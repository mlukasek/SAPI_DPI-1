"""Design rules / net classes of DPI-1S (applied to the board and written to DPI-1S.kicad_pro).

Finer than DPI-1 (tools/rules.py) for TSSOP-20 (pitch 0.65 mm), within the JLCPCB 4-layer capabilities.
GND and +3V3 are planes (In1, In2): only short tracks to the vias. +5V, VSYS and VBUS are routed
(VBUS narrower, the USB-C pads are 0.6 mm wide).
"""
import pcbnew

mm = pcbnew.FromMM


def netclass(ns, name, track, clearance, via, drill):
    nc = pcbnew.NETCLASS(name)
    nc.SetTrackWidth(mm(track))
    nc.SetClearance(mm(clearance))
    nc.SetViaDiameter(mm(via))
    nc.SetViaDrill(mm(drill))
    ns.SetNetclass(name, nc)


def apply_rules(board):
    ds = board.GetDesignSettings()
    ns = ds.m_NetSettings
    dc = ns.GetDefaultNetclass()
    dc.SetTrackWidth(mm(0.2))
    dc.SetClearance(mm(0.15))
    dc.SetViaDiameter(mm(0.6))
    dc.SetViaDrill(mm(0.3))
    netclass(ns, 'Power', 0.4, 0.15, 0.6, 0.3)
    netclass(ns, 'Power5V', 0.8, 0.2, 0.8, 0.4)
    netclass(ns, 'VBUS', 0.5, 0.15, 0.6, 0.3)      # fits the USB-C pads (0.6 mm wide)
    ns.ClearNetclassPatternAssignments()
    for pat in ('+3V3', 'GND'):
        ns.SetNetclassPatternAssignment(pat, 'Power')
    for pat in ('+5V', '/VSYS'):
        ns.SetNetclassPatternAssignment(pat, 'Power5V')
    ns.SetNetclassPatternAssignment('/VBUS', 'VBUS')
    ds.m_MinClearance = mm(0.15)
    ds.m_TrackMinWidth = mm(0.15)
    ds.m_ViasMinSize = mm(0.5)
    ds.m_MinThroughDrill = mm(0.3)
    ds.m_CopperEdgeClearance = mm(0.5)
    ds.m_HoleClearance = mm(0.25)
    ds.m_HoleToHoleMin = mm(0.25)
    ds.m_MinResolvedSpokes = 1
