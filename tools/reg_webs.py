#!/usr/bin/env python3
"""Web-level register comparison of one function against retail (for a function whose opcodes already agree).

`fndiff`/`fnalign` count every instruction that names a different register, so one exchanged pair of saved registers in a
big function reads as hundreds of edits and says nothing about how many *values* are miscoloured. This tool builds the
control-flow graph of both streams, runs reaching definitions per register and joins the definitions that reach a common
use into webs (the allocator's live ranges). A retail web is a "role"; the report lists every role whose register differs
in our object, with its instruction range, so a colouring residual becomes a short list of values to renumber
(docs/matching-levers.md F.10; `tools/ra_want.py` then names the virtual registers behind them).

It needs the two streams to be opcode-aligned 1:1 (same length, same mnemonic at every index): close the structure
first (`tools/fnalign.py`, `tools/arm_edits.py --noregs --nosp`).

Usage:
  python tools/reg_webs.py FILE FUNC [--all] [--class g|f] [--json OUT] [--addr HEX] [--candidate BODY.c]
    --candidate  a replacement definition (header through closing brace), spliced in without writing FILE
    --all        list the agreeing roles too
    --class      only the general (g) or the float (f) registers
    --json       write the roles as JSON

Output: `roles N  mismatched M (saved-register roles S)  operand cost C`, then one line per mismatched role:
  [first..last] retail-reg -> our reg(s)  defs D uses U  at <first definition indices>  (ours: K webs)
`(ours: K webs)` means our object holds that retail value in several live ranges (or several retail values in one):
a split or merge of variables, not just a different colour.

Model limits (the same rules are applied to both streams, so they cancel): a call defines every caller-saved register
and uses the argument registers written since the previous call; a `jr` through a jump table goes to the table's
targets when the `lui/addiu` + `sltiu` idiom before it is recognised, else to every block that follows a jump.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lever_lib as L  # noqa: E402
import fnalign  # noqa: E402

try:
    import rabbitizer
except ImportError:  # pragma: no cover
    rabbitizer = None

GN = ['zero', 'at', 'v0', 'v1', 'a0', 'a1', 'a2', 'a3', 't0', 't1', 't2', 't3', 't4', 't5', 't6', 't7',
      's0', 's1', 's2', 's3', 's4', 's5', 's6', 's7', 't8', 't9', 'k0', 'k1', 'gp', 'sp', 'fp', 'ra']
CALLER_G = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 24, 25]
CALLER_F = list(range(0, 20))
ARG_REGS = [('g', r) for r in (4, 5, 6, 7, 8, 9, 10, 11)] + [('f', r) for r in range(12, 20)]
ACC_ONLY = {'mula.s', 'adda.s', 'suba.s', 'madda.s', 'msuba.s'}       # write the accumulator, read fs/ft
SKIP = {('g', 0), ('g', 28), ('g', 29), ('g', 31)}


def regname(r):
    return '$' + GN[r[1]] if r[0] == 'g' else '$f%d' % r[1]


def is_saved(r):
    return (r[0] == 'g' and (16 <= r[1] <= 23 or r[1] == 30)) or (r[0] == 'f' and r[1] >= 20)


def operands(ins, name):
    """-> (defs, uses) of one non-call instruction."""
    defs, uses = [], []
    if name in ACC_ONLY:
        uses = [('f', ins.fs.value), ('f', ins.ft.value)]
    elif name in ('madd.s', 'msub.s'):
        uses = [('f', ins.fs.value), ('f', ins.ft.value)]
        defs = [('f', ins.fd.value)]
    else:
        for flag, cls, field in ((ins.readsRs, 'g', 'rs'), (ins.readsRt, 'g', 'rt'), (ins.readsRd, 'g', 'rd'),
                                 (ins.readsFs, 'f', 'fs'), (ins.readsFt, 'f', 'ft'), (ins.readsFd, 'f', 'fd')):
            if flag():
                uses.append((cls, getattr(ins, field).value))
        for flag, cls, field in ((ins.modifiesRs, 'g', 'rs'), (ins.modifiesRt, 'g', 'rt'), (ins.modifiesRd, 'g', 'rd'),
                                 (ins.modifiesFs, 'f', 'fs'), (ins.modifiesFt, 'f', 'ft'), (ins.modifiesFd, 'f', 'fd')):
            if flag():
                defs.append((cls, getattr(ins, field).value))
    return [r for r in defs if r not in SKIP], [r for r in uses if r not in SKIP]


def decode(words, addr):
    code = []
    for i, w in enumerate(words):
        ins = rabbitizer.Instruction(w, vram=addr + i * 4, category=rabbitizer.InstrCategory.R5900)
        name = ins.getOpcodeName()
        call = ins.isFunctionCall()
        defs, uses = ([], []) if call else operands(ins, name)
        code.append({'ins': ins, 'nm': name, 'call': call, 'defs': defs, 'uses': uses, 'succ': []})
    # a call uses the argument registers written since the previous call and defines the caller-saved ones
    last_call = -1
    for i, d in enumerate(code):
        if not d['call']:
            continue
        written = {r for k in range(last_call + 1, i) for r in code[k]['defs']}
        if i + 1 < len(code):
            written |= set(code[i + 1]['defs'])                  # a filled delay slot
        d['uses'] = [r for r in ARG_REGS if r in written]
        if d['nm'] == 'jalr':
            d['uses'].append(('g', d['ins'].rs.value))
        d['defs'] = [('g', r) for r in CALLER_G] + [('f', r) for r in CALLER_F]
        last_call = i
    return code


def jump_table(code, i, env, addr, n):
    """Targets (instruction indices) of the `jr` at I when the table idiom precedes it, else None."""
    base = count = None
    for k in range(i - 1, max(i - 14, 0), -1):
        ins, nm = code[k]['ins'], code[k]['nm']
        if nm == 'addiu' and base is None and k > 0 and code[k - 1]['nm'] == 'lui' and ins.rs.value == ins.rt.value:
            lo = ins.getProcessedImmediate()
            base = ((code[k - 1]['ins'].getProcessedImmediate() & 0xFFFF) << 16) + lo
        if nm == 'sltiu' and count is None:
            count = ins.getProcessedImmediate()
    if base is None or count is None or not 0 < count <= 512:
        return None
    out = []
    for k in range(count):
        t = int.from_bytes(env.retail.bytes_at(base + 4 * k, 4), 'little')
        if not addr <= t < addr + 4 * n or (t - addr) % 4:
            return None
        out.append((t - addr) // 4)
    return sorted(set(out))


def link(code, tables):
    """Fill the successor lists; `tables` maps the index of a table `jr` to its targets (shared by both streams)."""
    n = len(code)
    for i, d in enumerate(code):
        d['succ'] = [i + 1] if i + 1 < n else []
    after_jump = [i + 2 for i, d in enumerate(code)
                  if i + 2 < n and (d['nm'] == 'jr' or (d['ins'].isBranch() and d['ins'].isUnconditionalBranch()))]
    for i, d in enumerate(code):
        ins = d['ins']
        if i + 1 >= n:
            continue
        if ins.isBranch():
            target = i + ins.getBranchOffsetGeneric() // 4
            always = ins.isUnconditionalBranch() or (d['nm'] == 'beq' and ins.rs.value == ins.rt.value)
            code[i + 1]['succ'] = [target] if always else [target, i + 2]
        elif d['nm'] == 'jr':
            if ins.rs.value == 31:
                code[i + 1]['succ'] = []
            else:
                code[i + 1]['succ'] = list(tables.get(i) or after_jump)


def webs(code):
    """Reaching definitions per register -> (web of each definition site, web of each use site)."""
    n = len(code)
    preds = [[] for _ in range(n)]
    for i, d in enumerate(code):
        for s in d['succ']:
            if 0 <= s < n:
                preds[s].append(i)
    parent = {}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    usemap = {}
    for r in sorted({r for d in code for r in d['defs'] + d['uses']}):
        sites = [i for i, d in enumerate(code) if r in d['defs']]
        bit = {i: k + 1 for k, i in enumerate(sites)}            # bit 0 is the value on entry
        site_of = {k: i for i, k in bit.items()}
        site_of[0] = -1
        for i in sites + [-1]:
            parent[(r, i)] = (r, i)
        IN, OUT = [0] * n, [0] * n
        work, queued = list(range(n)), [True] * n
        while work:
            i = work.pop()
            queued[i] = False
            v = 1 if i == 0 else 0
            for p in preds[i]:
                v |= OUT[p]
            IN[i] = v
            o = (1 << bit[i]) if i in bit else v
            if o != OUT[i]:
                OUT[i] = o
                for s in code[i]['succ']:
                    if 0 <= s < n and not queued[s]:
                        queued[s] = True
                        work.append(s)
        for i, d in enumerate(code):
            if r not in d['uses']:
                continue
            v, k, first = IN[i], 0, None
            while v:
                if v & 1:
                    site = (r, site_of[k])
                    if first is None:
                        first = site
                    else:
                        a, b = find(first), find(site)
                        if a != b:
                            parent[b] = a
                v >>= 1
                k += 1
            usemap[(i, r)] = first
    defweb = {(i, r): find((r, i)) for (r, i) in list(parent)}
    useweb = {k: (find(v) if v is not None else None) for k, v in usemap.items()}
    return defweb, useweb


def roles_of(rc, oc):
    rdw, ruw = webs(rc)
    odw, ouw = webs(oc)
    roles = {}
    for i in range(len(rc)):
        if rc[i]['call']:
            continue
        for kind, rweb, oweb in (('defs', rdw, odw), ('uses', ruw, ouw)):
            for k, r in enumerate(rc[i][kind]):
                w = rweb.get((i, r))
                if w is None or k >= len(oc[i][kind]):
                    continue
                d = roles.setdefault(w, {'defs': [], 'uses': [], 'ours': {}})
                d[kind].append(i)
                ow = oweb.get((i, oc[i][kind][k]))
                d['ours'][ow] = d['ours'].get(ow, 0) + 1
    rows = []
    for (r, _site), d in roles.items():
        ours = sorted({w[0] for w in d['ours'] if w is not None})
        sites = d['defs'] + d['uses']
        ok = ours == [r]
        rows.append({'reg': regname(r), 'cls': r[0], 'saved': is_saved(r), 'ours': [regname(x) for x in ours], 'ok': ok,
                     'first': min(sites), 'last': max(sites), 'ndef': len(d['defs']), 'nuse': len(d['uses']),
                     'defs': sorted(d['defs'])[:6], 'our_webs': len([w for w in d['ours'] if w is not None]),
                     'cost': 0 if ok else len(sites)})
    rows.sort(key=lambda x: (x['first'], x['reg']))
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('file')
    ap.add_argument('function')
    ap.add_argument('--addr', help='retail address (hex); default: from the // FUN_ marker')
    ap.add_argument('--candidate', help='file with a replacement definition to splice in (the source is not written)')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--class', dest='cls', choices=['g', 'f'])
    ap.add_argument('--json')
    args = ap.parse_args()
    if rabbitizer is None:
        L.die('rabbitizer is required')
    env = L.Env.get()
    source = Path(args.file).resolve()
    addr = int(args.addr, 16) if args.addr else L.find_function(source, args.function).addr
    candidate = None
    if args.candidate:
        candidate = Path(args.candidate).read_bytes().decode('latin-1').replace('\r\n', '\n').rstrip('\n')
    body, _rels = fnalign.compile_function(source, args.function, candidate, env)
    retail = L.trim_zero_tail(env.retail.bytes_at(addr, env.window(addr)), len(body))
    rw = [int.from_bytes(retail[o:o + 4], 'little') for o in range(0, len(retail) - len(retail) % 4, 4)]
    ow = [int.from_bytes(body[o:o + 4], 'little') for o in range(0, len(body) - len(body) % 4, 4)]
    if len(rw) != len(ow):
        print(f'object has {len(ow)} instructions, retail {len(rw)}: close the structure first')
        return 1
    rc, oc = decode(rw, addr), decode(ow, addr)
    bad = [i for i in range(len(rc)) if rc[i]['nm'] != oc[i]['nm']]
    if bad:
        print(f'{len(bad)} opcode differences, first at instruction {bad[0]} '
              f'({rc[bad[0]]["nm"]} / {oc[bad[0]]["nm"]}): close the structure first')
        return 1
    tables = {}
    for i, d in enumerate(rc):
        if d['nm'] == 'jr' and d['ins'].rs.value != 31:
            tables[i] = jump_table(rc, i, env, addr, len(rc))
            if tables[i] is None:
                print(f'note: jump table of the jr at instruction {i} not recognised, using every post-jump block')
    link(rc, tables)
    link(oc, tables)
    rows = roles_of(rc, oc)
    wrong = [x for x in rows if not x['ok']]
    print(f'{args.function} @ {addr:#010x}: roles {len(rows)}  mismatched {len(wrong)} '
          f'(saved-register roles {sum(1 for x in wrong if x["saved"])})  operand cost {sum(x["cost"] for x in rows)}')
    for x in rows:
        if (args.cls and x['cls'] != args.cls) or (x['ok'] and not args.all):
            continue
        extra = '' if x['our_webs'] <= 1 else f'  (ours: {x["our_webs"]} webs)'
        print(f'  [{x["first"]:4d}..{x["last"]:4d}] {addr + 4 * x["first"]:08x} {x["reg"]:<5} -> {",".join(x["ours"]):<12} '
              f'defs {x["ndef"]} uses {x["nuse"]}  at {x["defs"]}{extra}')
    if args.json:
        Path(args.json).write_text(json.dumps(rows))
    return 0


if __name__ == '__main__':
    sys.exit(main())
