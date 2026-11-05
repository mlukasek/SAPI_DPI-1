"""Connect the second VBUS pad of the USB-C (J3 B4/A9) if Freerouting left it open (run with KiCad python).

The USB-C has two VBUS pads (A4/B9 and B4/A9), connected only on the board. In the routing of 2026-11-05 the pad
B4/A9 stayed unconnected (the CC1 track crosses the way). This adds a 0.3 mm track from the pad to a via and a
B.Cu track to the nearest VBUS via, at the first candidate place with clearance on both layers. Nothing is done when
DRC does not report the pad unconnected.
"""
import math
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stitch  # noqa: E402

NET = '/VBUS'
CLR = 0.2
mm = pcbnew.FromMM


def main():
    todo = stitch.unconnected_pads()
    if ('J3', 'B4') not in todo and ('J3', 'A9') not in todo:
        print('VBUS of J3 connected')
        return
    b = pcbnew.LoadBoard(stitch.PCB)
    items = list(b.GetTracks())
    for fp in b.GetFootprints():
        items += list(fp.Pads())

    def free(shape, layer):
        return not any(it.GetNetname() != NET and it.IsOnLayer(layer) and
                       shape.Collide(it.GetEffectiveShape(layer), mm(CLR)) for it in items)

    def track(p, q, w, layer):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(pcbnew.VECTOR2I(mm(p[0]), mm(p[1])))
        t.SetEnd(pcbnew.VECTOR2I(mm(q[0]), mm(q[1])))
        t.SetWidth(mm(w))
        t.SetLayer(layer)
        t.SetNet(b.FindNet(NET))
        return t

    pad = [p for p in b.FindFootprintByReference('J3').Pads() if p.GetNumber() == 'B4'][0]
    px, py = pcbnew.ToMM(pad.GetPosition().x), pcbnew.ToMM(pad.GetPosition().y)
    vias = [(pcbnew.ToMM(t.GetPosition().x), pcbnew.ToMM(t.GetPosition().y)) for t in b.GetTracks()
            if t.GetClass() == 'PCB_VIA' and t.GetNetname() == NET]
    cu = stitch.Copper(b)
    for dx in (2.0, 2.4, 2.8, 3.2, 1.6):
        for dy in (0.0, -0.1, 0.1, -0.2, 0.2):
            v = (px - dx, py + dy)
            target = min(vias, key=lambda q: math.hypot(q[0] - v[0], q[1] - v[1]))
            tf = track((px, py), v, 0.3, pcbnew.F_Cu)
            tb = track(v, target, 0.4, pcbnew.B_Cu)
            if free(tf.GetEffectiveShape(pcbnew.F_Cu), pcbnew.F_Cu) and \
                    free(tb.GetEffectiveShape(pcbnew.B_Cu), pcbnew.B_Cu) and cu.via_ok(v[0], v[1], NET):
                b.Add(tf)
                b.Add(tb)
                stitch.add_via(b, cu, v[0], v[1], NET)
                pcbnew.ZONE_FILLER(b).Fill(b.Zones())
                pcbnew.SaveBoard(stitch.PCB, b)
                print('VBUS J3 B4 -> via (%.2f, %.2f) -> B.Cu -> via (%.2f, %.2f)' % (v + target))
                return
    print('VBUS J3 B4: NO PLACE FOUND, route by hand')


if __name__ == '__main__':
    main()
