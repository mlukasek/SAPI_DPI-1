"""Production data of DPI-1S for JLCPCB (PCB + assembly):  python smd/tools/gen_jlc.py

smd/production/gerber/                        gerbers (4 layers), drill files, maps, job file
smd/production/DPI-1S_rev1.2_JLCPCB_gerber.zip  the same in one zip for the order
smd/production/DPI-1S_rev1.2_BOM_JLCPCB.csv     BOM: Comment, Designator, Footprint, JLCPCB Part #
smd/production/DPI-1S_rev1.2_CPL_JLCPCB.csv     placement: Designator, Mid X, Mid Y, Layer, Rotation
Parts without an LCSC number (J1, the FRB connector the user solders) and DNP parts (C16) are left out of the BOM and
the placement. Rotations are KiCad's: check them in the JLCPCB placement preview (production/README.md).
"""
import csv
import glob
import os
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
    n = 0
    with open(out, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
        for r in sorted(rows, key=lambda r: natural(r['Ref'])):
            if r['Ref'] not in placed:
                continue
            w.writerow([r['Ref'], '%.4fmm' % float(r['PosX']), '%.4fmm' % float(r['PosY']), 'Top',
                        '%g' % (float(r['Rot']) % 360)])
            n += 1
    missing = placed - {r['Ref'] for r in rows}
    print(out, n, 'parts', ('MISSING in pos: ' + ' '.join(sorted(missing))) if missing else '')


def main():
    os.makedirs(OUT, exist_ok=True)
    gerbers()
    placed = bom(components())
    cpl(placed)


if __name__ == '__main__':
    main()
