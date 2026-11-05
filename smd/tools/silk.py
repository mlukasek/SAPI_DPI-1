"""Tidy reference designators on the silkscreen of smd/DPI-1S.kicad_pcb (as tools/silk.py of DPI-1).

Every part gets its reference at the first free candidate position around the footprint (no overlap with pads,
silkscreen, other references, the Pico module or the board edge). Run with KiCad python.
"""
import os

import pcbnew

PCB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'DPI-1S.kicad_pcb')
mm = pcbnew.FromMM
BOARD = (50.0, 50.0, 200.0, 190.0)
# crowded front edge: fixed positions (x, y, angle, size)
USB_Y = 171.43                # as gen_pcb.py
FIXED = {'D3': (196.6, USB_Y - 17.3, 0, 0.8), 'D4': (196.6, USB_Y - 11.3, 0, 0.8), 'U13': (187.5, USB_Y - 2.85, 0, 0.8)}


def box(b, grow=0.0):
    return (pcbnew.ToMM(b.GetX()) - grow, pcbnew.ToMM(b.GetY()) - grow,
            pcbnew.ToMM(b.GetRight()) + grow, pcbnew.ToMM(b.GetBottom()) + grow)


def hit(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def main():
    board = pcbnew.LoadBoard(PCB)
    obstacles = []
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            obstacles.append(box(pad.GetBoundingBox(), 0.25))
        for g in fp.GraphicalItems():
            if g.GetLayer() == pcbnew.F_SilkS and g.GetClass() != 'PCB_TEXT':
                b = box(g.GetBoundingBox(), 0.2)
                if (b[2] - b[0]) < 1.0 or (b[3] - b[1]) < 1.0:   # lines only, not whole outlines
                    obstacles.append(b)
                else:
                    obstacles += [(b[0], b[1], b[2], b[1] + 0.4), (b[0], b[3] - 0.4, b[2], b[3]),
                                  (b[0], b[1], b[0] + 0.4, b[3]), (b[2] - 0.4, b[1], b[2], b[3])]
        if fp.GetFPID().GetLibItemName().wx_str().startswith('RaspberryPi_Pico'):
            obstacles.append(box(fp.GetCourtyard(pcbnew.F_CrtYd).BBox(), 0.0))   # covered by the module
    for d in board.GetDrawings():
        if d.GetLayer() == pcbnew.F_SilkS:
            obstacles.append(box(d.GetBoundingBox(), 0.2))
    placed = []
    for fp in sorted(board.GetFootprints(), key=lambda f: f.GetReference()):
        ref = fp.Reference()
        ref.SetTextSize(pcbnew.VECTOR2I(mm(1.0), mm(1.0)))
        ref.SetTextThickness(mm(0.15))
        name = fp.GetFPID().GetLibItemName().wx_str()
        if name.startswith('FRB_'):
            placed.append(box(ref.GetBoundingBox(), 0.1))
            continue
        if fp.GetReference() in FIXED:
            x, y, ang, size = FIXED[fp.GetReference()]
            ref.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
            ref.SetTextThickness(mm(0.12))
            ref.SetTextAngleDegrees(ang)
            ref.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
            ref.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
            placed.append(box(ref.GetBoundingBox(), 0.1))
            continue
        bb = box(fp.GetBoundingBox(False), 0.0)
        mx, my = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
        cands = [(mx, bb[1] - 0.9), (mx, bb[3] + 0.9), (bb[0] - 0.4, my, 'r'), (bb[2] + 0.4, my, 'l'),
                 (bb[0], bb[1] - 0.9, 'l'), (bb[2], bb[3] + 0.9, 'r'), (bb[2], bb[1] - 0.9, 'r'),
                 (bb[0], bb[3] + 0.9, 'l'), (mx, bb[1] - 2.2), (mx, bb[3] + 2.2), (bb[0] - 1.6, my, 'r'),
                 (bb[2] + 1.6, my, 'l')]
        # vertical text beside the part, for crowded places
        vert = [(bb[0] - 0.8, my, 'c', 90), (bb[2] + 0.8, my, 'c', 90), (bb[0] - 1.6, my, 'c', 90),
                (bb[2] + 1.6, my, 'c', 90)]
        ok = False
        for size in (1.0, 0.8):
            ref.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
            ref.SetTextThickness(mm(0.15 if size == 1.0 else 0.12))
            for c in cands + vert:
                j = c[2] if len(c) > 2 else 'c'
                ref.SetTextAngleDegrees(c[3] if len(c) > 3 else 0)
                ref.SetHorizJustify({'l': pcbnew.GR_TEXT_H_ALIGN_LEFT, 'r': pcbnew.GR_TEXT_H_ALIGN_RIGHT,
                                     'c': pcbnew.GR_TEXT_H_ALIGN_CENTER}[j])
                ref.SetPosition(pcbnew.VECTOR2I(mm(c[0]), mm(c[1])))
                tb = box(ref.GetBoundingBox(), 0.15)
                inside = tb[0] > BOARD[0] + 0.3 and tb[2] < BOARD[2] - 0.3 and tb[1] > BOARD[1] + 0.3 and \
                    tb[3] < BOARD[3] - 0.3
                if inside and not any(hit(tb, o) for o in obstacles + placed):
                    ok = True
                    break
            if ok:
                break
        if not ok:
            print('no free place for', fp.GetReference())
        placed.append(box(ref.GetBoundingBox(), 0.1))
    pcbnew.SaveBoard(PCB, board)


if __name__ == '__main__':
    main()
