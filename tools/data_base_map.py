#!/usr/bin/env python3
"""How retail's code reaches a data range: from which base address, with which displacement.

    python tools/data_base_map.py LO HI [--big BASE] [--region NAME:ADDR:SIZE ...]

tools/data_access_map.py says *what* touches an address. This tool says *how the code got there*, which is what tells a
member of a large object from a global of its own:

* a register built by `lui`/`addiu`/`ori` holds a full address constant; a load or store through it with displacement `d`
  reaches `base + d` (a pointer to an object, then a field);
* the sum of such a register and an unknown value (`addu rd, rs, rt`, an index) is a *derived* register: its base is the
  constant, the displacement of the later load/store is a member offset (`lb 0x5a7($a1)` is "base 0x836200 plus the
  member at 0x5a7, indexed");
* a `lui` alone with the displacement in the access (`lw 0x6794($v0)` after `lui $v0, 0x83`) only splits one address in
  two halves and says nothing about object boundaries; it is reported with the plain `hi` kind.

With `--big BASE` every derived access whose base is BASE (the start of the suspected large object) is "BIG": the code
reaches a sub-region as BASE plus a displacement. A sub-region whose own start is the base of the code that touches it is
"OWN". Report both per `--region`: a region that is BIG anywhere is a member of the large object (the code addresses it
from the object's start); a region that is only ever OWN is consistent with a global of its own *or* with a member whose
address was taken as a pointer, so OWN alone proves nothing. docs/notes/gglobalwork-one-object-or-several.md has the table
that this produced for gGlobalWork (0x836200).

Linear propagation like tools/data_access_map.py: it resets at `jal` and `jr`, and a base built across a branch or loaded
from memory is not tracked. Functions are approximated by their `addiu $sp, $sp, -N` prologue.
"""
from __future__ import annotations

import argparse
import bisect
import collections
import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
BASE = 0x100000
TEXT = (0x100000, 0x5A0000)
OPS = {0x20: "lb", 0x21: "lh", 0x23: "lw", 0x24: "lbu", 0x25: "lhu", 0x27: "lwu", 0x28: "sb", 0x29: "sh", 0x2B: "sw",
       0x31: "lwc1", 0x39: "swc1", 0x37: "ld", 0x3F: "sd", 0x1E: "lq", 0x1F: "sq"}


def s16(x: int) -> int:
    return x - 0x10000 if x & 0x8000 else x


def scan(data: bytes, lo: int, hi: int, base: int = BASE, text: tuple = TEXT):
    """-> [(pc, op, effective address, base constant, displacement, kind)] for accesses reaching [lo, hi).

    kind: 'full' (a lui+addiu/ori constant is the base), 'derived' (that constant plus an unknown value), 'hi' (lui alone),
    'addr' (the address itself is taken: an addiu/ori result inside the range)."""
    regs: dict = {}
    hits = []
    pc = text[0]
    while pc < text[1]:
        w = struct.unpack_from("<I", data, pc - base)[0]
        op, rs, rt, imm = w >> 26, (w >> 21) & 31, (w >> 16) & 31, w & 0xFFFF
        if op == 0x0F:
            regs[rt] = ((imm << 16) & 0xFFFFFFFF, "hi")
        elif op in (0x09, 0x19, 0x0D):
            if rs in regs:
                value = regs[rs][0]
                new = (value + s16(imm)) & 0xFFFFFFFF if op != 0x0D else value | imm
                kind = "full" if regs[rs][1] == "hi" else "ptr"
                regs[rt] = (new, kind)
                if lo <= new < hi and kind == "full":
                    hits.append((pc, "addr", new, new, 0, "addr"))
            else:
                regs.pop(rt, None)
        elif op in OPS:
            if rs in regs:
                value, kind = regs[rs]
                ea = (value + s16(imm)) & 0xFFFFFFFF
                if kind == "derived":
                    if lo <= value < hi or lo <= ea < hi:
                        hits.append((pc, OPS[op], ea, value, s16(imm), "derived"))
                elif lo <= ea < hi:
                    hits.append((pc, OPS[op], ea, value, s16(imm), kind))
            if OPS[op][0] == "l" and OPS[op] != "lwc1":
                regs.pop(rt, None)
        elif op == 0 and (w & 0x3F) == 0x08:
            regs.clear()
        elif op == 3:
            regs.clear()
        elif op == 0:
            rd, fn = (w >> 11) & 31, w & 0x3F
            if fn == 0x2D and rt == 0 and rs in regs:
                regs[rd] = regs[rs]
            elif fn in (0x21, 0x2D) and ((rs in regs and regs[rs][1] == "full" and rt not in regs)
                                          or (rt in regs and regs[rt][1] == "full" and rs not in regs)):
                source = regs[rs] if (rs in regs and regs[rs][1] == "full") else regs[rt]
                regs[rd] = (source[0], "derived")
            else:
                regs.pop(rd, None)
        pc += 4
    return hits


def function_starts(data: bytes, base: int = BASE, text: tuple = TEXT) -> list:
    out = []
    for pc in range(text[0], text[1], 4):
        w = struct.unpack_from("<I", data, pc - base)[0]
        if (w >> 16) == 0x27BD and (w & 0x8000):
            out.append(pc)
    return out


def classify(hits, starts, big: int, regions):
    """-> {region name: (BIG functions, OWN functions)}; BIG: a derived register based at `big`, OWN: any other access."""
    def fn(pc):
        i = bisect.bisect_right(starts, pc) - 1
        return starts[i] if i >= 0 else 0

    table = {name: (set(), set()) for name, _a, _s in regions}
    for pc, op, ea, base_value, _disp, kind in hits:
        for name, addr, size in regions:
            if kind == "derived" and base_value == big:
                if addr <= ea < addr + size:
                    table[name][0].add(fn(pc))
            elif addr <= ea < addr + size and (base_value >= addr or kind == "addr"):
                table[name][1].add(fn(pc))
    return table


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("lo")
    ap.add_argument("hi")
    ap.add_argument("--big", help="base address of the suspected large object")
    ap.add_argument("--region", action="append", default=[], metavar="NAME:ADDR:SIZE")
    args = ap.parse_args(argv)
    lo, hi = int(args.lo, 0), int(args.hi, 0)
    data = (REPO / "image.bin").read_bytes()
    hits = scan(data, lo, hi)
    by = collections.defaultdict(list)
    for hit in hits:
        by[(hit[5], hit[3], hit[4])].append(hit)
    for (kind, base_value, disp), xs in sorted(by.items()):
        print(f"{kind:8} base {base_value:08x} disp {disp:6}  n={len(xs)}")
    if args.big:
        regions = []
        for spec in args.region:
            name, addr, size = spec.rsplit(":", 2)
            regions.append((name, int(addr, 0), int(size, 0)))
        table = classify(hits, function_starts(data), int(args.big, 0), regions)
        print()
        for name, addr, size in regions:
            big, own = table[name]
            both = sorted(big & own)
            print(f"{name:30} {addr:08x} +{size:<5x} BIG {len(big):3}  OWN {len(own):3}"
                  + (("  both: " + " ".join(f"{x:06x}" for x in both)) if both else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
