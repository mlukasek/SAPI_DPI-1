"""Compare the circuit of DPI-1S with DPI-1 rev 1.2 (netlists exported by kicad-cli from both schematics).

Prints parts only in one board, pins whose net differs on parts in both boards, and the resistors as
(value, net, net) - the bussed SIP networks of DPI-1 and the 4 x 0603 arrays of DPI-1S are split into single
resistors, so a pull-up moved from one network to another is not a difference.
Run:  python smd/tools/net_compare.py
"""
import collections
import os
import re
import subprocess
import tempfile

SMD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(SMD)
CLI = 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'
REPLACED = ('J3',)    # DPI-1: header Pico 1-20, DPI-1S: USB-C


def netlist(sch):
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, 'n.net')
        subprocess.run([CLI, 'sch', 'export', 'netlist', '--format', 'kicadsexpr', '-o', path, sch],
                       check=True, capture_output=True)
        s = open(path, encoding='utf-8').read()
    comps = {}
    for m in re.finditer(r'\(comp\s+\(ref "([^"]+)"\)\s+\(value "([^"]*)"\)(.*?)\(tstamps', s, re.S):
        lib = re.search(r'\(libsource\s+\(lib "([^"]*)"\)\s+\(part "([^"]*)"\)', m.group(3))
        comps[m.group(1)] = (m.group(2), lib.group(2) if lib else '')
    pins = {}
    for m in re.finditer(r'\(net\s+\(code "?\d+"?\)\s+\(name "([^"]*)"\)(.*?)\n\t\t\)', s, re.S):
        for n in re.finditer(r'\(node\s+\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)', m.group(2)):
            pins[(n.group(1), n.group(2))] = m.group(1).lstrip('/')
    return comps, pins


def resistors(comps, pins):
    """multiset of (value, frozenset(net a, net b)) for every resistor, networks split."""
    out = collections.Counter()
    for ref, (value, part) in comps.items():
        if not ref.startswith('R'):
            continue
        p = lambda n: pins.get((ref, str(n)), '-')  # noqa: E731
        if part == 'R':
            pairs = [(1, 2)]
        elif part == 'R_Network08':
            pairs = [(1, n) for n in range(2, 10)]
        elif part == 'R_Network04':
            pairs = [(1, n) for n in range(2, 6)]
        elif part == 'R_Pack04':
            pairs = [(1, 8), (2, 7), (3, 6), (4, 5)]
        else:
            raise ValueError(ref + ' ' + part)
        for a, b in pairs:
            if p(a) == '-' and p(b) == '-':
                continue
            out[(value.replace('R', '').replace('Ω', ''), frozenset((p(a), p(b))))] += 1
    return out


def short(ref):
    return (re.sub(r'\d+', '', ref), int(re.sub(r'\D', '', ref) or 0))


def main():
    ca, pa = netlist(os.path.join(REPO, 'DPI-1.kicad_sch'))
    cb, pb = netlist(os.path.join(SMD, 'DPI-1S.kicad_sch'))
    for ref in REPLACED:                 # same reference, other part: compare as removed + added
        ca[ref + ' (DPI-1)'] = ca.pop(ref)
        cb[ref + ' (DPI-1S)'] = cb.pop(ref)
    print('only DPI-1:  ', ' '.join(sorted(set(ca) - set(cb), key=short)))
    print('only DPI-1S: ', ' '.join(sorted(set(cb) - set(ca), key=short)))
    print('\nvalues (parts in both, R networks excluded):')
    for ref in sorted(set(ca) & set(cb), key=short):
        if ca[ref][0] != cb[ref][0] and not ref.startswith('RN'):
            print('  %-5s %-28s -> %s' % (ref, ca[ref][0], cb[ref][0]))
    print('\npins with a different net (parts in both, R networks excluded):')
    both = set(ca) & set(cb)
    for k in sorted(set(pa) | set(pb), key=lambda k: (short(k[0]), k[1])):
        if k[0] in both and not k[0].startswith('RN') and pa.get(k) != pb.get(k):
            print('  %-5s pin %-4s %-14s -> %s' % (k[0], k[1], pa.get(k, '(none)'), pb.get(k, '(none)')))
    ra, rb = resistors(ca, pa), resistors(cb, pb)
    print('\nresistors (value, nets) only in DPI-1:')
    for k, n in sorted((ra - rb).items(), key=str):
        print('  %dx %-4s %s' % (n, k[0], ' - '.join(sorted(k[1]))))
    print('resistors (value, nets) only in DPI-1S:')
    for k, n in sorted((rb - ra).items(), key=str):
        print('  %dx %-4s %s' % (n, k[0], ' - '.join(sorted(k[1]))))
    na = {n for n in pa.values()}
    nb = {n for n in pb.values()}
    print('\nnets only in DPI-1: ', ' '.join(sorted(na - nb)))
    print('nets only in DPI-1S:', ' '.join(sorted(nb - na)))


if __name__ == '__main__':
    main()
