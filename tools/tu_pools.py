#!/usr/bin/env python3
"""Translation-unit evidence from retail string pools.

A string literal is pooled per translation unit: the compiler emits one copy per
TU and the linker does not merge copies across objects (the retail image holds
many separate "%s", "H_CutInDraw", ... strings). So two functions that use the
*same* pooled literal are in one TU, and since a TU's text is contiguous,
everything between them is too. This tool reads the splat disassembly
(asm/code1.s), collects the pooled literals each function in an address range
uses, and reports

  1. the spans of functions forced into one TU by shared literals
     (interval union of the sharers);
  2. per adjacent pair of functions, how many shared literals cross the gap
     (a gap crossed by nothing is a *candidate* boundary, not a proof);
  3. first-use order violations (a pooled literal's address must grow with the
     source order of its first use inside one TU);
  4. users of file-name literals (`*.c`), which mark a TU's assert/log sites;
  5. the literals just below and just above the range and who uses them, i.e.
     where the neighbouring TUs' pools sit.

What is NOT evidence: differing prototypes for one callee (a TU can declare a
callee per block, or in different orders), function alignment (every function
starts 16-aligned), switch tables (packed in function order, 16-aligned, across
TU boundaries), float constants (the linker merges `.lit4` across objects), and
pools of adjacent TUs abutting each other (no padding between them).

Usage:
  python tools/tu_pools.py 0x11a050 0x16ba00            # spans, cuts, neighbours
  python tools/tu_pools.py 0x11a050 0x16ba00 --functions # + per-function table
  python tools/tu_pools.py 0x11a050 0x16ba00 --context 0x2000

Needs asm/code1.s (python configure.py) and the retail ELF named in
tools/verify_config.local.json.
"""
from __future__ import annotations

import argparse
import collections
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify  # noqa: E402

GLABEL = re.compile(r"^glabel (\w+)")
INSN = re.compile(r"/\* \w+ ([0-9A-F]{8}) ")
HI = re.compile(r"%hi\((\w+)\)")
HEX_TAIL = re.compile(r"([0-9A-F]{8})$")
GP_ADDIU = re.compile(r"addiu\s+\$\d+, \$28, (-?0x[0-9A-Fa-f]+|-?\d+)")


def gp_value():
    return verify.gp_value() or 0


def parse_asm(lo, hi, context):
    """{address: (name, set of referenced data addresses)} for functions in [lo-context, hi+context)."""
    path = REPO / "asm" / "code1.s"
    if not path.is_file():
        sys.exit("tu_pools: asm/code1.s missing (run python configure.py)")
    gp = gp_value()
    funcs = {}
    name = addr = None
    refs = set()

    def flush():
        if name is not None and addr is not None:
            funcs[addr] = (name, refs)

    with path.open(encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.startswith("glabel "):
                flush()
                name, addr, refs = GLABEL.match(line).group(1), None, set()
                continue
            if name is None:
                continue
            if addr is None:
                m = INSN.search(line)
                if m:
                    addr = int(m.group(1), 16)
                    if addr >= hi + context:
                        name = None
                        break
                continue
            if addr < lo - context:
                continue
            for m in HI.finditer(line):
                t = HEX_TAIL.search(m.group(1))
                if t:
                    refs.add(int(t.group(1), 16))
            m = GP_ADDIU.search(line)
            if m:
                off = m.group(1)
                refs.add(gp + (int(off, 16) if "x" in off else int(off)))
    flush()
    return {a: v for a, v in funcs.items() if lo - context <= a < hi + context}


def string_at(retail, addr):
    for size in (96, 48, 24, 12, 6):
        try:
            blob = retail.bytes_at(addr, size)
            break
        except ValueError:
            continue
    else:
        return None
    end = blob.find(b"\0")
    if end < 2:
        return None
    s = blob[:end]
    if all(0x20 <= c < 0x7F or c in (9, 10) for c in s):
        return s.decode("ascii")
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("lo", type=lambda s: int(s, 0))
    ap.add_argument("hi", type=lambda s: int(s, 0))
    ap.add_argument("--context", type=lambda s: int(s, 0), default=0x1000,
                    help="bytes of text on each side kept for neighbour reporting")
    ap.add_argument("--functions", action="store_true", help="print the per-function literal table")
    args = ap.parse_args()

    cfg = verify.load_config()
    retail = verify.RetailElf(cfg["retail_elf"])
    allf = parse_asm(args.lo, args.hi, args.context)
    cache = {}

    def lit(a):
        if a not in cache:
            cache[a] = string_at(retail, a)
        return cache[a]

    inside = sorted(a for a in allf if args.lo <= a < args.hi)
    if not inside:
        sys.exit("tu_pools: no functions in range")
    pooled = {a: {r for r in allf[a][1] if lit(r)} for a in allf}

    if args.functions:
        for a in inside:
            print(f"{a:08x} {allf[a][0]:<36} " + " ".join(f"{r:x}" for r in sorted(pooled[a]))[:120])

    users = collections.defaultdict(list)
    for a in inside:
        for r in pooled[a]:
            users[r].append(a)
    shared = {r: u for r, u in users.items() if len(u) > 1}
    print(f"{len(inside)} functions {inside[0]:#x}..{inside[-1]:#x}; {len(users)} pooled literals, {len(shared)} shared by 2+ functions")

    # 1. interval union of sharers
    spans = sorted((min(u), max(u)) for u in shared.values())
    merged = []
    for s, e in spans:
        if merged and s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    print("\nsame-TU spans forced by shared literals:")
    for s, e in merged:
        n = sum(1 for a in inside if s <= a <= e)
        print(f"  {s:#x}..{e:#x}  {n} functions")
    uncovered = [a for a in inside if not any(s <= a <= e for s, e in merged)]
    if uncovered:
        print(f"  not covered by any span: {len(uncovered)} functions"
              f" ({uncovered[0]:#x}..{uncovered[-1]:#x} first/last)")

    # 2. cuts
    cuts = []
    for i in range(len(inside) - 1):
        lo_f, hi_f = inside[i], inside[i + 1]
        cross = [r for r, u in shared.items() if min(u) <= lo_f and max(u) >= hi_f]
        cuts.append((hi_f, len(cross)))
    free = [a for a, n in cuts if n == 0]
    print(f"\n{len(free)} of {len(cuts)} gaps between adjacent functions are crossed by no shared literal"
          " (candidate boundaries, not proofs)")

    # 3. first-use order
    seen, last, bad = set(), {"ro": 0, "sd": 0}, []
    for a in inside:
        for r in sorted(pooled[a] - seen):
            k = "ro" if r < 0x700000 else "sd"
            if r < last[k]:
                bad.append((a, r, lit(r)))
            last[k] = max(last[k], r)
        seen |= pooled[a]
    print(f"\nfirst-use order violations: {len(bad)}")
    for a, r, s in bad[:12]:
        print(f"  {a:#x} first uses {r:#x} {s[:30]!r} below an earlier first use")

    # 4. file-name literals
    print("\nfile-name literals (*.c):")
    for r, u in sorted(users.items()):
        s = lit(r)
        if s and s.endswith(".c"):
            print(f"  {r:#x} {s!r}: users {min(u):#x}..{max(u):#x} ({len(u)})")

    # 5. neighbours
    lo_lits = sorted(r for a in allf if a < args.lo for r in pooled[a])
    hi_lits = sorted(r for a in allf if a >= args.hi for r in pooled[a])
    mine = sorted(users)
    if mine:
        print(f"\nrange pool {mine[0]:#x}..{mine[-1]:#x}")
    below = [r for r in lo_lits if mine and r < mine[0]][-3:]
    above = [r for r in hi_lits if mine and r > mine[-1]][:3]
    for label, group in (("last literals used below the range", below), ("first literals used above the range", above)):
        print(label + ":")
        for r in group:
            who = [f"{a:#x}" for a in sorted(allf) if r in pooled[a]][:3]
            print(f"  {r:#x} {lit(r)[:28]!r} used by {who}")


if __name__ == "__main__":
    main()
