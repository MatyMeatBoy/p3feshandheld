#!/usr/bin/env python3
"""Spilled virtual register -> stack slot, from a regalloc_order / rareduce snapshot directory.

  python tools/rareduce.py SRC.c FUNC --tag TAG --pcode
  python tools/ra_slots.py "<debugger>/build/regalloc-order-TAG/variants/TAG/snapshots" [FRAME_SIZE]

Compares the pcode before register allocation with the pcode after the first colouring round (which carries the spill
loads and stores) and prints, from the highest slot down: the spilled vreg, its `$sp` offset (with FRAME_SIZE, else the
negative frame offset), the access width and the pcode index of its first use.

Why it matters: spill slots are handed out in ASCENDING VREG NUMBER, from the top of the frame down, and vregs are
numbered: declared locals in declaration order, then the front end's temporaries (hoisted invariants, common
subexpressions), then (under opt_lifetimes) the later live ranges of reused variables, then the backend's temporaries
(128-bit sq/lq slots).  So retail's slot ORDER tells what a spilled value is: a home between two declared locals is a
local declared between them; a typed (sw/sh) home below the hoisted temporaries is a second live range of a variable
used earlier (a reused loop index, `x = f(x)`); a u16 home among the hoisted temporaries is not a variable at all (the
compiler's own `(u16)id` temporary for direct arguments).
"""
import glob
import re
import sys

snap = sys.argv[1]
frame = int(sys.argv[2], 0) if len(sys.argv) > 2 else 0
before = sorted(glob.glob(snap + '/*-before_register_allocation.pcode.txt'))[0]
after = sorted(glob.glob(snap + '/*-after_colorgraph_assignment.pcode.txt'))[1]
OP = re.compile(r'^\s+pcode-(\d+): (\S+) (.*?)\s+; flags')
REG = re.compile(r'gpr:r(\d+)')
SLOT = re.compile(r'^gpr:r(\d+), mem\[gpr:r29\+0x(f[0-9a-f]{7})\]$')


def ops(path):
    out = []
    for line in open(path):
        m = OP.match(line)
        if m:
            out.append((int(m.group(1)), m.group(2), m.group(3)))
    return out


a, b = ops(before), ops(after)
nv = max(int(x) for _, _, t in a for x in REG.findall(t)) + 1
slot = {}
width = {}
first = {}
j = 0
for idx, op, text in a:
    # skip inserted loads
    pend = {}
    while True:
        _, op2, text2 = b[j]
        m = SLOT.match(text2)
        if m and int(m.group(1)) >= nv and op2 in ('lq', 'ld', 'lw', 'lh', 'lhu', 'lb', 'lbu', 'lwu'):
            pend[int(m.group(1))] = (int(m.group(2), 16) - (1 << 32), op2)
            j += 1
            continue
        break
    _, op2, text2 = b[j]
    j += 1
    ra, rb = REG.findall(text), REG.findall(text2)
    md = re.match(r'^gpr:r(\d+), mem\[gpr:r29\+0x(f[0-9a-f]{7})\]$', text2)
    if op != op2 and op in ('dmove', 'move', 'sext', 'zext', 'andi', 'addiu', 'or') and md and len(ra) >= 2:
        off = int(md.group(2), 16) - (1 << 32)
        v = int(ra[0]) if op2.startswith('s') else int(ra[1])
        slot.setdefault(v, off)
        width.setdefault(v, set()).add(op2)
        first.setdefault(v, idx)
        continue
    if op != op2 or len(ra) != len(rb):
        print('desync at', idx, op, text, '|', op2, text2)
        break
    tmp = {}
    for x, y in zip(ra, rb):
        if x != y:
            tmp[int(y)] = int(x)
    for t, (off, o) in pend.items():
        if t in tmp:
            slot.setdefault(tmp[t], off)
            width.setdefault(tmp[t], set()).add(o)
            first.setdefault(tmp[t], idx)
    while j < len(b):
        _, op3, text3 = b[j]
        m = SLOT.match(text3)
        if m and int(m.group(1)) >= nv and op3 in ('sq', 'sd', 'sw', 'sh', 'sb') and int(m.group(1)) in tmp:
            v = tmp[int(m.group(1))]
            slot.setdefault(v, int(m.group(2), 16) - (1 << 32))
            width.setdefault(v, set()).add(op3)
            first.setdefault(v, idx)
            j += 1
            continue
        break
for v in sorted(slot, key=lambda v: -slot[v]):
    print('v%-5d sp+0x%03x  %-12s first pcode %d' % (v, frame + slot[v], ','.join(sorted(width[v])), first[v]))
