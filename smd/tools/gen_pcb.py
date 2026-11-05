"""Create the DPI-1S PCB (smd/DPI-1S.kicad_pcb) from the schematic: outline, placement, nets, planes.

Run with KiCad python:  "C:/Program Files/KiCad/10.0/bin/python.exe" smd/tools/gen_pcb.py
Same card as DPI-1 (tools/gen_pcb.py): 150 x 140 mm at (50,50)-(200,190), bus edge x=50 (FRB J1), front edge x=200,
antenna notch at the front edge. All parts on the top side (JLCPCB assembles one side), J1 is THT.
Four layers: F.Cu and B.Cu signals, In1.Cu GND plane, In2.Cu +3V3 plane; +5V, VSYS and VBUS are routed.
The ICs sit where DPI-1 has its DIP sockets (same rotation), front-edge parts where DPI-1 has them.
"""
import os
import subprocess
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
SMD = os.path.dirname(HERE)
REPO = os.path.dirname(SMD)
sys.path.insert(0, os.path.join(REPO, 'tools'))
sys.path.insert(0, HERE)
from sexpr import parse, find, findall  # noqa: E402
from rules import apply_rules  # noqa: E402

KICAD = 'C:/Program Files/KiCad/10.0/'
FPLIB = KICAD + 'share/kicad/footprints/'
CLI = KICAD + 'bin/kicad-cli.exe'
PCB = os.path.join(SMD, 'DPI-1S.kicad_pcb')

X0, Y0, W, H = 50.0, 50.0, 150.0, 140.0
REV, DATE = '1.2', '2026-11-05'   # revision numbered as DPI-1 rev 1.2, whose circuit it has
mm = pcbnew.FromMM


def P(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


def dip20(x, y, rot):
    """centre of a DPI-1 DIP-20 socket with pin 1 at (x, y)"""
    return (x + 3.81, y + 11.43, rot) if rot == 0 else (x - 3.81, y - 11.43, rot)


def dip14(x, y):
    return (x + 3.81, y + 7.62, 0)


# ----------------------------------------------------------------------------- placement
# ref: (x, y, rotation)  position = footprint origin (centre for SMD parts, pin 1 for J1)
ROW = (90.0, 125.0, 160.0)
PICO_C = (174.13, 74.11)          # module centre: same outline as the Pico in the DPI-1 socket
EDGE = 200.0
SW_X = EDGE - 0.5 - 1.845     # Yuandi TS-1091C: slot pad (front tab) 1.845 mm in front of the origin, 0.5 mm from
                              # the edge; the actuator (H 7.5) goes 3.7 mm over the edge (for a 3 mm front panel)
USB_Y = 171.43                # USB-C and the LEDs at the level of U3, U6, U9 (Martin)
PLACE = {
    'J1': (60.0, 82.5, 0),
    'A1': (PICO_C[0], PICO_C[1], 90),
    # 74LVC245 bus buffers, 74HCT574, 74HCT273, 74LS05: where DPI-1 has the sockets
    'U1': dip20(80.0, ROW[0], 0), 'U2': dip20(80.0, ROW[1], 0), 'U3': dip20(80.0, ROW[2], 0),
    # U4 (strobes): A = Pico side, B = bus side -> turned 180 deg against DPI-1, A towards the Pico
    'U4': (103.81, 101.43, 180), 'U5': dip20(100.0, ROW[1], 0), 'U6': dip20(100.0, ROW[2], 0),
    'U7': dip20(127.62, ROW[0] + 22.86, 180), 'U8': dip20(127.62, ROW[1] + 22.86, 180),
    'U9': dip20(120.0, ROW[2], 0),
    'U10': dip14(137.0, ROW[0]), 'U11': dip14(137.0, ROW[1]),
    # power: bulk capacitor at the +5V pins of J1, diode +5V -> VSYS and 3V3 capacitor above the Pico
    'C1': (71.5, 97.0, 90),
    'D1': (148.0, 58.5, 0),
    'C2': (160.0, 58.5, 0),
    # pull-ups / pull-downs
    # pull-ups of /OE, DIR, BTN, CFG: below the channel under the Pico pin row 11-20
    'RN1': (156.0, 100.0, 90),
    'RN4': (163.0, 100.0, 90),
    'RN2': (112.0, 87.0, 0),
    'R1': (148.0, 100.0, 0),
    'R2': (148.0, 104.0, 0),
    # from DPI-1 rev 1.2: R6 in /RTL, R7 /RES pull-down, C16 /INT1 (DNP), near J1
    'R6': (70.0, 82.5, 0),
    'R7': (70.0, 90.0, 180),
    'C16': (70.0, 152.5, 0),
    # power-on reset supervisor
    'U12': (141.0, 150.0, 0),
    # SD card at the front edge (as DPI-1 rev 1.2)
    'J2': (191.1, 101.0, 90),
    'RN3': (176.0, 107.0, 90),       # SD pull-ups next to the slot pins
    'C15': (180.0, 102.0, 270),
    # front edge: side buttons 10 mm apart, side LEDs and USB-C at the level of the bottom IC row
    'SW1': (SW_X, 118.0, 90),
    'SW3': (SW_X, 128.0, 90),
    'SW2': (SW_X, 138.0, 90),
    'D3': (198.9, USB_Y - 15.5, 270),
    'D4': (198.9, USB_Y - 9.5, 270),
    'R4': (194.5, USB_Y - 15.5, 0),
    'R5': (194.5, USB_Y - 9.5, 0),
    'J3': (EDGE - 3.65, USB_Y, 90),
    'U13': (187.5, USB_Y, 90),
    'R8': (187.5, USB_Y - 4.5, 0),
    'R9': (187.5, USB_Y + 4.5, 0),
}
# decoupling capacitors next to the VCC pin
DECOUPLE = {'C3': 'U1', 'C4': 'U2', 'C5': 'U3', 'C6': 'U4', 'C7': 'U5', 'C8': 'U6',
            'C9': 'U7', 'C10': 'U8', 'C11': 'U9', 'C12': 'U10', 'C13': 'U11'}


def decouple_pos(ic):
    x, y, rot = PLACE[ic]
    dy = 5.6 if ic in ('U10', 'U11') else 4.6          # SOIC-14 is longer than TSSOP-20
    if rot == 0:      # VCC pin top right -> capacitor above, pad 1 on the right
        return (x + 1.5, y - dy, 180)
    return (x - 1.5, y + dy, 0)                         # rot 180: VCC pin bottom left


# notch in the board under the Pico 2 W antenna (the footprint has the antenna keep-out on all copper layers)
NOTCH = (191.0, 67.0, 81.2)   # x start, y top, y bottom (to the front edge x=200)


# ----------------------------------------------------------------------------- netlist
def netlist():
    path = os.path.join(os.environ.get('TEMP', '.'), 'dpi1s_net.net')
    subprocess.run([CLI, 'sch', 'export', 'netlist', '--format', 'kicadsexpr', '-o', path,
                    os.path.join(SMD, 'DPI-1S.kicad_sch')], check=True, capture_output=True)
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
        dnp = any(find(p, 'name')[1] == 'dnp' for p in findall(c, 'property'))
        comps[ref] = dict(value=find(c, 'value')[1], fp=find(c, 'footprint')[1], path=sp + ts, fields=fields,
                          dnp=dnp)
    nets = {}
    for n in findall(find(t, 'nets'), 'net'):
        name = find(n, 'name')[1]
        for node in findall(n, 'node'):
            nets[(find(node, 'ref')[1], find(node, 'pin')[1])] = name
    return comps, nets


def load_fp(fpid):
    lib, name = fpid.split(':')
    if lib == 'SAPI':
        path = os.path.join(REPO, 'lib', 'SAPI.pretty')
    elif lib == 'DPI-1S':
        path = os.path.join(SMD, 'lib', 'DPI-1S.pretty')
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
    board.Add(tx)
    return tx


def outline(board):
    x1, y1, x2, y2 = X0, Y0, X0 + W, Y0 + H
    nx, ny1, ny2 = NOTCH
    pts = [(x1, y1), (x2, y1), (x2, ny1), (nx, ny1), (nx, ny2), (x2, ny2), (x2, y2), (x1, y2), (x1, y1)]
    for a, b in zip(pts, pts[1:]):
        seg(board, a[0], a[1], b[0], b[1])


def zone(board, net, layer, pts, name, prio=0):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(board.FindNet(net))
    z.SetAssignedPriority(prio)
    z.SetLocalClearance(mm(0.3))
    z.SetMinThickness(mm(0.25))
    z.SetThermalReliefGap(mm(0.4))
    z.SetThermalReliefSpokeWidth(mm(0.5))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetZoneName(name)
    poly = z.Outline()
    poly.NewOutline()
    for x, y in pts:
        poly.Append(mm(x), mm(y))
    board.Add(z)
    return z


def planes(board):
    """In1.Cu GND and In2.Cu +3V3 over the whole card (the antenna keep-out cuts them)."""
    full = [(50.3, 50.3), (199.7, 50.3), (199.7, 189.7), (50.3, 189.7)]
    zone(board, 'GND', pcbnew.In1_Cu, full, 'GND_In1')
    zone(board, '+3V3', pcbnew.In2_Cu, full, '+3V3_In2')


def main():
    comps, nets = netlist()
    board = pcbnew.BOARD()
    board.SetCopperLayerCount(4)
    board.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER)
    board.SetLayerType(pcbnew.In2_Cu, pcbnew.LT_POWER)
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
        if c['dnp']:
            fp.SetDNP(True)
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
    planes(board)

    # texts
    text(board, 'SAPI-1  DPI-1S', 157.0, 172.0, 3.0, thick=0.5)
    text(board, 'Raspberry Pi Pico 2 W interface, SMD', 157.0, 176.5, 1.5)
    text(board, 'rev 1.2  2026-11  8bity.cz', 157.0, 179.8, 1.2, thick=0.18)
    text(board, 'SBERNICE', 69.0, 170.0, 1.2, rot=90, thick=0.18)
    text(board, 'DPI-1S', 53.2, 62.0, 3.0, rot=-90, thick=0.5)
    text(board, 'anténa', 189.5, 74.1, 1.0, rot=90, thick=0.15)
    for label, y in (('RESET', 118.0), ('BOOT', 128.0), ('BTN', 138.0), ('LED', USB_Y - 15.5),
                     ('PWR', USB_Y - 9.5), ('USB', USB_Y)):
        text(board, label, 186.0 if label == 'USB' else 192.5 if label in ('LED', 'PWR') else 194.0, y, 1.0,
             thick=0.15, justify='right')

    tb = board.GetTitleBlock()
    tb.SetTitle('DPI-1S - Raspberry Pi Pico 2 W pro SAPI-1 (SMD, osazení JLCPCB)')
    tb.SetRevision(REV)
    tb.SetDate(DATE)
    tb.SetCompany('SAPI-1 / 8bity.cz')
    apply_rules(board)
    pcbnew.SaveBoard(PCB, board)
    print('saved', PCB, 'footprints', len(comps), 'nets', len(netinfo))


if __name__ == '__main__':
    main()
