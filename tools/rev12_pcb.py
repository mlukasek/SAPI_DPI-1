"""DPI-1 rev 1.0 -> rev 1.2, made on the existing routed board (no autorouter, signal tracks stay as they are).

    "C:/Program Files/KiCad/10.0/bin/python.exe" tools/rev12_pcb.py [--dry] [--out file.kicad_pcb]

- 4 copper layers: In1.Cu GND (whole board), In2.Cu split into +5V and +3V3 (shapes in planes() below). THT pads
  connect to the planes with thermal reliefs.
- All tracks and vias of GND, +5V and +3V3 go away, except +3V3 to the test point TP2 (it sits in the +5V area).
- J2: Hirose DM3AT-SF-PEJM5 (push-push) instead of Molex 104031-0811, in the same place. Its contacts are at the
  back (13 mm further from the edge), so the SD lines from RN3 and SCK from the Pico are drawn again next to it:
  MOSI and DAT2 on F.Cu, MISO and DAT1 down on B.Cu and a via under MOSI, SCK from above under the slot body
  (F.Cu, right of the contact row). C15 moves under the slot.
- R6 330R in series with /RTL (U10 pin 6 -> bus), lying in the gap between U1 and U4 along the y axis: pad 2 on the
  straight /RTL track (U10 side, net /~{RTL_OC}), pad 1 10.16 mm below, back to the track by B.Cu and a via left of
  pad 2 (J1 side); the track between the via and pad 2 goes away.
- R7 10k pull-down on /RES next to J1, C16 220p on /INT1 (not fitted by default).
- Fields of U7, U8 and C1 as in the schematic, the values of C1 and C2 as the ordered parts (47u/25V, 10u/50V),
  the revision on the silkscreen.
Runs only on the rev 1.0 board (2 layers); --dry places J2 on a copy and prints its pads.
"""
import os
import sys
import uuid

import pcbnew

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = os.path.join(ROOT, 'DPI-1.kicad_pcb')
FPLIB = 'C:/Program Files/KiCad/10.0/share/kicad/footprints/'
NS = uuid.UUID('5a91d1a0-0000-4000-8000-445049310000')       # the same as tools/gen_sch.py

J2_AT, J2_ROT = (191.10, 101.00), 90                         # card opening to the right board edge (x = 200)
RN3 = {'/SD_MOSI': 168.54, '/SD_MISO': 171.08, '/SD_DAT1': 173.62, '/SD_DAT2': 176.16}     # pins at y = 97.5
RN3_Y = 97.50
MISO_VIA_Y = 101.60                                          # MISO goes under the MOSI line on B.Cu
SCK_FROM, SCK_VIA, X_SCK = (184.29, 88.74), (184.29, 90.60), 185.60     # SCK comes under the slot body
X_PWR = 181.60                                               # vias of the supply pads of the slot
SH_VIA = (180.20, 96.50)                                     # GND via for the top shield pad (Martin moved it)
C15_AT = (176.00, 109.60)
RTL_SPLIT = ((87.10, 111.45), (115.16, 111.45))              # the straight /RTL track for R6
R6_PAD2 = (96.00, 111.45)                                    # on the track (U10 side); pad 1 10.16 mm below
RTL_VIA = (93.60, 111.45)                                    # on the track (J1 side), B.Cu to R6 pad 1
R7_PAD1 = (69.46, 84.27)                                     # on the /RES track (B.Cu), pad 2 10.16 mm above
C16_PAD1 = (135.24, 144.15)                                  # on the /INT1 track (F.Cu), pad 2 5 mm below
W_SIG, W_PWR = 0.25, 0.40
VIA_SIG, VIA_PWR = (0.70, 0.35), (0.70, 0.35)

MM = pcbnew.FromMM


def P(x, y):
    return pcbnew.VECTOR2I(MM(x), MM(y))


def xy(v):
    return v.x / 1e6, v.y / 1e6


def path(ref):
    return pcbnew.KIID_PATH('/' + str(uuid.uuid5(NS, 'sym/%s/1' % ref)))


def set_fields(f, fields):
    for name, value in fields.items():
        new = not f.HasField(name)
        f.SetField(name, value)
        if new:
            fl = f.GetField(name)
            fl.SetVisible(False)
            fl.SetLayer(pcbnew.F_Fab)
            fl.SetPosition(f.GetPosition())


def fp(b, ref):
    return next(f for f in b.GetFootprints() if f.GetReference() == ref)


def load_fp(lib, name):
    f = pcbnew.FootprintLoad(FPLIB + lib + '.pretty', name)
    f.SetFPID(pcbnew.LIB_ID(lib, name))
    return f


def near(a, b):
    return abs(a[0] - b[0]) < 0.02 and abs(a[1] - b[1]) < 0.02


def main():
    dry = '--dry' in sys.argv
    out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else PCB
    b = pcbnew.LoadBoard(PCB)
    if b.GetCopperLayerCount() != 2:
        sys.exit('the board is not rev 1.0 (2 layers): nothing done')
    net = {n: b.FindNet(n) for n in ('GND', '+5V', '+3V3', '/~{RES}', '/~{RTL}', '/~{INT1}', '/SD_SCK',
                                     '/SD_MOSI', '/SD_MISO', '/SD_DAT1', '/SD_DAT2')}

    # BOARD.Delete, not Remove: after Remove the SWIG wrappers return untyped objects (KiCad 10.0.8);
    # the footprints are looked up and loaded before the board changes
    old, c15, u10, u12 = fp(b, 'J2'), fp(b, 'C15'), fp(b, 'U10'), fp(b, 'U12')
    fixes = [(fp(b, r), v) for r, v in (('U7', {'MPN': 'SN74HCT574N', 'Mouser': '595-SN74HCT574N'}),
                                         ('U8', {'MPN': 'SN74HCT574N', 'Mouser': '595-SN74HCT574N'}),
                                         ('C1', {'MPN': 'EEU-FC1E470H', 'Mouser': '667-EEU-FC1E470H'}))]
    j2 = load_fp('Connector_Card', 'microSD_HC_Hirose_DM3AT-SF-PEJM5')
    r6 = load_fp('Resistor_THT', 'R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal')
    r7 = load_fp('Resistor_THT', 'R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal')
    c16 = load_fp('Capacitor_THT', 'C_Disc_D5.0mm_W2.5mm_P5.00mm')

    # ---- J2: the new slot with the nets and the symbol link of the old one
    j2.SetPosition(P(*J2_AT))
    j2.SetOrientationDegrees(J2_ROT)
    nets_by_pad = {p.GetNumber(): p.GetNet() for p in old.Pads()}
    for p in j2.Pads():
        if p.GetNumber() in nets_by_pad and p.GetNumber() not in ('9', '10'):
            p.SetNet(nets_by_pad[p.GetNumber()])
    pads = {}
    for p in j2.Pads():
        pads.setdefault(p.GetNumber(), []).append(xy(p.GetPosition()))
    if dry:
        for k in sorted(pads, key=lambda s: (len(s), s)):
            print('J2 pad %-3s %s' % (k, ' '.join('(%.2f, %.2f)' % v for v in pads[k])))
        return
    j2.SetReference('J2')
    j2.SetValue(old.GetValue())
    j2.SetPath(path('J2'))
    j2.Reference().SetPosition(P(J2_AT[0], 92.30))          # above the slot, below the J3 row
    set_fields(j2, {'Manufacturer': 'Hirose', 'MPN': 'DM3AT-SF-PEJM5', 'Mouser': '798-DM3AT-SF-PEJM5'})
    b.Delete(old)
    b.Add(j2)

    # ---- copper layers
    b.SetCopperLayerCount(4)
    ls = b.GetEnabledLayers()
    ls.AddLayer(pcbnew.In1_Cu)
    ls.AddLayer(pcbnew.In2_Cu)
    b.SetEnabledLayers(ls)
    b.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER)
    b.SetLayerType(pcbnew.In2_Cu, pcbnew.LT_POWER)
    # the antenna keepout of the Pico holds for the inner layers too (in the library it is on all copper layers;
    # the nut keepouts of the FRB connector stay on the outer layers only)
    for f in b.GetFootprints():
        for z in f.Zones():
            zl = z.GetLayerSet()
            if z.GetIsRuleArea() and z.GetZoneName().startswith('Antenna'):
                zl.AddLayer(pcbnew.In1_Cu)
                zl.AddLayer(pcbnew.In2_Cu)
                z.SetLayerSet(zl)

    # ---- tracks: supplies away (not the +3V3 track to TP2), SD lines next to the slot away
    def tp2_path(t):                                  # TP2 (59.5; 62.5) -> C3 pad 1 (87.62; 86.19) on F.Cu
        xs = (t.GetStart().x, t.GetEnd().x)
        ys = (t.GetStart().y, t.GetEnd().y)
        return t.GetLayer() == pcbnew.F_Cu and min(xs) < MM(86.0) and max(ys) < MM(88.0)

    def drop(t):
        n = t.GetNetname()
        xs = (t.GetStart().x, t.GetEnd().x)
        if n in ('GND', '+5V'):
            return True
        if n == '+3V3':
            return t.Type() == pcbnew.PCB_VIA_T or not tp2_path(t)
        if n in ('/SD_DAT1', '/SD_DAT2'):
            return True
        if n == '/SD_MOSI':
            return t.Type() != pcbnew.PCB_VIA_T and t.GetLayer() == pcbnew.F_Cu
        if n == '/SD_MISO':
            return max(xs) > MM(178.5)
        if n == '/SD_SCK':
            return max(xs) > MM(184.5)
        if n == '/~{RTL}':                            # the straight track R6 goes into
            return near(xy(t.GetStart()), RTL_SPLIT[0]) and near(xy(t.GetEnd()), RTL_SPLIT[1])
        return False
    gone = [t for t in b.GetTracks() if drop(t)]
    assert sum(1 for t in gone if t.GetNetname() == '/~{RTL}') == 1, 'the /RTL track for R6 is not there'
    for t in gone:
        b.Delete(t)

    # the U10 side of /RTL (x > 100 mm, U10 pad 6) becomes /~{RTL_OC}
    rtl_oc = pcbnew.NETINFO_ITEM(b, '/~{RTL_OC}')
    b.Add(rtl_oc)
    net['/~{RTL_OC}'] = rtl_oc
    for t in b.GetTracks():
        if t.GetNetname() == '/~{RTL}' and min(t.GetStart().x, t.GetEnd().x) > MM(100.0):
            t.SetNet(rtl_oc)
    for p in u10.Pads():
        if p.GetNumber() == '6':
            p.SetNet(rtl_oc)

    def track(layer, n, w, *pts):
        for a, c in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b)
            t.SetLayer(layer)
            t.SetNet(net[n])
            t.SetWidth(MM(w))
            t.SetStart(P(*a))
            t.SetEnd(P(*c))
            b.Add(t)

    def via(n, at, size):
        v = pcbnew.PCB_VIA(b)
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetPosition(P(*at))
        v.SetWidth(MM(size[0]))
        v.SetDrill(MM(size[1]))
        v.SetNet(net[n])
        b.Add(v)

    px = pads['1'][0][0]
    y = {k: pads[k][0][1] for k in ('1', '2', '3', '4', '5', '6', '7', '8')}
    # DAT2 (top pad) and MOSI from RN3 on F.Cu: 45 degrees down, then straight into the pad
    for n, k in (('/SD_DAT2', '1'), ('/SD_MOSI', '3')):
        x0 = RN3[n]
        track(pcbnew.F_Cu, n, W_SIG, (x0, RN3_Y), (x0 + y[k] - RN3_Y, y[k]), (px, y[k]))
    # MISO: down on B.Cu under the MOSI line, via, F.Cu 45 degrees and into the pad
    x0 = RN3['/SD_MISO']
    track(pcbnew.B_Cu, '/SD_MISO', W_SIG, (x0, RN3_Y), (x0, MISO_VIA_Y))
    via('/SD_MISO', (x0, MISO_VIA_Y), VIA_SIG)
    track(pcbnew.F_Cu, '/SD_MISO', W_SIG, (x0, MISO_VIA_Y), (x0 + y['7'] - MISO_VIA_Y, y['7']), (px, y['7']))
    # DAT1 (bottom pad): down on B.Cu between CFG2 and CFG1, via, F.Cu straight into the pad
    x0 = RN3['/SD_DAT1']
    track(pcbnew.B_Cu, '/SD_DAT1', W_SIG, (x0, RN3_Y), (x0, y['8']))
    via('/SD_DAT1', (x0, y['8']), VIA_SIG)
    track(pcbnew.F_Cu, '/SD_DAT1', W_SIG, (x0, y['8']), (px, y['8']))
    # SCK: the B.Cu line from the Pico goes on a bit, via, F.Cu under the slot body right of the contacts
    track(pcbnew.B_Cu, '/SD_SCK', W_SIG, SCK_FROM, SCK_VIA)
    via('/SD_SCK', SCK_VIA, VIA_SIG)
    d = X_SCK - SCK_VIA[0]
    track(pcbnew.F_Cu, '/SD_SCK', W_SIG, SCK_VIA, (X_SCK, SCK_VIA[1] + d), (X_SCK, y['5']), (px, y['5']))
    # supply pads of the slot: via to the plane next to each, the top shield pad too
    for n, k in (('GND', '2'), ('+3V3', '4'), ('GND', '6')):
        via(n, (X_PWR, y[k]), VIA_PWR)
        track(pcbnew.F_Cu, n, W_PWR, (X_PWR, y[k]), (px, y[k]))
    sh = min(pads['SH'], key=lambda v: v[0] + v[1])
    via('GND', SH_VIA, VIA_PWR)
    track(pcbnew.F_Cu, 'GND', W_PWR, SH_VIA, (SH_VIA[0] + sh[1] - SH_VIA[1], sh[1]), sh)

    # ---- /RTL: the straight track split for R6 (pad 2 on the track, pad 1 below, B.Cu and a via back to the track)
    r6p1 = (R6_PAD2[0], R6_PAD2[1] + 10.16)
    d = r6p1[0] - RTL_VIA[0]
    track(pcbnew.F_Cu, '/~{RTL}', W_SIG, RTL_SPLIT[0], RTL_VIA)
    via('/~{RTL}', RTL_VIA, VIA_SIG)
    track(pcbnew.B_Cu, '/~{RTL}', W_SIG, RTL_VIA, (RTL_VIA[0], r6p1[1] - d), r6p1)
    track(pcbnew.F_Cu, '/~{RTL_OC}', W_SIG, R6_PAD2, RTL_SPLIT[1])

    def add(f, ref, value, at, rot, fields, nets, dnp=False):
        f.SetPosition(P(*at))
        f.SetOrientationDegrees(rot)
        f.SetReference(ref)
        f.SetValue(value)
        f.SetPath(path(ref))
        set_fields(f, fields)
        for p in f.Pads():
            p.SetNet(net[nets[p.GetNumber()]])
        if dnp:
            f.SetDNP(True)
        b.Add(f)
    add(r6, 'R6', '330R', r6p1, 90, {'Manufacturer': 'Yageo', 'MPN': 'MFR-25FBF52-330R',
                                        'Mouser': '603-MFR-25FBF52-330R'}, {'1': '/~{RTL}', '2': '/~{RTL_OC}'})
    add(r7, 'R7', '10k', R7_PAD1, 90, {'Manufacturer': 'Yageo', 'MPN': 'MFR-25FBF52-10K',
                                        'Mouser': '603-MFR-25FBF52-10K'}, {'1': '/~{RES}', '2': 'GND'})
    add(c16, 'C16', '220p', C16_PAD1, -90, {'Manufacturer': 'KEMET', 'MPN': 'C322C221J1G5TA',
                                             'Mouser': '80-C322C221J1G'}, {'1': '/~{INT1}', '2': 'GND'},
        dnp=True)
    c15.SetPosition(P(*C15_AT))
    u12.Reference().SetPosition(P(142.27, 153.60))          # below U12, clear of the outline of C16
    c15.SetOrientationDegrees(0)
    for f, v in fixes:
        set_fields(f, v)
    for f in b.GetFootprints():
        if f.GetReference() in ('C1', 'C2'):
            f.SetValue({'C1': '47u/25V', 'C2': '10u/50V'}[f.GetReference()])
    for t in b.GetDrawings():
        if t.GetClass() == 'PCB_TEXT' and t.GetText() == 'rev 1.0  2026-10  8bity.cz':
            t.SetText('rev 1.2  2026-11  8bity.cz')

    # ---- planes: copies of the outer GND pour settings
    ref = [z for z in b.Zones() if not z.GetIsRuleArea() and z.GetLayer() == pcbnew.F_Cu][0]

    def plane(layer, n, pts):
        z = pcbnew.ZONE(b)
        z.SetLayer(layer)
        z.SetNet(net[n])
        z.SetPadConnection(ref.GetPadConnection())
        z.SetMinThickness(ref.GetMinThickness())
        z.SetThermalReliefGap(ref.GetThermalReliefGap())
        z.SetThermalReliefSpokeWidth(ref.GetThermalReliefSpokeWidth())
        z.SetIslandRemovalMode(ref.GetIslandRemovalMode())
        o = z.Outline()
        o.NewOutline()
        for a, c in pts:
            o.Append(MM(a), MM(c))
        b.Add(z)
    # In2: +5V = strip at J1 (x < 74, y < 112) + top band (y < 81) + middle column U7-U12 (x 113-149, to y 164);
    # +3V3 = column U1-U6 (x 74-112, y > 81) + bottom band (y > 164) + right part (x > 149.6) with a narrow
    # corridor left of the pad rows of the Pico and J3/J4 (x 146.2-149.6, y 58-93: the rows have no gap between
    # their pins). 0.6 mm between the two.
    L, T, R, B = 50.3, 50.3, 199.7, 189.7
    plane(pcbnew.In1_Cu, 'GND', ((L, T), (R, T), (R, B), (L, B)))
    plane(pcbnew.In2_Cu, '+5V', ((L, T), (149.0, T), (149.0, 57.4), (145.6, 57.4), (145.6, 92.6), (149.0, 92.6),
                                 (149.0, 164.0), (113.0, 164.0), (113.0, 81.0), (74.0, 81.0), (74.0, 112.0),
                                 (L, 112.0)))
    plane(pcbnew.In2_Cu, '+3V3', ((149.6, T), (R, T), (R, B), (L, B), (L, 112.6), (74.6, 112.6), (74.6, 81.6),
                                  (112.4, 81.6), (112.4, 164.6), (149.6, 164.6), (149.6, 93.2), (146.2, 93.2),
                                  (146.2, 58.0), (149.6, 58.0)))

    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(out)
    print('saved', out)


if __name__ == '__main__':
    main()
