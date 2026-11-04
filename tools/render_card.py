"""Pictures of the card for docs/: KiCad 3D renders with the parts that have no 3D model and with chips in the sockets.

    python tools/render_card.py            # -> docs/DPI-1_karta.png (FRB connector down) and the views in VIEWS

KiCad 10 has no model for the FRB TY 517 62 11 (J1) and for the angled buttons Omron B3F-315x (SW1, SW2). This
script draws simple VRML models of them (boxes), adds a microSD card in the slot (J2, Hirose DM3AT-SF-PEJM5 has
its own model since rev 1.2) and a DIP package into every DIP socket, puts them into a COPY of the board in a temporary folder
and renders it there with kicad-cli; DPI-1.kicad_pcb is not touched (models added to the board itself would make DRC
report the footprints as different from the library).
The card: two renders combined, the colours from the 'high' one, the transparency from the 'basic' one (the high one
leaves a grey shadow around the board). The views: one 'high' render each, opaque background. Needs Pillow.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KICAD_CLI = 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'
BOARD = 'DPI-1'
OUT = os.path.join(ROOT, 'docs', BOARD + '_karta.png')
SIZE = 1600
# the 3D views docs/<BOARD>_<name>.png: (name, side, rotation for a perspective view or None, width, height)
VIEWS = (('top', 'top', None, 1568, 1288), ('bottom', 'bottom', None, 1568, 1288),
         ('3d', 'top', '-50,0,-25', 1768, 1288))
IC_LIFT = 3.6           # a DIP package in a socket: the socket is 4.0 mm high, the package body starts 0.4 mm up

# (diffuse, specular, shininess)
GREEN = ((0.10, 0.42, 0.26), (0.25, 0.30, 0.25), 0.25)
GREEN_D = ((0.08, 0.34, 0.21), (0.2, 0.25, 0.2), 0.2)
GOLD = ((0.85, 0.66, 0.22), (0.95, 0.85, 0.5), 0.7)
TIN = ((0.78, 0.78, 0.74), (0.9, 0.9, 0.9), 0.6)
STEEL = ((0.55, 0.56, 0.58), (0.6, 0.6, 0.6), 0.5)
BLACK = ((0.06, 0.06, 0.07), (0.3, 0.3, 0.3), 0.3)
CARD = ((0.10, 0.10, 0.12), (0.4, 0.4, 0.4), 0.4)
LABEL = ((0.85, 0.20, 0.18), (0.3, 0.3, 0.3), 0.2)
GREY = ((0.30, 0.30, 0.32), (0.4, 0.4, 0.4), 0.3)


class Model:
    """Boxes in footprint coordinates (mm, x right, y down as in the PCB, z up), written as VRML 2.0."""

    def __init__(self):
        self.shapes = []

    def box(self, x0, x1, y0, y1, z0, z1, mat):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((-y0, -y1))                 # the PCB's y goes down, the model's up
        z0, z1 = sorted((z0, z1))
        p = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        self.shapes.append((p, faces, mat))

    def write(self, path):
        out = ['#VRML V2.0 utf8']
        for p, faces, (dif, spec, shin) in self.shapes:
            out.append('Shape { appearance Appearance { material Material { diffuseColor %g %g %g specularColor %g %g %g '
                       'ambientIntensity 0.3 shininess %g } }' % (*dif, *spec, shin))
            out.append('  geometry IndexedFaceSet { creaseAngle 0.1 coord Coordinate { point [ %s ] }' %
                       ', '.join('%.4f %.4f %.4f' % q for q in p))
            out.append('    coordIndex [ %s ] } }' % ', '.join(' '.join(map(str, f)) + ' -1' for f in faces))
        with open(path, 'w') as f:
            f.write('\n'.join(out) + '\n')
        return path.replace('\\', '/')


def frb():
    # footprint SAPI:FRB_TY5176211_SAPI: pins at x 0 and 5, y 0..75 (2.5 mm), the board edge at x -10
    m = Model()
    m.box(-10, -2, -9, 84, 0, 8.5, GREEN)                       # the body on the board
    for y in (-5, 80):                                          # the two screws
        m.box(-6.4, -3.6, y - 1.4, y + 1.4, 8.5, 9.1, STEEL)
    for i in range(31):
        y = 2.5 * i
        m.box(-14.4, -10, y - 0.35, y + 0.35, 2.4, 3.1, GOLD)   # the pins over the board edge, two rows of 31
        m.box(-14.4, -10, y - 0.35, y + 0.35, 4.9, 5.6, GOLD)
        m.box(-2, 0.3, y - 0.3, y + 0.3, 1.7, 2.3, TIN)         # the near row: out at 2 mm, down into x=0
        m.box(-0.3, 0.3, y - 0.3, y + 0.3, -1.5, 2.3, TIN)
        m.box(-2, 5.3, y - 0.3, y + 0.3, 4.7, 5.3, TIN)         # the far row: out at 5 mm, down into x=5
        m.box(4.7, 5.3, y - 0.3, y + 0.3, -1.5, 5.3, TIN)
    for i in range(16):                                         # ribs on the top of the body
        y = -2.2 + 5.6 * i
        if -3 < y < 78:
            m.box(-9.4, -2.6, y - 0.25, y + 0.25, 8.5, 8.7, GREEN_D)
    return m


def microsd_card():
    # Connector_Card:microSD_HC_Hirose_DM3AT-SF-PEJM5 (its own model stays): the card goes in from +y, the body ends
    # at y = 8.18, the locked card sticks out to y = 13.78
    m = Model()
    m.box(-5.47, 4.62, 7.6, 13.78, 0.35, 1.05, CARD)            # the card, out of the slot
    m.box(-5.1, 4.25, 10.0, 13.4, 1.05, 1.08, LABEL)            # its label
    return m


def b3f():
    # Button_Switch_THT:SW_SPST_Omron_B3F-315x_Angled: the button points to -y, over the board edge
    m = Model()
    m.box(-1.4, 5.9, -2.25, 1.45, 0, 6.6, BLACK)                # the body, standing
    m.box(-1.4, 5.9, -2.25, -1.85, 0.3, 6.3, STEEL)             # the metal front
    m.box(-1.4, -0.85, 1.45, 4, 0, 5.8, STEEL)                  # the legs
    m.box(5.35, 5.9, 1.45, 4, 0, 5.8, STEEL)
    m.box(1.05, 3.45, -6.15, -2.25, 2.1, 4.5, GREY)             # the button
    return m


def model_block(path):
    s = 1 / 2.54                                                # KiCad VRML unit = 0.1 inch, the models are in mm
    return ('(model "%s"\n\t\t\t(offset\n\t\t\t\t(xyz 0 0 0)\n\t\t\t)\n\t\t\t(scale\n\t\t\t\t(xyz %g %g %g)\n\t\t\t)\n'
            '\t\t\t(rotate\n\t\t\t\t(xyz 0 0 0)\n\t\t\t)\n\t\t)' % (path, s, s, s))


def ic_block(pins):
    return ('(model "${KICAD10_3DMODEL_DIR}/Package_DIP.3dshapes/DIP-%d_W7.62mm.step"\n\t\t\t(offset\n\t\t\t\t(xyz 0 0 %g)'
            '\n\t\t\t)\n\t\t\t(scale\n\t\t\t\t(xyz 1 1 1)\n\t\t\t)\n\t\t\t(rotate\n\t\t\t\t(xyz 0 0 0)\n\t\t\t)\n\t\t)'
            % (pins, IC_LIFT))


REPLACE = (('J1', frb), ('SW1', b3f), ('SW2', b3f))         # parts without a model: our boxes instead
ADD = (('J2', microsd_card),)                    # parts with a model: our boxes added


def board_copy(tmp):
    models = {ref: fn().write(os.path.join(tmp, ref + '.wrl')) for ref, fn in REPLACE + ADD}
    replace = {ref for ref, _ in REPLACE}
    shutil.copy(os.path.join(ROOT, BOARD + '.kicad_pro'), tmp)
    with open(os.path.join(ROOT, BOARD + '.kicad_pcb'), encoding='utf-8') as f:
        s = f.read()
    out, pos, chips = [], 0, 0
    for m in re.finditer(r'\(footprint "[^"]+".*?\n\t\)', s, re.S):
        fp = m.group(0)
        ref = re.search(r'\(property "Reference" "([^"]+)"', fp).group(1)
        if ref in models:
            if ref in replace:
                fp = re.sub(r'\(model ".*?\n\t\t\)', '', fp, flags=re.S)
            fp = fp[:-3] + '\t\t' + model_block(models[ref]) + '\n\t)'
        dip = re.match(r'\(footprint "Package_DIP:DIP-(\d+)_W7\.62mm_Socket"', fp)
        if dip:
            fp = fp[:-3] + '\t\t' + ic_block(int(dip.group(1))) + '\n\t)'
            chips += 1
        out.append(s[pos:m.start()] + fp)
        pos = m.end()
    out.append(s[pos:])
    if len(models) != sum(1 for o in out if '.wrl"' in o):
        sys.exit('not all of %s found in the board' % ', '.join(models))
    print('chips in %d sockets' % chips)
    path = os.path.join(tmp, BOARD + '.kicad_pcb')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(''.join(out))
    return path


def render(pcb, quality, out):
    # --rotate 0,0,90: the FRB connector (the left edge of the board) down
    subprocess.run([KICAD_CLI, 'pcb', 'render', '--side', 'top', '--rotate', '0,0,90', '--zoom', '0.9',
                    '--quality', quality, '--width', str(SIZE), '--height', str(SIZE), '--background', 'transparent',
                    '-o', out, pcb], check=True, capture_output=True)
    return Image.open(out).convert('RGBA')


def view(pcb, name, side, rotate, width, height):
    out = os.path.join(ROOT, 'docs', '%s_%s.png' % (BOARD, name))
    cmd = [KICAD_CLI, 'pcb', 'render', '--side', side, '--quality', 'high', '--background', 'opaque',
           '--width', str(width), '--height', str(height), '-o', out, pcb]
    if rotate:
        cmd[5:5] = ['--perspective', '--rotate', rotate, '--zoom', '0.75']
    subprocess.run(cmd, check=True, capture_output=True)
    print(out)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        pcb = board_copy(tmp)
        high = render(pcb, 'high', os.path.join(tmp, 'high.png'))
        basic = render(pcb, 'basic', os.path.join(tmp, 'basic.png'))
        for v in VIEWS:
            view(pcb, *v)
    high.putalpha(basic.getchannel('A'))
    x0, y0, x1, y1 = high.getchannel('A').getbbox()
    pad = 8
    high = high.crop((x0 - pad, y0 - pad, x1 + pad, y1 + pad))
    high.save(OUT, optimize=True)
    print('%s (%d x %d)' % (OUT, *high.size))


if __name__ == '__main__':
    main()
