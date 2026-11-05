"""Project library of DPI-1S: smd/lib/DPI-1S.kicad_sym and smd/lib/DPI-1S.pretty/.

RaspberryPi_Pico_2_W_SMD
    KiCad symbol MCU_Module:RaspberryPi_Pico_W plus the pads on the module bottom as pins: test points TP1-TP6
    (TP1 GND, TP2 USB D-, TP3 USB D+, TP6 BOOTSEL; Pico 2 W datasheet 2.1) and the debug pads D1-D3 (SWCLK, GND,
    SWDIO). AGND (pin 33) is passive (see tools/gen_sch.py).
RaspberryPi_Pico_2_W_SMD (footprint)
    KiCad Module:RaspberryPi_Pico_W_SMD ("supports Raspberry Pi Pico 2 W"; pad positions checked against the SMT
    footprint in the Pico 2 W datasheet, figure 5) without its RF keep-out beyond the module end.
LED_LiteOn_LTST-S270
    Side-looking chip LED Lite-On LTST-S270xxKT (1.65 x 1.15 x 0.6 mm). Pads 1.1 x 1.1 mm, gap 0.9 mm (datasheet,
    "Suggest Soldering Pad Dimensions"). Pad 1 = cathode, pad 2 = anode. Body 0.68 mm deep centred on the pads, the
    lens sticks out 0.47 mm to -y: the light goes to -y.
SW_Yuandi_TS-1091C_Horizontal_H7.5
    Side-push SMD tact switch 4.5 x 4.5 mm, Yuandi TS-1091C-A9B3-D2 (H = 7.5 mm from the body back to the actuator
    tip; the same pattern: Ensheng ES414X, G-Switch GT-TC072). From the Yuandi drawing: pads 1, 2 1.0 x 1.9 mm,
    3.0 mm apart, and the plated slot 1.1 x 0.5 mm (pad 1.8 x 1.1 mm) for the front metal tab, 1.8 mm in front of the
    pads. Origin = centre of the body (2.83 mm deep incl. the front plate), the actuator (dia 2.4 mm) goes to +y.

Run:  python smd/tools/gen_lib.py
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SMD = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(os.path.dirname(SMD), 'tools'))
from sexpr import Sym as S, parse, dump, find, findall  # noqa: E402

FPLIB = 'C:/Program Files/KiCad/10.0/share/kicad/footprints/'

LIB = 'DPI-1S'
PICO = 'RaspberryPi_Pico_2_W_SMD'

# number: (name, electrical type, side x, y)   right side x = 22.86 (pin towards -x), left side x = -22.86
PICO_EXTRA = {
    'TP2': ('USB_DM', 'bidirectional', 22.86, 30.48),
    'TP3': ('USB_DP', 'bidirectional', 22.86, 27.94),
    'TP1': ('GND', 'passive', 22.86, 25.4),
    'TP6': ('BOOTSEL', 'passive', 22.86, 20.32),
    'TP4': ('WL_GPIO1', 'passive', 22.86, 17.78),
    'TP5': ('WL_GPIO0/LED', 'passive', 22.86, 15.24),
    'D1': ('SWCLK', 'input', -22.86, -25.4),
    'D2': ('GND', 'passive', -22.86, -27.94),
    'D3': ('SWDIO', 'bidirectional', -22.86, -30.48),
}


def font(size=1.27):
    return [S('effects'), [S('font'), [S('size'), size, size]]]


def gen_pico():
    import gen_sch                        # tools/gen_sch.py: flattens the derived KiCad symbol
    sym = copy.deepcopy(gen_sch.lib_symbol('MCU_Module:RaspberryPi_Pico_W'))
    sym[1] = PICO
    template = None
    for u in findall(sym, 'symbol'):
        u[1] = u[1].replace('RaspberryPi_Pico_W_', PICO + '_', 1)
        for p in findall(u, 'pin'):
            num = find(p, 'number')[1]
            if num == '33':
                p[1] = S('passive')          # AGND used as plain ground
            if num == '21':
                template = (u, p)
    unit, tp = template
    for num, (name, typ, x, y) in PICO_EXTRA.items():
        p = copy.deepcopy(tp)
        p[1] = S(typ)
        at = find(p, 'at')
        at[1], at[2], at[3] = x, y, 180 if x > 0 else 0
        find(p, 'name')[1] = name
        find(p, 'number')[1] = num
        unit.append(p)
    for prop in findall(sym, 'property'):
        if prop[1] == 'Value':
            prop[2] = PICO
        elif prop[1] == 'Footprint':
            prop[2] = 'DPI-1S:RaspberryPi_Pico_2_W_SMD'
        elif prop[1] == 'Datasheet':
            prop[2] = 'https://datasheets.raspberrypi.com/picow/pico-2-w-datasheet.pdf'
        elif prop[1] == 'Description':
            prop[2] = ('Raspberry Pi Pico 2 W soldered as an SMD module, with the bottom pads TP1-TP6 '
                       '(USB D-/D+, BOOTSEL) and D1-D3 (SWD)')
    return sym


def gen_symbols():
    lib = [S('kicad_symbol_lib'), [S('version'), 20251024], [S('generator'), 'dpi1s_gen_lib'],
           [S('generator_version'), '10.0'], gen_pico()]
    path = os.path.join(SMD, 'lib', LIB + '.kicad_sym')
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


def gen_led():
    name = 'LED_LiteOn_LTST-S270'
    fp = [S('footprint'), name, [S('version'), 20251024], [S('generator'), 'dpi1s_gen_lib'],
          [S('generator_version'), '10.0'], [S('layer'), 'F.Cu'],
          [S('descr'), 'Lite-On LTST-S270xxKT side-looking chip LED 1.65x1.15x0.6mm, light towards -y, '
                       'https://www.lcsc.com/datasheet/C125113.pdf'],
          [S('tags'), 'LED side view LiteOn LTST-S270'],
          txt('Reference', 'REF**', 0, 1.6, 'F.SilkS', 0.8, 0.12),
          txt('Value', name, 0, 2.8, 'F.Fab', 0.6, 0.09),
          [S('attr'), S('smd')]]
    body, lens = 0.34, 0.81              # body half depth, lens front (-y)
    fp.append(rect(-0.825, -body, 0.825, body, 'F.Fab', 0.1))
    fp.append(rect(-0.6, -lens, 0.6, -body, 'F.Fab', 0.1))
    fp.append(line(-0.825, 0.1, -0.5, body, 'F.Fab', 0.1))          # cathode corner
    # silk: back edge between the pads and a cathode mark beside pad 1
    fp.append(line(-0.35, 0.75, 0.35, 0.75, 'F.SilkS'))
    fp.append(line(-1.75, -0.55, -1.75, 0.55, 'F.SilkS'))
    fp.append(rect(-1.85, -1.05, 1.85, 0.85, 'F.CrtYd', 0.05))
    fp.append(txt('user', '${REFERENCE}', 0, 0, 'F.Fab', 0.4, 0.06))
    for num, x in (('1', -1.0), ('2', 1.0)):
        fp.append([S('pad'), num, S('smd'), S('roundrect'), [S('at'), x, 0], [S('size'), 1.1, 1.1],
                   [S('layers'), 'F.Cu', 'F.Mask', 'F.Paste'], [S('roundrect_rratio'), 0.1]])
    fp.append([S('embedded_fonts'), S('no')])
    d = os.path.join(SMD, 'lib', LIB + '.pretty')
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, name + '.kicad_mod')
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        f.write(dump(fp) + '\n')
    print('wrote', path)


SW_H = 7.5              # TS-1091C-A9: body back to actuator tip


def gen_switch():
    """Yuandi TS-1091C, along the mounting axis u from the lead tips: body back u = 0.47, lead ends 1.30, front plate
    outer face 3.30 (0.25 mm thick, its tab goes into the slot), actuator tip 0.47 + H. Origin at u = 1.885."""
    name = 'SW_Yuandi_TS-1091C_Horizontal_H%g' % SW_H
    u0 = 1.885
    back, front, tip = 0.47 - u0, 3.30 - u0, 0.47 + SW_H - u0
    slot_y = 3.30 - 0.125 - u0                 # the tab in the middle of the front plate
    pad_y = slot_y - 1.80 - 0.95               # pad centre: pad length 1.9, its front edge 1.8 behind the slot centre
    fp = [S('footprint'), name, [S('version'), 20251024], [S('generator'), 'dpi1s_gen_lib'],
          [S('generator_version'), '10.0'], [S('layer'), 'F.Cu'],
          [S('descr'), 'Side-push SMD tact switch 4.5x4.5mm, Yuandi TS-1091C-A9B3-D2 (H=%gmm), actuator towards +y, '
                       'https://www.lcsc.com/datasheet/C2874587.pdf' % SW_H],
          [S('tags'), 'switch tact side push right angle SMD 4.5x4.5 Yuandi TS-1091C'],
          txt('Reference', 'REF**', 0, back - 1.6, 'F.SilkS', 0.8, 0.12),
          txt('Value', name, 0, tip + 1.0, 'F.Fab', 0.6, 0.09),
          [S('attr'), S('smd')]]
    fp.append(rect(-2.25, back, 2.25, front, 'F.Fab', 0.1))
    fp.append(rect(-1.2, front, 1.2, tip, 'F.Fab', 0.1))
    # silk: the body sides between the pads and the slot, and the front plate beside the slot
    for x in (-2.35, 2.35):
        fp.append(line(x, pad_y + 1.15, x, front + 0.1, 'F.SilkS'))
    fp.append(line(-2.35, front + 0.1, -1.1, front + 0.1, 'F.SilkS'))
    fp.append(line(1.1, front + 0.1, 2.35, front + 0.1, 'F.SilkS'))
    fp.append(rect(-2.6, pad_y - 1.2, 2.6, tip + 0.25, 'F.CrtYd', 0.05))
    fp.append(txt('user', '${REFERENCE}', 0, 0, 'F.Fab', 0.6, 0.09))
    for num, x in (('1', -1.5), ('2', 1.5)):
        fp.append([S('pad'), num, S('smd'), S('roundrect'), [S('at'), x, round(pad_y, 4)], [S('size'), 1.0, 1.9],
                   [S('layers'), 'F.Cu', 'F.Mask', 'F.Paste'], [S('roundrect_rratio'), 0.1]])
    fp.append([S('pad'), 'MP', S('thru_hole'), S('oval'), [S('at'), 0, round(slot_y, 4)], [S('size'), 1.8, 1.1],
               [S('drill'), S('oval'), 1.1, 0.5], [S('layers'), '*.Cu', '*.Mask']])
    fp.append([S('embedded_fonts'), S('no')])
    d = os.path.join(SMD, 'lib', LIB + '.pretty')
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, name + '.kicad_mod')
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        f.write(dump(fp) + '\n')
    print('wrote', path, 'pads y %.3f, slot y %.3f, front %.3f, tip %.3f' % (pad_y, slot_y, front, tip))


def gen_pico_fp():
    """KiCad Module:RaspberryPi_Pico_W_SMD without the zones 'RF Copper Keep Out' and 'Board Keep Out Suggestion RF'
    (10 mm beyond the module end, outside the card here: the antenna sits over the notch at the front edge).
    The zone 'Antenna Copper Keep Out' under the antenna stays (all copper layers)."""
    src = FPLIB + 'Module.pretty/RaspberryPi_Pico_W_SMD.kicad_mod'
    fp = parse(open(src, encoding='utf8').read())
    name = 'RaspberryPi_Pico_2_W_SMD'
    fp[1] = name
    out = []
    for x in fp:
        if isinstance(x, list) and x and x[0] == 'zone':
            zn = find(x, 'name')
            if zn and zn[1] in ('RF Copper Keep Out', 'Board Keep Out Suggestion RF'):
                continue
        if isinstance(x, list) and x and x[0] == 'descr':
            x = [S('descr'), 'Raspberry Pi Pico 2 W surface-mount footprint (KiCad Module:RaspberryPi_Pico_W_SMD) '
                             'without the RF keep-out beyond the module end; antenna keep-out under the antenna kept']
        out.append(x)
    d = os.path.join(SMD, 'lib', LIB + '.pretty')
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, name + '.kicad_mod')
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        f.write(dump(out) + '\n')
    print('wrote', path)


if __name__ == '__main__':
    gen_symbols()
    gen_led()
    gen_pico_fp()
    gen_switch()
