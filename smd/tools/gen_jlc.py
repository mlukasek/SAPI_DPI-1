"""Production data of DPI-1S for JLCPCB (PCB + assembly):  python smd/tools/gen_jlc.py

smd/production/gerber/                        gerbers (4 layers), drill files, maps, job file
smd/production/DPI-1S_rev1.2_JLCPCB_gerber.zip  the same in one zip for the order
smd/production/DPI-1S_rev1.2_BOM_JLCPCB.csv     BOM: Comment, Designator, Footprint, JLCPCB Part #
smd/production/DPI-1S_rev1.2_CPL_JLCPCB.csv     placement: Designator, Mid X, Mid Y, Layer, Rotation
Parts without an LCSC number (J1, the FRB connector the user solders) and DNP parts (C16) are left out of the BOM and
the placement. Rotations and positions are KiCad's with the corrections in JLC_FIX (from the JLCPCB placement preview);
check the preview again after every change (production/README.md).
"""
import csv
import glob
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
SMD = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(os.path.dirname(SMD), 'tools'))
from sexpr import parse, find, findall  # noqa: E402

CLI = 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'
NAME, REV = 'DPI-1S', 'rev1.2'
PCB = os.path.join(SMD, NAME + '.kicad_pcb')
SCH = os.path.join(SMD, NAME + '.kicad_sch')
OUT = os.path.join(SMD, 'production')
GERBER = os.path.join(OUT, 'gerber')
LAYERS = 'F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts'

# KiCad footprint -> JLCPCB part: (footprint name regex, rotation to add, origin offset in footprint coordinates
# in mm, KiCad y down). From the JLCPCB placement preview of 2026-11-05: their TSSOP / SOIC / SOT-23-6 and the Pico
# have the pins turned 90 degrees against KiCad, SOT-23-3 180 degrees, the HRO USB-C origin is 1.55 mm further to the
# opening (leads 1.55 mm off the pads), so the placement point goes 1.55 mm to the back of the connector.
JLC_FIX = [
    (r'TSSOP-', -90, (0, 0)),
    (r'SOIC-', -90, (0, 0)),
    (r'SOT-23-6', -90, (0, 0)),
    (r'SOT-23-3', 180, (0, 0)),
    (r'RaspberryPi_Pico', -90, (0, 0)),
    (r'USB_C_Receptacle_HRO_TYPE-C-31-M-12', 0, (0, -1.55)),
    (r'R_Array_Convex_4x0603', 90, (0, 0)),           # Martin, JLCPCB preview 2026-11-05
]


def run(*args):
    subprocess.run([CLI] + list(args), check=True, capture_output=True)


def gerbers():
    shutil.rmtree(GERBER, ignore_errors=True)
    os.makedirs(GERBER)
    run('pcb', 'export', 'gerbers', PCB, '-o', GERBER, '--layers', LAYERS, '--subtract-soldermask', '--no-x2',
        '--check-zones')
    run('pcb', 'export', 'drill', PCB, '-o', GERBER + '/', '--excellon-units', 'mm', '--excellon-zeros-format',
        'decimal', '--excellon-separate-th', '--generate-map', '--map-format', 'gerberx2')
    zpath = os.path.join(OUT, '%s_%s_JLCPCB_gerber.zip' % (NAME, REV))
    files = sorted(glob.glob(os.path.join(GERBER, '*')))
    with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, os.path.basename(f))
    print(zpath, len(files), 'files')


def components():
    """ref -> (comment, footprint name, LCSC, dnp) from the schematic netlist; comment = value for R and C, MPN else"""
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, 'n.net')
        run('sch', 'export', 'netlist', '--format', 'kicadsexpr', '-o', path, SCH)
        t = parse(open(path, encoding='utf8').read())
    out = {}
    for c in findall(find(t, 'components'), 'comp'):
        ref = find(c, 'ref')[1]
        fields = {}
        fl = find(c, 'fields')
        for f in (findall(fl, 'field') if fl else []):
            fields[find(f, 'name')[1]] = f[-1] if len(f) > 2 and isinstance(f[-1], str) else ''
        dnp = any(find(p, 'name')[1] == 'dnp' for p in findall(c, 'property'))
        value = find(c, 'value')[1]
        if ref[0] not in 'RC' and fields.get('MPN'):      # not R or C: the part number, not a Czech description
            value = fields['MPN']
        out[ref] = (value, find(c, 'footprint')[1].split(':')[-1], fields.get('LCSC', ''), dnp)
    return out


def natural(ref):
    head = ref.rstrip('0123456789')
    return head, int(ref[len(head):] or 0)


def bom(comps):
    groups = {}
    skipped = []
    for ref, (value, fp, lcsc, dnp) in comps.items():
        if dnp or not lcsc:
            skipped.append(ref)
            continue
        groups.setdefault((value, fp, lcsc), []).append(ref)
    path = os.path.join(OUT, '%s_%s_BOM_JLCPCB.csv' % (NAME, REV))
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Comment', 'Designator', 'Footprint', 'JLCPCB Part #'])
        for (value, fp, lcsc), refs in sorted(groups.items(), key=lambda g: natural(sorted(g[1], key=natural)[0])):
            w.writerow([value, ','.join(sorted(refs, key=natural)), fp, lcsc])
    print(path, len(groups), 'lines; left out:', ' '.join(sorted(skipped, key=natural)))
    return {r for refs in groups.values() for r in refs}


def cpl(placed):
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, 'pos.csv')
        run('pcb', 'export', 'pos', PCB, '-o', path, '--format', 'csv', '--units', 'mm', '--side', 'front',
            '--exclude-dnp')
        rows = list(csv.DictReader(open(path, encoding='utf-8')))
    out = os.path.join(OUT, '%s_%s_CPL_JLCPCB.csv' % (NAME, REV))
    n, fixed = 0, []
    with open(out, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
        for r in sorted(rows, key=lambda r: natural(r['Ref'])):
            if r['Ref'] not in placed:
                continue
            x, y, rot = float(r['PosX']), float(r['PosY']), float(r['Rot'])
            for pat, drot, (lx, ly) in JLC_FIX:
                if re.match(pat, r['Package']):
                    # offset given in footprint coordinates (KiCad, y down) -> board, the pos file has y up
                    a = math.radians(rot)
                    bx = lx * math.cos(a) + ly * math.sin(a)
                    by = -lx * math.sin(a) + ly * math.cos(a)
                    x, y, rot = x + bx, y - by, rot + drot
                    fixed.append(r['Ref'])
                    break
            w.writerow([r['Ref'], '%.4fmm' % x, '%.4fmm' % y, 'Top', '%g' % (rot % 360)])
            n += 1
    print('corrected for JLCPCB:', ' '.join(fixed))
    missing = placed - {r['Ref'] for r in rows}
    print(out, n, 'parts', ('MISSING in pos: ' + ' '.join(sorted(missing))) if missing else '')


def main():
    os.makedirs(OUT, exist_ok=True)
    if '--no-gerber' not in sys.argv:          # BOM and CPL only (gerbers differ just by their date)
        gerbers()
    placed = bom(components())
    cpl(placed)


if __name__ == '__main__':
    main()
