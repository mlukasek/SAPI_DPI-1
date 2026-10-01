"""Minimal S-expression parser/writer for KiCad files."""
import re

_tok = re.compile(r'\s*(\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+)')
BS = chr(92)


class Sym(str):
    """Unquoted atom."""


def _unq(t):
    out, i = [], 1
    while i < len(t) - 1:
        c = t[i]
        if c == BS and i + 1 < len(t) - 1:
            n = t[i + 1]
            out.append({'n': '\n', 't': '\t'}.get(n, n))
            i += 2
        else:
            out.append(c)
            i += 1
    return ''.join(out)


def parse(text):
    pos = 0
    stack = [[]]
    while True:
        m = _tok.match(text, pos)
        if not m:
            break
        t = m.group(1)
        pos = m.end()
        if t == '(':
            stack.append([])
        elif t == ')':
            v = stack.pop()
            stack[-1].append(v)
        elif t.startswith('"'):
            stack[-1].append(_unq(t))
        else:
            stack[-1].append(Sym(t))
    return stack[0][0] if len(stack[0]) == 1 else stack[0]


def q(s):
    s = str(s).replace(BS, BS + BS).replace('"', BS + '"').replace('\n', BS + 'n')
    return '"' + s + '"'


def fmt(v):
    if isinstance(v, int):
        return str(v)
    s = ('%.4f' % v).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def dump(e, ind=0):
    if isinstance(e, list):
        if not e:
            return '()'
        if all(not isinstance(x, list) for x in e):
            return '(' + ' '.join(dump(x) for x in e) + ')'
        out = '(' + dump(e[0])
        for x in e[1:]:
            if isinstance(x, list):
                out += '\n' + '\t' * (ind + 1) + dump(x, ind + 1)
            else:
                out += ' ' + dump(x)
        return out + '\n' + '\t' * ind + ')'
    if isinstance(e, Sym):
        return str(e)
    if isinstance(e, bool):
        return 'yes' if e else 'no'
    if isinstance(e, (int, float)):
        return fmt(e)
    return q(e)


def find(e, key):
    for x in e:
        if isinstance(x, list) and x and x[0] == key:
            return x
    return None


def findall(e, key):
    return [x for x in e if isinstance(x, list) and x and x[0] == key]
