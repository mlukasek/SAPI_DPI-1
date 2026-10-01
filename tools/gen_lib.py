"""Generate project library lib/SAPI.kicad_sym and lib/SAPI.pretty/*.kicad_mod.

SAPI-1 bus (ARB-1 / ARB-1C, peripheral slot X2..X8) and the card connector
FRB TY 517 6211 (62 pins, 2 rows x 31, pitch 2.5 mm, row spacing 5.0 mm).
Run:  python tools/gen_lib.py
"""
import os
from sexpr import Sym as S, dump

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEEPOUT_R = 3.0  # mm, around connector mounting holes (M1.6 nut ~3.5 mm across corners)

# pin -> signal name (KiCad overbar syntax), peripheral slot view
BUS = {
    1: '~{RTL}', 2: '~{HOLD}', 3: 'RDY', 4: 'STSTB', 5: '~{HLDA}', 6: '~{M1}',
    7: '~{REF}/INTE', 8: '~{RES}', 9: '~{MR}', 10: '~{IOR}', 11: '~{MW}', 12: '~{IOW}',
    13: '~{AEN}', 14: '~{DEN}', 15: '+5V', 16: '+5V', 17: '+5V', 18: '+5V',
    19: '0V', 20: '0V', 21: 'S1/MAP1', 22: 'S2/MAP2',
    23: 'A9', 24: 'A15', 25: 'A11', 26: 'A14', 27: 'A13', 28: 'A12', 29: 'A10', 30: 'A8',
    31: 'D4', 32: 'D3', 33: 'D6', 34: 'D5', 35: 'D2', 36: 'D7', 37: 'D0', 38: 'D1',
    39: 'A1', 40: 'A0', 41: 'A3', 42: 'A2', 43: 'A5', 44: 'A4', 45: 'A7', 46: 'A6',
    47: 'S3/-15V', 48: 'S4/UZ', 49: 'S5', 50: 'S6/+15V', 51: '+12V', 52: '+12V',
    53: '0V', 54: '0V', 55: '-5V', 56: '-5V', 57: '-12V', 58: '-12V',
    59: '~{INT1}', 60: 'FI2', 61: '~{INTA}', 62: '~{INT0}',
}


def font(size=1.27):
    return [S('effects'), [S('font'), [S('size'), size, size]]]


def prop(name, val, x, y, hide=False, justify=None):
    e = [S('property'), name, val, [S('at'), x, y, 0]]
    eff = font()
    if justify:
        eff.append([S('justify'), S(justify)])
    if hide:
        eff.append([S('hide'), S('yes')])
    e.append(eff)
    return e


def gen_symbol():
    rows = 31
    pitch = 2.54
    top = (rows - 1) / 2 * pitch  # y of first row
    w = 15.24  # half width of body
    plen = 5.08
    name = 'SAPI_Bus_62'
    sym = [S('symbol'), name,
           [S('pin_names'), [S('offset'), 1.016]],
           [S('exclude_from_sim'), S('no')], [S('in_bom'), S('yes')], [S('on_board'), S('yes')],
           prop('Reference', 'J', 0, top + 3.81),
           prop('Value', name, 0, -top - 3.81),
           prop('Footprint', 'SAPI:FRB_TY5176211_SAPI', 0, -top - 6.35, hide=True),
           prop('Datasheet', 'https://sapi.cz/sapi/arb-1.php', 0, -top - 8.89, hide=True),
           prop('Description', 'SAPI-1 internal bus ARB-1/ARB-1C, peripheral slot, FRB 62 pin (TY 517 6211)',
                0, -top - 11.43, hide=True),
           prop('ki_keywords', 'SAPI ARB-1 FRB TY517', 0, 0, hide=True)]
    body = [S('symbol'), name + '_0_1',
            [S('rectangle'), [S('start'), -w, top + 2.54], [S('end'), w, -top - 2.54],
             [S('stroke'), [S('width'), 0.254], [S('type'), S('default')]],
             [S('fill'), [S('type'), S('background')]]]]
    pins = [S('symbol'), name + '_1_1']
    for n in range(1, 63):
        row = (n - 1) // 2
        y = top - row * pitch
        if n % 2:
            x, ang = -w - plen, 0
        else:
            x, ang = w + plen, 180
        pins.append([S('pin'), S('passive'), S('line'), [S('at'), x, y, ang], [S('length'), plen],
                     [S('name'), BUS[n], font()], [S('number'), str(n), font()]])
    sym += [body, pins, [S('embedded_fonts'), S('no')]]
    lib = [S('kicad_symbol_lib'), [S('version'), 20251024], [S('generator'), 'dpi1_gen_lib'],
           [S('generator_version'), '10.0'], sym]
    path = os.path.join(ROOT, 'lib', 'SAPI.kicad_sym')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        f.write(dump(lib) + '\n')
    print('wrote', path)


def line(x1, y1, x2, y2, layer, w=0.12):
    return [S('fp_line'), [S('start'), x1, y1], [S('end'), x2, y2],
            [S('stroke'), [S('width'), w], [S('type'), S('solid')]], [S('layer'), layer]]


def rect(x1, y1, x2, y2, layer, w=0.12):
    return [S('fp_rect'), [S('start'), x1, y1], [S('end'), x2, y2],
            [S('stroke'), [S('width'), w], [S('type'), S('solid')]], [S('fill'), S('no')], [S('layer'), layer]]


def txt(kind, t, x, y, layer, size=1.0, thick=0.15, hide=False):
    e = [S('fp_text') if kind == 'user' else S('property')]
    if kind == 'user':
        e += [S('user'), t]
    else:
        e += [kind, t]
    e += [[S('at'), x, y, 0], [S('layer'), layer]]
    if hide:
        e.append([S('hide'), S('yes')])
    e.append([S('effects'), [S('font'), [S('size'), size, size], [S('thickness'), thick]]])
    return e


def gen_footprint():
    """Origin = pin 1. Odd pins x=0 (row closer to board edge), even pins x=5.
    Pins go +y (KiCad, y down) with pitch 2.5 mm. Board edge is at x=-10."""
    name = 'FRB_TY5176211_SAPI'
    fp = [S('footprint'), name, [S('version'), 20251024], [S('generator'), 'dpi1_gen_lib'],
          [S('generator_version'), '10.0'], [S('layer'), 'F.Cu'],
          [S('descr'), 'Tesla FRB TY 517 6211 62pin angled male, SAPI-1 card bus connector, '
                       'pitch 2.5mm, rows 5mm, card edge at x=-10mm from pin 1, mounting holes M1.6'],
          [S('tags'), 'SAPI FRB TY517 ARB-1'],
          txt('Reference', 'REF**', -5, -11, 'F.SilkS'),
          txt('Value', name, -5, 87, 'F.Fab'),
          [S('attr'), S('through_hole')]]
    # body outline (from DTR-1 / JPR-1V library), body front face flush with board edge (x=-10)
    y1, y2 = -9.0, 84.0
    fp.append(rect(-9.8, y1, -2, y2, 'F.SilkS'))
    fp.append(rect(-10, y1, -2, y2, 'F.Fab', 0.1))
    # contacts sticking out of the board edge (fab only)
    fp.append(rect(-14.4, -1.0, -10, 76.0, 'F.Fab', 0.1))
    fp.append(line(-15.6, -5.0, -10, -5.0, 'F.Fab', 0.1))
    fp.append(line(-15.6, 80.0, -10, 80.0, 'F.Fab', 0.1))
    fp.append(rect(-10.5, y1 - 0.5, 6.5, y2 + 0.5, 'F.CrtYd', 0.05))
    # key position marks (pairs 9/10, 19/20 ... 59/60) at 12.5 mm pitch
    for i, n in enumerate((9, 19, 29, 39, 49, 59)):
        y = 2.5 * ((n - 1) // 2)
        fp.append(line(-2, y, -0.9, y, 'F.SilkS'))
        fp.append(txt('user', 'ABCDEF'[i], -3.2, y - 1.25, 'F.SilkS', 0.8, 0.12))
    fp.append(txt('user', 'klic C6', -6, 42, 'F.SilkS', 1.0, 0.15))
    fp.append(txt('user', '1', -1.2, 0, 'F.SilkS', 0.8, 0.12))
    fp.append(txt('user', '${REFERENCE}', -6, 35, 'F.Fab', 1.0, 0.15))
    for n in range(1, 63):
        row = (n - 1) // 2
        x = 0.0 if n % 2 else 5.0
        y = row * 2.5
        shape = S('rect') if n == 1 else S('circle')
        fp.append([S('pad'), str(n), S('thru_hole'), shape, [S('at'), x, y], [S('size'), 1.5, 1.5],
                   [S('drill'), 0.85], [S('layers'), '*.Cu', '*.Mask']])
    for y in (-5.0, 80.0):
        fp.append([S('pad'), '', S('np_thru_hole'), S('circle'), [S('at'), -5.0, y], [S('size'), 2.0, 2.0],
                   [S('drill'), 2.0], [S('layers'), '*.Cu', '*.Mask']])
    # keep-out around the mounting holes: an M1.6 nut (+ wrench) is tightened from the
    # solder side, no tracks / vias / copper pour within r = 4 mm on both layers
    import math
    for i, y in enumerate((-5.0, 80.0)):
        pts = [[S('xy'), round(-5.0 + KEEPOUT_R * math.cos(a * math.pi / 16), 4),
                round(y + KEEPOUT_R * math.sin(a * math.pi / 16), 4)] for a in range(32)]
        fp.append([S('zone'), [S('layers'), 'F.Cu', 'B.Cu'], [S('name'), 'Nut keepout %d' % (i + 1)],
                   [S('hatch'), S('full'), 0.5], [S('connect_pads'), [S('clearance'), 0]],
                   [S('min_thickness'), 0.25],
                   [S('keepout'), [S('tracks'), S('not_allowed')], [S('vias'), S('not_allowed')],
                    [S('pads'), S('allowed')], [S('copperpour'), S('not_allowed')],
                    [S('footprints'), S('allowed')]],
                   [S('fill'), [S('thermal_gap'), 0.5], [S('thermal_bridge_width'), 0.5]],
                   [S('polygon'), [S('pts')] + pts]])
        fp.append([S('fp_circle'), [S('center'), -5.0, y], [S('end'), -5.0 + 1.75, y],
                   [S('stroke'), [S('width'), 0.1], [S('type'), S('solid')]], [S('fill'), S('no')],
                   [S('layer'), 'B.Fab']])
    fp.append([S('embedded_fonts'), S('no')])
    d = os.path.join(ROOT, 'lib', 'SAPI.pretty')
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, name + '.kicad_mod')
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        f.write(dump(fp) + '\n')
    print('wrote', path)


if __name__ == '__main__':
    gen_symbol()
    gen_footprint()
