"""Create the initial DPI-1 PCB (DPI-1.kicad_pcb) from the schematic netlist: outline, placement, nets.

Run with KiCad python:  "C:/Program Files/KiCad/10.0/bin/python.exe" tools/gen_pcb.py
Board coordinates: card 150 x 140 mm placed at (50,50)-(200,190) [KiCad mm, y down].
Bus edge (connector) is x=50, front edge x=200, top edge y=50.
Conversion from Eagle card coordinates (origin bottom-left, y up): kx = 50 + ex, ky = 190 - ey.
"""
import os
import subprocess
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexpr import parse, find, findall  # noqa: E402
from rules import apply_rules  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KICAD = 'C:/Program Files/KiCad/10.0/'
FPLIB = KICAD + 'share/kicad/footprints/'
CLI = KICAD + 'bin/kicad-cli.exe'

X0, Y0, W, H = 50.0, 50.0, 150.0, 140.0
mm = pcbnew.FromMM


def P(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


# ----------------------------------------------------------------------------- placement
# ref: (x, y, rotation, side)  position = footprint origin (pin 1 for THT parts)
ROW = (90.0, 125.0, 160.0)
PLACE = {
    'J1': (60.0, 82.5, 0),
    # Pico 2 W: rotated 90 deg, pins 1-20 on y=80 row, antenna end flush with the front edge
    'A1': (150.0, 83.0, 90),
    # 74LVC245 bus buffers
    'U1': (80.0, ROW[0], 0), 'U2': (80.0, ROW[1], 0), 'U3': (80.0, ROW[2], 0),
    'U4': (100.0, ROW[0], 0), 'U5': (100.0, ROW[1], 0), 'U6': (100.0, ROW[2], 0),
    # 74HCT574 address out (rotated 180: Q towards bus), 74HCT273
    'U7': (127.62, ROW[0] + 22.86, 180), 'U8': (127.62, ROW[1] + 22.86, 180), 'U9': (120.0, ROW[2], 0),
    # 74LS05
    'U10': (137.0, ROW[0], 0), 'U11': (137.0, ROW[1], 0),
    # power
    'C1': (71.5, 96.0, 270),
    'D1': (145.0, 55.0, 180),
    'C2': (150.0, 110.0, 0),
    # pull-ups / pull-downs
    'RN1': (155.0, 93.5, 0),
    'RN2': (112.0, 85.0, 0),
    'R1': (148.0, 100.0, 0),
    'R2': (148.0, 104.0, 0),
    # power-on reset supervisor
    'U12': (141.0, 150.0, 0),
    # SD card at the front edge (below the Pico, leaving a routing channel under the Pico end)
    'J2': (193.5, 101.0, 270),   # card opening at the front edge, card sticks out ~3 mm
    'RN3': (166.0, 97.5, 0),
    'C15': (180.0, 102.0, 270),
    # user I/O at the front edge: right-angle buttons (plunger ~0.5 mm over the edge) and LEDs
    'SW1': (194.08, 116.0, 270),
    'SW2': (194.08, 128.0, 270),
    'D3': (190.85, 141.0, 90),
    'D4': (190.85, 147.0, 90),
    'R4': (172.0, 141.0, 0),
    'R5': (172.0, 147.0, 0),
    'JP1': (178.0, 155.0, 90),
    'JP2': (178.0, 160.0, 90),
    # measurement headers: parallel to the Pico socket rows
    'J3': (150.0, 88.08, 90),     # pin i = Pico pin i (1..20), 5.08 mm from the socket row (Dupont)
    'J4': (150.0, 60.14, 90),     # pin i = Pico pin 41-i (40..21)
    # bus side headers
    'J5': (66.0, 56.0, 90),
    'J6': (100.0, 56.0, 90),
    'J7': (66.0, 63.5, 90),
    'J8': (100.0, 63.5, 90),
    # test loops
    'TP1': (59.5, 57.0, 0), 'TP2': (59.5, 62.5, 0), 'TP3': (59.5, 68.0, 0), 'TP4': (186.0, 186.0, 0),
}
# decoupling capacitors: pad 1 next to VCC pin, pad 2 (GND) 5 mm away
DECOUPLE = {'C3': 'U1', 'C4': 'U2', 'C5': 'U3', 'C6': 'U4', 'C7': 'U5', 'C8': 'U6',
            'C9': 'U7', 'C10': 'U8', 'C11': 'U9', 'C12': 'U10', 'C13': 'U11'}


def decouple_pos(ic):
    x, y, rot = PLACE[ic]
    if rot == 0:      # VCC pin top right -> cap above, pad1 at (x+7.62, y-3.81), pad2 to the left
        return (x + 7.62, y - 3.81, 180)
    # rot 180: VCC pin (pin 20) at (x-7.62, y) bottom left -> cap below
    return (x - 7.62, y + 3.81, 0)


# ----------------------------------------------------------------------------- netlist
def netlist():
    path = os.path.join(os.environ.get('TEMP', '.'), 'dpi1_net.net')
    subprocess.run([CLI, 'sch', 'export', 'netlist', '--format', 'kicadsexpr', '-o', path,
                    os.path.join(ROOT, 'DPI-1.kicad_sch')], check=True, capture_output=True)
    t = parse(open(path, encoding='utf8').read())
    comps = {}
    for c in findall(find(t, 'components'), 'comp'):
        ref = find(c, 'ref')[1]
        sp = find(find(c, 'sheetpath'), 'tstamps')[1]
        ts = find(c, 'tstamps')[1]
        fields = {}
        fl = find(c, 'fields')
        for f in (findall(fl, 'field') if fl else []):
            fields[find(f, 'name')[1]] = f[-1] if len(f) > 2 else ''
        comps[ref] = dict(value=find(c, 'value')[1], fp=find(c, 'footprint')[1], path=sp + ts, fields=fields)
    nets = {}
    for n in findall(find(t, 'nets'), 'net'):
        name = find(n, 'name')[1]
        for node in findall(n, 'node'):
            nets[(find(node, 'ref')[1], find(node, 'pin')[1])] = name
    return comps, nets


def load_fp(fpid):
    lib, name = fpid.split(':')
    if lib == 'SAPI':
        path = os.path.join(ROOT, 'lib', 'SAPI.pretty')
    else:
        path = FPLIB + lib + '.pretty'
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise RuntimeError('footprint not found ' + fpid)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


def seg(board, x1, y1, x2, y2, layer=pcbnew.Edge_Cuts, w=0.1):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(x1, y1))
    s.SetEnd(P(x2, y2))
    s.SetLayer(layer)
    s.SetWidth(mm(w))
    board.Add(s)


def text(board, t, x, y, size=1.5, layer=pcbnew.F_SilkS, thick=0.25, rot=0, justify=None):
    tx = pcbnew.PCB_TEXT(board)
    tx.SetText(t)
    tx.SetPosition(P(x, y))
    tx.SetLayer(layer)
    tx.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    tx.SetTextThickness(mm(thick))
    tx.SetTextAngleDegrees(rot)
    if justify == 'left':
        tx.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    elif justify == 'right':
        tx.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT)
    if layer == pcbnew.B_SilkS:
        tx.SetMirrored(True)
    board.Add(tx)
    return tx


# antenna notch (cut-out under the Pico 2 W antenna), from footprint keep-out zone
NOTCH = (191.0, 67.0, 81.2)   # x start, y top, y bottom (to the front edge x=200)


def outline(board):
    x1, y1, x2, y2 = X0, Y0, X0 + W, Y0 + H
    nx, ny1, ny2 = NOTCH
    pts = [(x1, y1), (x2, y1), (x2, ny1), (nx, ny1), (nx, ny2), (x2, ny2), (x2, y2), (x1, y2), (x1, y1)]
    for a, b in zip(pts, pts[1:]):
        seg(board, a[0], a[1], b[0], b[1])


PICO_PIN = {1: '0', 2: '1', 3: 'G', 4: '2', 5: '3', 6: '4', 7: '5', 8: 'G', 9: '6', 10: '7', 11: '8', 12: '9',
            13: 'G', 14: '10', 15: '11', 16: '12', 17: '13', 18: 'G', 19: '14', 20: '15', 21: '16', 22: '17',
            23: 'G', 24: '18', 25: '19', 26: '20', 27: '21', 28: 'G', 29: '22', 30: 'RN', 31: '26', 32: '27',
            33: 'G', 34: '28', 35: 'VR', 36: '3V', 37: 'EN', 38: 'G', 39: 'VS', 40: 'VB'}


def short(net):
    n = net.lstrip('/')
    if n.startswith('~{') and n.endswith('}'):
        n = '/' + n[2:-1]
    return n


def pin_labels(board, nets):
    """Silkscreen labels next to every pin of the measurement headers."""
    # Pico parallel headers: GPIO numbers (as printed on the Pico), horizontal, 2-3 chars
    for ref, (x0, y0, _), dy, pmap in (('J3', PLACE['J3'], 2.35, lambda i: i),
                                       ('J4', PLACE['J4'], -2.3, lambda i: 41 - i)):
        for i in range(1, 21):
            text(board, PICO_PIN[pmap(i)], x0 + 2.54 * (i - 1), y0 + dy, 0.8, thick=0.12)
    text(board, 'GP', 148.9, PLACE['J3'][1] + 2.35, 0.8, thick=0.12, justify='right')
    text(board, 'GP', 148.9, PLACE['J4'][1] - 2.3, 0.8, thick=0.12, justify='right')
    # bus headers: signal names, rotated, above the row
    for ref in ('J5', 'J6', 'J7', 'J8'):
        x0, y0, _ = PLACE[ref]
        i = 1
        while (ref, str(i)) in nets:
            t = text(board, short(nets[(ref, str(i))]), x0 + 2.54 * (i - 1), y0 - 1.6, 0.8, thick=0.12, rot=90,
                     justify='left')
            i += 1


def main():
    comps, nets = netlist()
    board = pcbnew.BOARD()
    board.SetCopperLayerCount(2)
    ds = board.GetDesignSettings()
    ds.SetBoardThickness(mm(1.6))
    netinfo = {}
    for name in sorted(set(nets.values())):
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        netinfo[name] = ni

    for ref, c in comps.items():
        fp = load_fp(c['fp'])
        fp.SetReference(ref)
        fp.SetValue(c['value'])
        fp.SetPath(pcbnew.KIID_PATH(c['path']))
        for k, v in c['fields'].items():
            if k not in ('Footprint', 'Datasheet', 'Description') and isinstance(v, str):
                fp.SetField(k, v)
                fld = fp.GetField(k)
                if fld:
                    fld.SetVisible(False)
        board.Add(fp)
        if ref in DECOUPLE:
            x, y, rot = decouple_pos(DECOUPLE[ref])
        elif ref in PLACE:
            x, y, rot = PLACE[ref]
        else:
            raise RuntimeError('no placement for ' + ref)
        fp.SetPosition(P(x, y))
        fp.SetOrientationDegrees(rot)
        for pad in fp.Pads():
            n = nets.get((ref, pad.GetNumber()))
            if n:
                pad.SetNet(netinfo[n])
    outline(board)
    pin_labels(board, nets)

    # texts
    text(board, 'SAPI-1  DPI-1', 157.0, 172.0, 3.0, thick=0.5)
    text(board, 'Raspberry Pi Pico 2 W interface', 157.0, 176.5, 1.5)
    text(board, 'rev 1.0  2026-10  8bity.cz', 157.0, 179.8, 1.2, thick=0.18)
    text(board, 'USB', 124.0, 74.1, 1.2, thick=0.18)
    text(board, 'SBERNICE', 69.0, 170.0, 1.2, rot=90, thick=0.18)
    # card name along the bus edge above the connector, like the original SAPI cards (AND-1Z ...)
    text(board, 'DPI-1', 53.2, 62.0, 3.0, rot=-90, thick=0.5)
    text(board, 'anténa', 196.5, 74.1, 1.0, rot=90, thick=0.15)

    path = os.path.join(ROOT, 'DPI-1.kicad_pcb')
    apply_rules(board)
    pcbnew.SaveBoard(path, board)
    print('saved', path, 'footprints', len(comps), 'nets', len(netinfo))


if __name__ == '__main__':
    main()
