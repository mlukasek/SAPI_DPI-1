"""Tidy reference designators on the silkscreen of DPI-1.kicad_pcb.

DIP ICs get the reference in the middle of the socket (rotated), other parts get the first
free candidate position around the footprint (no overlap with pads, other texts or board edge).
Run with KiCad python.
"""
import os

import pcbnew

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = os.path.join(ROOT, 'DPI-1.kicad_pcb')
mm = pcbnew.FromMM
BOARD = (50.0, 50.0, 200.0, 190.0)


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
                    # outline rectangle: add its four edges
                    obstacles += [(b[0], b[1], b[2], b[1] + 0.4), (b[0], b[3] - 0.4, b[2], b[3]),
                                  (b[0], b[1], b[0] + 0.4, b[3]), (b[2] - 0.4, b[1], b[2], b[3])]
    for d in board.GetDrawings():
        if d.GetLayer() == pcbnew.F_SilkS:
            obstacles.append(box(d.GetBoundingBox(), 0.2))
    placed = []
    size = 1.0
    for fp in sorted(board.GetFootprints(), key=lambda f: f.GetReference()):
        ref = fp.Reference()
        ref.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
        ref.SetTextThickness(mm(0.15))
        name = fp.GetFPID().GetLibItemName().wx_str()
        if fp.GetReference().startswith('H'):
            ref.SetVisible(False)
            continue
        cx, cy = pcbnew.ToMM(fp.GetPosition().x), pcbnew.ToMM(fp.GetPosition().y)
        if name.startswith('DIP-'):
            rows = 10 if '20' in name else 7
            rot = fp.GetOrientationDegrees()
            sgn = 1 if abs(rot) < 1 else -1
            ref.SetPosition(pcbnew.VECTOR2I(mm(cx + sgn * 3.81), mm(cy + sgn * 2.54 * (rows - 1) / 2)))
            ref.SetTextAngleDegrees(90)
            ref.SetTextSize(pcbnew.VECTOR2I(mm(1.5), mm(1.5)))
            ref.SetTextThickness(mm(0.25))
            placed.append(box(ref.GetBoundingBox(), 0.1))
            continue
        if name.startswith('RaspberryPi_Pico'):
            ref.SetPosition(pcbnew.VECTOR2I(mm(cx - 3.6), mm(cy - 8.9)))
            ref.SetTextAngleDegrees(90)
            placed.append(box(ref.GetBoundingBox(), 0.1))
            continue
        r = fp.GetReference()
        fixed = None
        if r in ('J3', 'J4'):      # Pico parallel headers: ref left of the 'GP' label
            fixed = (cx - 1.6, cy + (4.4 if r == 'J3' else -4.3), 'r')
        elif r in ('J5', 'J6', 'J7', 'J8'):
            fixed = (cx - 1.6, cy, 'r')
        elif r.startswith('TP'):
            fixed = (cx + 1.6, cy - 2.6, 'l')
        if fixed:
            ref.SetTextAngleDegrees(0)
            ref.SetHorizJustify({'r': pcbnew.GR_TEXT_H_ALIGN_RIGHT, 'c': pcbnew.GR_TEXT_H_ALIGN_CENTER,
                                 'l': pcbnew.GR_TEXT_H_ALIGN_LEFT}[fixed[2]])
            ref.SetPosition(pcbnew.VECTOR2I(mm(fixed[0]), mm(fixed[1])))
            placed.append(box(ref.GetBoundingBox(), 0.1))
            continue
        if name.startswith('FRB_'):
            placed.append(box(ref.GetBoundingBox(), 0.1))
            continue
        bb = box(fp.GetBoundingBox(False), 0.0)
        mx, my = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
        cands = [(mx, bb[1] - 0.9), (mx, bb[3] + 0.9), (bb[0] - 0.4, my, 'r'), (bb[2] + 0.4, my, 'l'),
                 (bb[0], bb[1] - 0.9, 'l'), (bb[2], bb[3] + 0.9, 'r'), (mx, my)]
        ref.SetTextAngleDegrees(0)
        ok = False
        for c in cands:
            j = c[2] if len(c) > 2 else 'c'
            ref.SetHorizJustify({'l': pcbnew.GR_TEXT_H_ALIGN_LEFT, 'r': pcbnew.GR_TEXT_H_ALIGN_RIGHT,
                                 'c': pcbnew.GR_TEXT_H_ALIGN_CENTER}[j])
            ref.SetPosition(pcbnew.VECTOR2I(mm(c[0]), mm(c[1])))
            tb = box(ref.GetBoundingBox(), 0.15)
            inside = tb[0] > BOARD[0] + 0.3 and tb[2] < BOARD[2] - 0.3 and tb[1] > BOARD[1] + 0.3 and \
                tb[3] < BOARD[3] - 0.3
            if inside and not any(hit(tb, o) for o in obstacles + placed):
                ok = True
                break
        if not ok:
            print('no free place for', fp.GetReference())
        placed.append(box(ref.GetBoundingBox(), 0.1))
    pcbnew.SaveBoard(PCB, board)


if __name__ == '__main__':
    main()
