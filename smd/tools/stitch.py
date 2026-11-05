"""Vias to the planes In1.Cu (GND) and In2.Cu (+3V3) of smd/DPI-1S.kicad_pcb (run with KiCad python).

  stitch.py fanout   before Freerouting: every SMD pad of GND or +3V3 gets a short track and a via to its plane
                     (locked, the router keeps them and routes around; it does not use the planes well itself)
  stitch.py stitch   after Freerouting: pads of GND / +3V3 still reported unconnected by DRC lose their dangling
                     tracks and get a via, plus GND stitching vias on a grid (ties the F.Cu / B.Cu pours to In1)
A via is placed only with the clearance to all copper of other nets, holes, keep-outs and the board edge.
"""
import math
import os
import re
import subprocess
import sys
import tempfile

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rules import apply_rules  # noqa: E402

PCB = os.path.join(os.path.dirname(HERE), 'DPI-1S.kicad_pcb')
CLI = 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'
mm = pcbnew.FromMM
VIA_D, VIA_DRILL = 0.6, 0.3
CLEAR = 0.2                    # a bit more than the rule (0.15)
EDGE = 0.6
PLANES = ('GND', '+3V3')
OUTER = (pcbnew.F_Cu, pcbnew.B_Cu)


class Copper:
    """Copper items of the outer layers for collision tests (with a coarse grid index)."""

    def __init__(self, board):
        self.board = board
        self.items = []
        for fp in board.GetFootprints():
            for pad in fp.Pads():
                self.add(pad)
        for t in board.GetTracks():
            self.add(t)
        self.holes = []
        for fp in board.GetFootprints():
            for pad in fp.Pads():
                if pad.HasHole():
                    self.holes.append((pcbnew.ToMM(pad.GetPosition().x), pcbnew.ToMM(pad.GetPosition().y),
                                       pcbnew.ToMM(max(pad.GetDrillSizeX(), pad.GetDrillSizeY())) / 2))
        self.keepouts = [z for z in board.Zones() if z.GetIsRuleArea()]
        for fp in board.GetFootprints():
            self.keepouts += [z for z in fp.Zones() if z.GetIsRuleArea() and z.GetDoNotAllowVias()]
        self.edge = board.GetBoardEdgesBoundingBox()
        self.outline = pcbnew.SHAPE_POLY_SET()
        board.GetBoardPolygonOutlines(self.outline, True)

    def add(self, item):
        self.items.append(item)

    def free(self, shape_fn, net, bbox):
        """shape_fn(layer) -> SHAPE; bbox (x1,y1,x2,y2) in mm grown by the clearance."""
        for it in self.items:
            if it.GetNetname() == net:
                continue
            b = it.GetBoundingBox()
            if pcbnew.ToMM(b.GetRight()) < bbox[0] or pcbnew.ToMM(b.GetX()) > bbox[2] or \
                    pcbnew.ToMM(b.GetBottom()) < bbox[1] or pcbnew.ToMM(b.GetY()) > bbox[3]:
                continue
            for layer in OUTER:
                if not it.IsOnLayer(layer):
                    continue
                s = shape_fn(layer)
                if s is not None and s.Collide(it.GetEffectiveShape(layer), mm(CLEAR)):
                    return False
        return True

    def via_ok(self, x, y, net):
        r = VIA_D / 2
        for hx, hy, hr in self.holes:
            if math.hypot(x - hx, y - hy) < r + hr + 0.3:
                return False
        p = pcbnew.VECTOR2I(mm(x), mm(y))
        if not self.outline.Contains(p):
            return False
        # distance to the board edge
        for k in range(8):
            a = k * math.pi / 4
            if not self.outline.Contains(pcbnew.VECTOR2I(mm(x + (r + EDGE) * math.cos(a)),
                                                         mm(y + (r + EDGE) * math.sin(a)))):
                return False
        for z in self.keepouts:
            if z.Outline().Collide(p, mm(r + 0.3)):
                return False
        v = pcbnew.PCB_VIA(self.board)                 # temporary, for its shape
        v.SetPosition(p)
        v.SetWidth(mm(VIA_D))
        v.SetDrill(mm(VIA_DRILL))
        shape = v.GetEffectiveShape(pcbnew.F_Cu)
        return self.free(lambda layer: shape, net, (x - r - 1, y - r - 1, x + r + 1, y + r + 1))

    def track_ok(self, x1, y1, x2, y2, w, net, own_pad):
        t = pcbnew.PCB_TRACK(self.board)               # temporary, for its shape
        t.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1)))
        t.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
        t.SetWidth(mm(w))
        t.SetLayer(pcbnew.F_Cu)
        seg = t.GetEffectiveShape(pcbnew.F_Cu)
        bbox = (min(x1, x2) - 1, min(y1, y2) - 1, max(x1, x2) + 1, max(y1, y2) + 1)
        for it in self.items:
            if it is own_pad or it.GetNetname() == net:
                continue
            b = it.GetBoundingBox()
            if pcbnew.ToMM(b.GetRight()) < bbox[0] or pcbnew.ToMM(b.GetX()) > bbox[2] or \
                    pcbnew.ToMM(b.GetBottom()) < bbox[1] or pcbnew.ToMM(b.GetY()) > bbox[3]:
                continue
            if it.IsOnLayer(pcbnew.F_Cu) and seg.Collide(it.GetEffectiveShape(pcbnew.F_Cu), mm(CLEAR)):
                return False
        return True


def add_via(board, cu, x, y, net):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
    v.SetWidth(mm(VIA_D))
    v.SetDrill(mm(VIA_DRILL))
    v.SetNet(board.FindNet(net))
    board.Add(v)
    cu.add(v)
    return v


def add_track(board, cu, x1, y1, x2, y2, w, net):
    t = pcbnew.PCB_TRACK(board)
    t.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1)))
    t.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
    t.SetWidth(mm(w))
    t.SetLayer(pcbnew.F_Cu)
    t.SetNet(board.FindNet(net))
    board.Add(t)
    cu.add(t)
    return t


def unconnected_pads():
    """(ref, pad number) of the unconnected pads from a DRC run of kicad-cli"""
    with tempfile.TemporaryDirectory() as tmp:
        rpt = os.path.join(tmp, 'drc.rpt')
        subprocess.run([CLI, 'pcb', 'drc', '-o', rpt, PCB], check=True, capture_output=True)
        txt = open(rpt, encoding='utf-8').read()
    out = set()
    for block in txt.split('[unconnected_items]')[1:]:
        for m in re.finditer(r'Pad (\S+) \[([^\]]*)\] of (\S+) on', block.split('\n[')[0]):
            out.add((m.group(3), m.group(1)))
    return out


def remove_dangling(board, cu, pad):
    """tracks of the pad net hanging on the pad (chain of tracks, stops at vias and other pads)"""
    net = pad.GetNetname()
    tracks = [t for t in board.GetTracks() if t.GetClass() == 'PCB_TRACK' and t.GetNetname() == net]
    shape = pad.GetEffectiveShape(pcbnew.F_Cu)
    chain = [t for t in tracks if t.IsOnLayer(pcbnew.F_Cu) and shape.Collide(t.GetEffectiveShape(pcbnew.F_Cu), 0)]
    seen = set(t.m_Uuid.AsString() for t in chain)
    i = 0
    while i < len(chain):
        t = chain[i]
        for u in tracks:
            if u.m_Uuid.AsString() not in seen and u.GetLayer() == t.GetLayer() and \
                    t.GetEffectiveShape(t.GetLayer()).Collide(u.GetEffectiveShape(u.GetLayer()), 0):
                seen.add(u.m_Uuid.AsString())
                chain.append(u)
        i += 1
    cu.items = [x for x in cu.items if x.m_Uuid.AsString() not in seen]
    for t in chain:
        board.Delete(t)
    return len(chain)


def plane_pads(board, cu, todo, lock=False):
    """Fan out the unconnected GND / +3V3 pads: a via straight out of the pad (away from the footprint centre),
    or in other directions, at growing distance."""
    done, failed, removed = 0, [], 0
    seen = set()                    # pads on the same place (USB-C A1/B12, B1/A12) get one via
    for fp in board.GetFootprints():
        fx, fy = pcbnew.ToMM(fp.GetPosition().x), pcbnew.ToMM(fp.GetPosition().y)
        for pad in fp.Pads():
            net = pad.GetNetname()
            if net not in PLANES or pad.HasHole() or not pad.IsOnLayer(pcbnew.F_Cu):
                continue
            if todo is not None:
                if (fp.GetReference(), pad.GetNumber()) not in todo:
                    continue
                removed += remove_dangling(board, cu, pad)
            px, py = pcbnew.ToMM(pad.GetPosition().x), pcbnew.ToMM(pad.GetPosition().y)
            key = (net, round(px, 2), round(py, 2))
            if key in seen:
                continue
            seen.add(key)
            ang0 = math.atan2(py - fy, px - fx) if (px, py) != (fx, fy) else 0.0
            # outward direction snapped to 90 degrees first, then the others
            base = round(ang0 / (math.pi / 2)) * (math.pi / 2)
            dirs = [base, base + math.pi / 2, base - math.pi / 2, base + math.pi / 4, base - math.pi / 4,
                    base + math.pi]
            half = max(pcbnew.ToMM(pad.GetSizeX()), pcbnew.ToMM(pad.GetSizeY())) / 2
            w = 0.3
            ok = False
            for dist in (half + 0.55, half + 0.8, half + 1.1, half + 1.5, half + 2.0):
                for a in dirs:
                    x, y = px + dist * math.cos(a), py + dist * math.sin(a)
                    if cu.via_ok(x, y, net) and cu.track_ok(px, py, x, y, w, net, pad):
                        add_track(board, cu, px, py, x, y, w, net).SetLocked(lock)
                        add_via(board, cu, x, y, net).SetLocked(lock)
                        ok = True
                        break
                if ok:
                    break
            if ok:
                done += 1
            else:
                failed.append('%s.%s' % (fp.GetReference(), pad.GetNumber()))
    print('plane vias:', done, 'dangling tracks removed:', removed, 'failed:', ' '.join(failed) or '-')


def stitching(board, cu, step=7.5):
    n = 0
    y = 52.5
    while y < 188:
        x = 52.5
        while x < 198:
            if cu.via_ok(x, y, 'GND'):
                add_via(board, cu, x, y, 'GND')
                n += 1
            x += step
        y += step
    print('stitching vias:', n)


def main():
    board = pcbnew.LoadBoard(PCB)
    apply_rules(board)
    cu = Copper(board)
    if sys.argv[1] == 'fanout':
        plane_pads(board, cu, None, lock=True)
    else:
        plane_pads(board, cu, unconnected_pads())
        stitching(board, cu)
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    pcbnew.SaveBoard(PCB, board)


if __name__ == '__main__':
    main()
