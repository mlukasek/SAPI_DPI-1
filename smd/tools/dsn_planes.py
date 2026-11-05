"""Take the plane nets out of a Specctra DSN for Freerouting:  python smd/tools/dsn_planes.py x.dsn

GND and +3V3 are connected by stitch.py (fanout vias to In1 / In2 before routing, the rest after it). Freerouting
does not treat the planes as connections: it would route these nets with tracks between the vias. So here
- the nets GND and +3V3 are removed from the network (their pads become netless obstacles), with their planes and
  their net class,
- their tracks and vias in the wiring (the fixed fanout, or all of them when an already routed board is exported
  again) become keep-outs on the signal layers, grown by the clearance, and are removed from the wiring
  (Freerouting skips wiring of unknown nets).
The fanout itself stays in the KiCad board (locked), route.py import keeps it.
"""
import re
import sys

PLANES = ('GND', '+3V3')
CLEAR = 160           # um, the router clearance (route.py export: rule clearance + 10 um)
SIGNAL = ('F.Cu', 'B.Cu')


def cut_block(s, start):
    """remove the parenthesised block starting at index start"""
    depth, k = 0, start
    while True:
        if s[k] == '(':
            depth += 1
        elif s[k] == ')':
            depth -= 1
            if depth == 0:
                break
        k += 1
    return s[:start] + s[k + 1:]


def main():
    path = sys.argv[1]
    with open(path, encoding='utf-8') as f:
        s = f.read()
    for net in PLANES:
        pat = r'\n\s*\(net ' + re.escape(net) + r'\s*\n\s*\(pins[^)]*\)\s*\n\s*\)'
        s, n = re.subn(pat, '', s)
        print(net, 'net removed' if n else 'net NOT FOUND')
        i = s.find('(plane ' + net + ' ')
        if i >= 0:
            s = cut_block(s, i)
    m = re.search(r'\n\s*\(class Power((?: [^\s()]+)+)\s*\n', s)
    if m and not [n for n in m.group(1).split() if n not in PLANES]:
        s = cut_block(s, s.index('(class Power', m.start()))
    keep = []
    nets = '|'.join(re.escape(n) for n in PLANES)
    num = r'(-?[0-9.]+)'
    wire_re = re.compile(r'\n\s*\(wire \(path (\S+) ([0-9.]+)\s+' + num + ' ' + num + r'\s+' + num + ' ' + num +
                         r'\)\(net (?:' + nets +
                         r')\)(?:\(type \w+\))?\)')
    via_re = re.compile(r'\n\s*\(via "Via\[0-3\]_(\d+):\d+_um"\s+' + num + ' ' + num + r' \(net (?:' + nets +
                        r')\)(?:\(type \w+\))?\)')
    for m in wire_re.finditer(s):
        layer, w = m.group(1), float(m.group(2))
        x1, y1, x2, y2 = (float(v) for v in m.group(3, 4, 5, 6))
        h = w / 2 + CLEAR
        dx, dy = x2 - x1, y2 - y1
        ln = (dx * dx + dy * dy) ** 0.5 or 1
        ux, uy = dx / ln * h, dy / ln * h          # along the segment
        nx, ny = -uy, ux                           # across it
        pts = [(x1 - ux + nx, y1 - uy + ny), (x2 + ux + nx, y2 + uy + ny), (x2 + ux - nx, y2 + uy - ny),
               (x1 - ux - nx, y1 - uy - ny)]
        keep.append('    (keepout "" (polygon %s 0  %s))' % (layer, '  '.join('%.1f %.1f' % p for p in pts)))
    for m in via_re.finditer(s):
        d, x, y = int(m.group(1)), float(m.group(2)), float(m.group(3))
        for layer in SIGNAL:
            keep.append('    (keepout "" (circle %s %d %.1f %.1f))' % (layer, d + 2 * CLEAR, x, y))
    nw = len(wire_re.findall(s))
    nv = len(via_re.findall(s))
    s = wire_re.sub('', s)
    s = via_re.sub('', s)
    anchor = s.index('\n    (via "Via[0-3]')
    s = s[:anchor] + '\n' + '\n'.join(keep) + s[anchor:]
    print('fanout -> keep-outs: %d tracks, %d vias' % (nw, nv))
    with open(path, 'w', encoding='utf-8') as f:
        f.write(s)


if __name__ == '__main__':
    main()
