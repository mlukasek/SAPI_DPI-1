"""Autoroute smd/DPI-1S.kicad_pcb with Freerouting and add the outer ground pours.

Usage (KiCad python):
  "C:/Program Files/KiCad/10.0/bin/python.exe" smd/tools/route.py export <out.dsn>
  "C:/Program Files/KiCad/10.0/bin/python.exe" smd/tools/route.py import <in.ses>
  "C:/Program Files/KiCad/10.0/bin/python.exe" smd/tools/route.py zones
The planes In1.Cu (GND) and In2.Cu (+3V3) made by gen_pcb.py go to Freerouting as power planes (it connects the pads
to them with vias); F.Cu and B.Cu are the signal layers. After the import, GND pours on F.Cu and B.Cu.
"""
import os
import re
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rules import apply_rules  # noqa: E402

PCB = os.path.join(os.path.dirname(HERE), 'DPI-1S.kicad_pcb')
mm = pcbnew.FromMM
OUTER = ('GND_F', 'GND_B')


def add_outer_gnd(board):
    gnd = board.FindNet('GND')
    for z in list(board.Zones()):
        if z.GetZoneName() in OUTER:
            board.Delete(z)
    for layer, name in ((pcbnew.F_Cu, 'GND_F'), (pcbnew.B_Cu, 'GND_B')):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer)
        z.SetNet(gnd)
        z.SetAssignedPriority(0)
        z.SetLocalClearance(mm(0.3))
        z.SetMinThickness(mm(0.25))
        z.SetThermalReliefGap(mm(0.4))
        z.SetThermalReliefSpokeWidth(mm(0.5))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetZoneName(name)
        poly = z.Outline()
        poly.NewOutline()
        for x, y in ((50.3, 50.3), (199.7, 50.3), (199.7, 189.7), (50.3, 189.7)):
            poly.Append(mm(x), mm(y))
        board.Add(z)


def fill(board):
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())


def main():
    cmd = sys.argv[1]
    board = pcbnew.LoadBoard(PCB)
    apply_rules(board)
    if cmd == 'export':
        for z in list(board.Zones()):
            if z.GetZoneName() in OUTER:
                board.Delete(z)
        fill(board)
        ok = pcbnew.ExportSpecctraDSN(board, sys.argv[2])
        # 10 um more clearance for the router: its rounding gave 0.149 mm against 0.15 mm
        with open(sys.argv[2], encoding='utf-8') as f:
            dsn = f.read()
        dsn = re.sub(r'\(clearance (\d+(?:\.\d+)?)\)', lambda m: '(clearance %g)' % (float(m.group(1)) + 10), dsn)
        with open(sys.argv[2], 'w', encoding='utf-8') as f:
            f.write(dsn)
        print('export', ok)
    elif cmd == 'import':
        for t in list(board.GetTracks()):
            if not t.IsLocked():            # the locked fanout vias of stitch.py stay
                board.Delete(t)
        ok = pcbnew.ImportSpecctraSES(board, sys.argv[2])
        print('import', ok)
        add_outer_gnd(board)
        fill(board)
        pcbnew.SaveBoard(PCB, board)
    elif cmd == 'zones':
        add_outer_gnd(board)
        fill(board)
        pcbnew.SaveBoard(PCB, board)


if __name__ == '__main__':
    main()
