#!/usr/bin/env python3
"""Name the retail register of every virtual register of a captured function, and search the renumbering that gets there.

`tools/rareduce.py FILE FUNC --tag TAG` captures b210's allocator state for our source, `tools/ra_whatif.py` replays
the colouring under a renumbering, but both need a human to say which virtual register *should* have which register.
For a function whose opcodes already agree with retail (structure closed, only registers differ) that answer is in the
retail bytes: this tool aligns the captured PCode with our object code (the PCode before allocation gives the virtual
operands, the PCode after allocation the physical ones, which are our object's), reads the retail register at the same
instruction and operand, and prints

  * every virtual register whose retail register differs from ours (class, flags, degree, spill score, instruction
    range): the values that are miscoloured, by vreg number, and
  * with --search, a greedy sequence of single renumberings ("v38 below v32") that makes the replayed colouring equal
    retail's for every mapped vreg. A move is a statement about numbering: a declared local is numbered by its
    declaration, a temporary by the code that creates it (docs/matching-levers.md F.10), so the moves read as
    "declare A after B" / "create this value later". They are hypotheses: apply them in source and compile.

Usage:
  python tools/ra_want.py FILE FUNC SNAP [--all] [--search [SWEEPS]] [--class gpr|fpr] [--json OUT]
    SNAP      the snapshots directory printed by rareduce/regalloc_order, or the rareduce --tag
              (<debugger>/build/regalloc-order-TAG/variants/TAG/snapshots; --debugger or P3_MWCC_DEBUGGER)
    --all     list the agreeing vregs too
    --search  greedy renumbering search (default 3 sweeps) per class
    --json    write {class: {vreg: {ours, retail, first, last, flags, deg, score}}}

Worked example (FUN_0022fa80, 13 KB): 46 miscoloured roles -> `--search` answered "table above the counters" and
"posX first, posY last" in three and seven moves; both were declaration reorders and closed the function.
"""
from __future__ import annotations

import argparse
import difflib
import glob
import json
import os
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lever_lib as L  # noqa: E402
import fnalign  # noqa: E402
import ra_whatif  # noqa: E402

DEFAULT_DEBUGGER = Path(__file__).resolve().parents[2] / "mwccps2-debugger"   # a sibling checkout; P3_MWCC_DEBUGGER overrides
GN = ['zero', 'at', 'v0', 'v1', 'a0', 'a1', 'a2', 'a3', 't0', 't1', 't2', 't3', 't4', 't5', 't6', 't7',
      's0', 's1', 's2', 's3', 's4', 's5', 's6', 's7', 't8', 't9', 'k0', 'k1', 'gp', 'sp', 'fp', 'ra']
PCODE_OP = re.compile(r'\s+pcode-\d+: (\S+)(.*?)\s*(?:; flags|$)')
PCODE_REG = re.compile(r'(gpr|class-1):r(\d+)')
ASM_REG = re.compile(r'\$(\w+)')
RENAME = {'dmove': 'daddu', 'fcopy': 'mov.s', 'move': 'addu'}


def snapshots_dir(arg: str, debugger: Path) -> Path:
    p = Path(arg)
    if p.is_dir():
        return p
    q = debugger / 'build' / ('regalloc-order-' + arg) / 'variants' / arg / 'snapshots'
    if not q.is_dir():
        sys.exit(f'no snapshots directory: {arg} (looked in {q})')
    return q


def pcode_ops(path: Path):
    ops = []
    for line in path.read_text().split('\n'):
        m = PCODE_OP.match(line)
        if not m or m.group(1).startswith('.'):
            continue
        name = m.group(1)
        regs = [] if name in ('jal', 'jalr') else [('g' if c == 'gpr' else 'f', int(n)) for c, n in PCODE_REG.findall(m.group(2))]
        ops.append((name, regs))
    return ops


def asm_ops(words, addr):
    out = []
    for i, w in enumerate(words):
        text = L.disasm_word(w, addr + i * 4)
        regs = []
        for tok in ASM_REG.findall(text):
            if tok[0] == 'f' and tok[1:].isdigit():
                regs.append(('f', int(tok[1:])))
            elif tok in GN:
                regs.append(('g', GN.index(tok)))
        out.append((text.split(' ')[0], regs))
    return out


def reg_name(r):
    return '$' + GN[r[1]] if r[0] == 'g' else '$f%d' % r[1]


def build_map(snap: Path, source: Path, function: str, addr: int, env):
    body, _rels = fnalign.compile_function(source, function, None, env)
    retail = L.trim_zero_tail(env.retail.bytes_at(addr, env.window(addr)), len(body))
    rw = [int.from_bytes(retail[o:o + 4], 'little') for o in range(0, len(retail) - len(retail) % 4, 4)]
    ow = [int.from_bytes(body[o:o + 4], 'little') for o in range(0, len(body) - len(body) % 4, 4)]
    if len(rw) != len(ow):
        sys.exit(f'object has {len(ow)} instructions, retail {len(rw)}: close the structure first')
    ra, oa = asm_ops(rw, addr), asm_ops(ow, addr)
    differ = sum(1 for a, b in zip(ra, oa) if a[0] != b[0])
    if differ:
        sys.exit(f'{differ} opcode differences between object and retail: close the structure first')
    before = sorted(glob.glob(str(snap / '*-before_register_allocation.pcode.txt')))
    after = sorted(glob.glob(str(snap / '*-after_register_allocation.pcode.txt')))
    if not before or not after:
        sys.exit(f'no before/after register-allocation PCode in {snap}')
    virt, phys = pcode_ops(Path(before[0])), pcode_ops(Path(after[-1]))
    if len(virt) != len(phys):
        sys.exit('the PCode before and after allocation differ in length (a spill rewrote it): not supported')
    key = lambda name, regs: RENAME.get(name, name) + ' ' + ' '.join('%s%d' % r for r in regs)
    kp = [key(n, r) + (' g0' if n == 'dmove' else '') for n, r in phys]
    ka = [key(n, r) for n, r in oa]
    vmap = {'g': {}, 'f': {}}
    matched = 0
    for tag, i1, i2, j1, _j2 in difflib.SequenceMatcher(None, kp, ka, autojunk=False).get_opcodes():
        if tag != 'equal':
            continue
        for k in range(i2 - i1):
            rv, ai = virt[i1 + k][1], j1 + k
            ours, theirs = oa[ai][1], ra[ai][1]
            if len(rv) > len(ours) or len(ours) != len(theirs):
                continue
            matched += 1
            for q, (cls, n) in enumerate(rv):
                if n < 32:
                    continue
                d = vmap[cls].setdefault(n, {'retail': {}, 'ours': {}, 'first': ai, 'last': ai})
                for side, reg in (('retail', theirs[q]), ('ours', ours[q])):
                    d[side][reg_name(reg)] = d[side].get(reg_name(reg), 0) + 1
                d['first'], d['last'] = min(d['first'], ai), max(d['last'], ai)
    return vmap, matched, len(virt), len(oa)


def search(graph, want, info, name, sweeps):
    """Greedy single renumberings toward `want` (vreg -> colour number); prints the moves kept."""
    cost = lambda colours: sum(1 for v, c in want.items() if colours.get(v) != c)
    key = {}
    _order, colours = graph.run(key)
    best = cost(colours)
    cand = sorted(v for v in graph.act if v in want and len(graph.nb[v]) >= graph.k - 6)
    print(f'  search: {best} of {len(want)} mapped vregs miscoloured, {len(cand)} high-degree candidates')
    t0, moves = time.time(), 0
    span = lambda v: '[%s..%s]' % (info[v]['first'], info[v]['last']) if v in info else ''
    for _ in range(sweeps):
        improved = False
        for v in [x for x in cand if colours.get(x) != want[x]]:
            if colours.get(v) == want[v]:
                continue
            pick = None
            for m in cand:
                if m == v:
                    continue
                for delta in (-1, 1):
                    trial = dict(key)
                    trial[v] = key.get(m, m) + delta * 0.0005 * (1 + moves)
                    c = cost(graph.run(trial)[1])
                    if c < best:
                        best, pick = c, (trial, m, delta)
            if pick:
                key, m, delta = pick
                colours = graph.run(key)[1]
                moves += 1
                improved = True
                print(f'    v{v} {span(v)} {"below" if delta < 0 else "above"} v{m} {span(m)} -> {best} left '
                      f'({time.time() - t0:.0f}s)')
                sys.stdout.flush()
        if not improved:
            break
    for v in cand:
        if colours.get(v) != want[v]:
            print(f'    left: v{v} {span(v)} ${name(colours.get(v, -1))} want ${name(want[v])}')
    if key:
        print('  ra_whatif --key "%s"' % ','.join('%d=%s' % (v, n) for v, n in sorted(key.items())))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('file')
    ap.add_argument('function')
    ap.add_argument('snap')
    ap.add_argument('--addr', help='retail address (hex); default: from the // FUN_ marker')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--class', dest='cls', choices=['gpr', 'fpr'])
    ap.add_argument('--search', nargs='?', type=int, const=3, default=0)
    ap.add_argument('--json')
    ap.add_argument('--debugger', type=Path, default=Path(os.environ.get('P3_MWCC_DEBUGGER', DEFAULT_DEBUGGER)))
    args = ap.parse_args()
    env = L.Env.get()
    source = Path(args.file).resolve()
    addr = int(args.addr, 16) if args.addr else L.find_function(source, args.function).addr
    snap = snapshots_dir(args.snap, args.debugger)
    vmap, matched, npcode, nasm = build_map(snap, source, args.function, addr, env)
    print(f'{args.function}: {npcode} PCode operations, {nasm} instructions, {matched} aligned')
    out = {}
    for cls, short in (('gpr', 'g'), ('fpr', 'f')):
        if args.cls and args.cls != cls:
            continue
        doc, _path = ra_whatif.load(str(snap), cls)
        graph = ra_whatif.Graph(doc)
        name = (lambda c: ra_whatif.GPR.get(c, str(c))) if cls == 'gpr' else (lambda c: f'f{c}')
        info = vmap[short]
        wrong = 0
        for v, d in sorted(info.items(), key=lambda kv: kv[1]['first']):
            node = graph.nodes.get(v)
            d['flags'] = node['flags_raw_u16'] if node else '?'
            d['deg'] = len(node['neighbors']) if node else -1
            d['score'] = node['spill_score_i32'] if node else -1
            same = sorted(d['ours']) == sorted(d['retail'])
            wrong += not same
            if same and not args.all:
                continue
            print(f'  {cls} v{v:<5} {d["flags"]} deg {d["deg"]:3d} score {d["score"]:3d}  [{d["first"]:4d}..{d["last"]:4d}] '
                  f'ours {",".join(sorted(d["ours"])):<8} retail {" ".join("%s:%d" % kv for kv in sorted(d["retail"].items()))}')
        print(f'{cls}: {len(info)} vregs mapped, {wrong} with another register in retail')
        out[cls] = info
        if args.search and wrong:
            want = {}
            for v, d in info.items():
                if len(d['retail']) == 1 and v in graph.act:
                    r = next(iter(d['retail']))
                    want[v] = GN.index(r[1:]) if cls == 'gpr' else int(r[2:])
            search(graph, want, info, name, args.search)
    if args.json:
        Path(args.json).write_text(json.dumps(out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
