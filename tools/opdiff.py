#!/usr/bin/env python3
"""Opcode-only diff of one function against retail: shows the structural hunks, hides register renames.

    python tools/opdiff.py UNIT FUNC ADDR [--ctx N] [--max N]
    python tools/opdiff.py UNIT FUNC ADDR --splice SRC MARK CAND.c [--ctx N] [--max N]

UNIT   the translation unit (as for tools/fnalign.py), FUNC the symbol, ADDR the retail address (hex)
--splice  first splice CAND.c over MARK in SRC (tools/fn_splice.py put), diff, then restore SRC

tools/fnalign.py reports every register difference; after a register-allocation change that is hundreds of lines.
This diffs the opcode sequences only (difflib), so the output is the instructions that were inserted, deleted or
replaced: the real structural differences (a missing normalising `sltu`, a hoisted constant, a different branch
shape).  `R` lines are retail, `O` lines are the object.  Writes build/_opdiff.json.
"""
import argparse
import difflib
import json
import os
import subprocess
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('unit')
    ap.add_argument('func')
    ap.add_argument('addr')
    ap.add_argument('--ctx', type=int, default=2)
    ap.add_argument('--max', type=int, default=40)
    ap.add_argument('--splice', nargs=3, metavar=('SRC', 'MARK', 'CAND'))
    a = ap.parse_args()
    os.makedirs('build', exist_ok=True)
    dump = 'build/_opdiff.json'
    orig = None
    try:
        if a.splice:
            src, mark, cand = a.splice
            orig = open(src, 'rb').read()
            subprocess.run([sys.executable, 'tools/fn_splice.py', 'put', src, mark, cand], capture_output=True)
        r = subprocess.run([sys.executable, 'tools/fnalign.py', a.unit, a.func, '--addr', a.addr, '--dump', dump, '--quiet'],
                           capture_output=True, text=True)
    finally:
        if orig is not None:
            open(a.splice[0], 'wb').write(orig)
    if not os.path.exists(dump):
        sys.exit((r.stdout + r.stderr)[-1500:])
    d = json.load(open(dump))
    ret, obj = d['retail'], d['object']
    sm = difflib.SequenceMatcher(None, [i.split()[0] for i in ret], [i.split()[0] for i in obj], autojunk=False)
    n = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            continue
        n += 1
        if n > a.max:
            break
        print('--- %s retail[%d:%d] object[%d:%d]' % (tag, i1, i2, j1, j2))
        for k in range(max(0, i1 - a.ctx), i1):
            jj = j1 - (i1 - k)
            print('   ', ret[k], '|', obj[jj] if jj >= 0 else '')
        for k in range(i1, min(i2, i1 + 14)):
            print(' R ', ret[k])
        for k in range(j1, min(j2, j1 + 14)):
            print(' O ', obj[k])
    print('hunks', n)


if __name__ == '__main__':
    main()
