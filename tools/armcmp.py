#!/usr/bin/env python3
"""Compare the callee multiset of every top-level switch arm of a typed C function against its m2c decompilation.

    python tools/armcmp.py M2C_FILE C_FILE ["signature text of the C function"]

M2C_FILE  tools/m2c_decompile.py output (build/m2c/func_XXXXXXXX.c; `m2c_decompile.py - func_XXXXXXXX` for K&R units)
C_FILE    a file containing the typed body; the optional text selects where the function starts (it is cut at the first
          `}` in column 0)

Both texts are scanned for a function-level `switch` whose `case N:` / `default:` labels sit at exactly four spaces of
indentation (keep that layout in the C).  Per arm the calls are counted, `func_`/`FUN_` names are folded together and
`M2C_*` helpers ignored; arms whose multisets differ are printed as missing/extra callees.  This is the progress meter
for a big state machine that cannot be diffed until it is complete (as for FUN_0043ca30, 49 states).
"""
import re
import sys
from collections import Counter

KW = {'if', 'for', 'while', 'switch', 'return', 'sizeof', 'case', 'else', 'do', 'defined', 'u8', 'u16', 'u32', 's8', 's16',
      's32', 'f32', 'u64', 's64', 'void', 'int', 'char', 'float'}


_ADDR = None


def _addr_map():
    """name -> canonical func_XXXXXXXX from the symbol lists (so a named function and its m2c func_ name compare equal)."""
    global _ADDR
    if _ADDR is None:
        _ADDR = {}
        import os
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'config')
        for f in ('symbol_addrs.txt', 'symbols_recovered.txt', 'name_sources.txt'):
            try:
                for ln in open(os.path.join(root, f), encoding='latin-1'):
                    m = (re.match(r'\s*([A-Za-z_]\w*)\s*=\s*0x([0-9a-fA-F]+)', ln) or
                         re.match(r'([A-Za-z_]\w*)\s+([0-9a-fA-F]{8})\s', ln))
                    if m:
                        _ADDR[m.group(1)] = 'func_%08x' % int(m.group(2), 16)
            except OSError:
                pass
    return _ADDR


def norm(name):
    n = name
    if n.startswith('FUN_'):
        n = 'func_' + n[4:].lower()
    return _addr_map().get(n, n)


def arms(text, label_re):
    lines = text.split('\n')
    cur = None
    out = {}
    order = []
    for ln in lines:
        m = label_re.match(ln)
        if m:
            cur = m.group(1)
            order.append(cur)
            out.setdefault(cur, [])
            continue
        if cur is not None:
            out[cur].append(ln)
    return order, {k: '\n'.join(v) for k, v in out.items()}


def calls(body):
    c = Counter()
    for m in re.finditer(r'\b([A-Za-z_][A-Za-z_0-9]*)\s*\(', body):
        n = m.group(1)
        if n in KW or n.startswith('M2C_') or n.startswith('temp_') or n.startswith('var_'):
            continue
        c[norm(n)] += 1
    return c


def main():
    m2c = open(sys.argv[1], encoding='latin-1').read().replace('\r\n', '\n')
    cfile = open(sys.argv[2], encoding='latin-1').read().replace('\r\n', '\n')
    if len(sys.argv) > 3:
        i = cfile.index(sys.argv[3])
        cfile = cfile[i:]
        cfile = cfile[:cfile.index(chr(10) + '}' + chr(10)) + 3]
    lab = re.compile(r'^    (?:case (\d+|0x[0-9A-Fa-f]+):|(default):)')

    def parse(t):
        order, a = arms(t, re.compile(r'^    (?:case ([0-9]+|0x[0-9A-Fa-f]+):|(default):)'))
        return order, a

    def labelkey(ln):
        m = lab.match(ln)
        if not m:
            return None
        v = m.group(1) or m.group(2)
        try:
            return str(int(v, 0))
        except ValueError:
            return v

    def split(t):
        cur = None
        out = {}
        order = []
        for ln in t.split('\n'):
            k = labelkey(ln)
            if k is not None:
                cur = k
                if k not in out:
                    out[k] = []
                    order.append(k)
                continue
            if re.match(r'^    \}', ln) and cur is not None and ln.strip() == '}':
                cur = None
                continue
            if cur is not None:
                out[cur].append(ln)
        return order, {k: '\n'.join(v) for k, v in out.items()}

    o1, a1 = split(m2c)
    o2, a2 = split(cfile)
    bad = 0
    for k in o1:
        c1 = calls(a1[k])
        c2 = calls(a2.get(k, ''))
        if c1 != c2:
            bad += 1
            miss = c1 - c2
            extra = c2 - c1
            print('arm %s: missing %s extra %s' % (k, dict(miss), dict(extra)))
    for k in o2:
        if k not in a1:
            print('arm %s: only in C' % k)
    print('arms in m2c %d, compared %d, differing %d' % (len(o1), len(o1), bad))


main()
