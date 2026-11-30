"""Probe a candidate for one function of mdlEffect.c.

usage: python build/batch_pr.py ADDR8 FNAME CAND.c [--diff] [--full OUT.c]
The candidate text replaces the region starting at the '// FUN_<ADDR8>' marker line and ending at the
function's closing '}' line (landed body) or at the INCLUDE_ASM line (stub).
Prints  x {'nd':..,'edits':..,...}  and with --diff the differing rows (left = retail, right = ours).
"""
import sys, re
sys.path.insert(0, 'build')
from probe import *

def region(text, addr):
    lines = text.split('\n')
    mi = None
    for i, l in enumerate(lines):
        if re.match(r'^// FUN_%s\b' % addr, l, re.I):
            mi = i
            break
    assert mi is not None, 'marker not found'
    j = mi + 1
    if lines[j].startswith('INCLUDE_ASM'):
        return mi, j
    if lines[j].startswith('#ifdef NON_MATCHING'):
        while not lines[j].startswith('#endif'):
            j += 1
        return mi, j
    while not (lines[j] == '}'):
        j += 1
    return mi, j

def build(text, addr, cand):
    lines = text.split('\n')
    a, b = region(text, addr)
    return '\n'.join(lines[:a] + cand.rstrip('\n').split('\n') + lines[b + 1:])

if __name__ == '__main__':
    addr, fn, cf_ = sys.argv[1], sys.argv[2], sys.argv[3]
    cand = open(cf_, encoding='latin-1').read().replace('\r\n', '\n')
    full = build(base, addr, cand)
    if '--full' in sys.argv:
        open(sys.argv[sys.argv.index('--full') + 1], 'w', encoding='latin-1').write(full)
    obj, err = compile_in_build(full)
    if obj is None:
        print(err[:3500]); sys.exit(1)
    sweep(addr, fn, {'x': full}, log='pr', diff='--diff' in sys.argv, jobs=1)
