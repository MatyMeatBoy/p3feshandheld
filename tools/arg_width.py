#!/usr/bin/env python3
"""Retail evidence for the width of an integer parameter (the u16 skill-id family was found with this).

  python tools/arg_width.py ADDR[:K[,K]] ... [-v]        one function address (hex), parameter indices (default 0..3)
  python tools/arg_width.py --closure ADDR:K ...         follow raw pass-throughs to every function sharing the value
  python tools/arg_width.py --ret ADDR ... [-v]          how each caller first reads the result ($v0) after the call

callee: how the function reads argument register K (through its saved-register copies):
    u16 / u8     masked (andi) before a compare, an index or a wider store: a narrow unsigned parameter being widened
    s16? / s8?   sign-extended (dsll32/dsra32)
    raw->F[J]    handed to parameter J of F unmasked: F's parameter has the same type
    wide:...     used as it arrived
callers: at every `jal ADDR`, the instruction that last set argument register K (andi16 = narrowed at the call, lhu = a
    u16 load, raw = a register copy, const, none = passed through in place).  An `andi $aK, $v0, 0xFFFF` right after
    another call is that call's u16 RESULT being normalised, not evidence about this parameter.

MWCC rule behind it: a u16 parameter is not trusted by the callee. It is masked where it is widened and passed on
unmasked to another u16 parameter; callers narrow at the call unless the argument already is a u16.
"""
import re
import struct
import sys

sys.path.insert(0, 'tools')
import lever_lib as L  # noqa: E402
import symnames  # noqa: E402

ARGS = ['$a0', '$a1', '$a2', '$a3', '$t0', '$t1', '$t2', '$t3']
TEXT_LO, TEXT_HI = 0x00100000, 0x00690000

env = L.Env.get()
_rev = {}
for nm, a in symnames.registered().items():
    _rev.setdefault(a, nm)
for nm, a in symnames.source_names()[0].items():
    _rev.setdefault(a, nm)
name = lambda a: _rev.get(a, '%08x' % a)

_text = None


def text():
    global _text
    if _text is None:
        _text = env.retail.bytes_at(TEXT_LO, TEXT_HI - TEXT_LO)
    return _text


def word(addr):
    return struct.unpack_from('<I', text(), addr - TEXT_LO)[0]


def dis(addr):
    return L.disasm_word(word(addr), addr)


def fn_start(addr):
    """Start of the function holding addr (boundary table)."""
    import bisect
    b = env.boundaries
    i = bisect.bisect_right(b, addr) - 1
    return b[i]


def defs(text_):
    """Register written by an instruction text (first operand for most)."""
    m = re.match(r'(\w+) (\$\w+)', text_)
    if not m:
        return None
    if m.group(1) in ('sw', 'sh', 'sb', 'sd', 'sq', 'swc1', 'beq', 'bne', 'beqz', 'bnez', 'bltz', 'bgez', 'blez', 'bgtz', 'jr', 'mtc1',
                      'beql', 'bnel', 'bltzl', 'bgezl', 'jalr', 'mult', 'div', 'divu', 'multu'):
        return None
    return m.group(2)


def callee(addr, k):
    size = env.window(addr)
    ins = [dis(addr + o) for o in range(0, size, 4)]
    holders = {ARGS[k]}
    out = []
    for i, t in enumerate(ins):
        w = word(addr + i * 4)
        ops = re.findall(r'\$\w+', t)
        d = defs(t)
        srcs = ops[1:] if d else ops
        used = [r for r in srcs if r in holders]
        if used:
            m = re.match(r'daddu (\$\w+), (\$\w+), \$zero', t)
            if m and m.group(2) in holders:
                dst = m.group(1)
                if dst in ARGS:
                    # raw pass: find the next jal
                    tgt, at = None, addr + i * 4
                    for j in range(i + 1, min(i + 12, len(ins))):
                        wj = word(addr + j * 4)
                        if wj >> 26 == 3:
                            tgt, at = (wj & 0x3ffffff) << 2, addr + j * 4
                            break
                    out.append('raw->%s[%d]@%x' % (name(tgt) if tgt else '?', ARGS.index(dst), at))
                else:
                    holders.add(dst)
                    d = None
            elif re.match(r'andi \$\w+, \$\w+, 0xFFFF', t):
                out.append('u16')
            elif re.match(r'andi \$\w+, \$\w+, 0xFF$', t):
                out.append('u8')
            elif re.match(r'dsll32 \$\w+, \$\w+, 16', t):
                out.append('s16?')
            elif re.match(r'dsll32 \$\w+, \$\w+, 24', t):
                out.append('s8?')
            elif re.match(r'dsll32 \$\w+, \$\w+, 0$', t):
                out.append('32')
            elif t.startswith(('sw ', 'sd ', 'sh ', 'sb ', 'sq ')) and ops[0] in holders:
                out.append('store:' + t.split(' ')[0])
            else:
                out.append('wide:' + t)
        if d and d in holders and not (used and re.match(r'daddu', t) and d not in ARGS):
            holders.discard(d)
        if i > 0 and (word(addr + (i - 1) * 4) >> 26 == 3):
            # the instruction before was a jal: argument registers still holding the parameter are passed in place
            tgt = (word(addr + (i - 1) * 4) & 0x3ffffff) << 2
            for r in sorted(holders):
                if r in ARGS:
                    out.append('raw->%s[%d]@%x' % (name(tgt), ARGS.index(r), addr + (i - 1) * 4))
        if i > 0 and (word(addr + (i - 1) * 4) >> 26 == 3):
            for r in ARGS + ['$v0', '$v1', '$t4', '$t5', '$t6', '$t7', '$t8', '$t9']:
                holders.discard(r)
        if not holders:
            break
    return out


def callers(addr, k):
    target = 0x0c000000 | (addr >> 2)
    data = text()
    out = []
    reg = ARGS[k]
    for off in range(0, len(data), 4):
        if struct.unpack_from('<I', data, off)[0] != target:
            continue
        site = TEXT_LO + off
        start = fn_start(site)
        found = None
        # the delay slot first, then backwards
        cand = [site + 4] + list(range(site - 4, max(start, site - 4 * 40) - 4, -4))
        for a in cand:
            t = dis(a)
            if a != site + 4 and (word(a) >> 26 == 3):
                found = 'after-jal'
                break
            if defs(t) == reg:
                found = t
                break
        out.append((site, name(start), found))
    return out


def returns(addr):
    """How each caller first reads $v0 after `jal ADDR`: (site, caller, instruction)."""
    target = 0x0c000000 | (addr >> 2)
    data = text()
    out = []
    for off in range(0, len(data), 4):
        if struct.unpack_from('<I', data, off)[0] != target:
            continue
        site = TEXT_LO + off
        found = None
        for a in range(site + 8, site + 8 + 4 * 12, 4):
            t = dis(a)
            ops = re.findall(r'\$\w+', t)
            d = defs(t)
            if '$v0' in (ops[1:] if d else ops):
                found = t
                break
            if d == '$v0' or word(a) >> 26 == 3:
                found = 'unused'
                break
        out.append((site, name(fn_start(site)), found))
    return out


def classify_ret(t):
    if t is None:
        return 'none'
    if t == 'unused':
        return 'unused'
    if re.match(r'andi \$\w+, \$v0, 0xFFFF', t):
        return 'u16'
    if re.match(r'andi \$\w+, \$v0, 0xFF$', t):
        return 'u8'
    if re.match(r'dsll32 \$\w+, \$v0, 16', t):
        return 's16'
    if re.match(r'dsll32 \$\w+, \$v0, 24', t):
        return 's8'
    return 'wide'


def classify(t):
    if t is None:
        return 'none'
    if re.match(r'andi \$\w+, \$\w+, 0xFFFF', t):
        return 'andi16'
    if t.startswith('lhu'):
        return 'lhu'
    if t.startswith('lh '):
        return 'lh'
    if re.match(r'daddu \$\w+, \$\w+, \$zero', t):
        return 'raw' if '$zero, $zero' not in t else 'const'
    if re.match(r'(addiu|ori) \$\w+, \$zero', t):
        return 'const'
    if t.startswith('dsra32'):
        return 'sext'
    if t.startswith('lw'):
        return 'lw'
    if t.startswith('lbu'):
        return 'lbu'
    return 'other'


def closure(seeds):
    seen, todo, edges = {}, list(seeds), []
    while todo:
        f, k = todo.pop()
        if (f, k) in seen or f in (0x0019d3f0, 0x0016f190):
            continue
        try:
            ce = callee(f, k)
        except SystemExit:
            ce = ['?']
        cs = callers(f, k)
        seen[(f, k)] = (ce, cs)
        for e in ce:
            m = re.match(r'raw->(\S+)\[(\d)\]@', e)
            if m:
                tgt = symnames.name_address(m.group(1)) if not re.fullmatch(r'[0-9a-f]{8}', m.group(1)) else int(m.group(1), 16)
                if tgt is not None:
                    todo.append((tgt, int(m.group(2))))
                    edges.append(((f, k), (tgt, int(m.group(2)))))
        for site, fn, tx in cs:
            if classify(tx) not in ('raw', 'none'):
                continue
            h = fn_start(site)
            for i in range(8):
                try:
                    hc = callee(h, i)
                except SystemExit:
                    break
                if any(e.endswith('@%x' % site) and ('[%d]@' % k) in e for e in hc):
                    todo.append((h, i))
                    edges.append(((h, i), (f, k)))
    return seen, edges


def main():
    if '--closure' in sys.argv:
        seeds = []
        for a in [x for x in sys.argv[1:] if not x.startswith('-')]:
            a, ks = a.split(':')
            seeds.append((int(a, 16), int(ks)))
        seen, edges = closure(seeds)
        for (f, k) in sorted(seen):
            ce, cs = seen[(f, k)]
            hist = {}
            for _, _, tx in cs:
                c = classify(tx)
                hist[c] = hist.get(c, 0) + 1
            kinds = sorted(set(e.split('->')[0].split(':')[0] for e in ce))
            print('%08x %-34s [%d] callee %-28s callers %s' % (f, name(f), k, ','.join(kinds) or '-', hist))
        return

    verbose = '-v' in sys.argv
    if '--ret' in sys.argv:
        for a in [x for x in sys.argv[1:] if not x.startswith('-')]:
            addr = int(a.split(':')[0], 16)
            rs = returns(addr)
            hist = {}
            for _, _, tx in rs:
                c = classify_ret(tx)
                hist[c] = hist.get(c, 0) + 1
            print('%s returns: callers(%d) %s' % (name(addr), len(rs), hist))
            if verbose:
                for site, fn, tx in rs:
                    print('         %08x %-36s %s' % (site, fn, tx))
        return
    for a in [x for x in sys.argv[1:] if not x.startswith('-')]:
        if ':' in a:
            a, ks = a.split(':')
            ks = [int(x) for x in ks.split(',')]
        else:
            ks = [0, 1, 2, 3]
        addr = int(a, 16)
        for k in ks:
            ce = callee(addr, k)
            cs = callers(addr, k)
            hist = {}
            for _, _, t in cs:
                c = classify(t)
                hist[c] = hist.get(c, 0) + 1
            print('%s[%d] callee: %s' % (name(addr), k, ' '.join(ce[:10]) or '-'))
            print('      callers(%d): %s' % (len(cs), hist))
            if verbose:
                for site, fn, t in cs:
                    print('         %08x %-36s %s' % (site, fn, t))


if __name__ == '__main__':
    main()
