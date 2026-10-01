"""Autoroute DPI-1.kicad_pcb with Freerouting and add ground pours.

Usage (KiCad python):
  "C:/Program Files/KiCad/10.0/bin/python.exe" tools/route.py export <out.dsn>
  "C:/Program Files/KiCad/10.0/bin/python.exe" tools/route.py import <in.ses>
Freerouting (needs Java 21+):
  java -jar freerouting.jar -de out.dsn -do in.ses -mp 100
"""
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rules import apply_rules  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = os.path.join(ROOT, 'DPI-1.kicad_pcb')
mm = pcbnew.FromMM


def P(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


def add_gnd_zones(board):
    gnd = board.FindNet('GND')
    for z in list(board.Zones()):
        if z.GetNetname() == 'GND':
            board.Remove(z)
    for layer, prio in ((pcbnew.B_Cu, 0), (pcbnew.F_Cu, 0)):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer)
        z.SetNet(gnd)
        z.SetAssignedPriority(prio)
        z.SetLocalClearance(mm(0.3))
        z.SetMinThickness(mm(0.25))
        z.SetThermalReliefGap(mm(0.4))
        z.SetThermalReliefSpokeWidth(mm(0.5))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetZoneName('GND_' + ('B' if layer == pcbnew.B_Cu else 'F'))
        poly = z.Outline()
        poly.NewOutline()
        for x, y in ((50.3, 50.3), (199.7, 50.3), (199.7, 189.7), (50.3, 189.7)):
            poly.Append(mm(x), mm(y))
        board.Add(z)
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())


def main():
    cmd, path = sys.argv[1], sys.argv[2]
    board = pcbnew.LoadBoard(PCB)
    apply_rules(board)
    if cmd == 'export':
        for z in list(board.Zones()):
            if z.GetNetname() == 'GND':
                board.Remove(z)
        ok = pcbnew.ExportSpecctraDSN(board, path)
        print('export', ok)
    elif cmd == 'import':
        for t in list(board.GetTracks()):
            board.Remove(t)
        ok = pcbnew.ImportSpecctraSES(board, path)
        print('import', ok)
        add_gnd_zones(board)
        pcbnew.SaveBoard(PCB, board)
    elif cmd == 'zones':
        add_gnd_zones(board)
        pcbnew.SaveBoard(PCB, board)


if __name__ == '__main__':
    main()
