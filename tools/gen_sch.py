"""Generate the initial DPI-1 schematic (DPI-1.kicad_sch) from a netlist description.

The schematic uses short wire stubs + net labels on every pin (no long wires),
power symbols for supply nets and no-connect flags on unused pins.
This script made rev 1.0 and is kept up to date (rev 1.2): it regenerates the schematic as it is.
Run:  python tools/gen_sch.py
"""
import os
import uuid as _uuid
from sexpr import Sym as S, parse, dump, find, findall

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KLIB = 'C:/Program Files/KiCad/10.0/share/kicad/symbols/'
PROJECT = 'DPI-1'
NS = _uuid.UUID('5a91d1a0-0000-4000-8000-445049310000')


def uid(*k):
    return str(_uuid.uuid5(NS, '/'.join(map(str, k))))


ROOT_UUID = uid('root')
POWER_NETS = {'+5V', '+3V3', 'GND'}
STUB = 2.54

# ----------------------------------------------------------------------------- library handling
_libcache = {}


def _lib(name):
    if name not in _libcache:
        if name == 'SAPI':
            path = os.path.join(ROOT, 'lib', 'SAPI.kicad_sym')
        else:
            path = KLIB + name + '.kicad_sym'
        _libcache[name] = {s[1]: s for s in findall(parse(open(path, encoding='utf8').read()), 'symbol')}
    return _libcache[name]


def lib_symbol(lib_id):
    """Return flattened symbol (list) named lib_id for the schematic lib_symbols section."""
    lib, name = lib_id.split(':')
    syms = _lib(lib)
    s = syms[name]
    ext = find(s, 'extends')
    if ext:
        base = syms[ext[1]]
        props = {p[1]: p for p in findall(s, 'property')}
        out = [S('symbol'), lib_id]
        for x in base[2:]:
            if isinstance(x, list) and x[0] == 'property' and x[1] in props:
                out.append(props.pop(x[1]))
            elif isinstance(x, list) and x[0] == 'symbol':
                out.append([S('symbol'), x[1].replace(ext[1] + '_', name + '_', 1)] + x[2:])
            else:
                out.append(x)
        for p in props.values():
            out.insert(len([y for y in out if not (isinstance(y, list) and y[0] == 'symbol')]), p)
        return _patch(lib_id, out)
    return _patch(lib_id, [S('symbol'), lib_id] + s[2:])


def _patch(lib_id, sym):
    # Pico: AGND (pin 33) is power_out like GND pin 3 -> ERC error when both are tied to GND.
    # AGND is used as plain ground here (GP26-28 are digital SPI), make it passive.
    if lib_id == 'MCU_Module:RaspberryPi_Pico_W':
        for u in findall(sym, 'symbol'):
            for p in findall(u, 'pin'):
                if find(p, 'number')[1] == '33':
                    p[1] = S('passive')
    return sym


def sym_pins(lib_id):
    """pin number -> list of (unit, x, y, angle, name, type, hidden)."""
    s = lib_symbol(lib_id)
    res = {}
    for u in findall(s, 'symbol'):
        parts = u[1].rsplit('_', 2)
        unit, style = int(parts[1]), int(parts[2])
        if style == 2:
            continue
        for p in findall(u, 'pin'):
            at = find(p, 'at')
            num = find(p, 'number')[1]
            res.setdefault(num, []).append(dict(unit=unit, x=float(at[1]), y=float(at[2]), a=int(float(at[3])),
                                                name=find(p, 'name')[1], type=str(p[1]),
                                                hidden=bool(find(p, 'hide'))))
    return res


# ----------------------------------------------------------------------------- schematic objects
items = []          # wires, labels, no_connects, symbols
used_libs = []
pwr_count = [0]
occupied = {}       # stub endpoint -> net (sanity check for accidental shorts)


def r(v):
    return round(v / 1.27) * 1.27


def transform(px, py, rot):
    x, y = px, -py
    for _ in range((rot // 90) % 4):
        x, y = y, -x
    return x, y


def outward(a, rot):
    """unit vector pointing away from the symbol for a pin with lib angle a."""
    dx, dy = {0: (-1, 0), 90: (0, 1), 180: (1, 0), 270: (0, -1)}[a]
    # lib angle given in lib coords (y up). pin at angle 0 extends to +x from connection point,
    # so outward is -x. Angle 90 extends to +y (up) -> outward is down (+y in sch).
    for _ in range((rot // 90) % 4):
        dx, dy = dy, -dx
    return dx, dy


def eff(size=1.27, justify=None, hide=False):
    e = [S('effects'), [S('font'), [S('size'), size, size]]]
    if justify:
        e.append([S('justify')] + [S(j) for j in justify.split()])
    if hide:
        e.append([S('hide'), S('yes')])
    return e


# ref -> (Manufacturer, MPN, Mouser PN)   (Mouser numbers verified 2026-10, see docs/navrh.md)
HDR = ('Würth Elektronik', '61304011121 (lámací lišta 1x40)', '710-61304011121')
PARTS = {}
for _r in ('U1', 'U2', 'U3', 'U4', 'U5', 'U6'):
    PARTS[_r] = ('Texas Instruments', 'SN74LVC245AN', '595-SN74LVC245AN')
for _r in ('U7', 'U8'):
    PARTS[_r] = ('Texas Instruments', 'SN74HCT574N', '595-SN74HCT574N')
PARTS['U9'] = ('Texas Instruments', 'CD74HCT273E', '595-CD74HCT273E')
for _r in ('U10', 'U11'):
    PARTS[_r] = ('Texas Instruments', 'SN74LS05N', '595-SN74LS05N')
PARTS['U12'] = ('Microchip', 'MCP100-450DI/TO', '579-MCP100-450DI/TO')
PARTS['A1'] = ('Raspberry Pi', 'SC1634 (Pico 2 WH)', '358-SC1634')
PARTS['J1'] = ('Tesla', 'TY 517 62 11', '')
PARTS['J2'] = ('Hirose', 'DM3AT-SF-PEJM5', '798-DM3AT-SF-PEJM5')
for _r in ('J3', 'J4', 'J5', 'J6', 'J7', 'J8', 'JP1', 'JP2'):
    PARTS[_r] = HDR
PARTS['TP1'] = PARTS['TP2'] = ('Keystone', '5000', '534-5000')
PARTS['TP3'] = PARTS['TP4'] = ('Keystone', '5001', '534-5001')
PARTS['SW1'] = PARTS['SW2'] = ('Omron', 'B3F-3150', '653-B3F-3150')
PARTS['D1'] = ('onsemi', '1N5817G', '863-1N5817G')
PARTS['D3'] = ('Kingbright', 'WP710A10GD', '604-WP710A10GD')
PARTS['D4'] = ('Kingbright', 'WP710A10YD', '604-WP710A10YD')
PARTS['R1'] = PARTS['R4'] = ('Yageo', 'MFR-25FBF52-1K', '603-MFR-25FBF52-1K')
PARTS['R2'] = ('Yageo', 'MFR-25FBF52-4K7', '603-MFR-25FBF52-4K7')
PARTS['R5'] = ('Yageo', 'MFR-25FBF52-680R', '603-MFR-25FBF52-680R')
PARTS['R6'] = ('Yageo', 'MFR-25FBF52-330R', '603-MFR-25FBF52-330R')
PARTS['R7'] = ('Yageo', 'MFR-25FBF52-10K', '603-MFR-25FBF52-10K')
PARTS['C16'] = ('KEMET', 'C322C221J1G5TA', '80-C322C221J1G5TA')
DNP = {'C16'}            # footprint on the board, not fitted by default
PARTS['RN1'] = ('Bourns', '4609X-101-103LF', '652-4609X-1LF-10K')
PARTS['RN2'] = ('Bourns', '4605X-101-472LF', '652-4605X-1LF-4.7K')
PARTS['RN3'] = ('Bourns', '4605X-101-103LF', '652-4605X-1LF-10K')
PARTS['C1'] = ('Panasonic', 'EEU-FC1E470H', '667-EEU-FC1E470H')
PARTS['C2'] = ('Panasonic', 'EEU-FR1H100', '667-EEU-FR1H100')
for _i in list(range(3, 14)) + [15]:
    PARTS['C%d' % _i] = ('KEMET', 'C322C104K5R5TA', '80-C322C104K5R')


def add_symbol(lib_id, ref, value, x, y, rot=0, unit=1, fp='', props=None, ref_at=None, val_at=None,
               in_bom=True, hide_val=False, fields_hidden=False):
    if lib_id not in used_libs:
        used_libs.append(lib_id)
    k = ('sym', ref, unit)
    e = [S('symbol'), [S('lib_id'), lib_id], [S('at'), x, y, rot], [S('unit'), unit],
         [S('exclude_from_sim'), S('no')], [S('in_bom'), S('yes' if in_bom else 'no')],
         [S('on_board'), S('yes')], [S('dnp'), S('yes' if ref in DNP else 'no')], [S('uuid'), uid(*k)]]
    ra = ref_at or (x, y - 5)
    va = val_at or (x, y + 5)
    fa = (360 - rot) % 360 if rot in (90, 270) else 0
    e.append([S('property'), 'Reference', ref, [S('at'), ra[0], ra[1], fa],
              eff(justify=ra[2] if len(ra) > 2 else None, hide=fields_hidden)])
    e.append([S('property'), 'Value', value, [S('at'), va[0], va[1], fa],
              eff(justify=va[2] if len(va) > 2 else None, hide=hide_val or fields_hidden)])
    e.append([S('property'), 'Footprint', fp, [S('at'), x, y, 0], eff(hide=True)])
    e.append([S('property'), 'Datasheet', '', [S('at'), x, y, 0], eff(hide=True)])
    props = dict(props or {})
    if ref in PARTS:
        props.update(zip(('Manufacturer', 'MPN', 'Mouser'), PARTS[ref]))
    for kk, vv in props.items():
        e.append([S('property'), kk, vv, [S('at'), x, y, 0], eff(hide=True)])
    for num in sym_pins(lib_id):
        e.append([S('pin'), num, [S('uuid'), uid(*k, 'pin', num)]])
    e.append([S('instances'), [S('project'), PROJECT,
                               [S('path'), '/' + ROOT_UUID, [S('reference'), ref], [S('unit'), unit]]]])
    items.append(e)


def add_wire(x1, y1, x2, y2):
    items.append([S('wire'), [S('pts'), [S('xy'), x1, y1], [S('xy'), x2, y2]],
                  [S('stroke'), [S('width'), 0], [S('type'), S('default')]], [S('uuid'), uid('w', x1, y1, x2, y2)]])


def add_label(net, x, y, d):
    ang = {(-1, 0): 180, (1, 0): 0, (0, -1): 90, (0, 1): 270}[d]
    just = 'left bottom' if ang in (0, 90) else 'right bottom'
    items.append([S('label'), net, [S('at'), x, y, ang], eff(justify=just), [S('uuid'), uid('l', net, x, y)]])


def add_power(net, x, y, d):
    if net == 'GND':
        rot = {(0, 1): 0, (1, 0): 90, (0, -1): 180, (-1, 0): 270}[d]
        lib_id = 'power:GND'
    else:
        rot = {(0, -1): 0, (-1, 0): 90, (0, 1): 180, (1, 0): 270}[d]
        lib_id = 'power:' + net
    pwr_count[0] += 1
    ref = '#PWR%03d' % pwr_count[0]
    tx, ty = transform(0, 5.08 if net != 'GND' else -5.08, rot)
    add_symbol(lib_id, ref, net, x, y, rot, ref_at=(x, y), val_at=(x + tx * 0.75, y + ty * 0.75),
               fields_hidden=False)
    # hide reference
    for p in findall(items[-1], 'property'):
        if p[1] == 'Reference':
            p[-1] = eff(hide=True)


def add_noconnect(x, y):
    items.append([S('no_connect'), [S('at'), x, y], [S('uuid'), uid('nc', x, y)]])


def place(lib_id, ref, value, x, y, nets, rot=0, unit=None, fp='', stub=STUB, props=None, ref_at=None,
          val_at=None, hide_val=False, in_bom=True, flags=None):
    """Place symbol and connect pins. nets: pin number -> net name, None = no-connect.
    Power pins of the same net lying next to each other (2.54 mm) are joined by a wire
    and get a single power symbol. flags: pin number -> rotation of a PWR_FLAG at the stub end."""
    pins = sym_pins(lib_id)
    units = {unit} if unit else {1}
    add_symbol(lib_id, ref, value, x, y, rot, unit or 1, fp, props, ref_at, val_at, hide_val=hide_val,
               in_bom=in_bom)
    done = set()
    power_ends = []
    for num, net in nets.items():
        cands = [p for p in pins[num] if p['unit'] in units or p['unit'] == 0]
        if not cands:
            raise ValueError('%s pin %s not in unit %s' % (ref, num, units))
        p = cands[0]
        tx, ty = transform(p['x'], p['y'], rot)
        px, py = r(x + tx), r(y + ty)
        if (px, py) in done:
            continue
        done.add((px, py))
        d = outward(p['a'], rot)
        if net is None:
            add_noconnect(px, py)
            continue
        ex, ey = r(px + d[0] * stub), r(py + d[1] * stub)
        key = (ex, ey)
        if key in occupied and occupied[key] != net:
            raise ValueError('stub collision at %s: %s vs %s (%s.%s)' % (key, occupied[key], net, ref, num))
        occupied[key] = net
        add_wire(px, py, ex, ey)
        if flags and num in flags:
            add_flag(ex, ey, flags[num])
        if net in POWER_NETS:
            power_ends.append((net, d, ex, ey))
        else:
            add_label(net, ex, ey, d)
    # group neighbouring power stubs
    power_ends.sort(key=lambda t: (t[0], t[1], t[2], t[3]))
    groups = []
    for t in power_ends:
        g = groups[-1] if groups else None
        if g and g[-1][0] == t[0] and g[-1][1] == t[1] and abs(g[-1][2] - t[2]) < 0.01 and                 abs(t[3] - g[-1][3] - 2.54) < 0.01 and t[1][1] == 0:
            g.append(t)
        else:
            groups.append([t])
    for g in groups:
        net, d, ex, ey = g[0]
        for a, b in zip(g, g[1:]):
            add_wire(ex, a[3], ex, b[3])
        for t in g[1:-1]:
            items.append([S('junction'), [S('at'), ex, t[3]], [S('diameter'), 0], [S('color'), 0, 0, 0, 0],
                          [S('uuid'), uid('j', ex, t[3])]])
        add_power(net, ex, ey, d)


def add_flag(x, y, rot):
    pwr_count[0] += 1
    add_symbol('power:PWR_FLAG', '#FLG%03d' % pwr_count[0], 'PWR_FLAG', x, y, rot, ref_at=(x, y), val_at=(x, y),
               fields_hidden=True)


# ----------------------------------------------------------------------------- circuit
FP_DIP20 = 'Package_DIP:DIP-20_W7.62mm_Socket'
FP_DIP14 = 'Package_DIP:DIP-14_W7.62mm_Socket'
FP_R = 'Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal'
FP_R_V = 'Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P2.54mm_Vertical'
FP_C = 'Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm'
FP_CP = 'Capacitor_THT:CP_Radial_D5.0mm_P2.00mm'
G = 2.54

BUSNET = {
    1: '~{RTL}', 2: '~{HOLD}', 3: 'RDY', 4: None, 5: '~{HLDA}', 6: '~{M1}', 7: None, 8: '~{RES}',
    9: '~{MR}', 10: '~{IOR}', 11: '~{MW}', 12: '~{IOW}', 13: '~{AEN}', 14: None,
    15: '+5V', 16: '+5V', 17: '+5V', 18: '+5V', 19: 'GND', 20: 'GND', 21: 'MAP1', 22: 'MAP2',
    23: 'A9', 24: 'A15', 25: 'A11', 26: 'A14', 27: 'A13', 28: 'A12', 29: 'A10', 30: 'A8',
    31: 'D4', 32: 'D3', 33: 'D6', 34: 'D5', 35: 'D2', 36: 'D7', 37: 'D0', 38: 'D1',
    39: 'A1', 40: 'A0', 41: 'A3', 42: 'A2', 43: 'A5', 44: 'A4', 45: 'A7', 46: 'A6',
    47: None, 48: None, 49: None, 50: None, 51: None, 52: None, 53: 'GND', 54: 'GND',
    55: None, 56: None, 57: None, 58: None, 59: '~{INT1}', 60: None, 61: '~{INTA}', 62: '~{INT0}',
}

PB = ['PB%d' % i for i in range(8)]


def lvc245(ref, x, y, dirnet, oenet, a, b, note):
    """74LVC245: a = list of 8 nets for A0..A7 (bus side), b = list for B0..B7 (Pico side)."""
    nets = {'1': dirnet, '19': oenet, '10': 'GND', '20': '+3V3'}
    for i in range(8):
        nets[str(2 + i)] = a[i]
        nets[str(18 - i)] = b[i]
    place('74xx:74HC245', ref, 'SN74LVC245AN', x, y, nets, fp=FP_DIP20,
          ref_at=(x + 2.54, y - 22.86, 'left'), val_at=(x + 2.54, y + 22.86, 'left'))
    add_text(note, x, y + 29.21)


def add_text(t, x, y, size=1.27):
    items.append([S('text'), t, [S('exclude_from_sim'), S('no')], [S('at'), x, y, 0],
                  eff(size=size), [S('uuid'), uid('t', t, x, y)]])


def build():
    # ---- bus connector
    place('SAPI:SAPI_Bus_62', 'J1', 'SAPI bus (TY 517 6211)', 50.8, 110.49,
          {str(k): v for k, v in BUSNET.items()}, fp='SAPI:FRB_TY5176211_SAPI',
          ref_at=(50.8, 68.58), val_at=(50.8, 152.4))
    add_text('Sbernice SAPI-1 ARB-1C (slot periferie, klic C6)', 50.8, 66.04, 1.5)

    # ---- address / data / control input buffers (3.3 V)
    lvc245('U1', 116.84, 55.88, '+3V3', '~{OE_AL}', ['A%d' % i for i in range(8)], PB, 'A0-A7 -> PB')
    lvc245('U2', 116.84, 119.38, '+3V3', '~{OE_AH}', ['A%d' % i for i in range(8, 16)], PB, 'A8-A15 -> PB')
    lvc245('U3', 116.84, 182.88, 'DIR_D', '~{OE_D}', ['D%d' % i for i in range(8)], PB,
           'D0-D7 <-> PB (DIR_D=H: sbernice->Pico)')
    # U4: A = Pico side, B = bus side, DIR = MASTER (L = bus -> Pico, also when +5V is missing)
    lvc245('U4', 177.8, 55.88, 'MASTER', 'GND', ['~{P_MR}', '~{P_MW}', '~{P_IOR}', '~{P_IOW}', 'GND', 'GND', 'GND', 'GND'],
           ['~{MR}', '~{MW}', '~{IOR}', '~{IOW}', 'GND', 'GND', 'GND', 'GND'],
           'Strobe: A=Pico, B=sbernice, DIR=MASTER')
    lvc245('U5', 177.8, 119.38, '+3V3', 'GND', ['~{M1}', '~{INTA}', 'GND', 'GND', 'GND', 'GND', 'GND', 'GND'],
           ['~{P_M1}', '~{P_INTA}', None, None, None, None, None, None], '/M1, /INTA -> Pico')
    lvc245('U6', 177.8, 182.88, '+3V3', '~{OE_ST}',
           ['~{RES}', '~{HLDA}', '~{AEN}', 'MAP1', 'MAP2', '~{BTN}', 'CFG1', 'CFG2'], PB, 'Stavovy registr')

    # ---- bus master address latches + control latch (5 V)
    for ref, y, clk, base in (('U7', 55.88, 'CLK_AL', 0), ('U8', 119.38, 'CLK_AH', 8)):
        nets = {'1': '~{MASTER}', '11': clk, '10': 'GND', '20': '+5V'}
        for i in range(8):
            nets[str(2 + i)] = PB[i]
            nets[str(19 - i)] = 'A%d' % (base + i)
        place('74xx:74HCT574', ref, '74HCT574', 238.76, y, nets, fp=FP_DIP20,
              ref_at=(241.3, y - 22.86, 'left'), val_at=(241.3, y + 22.86, 'left'))
        add_text('PB -> A%d-A%d (bus master)' % (base, base + 7), 238.76, y + 29.21)
    q = ['MASTER', 'HOLD_O', 'RTL_O', 'INT0_O', 'INT1_O', 'MAP1_O', 'MAP2_O', 'LED_O']
    dpin = ['3', '4', '7', '8', '13', '14', '17', '18']
    qpin = ['2', '5', '6', '9', '12', '15', '16', '19']
    nets = {'1': '~{POR}', '11': 'CLK_CTL', '10': 'GND', '20': '+5V'}
    for i in range(8):
        nets[dpin[i]] = PB[i]
        nets[qpin[i]] = q[i]
    place('74xx:74HCT273', 'U9', '74HCT273', 238.76, 182.88, nets, fp=FP_DIP20,
          ref_at=(241.3, 160.02, 'left'), val_at=(241.3, 205.74, 'left'))
    add_text('Ridici latch', 238.76, 212.09)

    # ---- open collector drivers 74LS05
    gates = [('U10', 1, 'MASTER', '~{MASTER}'), ('U10', 2, 'HOLD_O', '~{HOLD}'), ('U10', 3, 'RTL_O', '~{RTL_OC}'),
             ('U10', 4, 'INT0_O', '~{INT0}'), ('U10', 5, 'INT1_O', '~{INT1}'), ('U10', 6, 'WAIT', 'RDY'),
             ('U11', 1, 'MAP1_O', 'MAP1'), ('U11', 2, 'MAP2_O', 'MAP2'), ('U11', 3, 'GND', None),
             ('U11', 4, 'GND', None), ('U11', 5, 'GND', None), ('U11', 6, 'GND', None)]
    io = {1: ('1', '2'), 2: ('3', '4'), 3: ('5', '6'), 4: ('9', '8'), 5: ('11', '10'), 6: ('13', '12')}
    for i, (ref, u, a, yv) in enumerate(gates):
        col, row = divmod(i, 6)
        x = 292.1 + col * 40.64
        y = 45.72 + row * 12.7
        ip, op = io[u]
        place('74xx:74LS05', ref, '74LS05', x, y, {ip: a, op: yv}, unit=u, fp=FP_DIP14,
              ref_at=(x, y - 3.81), val_at=(x, y + 3.81), hide_val=True)
    for ref, x in (('U10', 292.1), ('U11', 332.74)):
        place('74xx:74LS05', ref, '74LS05', x, 133.35, {'14': '+5V', '7': 'GND'}, unit=7, fp=FP_DIP14,
              ref_at=(x + 2.54, 127, 'left'), val_at=(x + 2.54, 139.7, 'left'))
    add_text('OC budice sbernice (74LS05)', 312.42, 36.83, 1.5)

    # ---- Raspberry Pi Pico 2 W
    pico = {'1': 'PB0', '2': 'PB1', '3': 'GND', '4': 'PB2', '5': 'PB3', '6': 'PB4', '7': 'PB5', '8': 'GND',
            '9': 'PB6', '10': 'PB7', '11': '~{OE_AL}', '12': '~{OE_AH}', '13': 'GND', '14': '~{OE_D}',
            '15': 'DIR_D', '16': '~{P_MR}', '17': '~{P_MW}', '18': 'GND', '19': '~{P_IOR}', '20': '~{P_IOW}',
            '21': '~{P_M1}', '22': '~{P_INTA}', '23': 'GND', '24': 'WAIT', '25': 'CLK_AL', '26': 'CLK_AH',
            '27': 'CLK_CTL', '28': 'GND', '29': '~{OE_ST}', '30': '~{RUN}', '31': 'SD_SCK', '32': 'SD_MOSI',
            '33': 'GND', '34': 'SD_MISO', '35': None, '36': '+3V3', '37': '3V3_EN', '38': 'GND', '39': 'VSYS',
            '40': 'VBUS'}
    place('MCU_Module:RaspberryPi_Pico_W', 'A1', 'Raspberry Pi Pico 2 W', 381.0, 101.6, pico,
          fp='Module:RaspberryPi_Pico_Common_THT', ref_at=(363.22, 60.96, 'left'), val_at=(386.08, 60.96, 'left'))
    add_text('Pico 2 W v patici (2x dutá lišta 1x20), anténa k přední hraně', 381.0, 146.05)

    # ---- power
    place('Device:D_Schottky', 'D1', '1N5817', 309.88, 167.64, {'2': '+5V', '1': 'VSYS'}, rot=0,
          fp='Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal', ref_at=(309.88, 163.83), val_at=(309.88, 171.45),
          flags={'1': 0})
    place('Device:C_Polarized', 'C1', '47u/25V', 284.48, 172.72, {'1': '+5V', '2': 'GND'}, fp=FP_CP,
          ref_at=(287.02, 171.45, 'left'), val_at=(287.02, 173.99, 'left'), flags={'1': 90})
    place('Device:C_Polarized', 'C2', '10u/50V', 337.82, 172.72, {'1': '+3V3', '2': 'GND'}, fp=FP_CP,
          ref_at=(340.36, 171.45, 'left'), val_at=(340.36, 173.99, 'left'))
    add_text('Napájení: +5V sběrnice -> 1N5817 -> VSYS (USB lze připojit současně)', 309.88, 156.21)
    # decoupling 100n: U1..U6 on 3V3, U7..U11 on 5V
    for i in range(11):
        ref = 'C%d' % (3 + i)
        x = 284.48 + (i % 6) * 10.16
        y = 200.66 + (i // 6) * 22.86
        net = '+3V3' if i < 6 else '+5V'
        place('Device:C', ref, '100n', x, y, {'1': net, '2': 'GND'}, fp=FP_C,
              ref_at=(x + 2.54, y - 1.27, 'left'), val_at=(x + 2.54, y + 1.27, 'left'))
    add_text('Blokování U1-U6 (+3V3), U7-U11 (+5V)', 309.88, 189.23)

    # ---- power-on reset of control latch: supervisor MCP100-450 (TO-92 'D' bondout: RST, VDD, VSS)
    place('Power_Supervisor:MCP100-450D', 'U12', 'MCP100-450DI/TO', 251.46, 246.38,
          {'1': '~{POR}', '2': '+5V', '3': 'GND'}, fp='Package_TO_SOT_THT:TO-92_Inline',
          ref_at=(245.11, 243.84, 'right'), val_at=(245.11, 248.92, 'right'))
    add_text('POR: nulování latche U9 (+5V < 4,38 V, po náběhu ~350 ms)', 248.92, 227.33)

    # ---- pull-ups / pull-downs
    rn1 = {'1': '+3V3', '2': '~{OE_AL}', '3': '~{OE_AH}', '4': '~{OE_D}', '5': '~{OE_ST}', '6': '~{BTN}',
           '7': 'CFG1', '8': 'CFG2', '9': 'DIR_D'}
    place('Device:R_Network08', 'RN1', '10k', 157.48, 241.3, rn1, fp='Resistor_THT:R_Array_SIP9',
          ref_at=(144.78, 238.76, 'right'), val_at=(144.78, 241.3, 'right'))
    place('Device:R_Network04', 'RN2', '4k7', 190.5, 241.3,
          {'1': 'GND', '2': 'CLK_AL', '3': 'CLK_AH', '4': 'CLK_CTL', '5': None}, rot=180,
          fp='Resistor_THT:R_Array_SIP5', ref_at=(198.12, 236.22, 'left'), val_at=(198.12, 238.76, 'left'))
    place('Device:R', 'R1', '1k', 210.82, 241.3, {'1': 'WAIT', '2': 'GND'}, fp=FP_R,
          ref_at=(213.36, 240.03, 'left'), val_at=(213.36, 242.57, 'left'))
    place('Device:R', 'R2', '4k7', 223.52, 241.3, {'1': '+5V', '2': '~{MASTER}'}, fp=FP_R,
          ref_at=(226.06, 240.03, 'left'), val_at=(226.06, 242.57, 'left'))
    add_text('Klidové stavy: /OE neaktivní, hodiny latchí a WAIT v L, ~MASTER v H', 177.8, 223.52)

    # ---- user I/O
    place('Switch:SW_Push', 'SW1', 'RESET Pico', 50.8, 190.5, {'1': '~{RUN}', '2': 'GND'},
          fp='Button_Switch_THT:SW_SPST_Omron_B3F-315x_Angled', props={'MPN': 'Omron B3F-3150'}, ref_at=(50.8, 186.69), val_at=(50.8, 194.31))
    place('Switch:SW_Push', 'SW2', 'BTN', 50.8, 205.74, {'1': '~{BTN}', '2': 'GND'},
          fp='Button_Switch_THT:SW_SPST_Omron_B3F-315x_Angled', props={'MPN': 'Omron B3F-3150'}, ref_at=(50.8, 201.93), val_at=(50.8, 209.55))
    place('Connector_Generic:Conn_01x02', 'JP1', 'CFG1', 50.8, 223.52, {'1': 'CFG1', '2': 'GND'},
          fp='Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical', rot=180,
          ref_at=(43.18, 222.25, 'right'), val_at=(43.18, 224.79, 'right'))
    place('Connector_Generic:Conn_01x02', 'JP2', 'CFG2', 50.8, 236.22, {'1': 'CFG2', '2': 'GND'},
          fp='Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical', rot=180,
          ref_at=(43.18, 234.95, 'right'), val_at=(43.18, 237.49, 'right'))
    place('Device:R', 'R4', '1k', 81.28, 190.5, {'1': 'LED_O', '2': 'LED_A'}, fp=FP_R,
          ref_at=(83.82, 189.23, 'left'), val_at=(83.82, 191.77, 'left'))
    place('Device:LED', 'D3', 'LED zelená (uživ.)', 81.28, 203.2, {'2': 'LED_A', '1': 'GND'}, rot=90,
          fp='LED_THT:LED_D3.0mm_Horizontal_O3.81mm_Z2.0mm', ref_at=(85.09, 201.93, 'left'), val_at=(85.09, 204.47, 'left'))
    place('Device:R', 'R5', '680', 81.28, 226.06, {'1': '+3V3', '2': 'PWR_A'}, fp=FP_R,
          ref_at=(83.82, 224.79, 'left'), val_at=(83.82, 227.33, 'left'))
    place('Device:LED', 'D4', 'LED žlutá (napájení)', 81.28, 238.76, {'2': 'PWR_A', '1': 'GND'}, rot=90,
          fp='LED_THT:LED_D3.0mm_Horizontal_O3.81mm_Z2.0mm', ref_at=(85.09, 237.49, 'left'), val_at=(85.09, 240.03, 'left'))
    add_text('Ovládání a indikace', 50.8, 180.34, 1.5)

    # ---- SD card
    sd = {'1': 'SD_DAT2', '2': 'GND', '3': 'SD_MOSI', '4': '+3V3', '5': 'SD_SCK', '6': 'GND', '7': 'SD_MISO',
          '8': 'SD_DAT1', 'SH': 'GND'}
    place('Connector:Micro_SD_Card', 'J2', 'microSD (SPI, CS=GND)', 381.0, 203.2, sd,
          fp='Connector_Card:microSD_HC_Hirose_DM3AT-SF-PEJM5', ref_at=(358.14, 187.96, 'left'),
          val_at=(358.14, 220.98, 'left'))
    place('Device:R_Network04', 'RN3', '10k', 345.44, 241.3,
          {'1': '+3V3', '2': 'SD_MOSI', '3': 'SD_MISO', '4': 'SD_DAT1', '5': 'SD_DAT2'},
          fp='Resistor_THT:R_Array_SIP5', ref_at=(337.82, 238.76, 'right'), val_at=(337.82, 241.3, 'right'))
    place('Device:C', 'C15', '100n', 393.7, 236.22, {'1': '+3V3', '2': 'GND'}, fp=FP_C,
          ref_at=(396.24, 234.95, 'left'), val_at=(396.24, 237.49, 'left'))
    add_text('SD karta na SPI1 (GP26-28), CS trvale aktivní (kompatibilní s MZPico)', 381.0, 182.88)
    add_text('Slot push-push (rev 1.2), kontakt vložené karty nezapojený', 381.0, 186.69)

    # ---- rev 1.2: series resistor in /RTL, /RES pull-down, optional capacitor on /INT1
    place('Device:R', 'R6', '330R', 309.88, 294.64, {'1': '~{RTL}', '2': '~{RTL_OC}'}, fp=FP_R_V,
          ref_at=(312.42, 293.37, 'left'), val_at=(312.42, 295.91, 'left'))
    place('Device:R', 'R7', '10k', 335.28, 294.64, {'1': '~{RES}', '2': 'GND'}, fp=FP_R,
          ref_at=(337.82, 293.37, 'left'), val_at=(337.82, 295.91, 'left'))
    place('Device:C', 'C16', '220p', 360.68, 294.64, {'1': '~{INT1}', '2': 'GND'}, fp=FP_C,
          ref_at=(363.22, 293.37, 'left'), val_at=(363.22, 295.91, 'left'))
    add_text('Rev 1.2', 335.28, 276.86, 1.5)
    add_text('R6: /RTL z U10 přes 330R (LS05 vybíjí 20u na JPR-1V), stojící odpor', 335.28, 307.34)
    add_text('R7: pull-down /RES (při vypnutém SAPI čte L), volitelný', 335.28, 311.15)
    add_text('C16: /INT1 (NMI) proti špičkám při WAIT, neosazuje se (DNP)', 335.28, 314.96)

    # ---- debug / measurement headers (logic analyser)
    PICO_NAMES = {}
    for k, v in pico.items():
        PICO_NAMES[k] = v
    # J3 parallel to Pico pins 1..20, J4 parallel to Pico pins 40..21 (same physical order on the PCB)
    place('Connector:Conn_01x20_Pin', 'J3', 'Pico 1-20', 444.5, 101.6,
          {str(i): pico[str(i)] for i in range(1, 21)}, fp='Connector_PinHeader_2.54mm:PinHeader_1x20_P2.54mm_Vertical',
          ref_at=(444.5, 73.66), val_at=(444.5, 129.54))
    place('Connector:Conn_01x20_Pin', 'J4', 'Pico 40-21', 495.3, 101.6,
          {str(i): pico[str(41 - i)] for i in range(1, 21)},
          fp='Connector_PinHeader_2.54mm:PinHeader_1x20_P2.54mm_Vertical',
          ref_at=(495.3, 73.66), val_at=(495.3, 129.54))
    add_text('Měřicí lišty souběžně s paticí Pico (logický analyzátor)', 469.9, 66.04, 1.5)
    hdr = {
        'J5': ('BUS CTRL', ['GND', '~{MR}', '~{MW}', '~{IOR}', '~{IOW}', '~{M1}', 'RDY', '~{INTA}', '~{INT0}',
                            '~{RES}', '~{HOLD}', '~{HLDA}']),
        'J6': ('D0-D7', ['GND'] + ['D%d' % i for i in range(8)] + ['GND']),
        'J7': ('A0-A7', ['GND'] + ['A%d' % i for i in range(8)] + ['GND']),
        'J8': ('A8-A15', ['GND'] + ['A%d' % i for i in range(8, 16)] + ['GND']),
    }
    for i, (ref, (val, nets)) in enumerate(hdr.items()):
        x = 436.88 + i * 35.56
        n = len(nets)
        y = 182.88
        place('Connector:Conn_01x%02d_Pin' % n, ref, val, x, y, {str(k + 1): nets[k] for k in range(n)},
              fp='Connector_PinHeader_2.54mm:PinHeader_1x%02d_P2.54mm_Vertical' % n,
              ref_at=(x, y - 17.78), val_at=(x, y + 17.78))
    add_text('Měřicí lišty na straně sběrnice SAPI', 487.68, 157.48, 1.5)
    for i, (ref, net) in enumerate((('TP1', '+5V'), ('TP2', '+3V3'), ('TP3', 'GND'), ('TP4', 'GND'))):
        x = 441.96 + i * 15.24
        place('Connector:TestPoint', ref, net, x, 223.52, {'1': net},
              fp='TestPoint:TestPoint_Loop_D2.50mm_Drill1.0mm', ref_at=(x + 1.27, 218.44, 'left'),
              val_at=(x + 1.27, 220.98, 'left'))
    add_text('Měřicí očka', 464.82, 213.36, 1.5)


def write():
    build()
    lib_syms = [S('lib_symbols')] + [lib_symbol(l) for l in used_libs]
    sch = [S('kicad_sch'), [S('version'), 20250114], [S('generator'), 'eeschema'], [S('generator_version'), '9.0'],
           [S('uuid'), ROOT_UUID], [S('paper'), 'A2'],
           [S('title_block'), [S('title'), 'DPI-1 - Raspberry Pi Pico 2 W pro SAPI-1'], [S('date'), '2026-11-04'],
            [S('rev'), '1.2'], [S('company'), 'SAPI-1 / 8bity.cz'],
            [S('comment'), 1, 'Karta na sběrnici ARB-1C (JPR-1V, Z80). Popis: docs/navrh.md'],
            [S('comment'), 2, 'Pico 2 W: GP0-7 = PB (multiplex A/D/stav/latch), GP8-11 /OE+DIR, GP12-17 řízení']],
           lib_syms] + items + [[S('sheet_instances'), [S('path'), '/', [S('page'), '1']]],
                                [S('embedded_fonts'), S('no')]]
    path = os.path.join(ROOT, 'DPI-1.kicad_sch')
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        f.write(dump(sch) + '\n')
    print('wrote', path, len(items), 'items')


if __name__ == '__main__':
    write()
