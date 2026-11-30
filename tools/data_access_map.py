#!/usr/bin/env python3
"""Every retail access to a data address range: who reads or writes it, at what width, from which function.

    python tools/data_access_map.py LO HI            # one line per address: ops (load/store widths), functions
    python tools/data_access_map.py LO HI --raw      # one line per instruction: pc, op, effective address

Decodes retail's text (image.bin, 0x100000..0x5a0000) with a linear constant propagation that resets at `jal`/`jr`:
`lui`/`addiu`/`ori` build addresses, `daddu rd,rs,$0` moves them, and loads and stores through a register holding a
known address are accesses; so are the gp-relative ones (`lw $v0, off($gp)`, `addiu $v0, $gp, off`), which is where
the small-data globals (0x7c0000..0x7d8000, the `iGp`/`fGp` placeholders) are touched. `addr` rows are address-of
(`addiu`/`ori` results) rather than loads or stores. Functions come from tools/slus21621_functions.json.

Use it to see which neighbouring placeholders are one object: consecutive addresses touched together by the same
functions, a base plus constant offsets, mixed widths on one address (a struct or a union), or a lone `addr` row
(the object is passed by pointer). Not exhaustive: a base loaded from memory or built across a branch is not tracked.
"""
from __future__ import annotations

import bisect
import collections
import json
import re
import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
BASE = 0x100000
TEXT = (0x100000, 0x5A0000)
LOADS = {0x20: ("lb", 1), 0x21: ("lh", 2), 0x23: ("lw", 4), 0x24: ("lbu", 1), 0x25: ("lhu", 2), 0x27: ("lwu", 4),
         0x31: ("lwc1", 4), 0x37: ("ld", 8), 0x1E: ("lq", 16)}
STORES = {0x28: ("sb", 1), 0x29: ("sh", 2), 0x2B: ("sw", 4), 0x39: ("swc1", 4), 0x3F: ("sd", 8), 0x1F: ("sq", 16)}
ALU_RD = {0x21, 0x2D, 0x25, 0x23, 0x20, 0x24, 0x00, 0x02, 0x03, 0x2A, 0x2B, 0x18, 0x1A, 0x12, 0x10}


def s16(x: int) -> int:
    return x - 0x10000 if x & 0x8000 else x


def gp_value() -> int:
    for line in (REPO / "config" / "symbols_recovered.txt").read_text(errors="replace").splitlines():
        m = re.match(r"_gp\s*=\s*0x([0-9a-fA-F]+)", line)
        if m:
            return int(m.group(1), 16)
    return 0x007D2CF0


def scan(image: bytes, lo: int, hi: int, gp: int, base: int = BASE, text: tuple[int, int] = TEXT):
    """Return [(pc, kind, effective address, width)] for accesses to [lo, hi); kind is the mnemonic or 'addr'."""
    regs: dict[int, int] = {}
    hits = []
    pc = text[0]
    while pc < text[1]:
        word = struct.unpack_from("<I", image, pc - base)[0]
        op, rs, rt, imm = word >> 26, (word >> 21) & 31, (word >> 16) & 31, word & 0xFFFF
        if op == 0x0F:  # lui
            regs[rt] = (imm << 16) & 0xFFFFFFFF
        elif op in (0x09, 0x19, 0x0D):  # addiu daddiu ori
            origin = gp if rs == 28 else regs.get(rs)
            if origin is None:
                regs.pop(rt, None)
            else:
                value = (origin | imm) if op == 0x0D else (origin + s16(imm)) & 0xFFFFFFFF
                regs[rt] = value
                if lo <= value < hi:
                    hits.append((pc, "addr", value, 0))
        elif op in LOADS or op in STORES:
            name, width = LOADS.get(op) or STORES[op]
            origin = gp if rs == 28 else regs.get(rs)
            if origin is not None:
                ea = (origin + s16(imm)) & 0xFFFFFFFF
                if lo <= ea < hi:
                    hits.append((pc, name, ea, width))
            if op in LOADS and name != "lwc1":
                regs.pop(rt, None)
        elif op == 3 or (op == 0 and (word & 0x3F) == 0x08):  # jal / jr
            regs.clear()
        elif op == 0:
            rd = (word >> 11) & 31
            if (word & 0x3F) == 0x2D and rt == 0 and rs in regs:  # daddu rd, rs, $0
                regs[rd] = regs[rs]
            elif (word & 0x3F) in ALU_RD:
                regs.pop(rd, None)
        pc += 4
    return hits


def function_starts() -> list[int]:
    windows = json.loads((REPO / "tools" / "slus21621_functions.json").read_text())["windows"]
    return sorted(int(k, 16) for k in windows)


def summarize(hits, starts):
    per = collections.defaultdict(collections.Counter)
    owners = collections.defaultdict(set)
    for pc, kind, ea, _width in hits:
        per[ea][kind] += 1
        i = bisect.bisect_right(starts, pc) - 1
        owners[ea].add(starts[i] if i >= 0 else 0)
    return per, owners


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    lo, hi = int(argv[0], 0), int(argv[1], 0)
    hits = scan((REPO / "image.bin").read_bytes(), lo, hi, gp_value())
    if "--raw" in argv:
        for pc, kind, ea, _width in hits:
            print("%08x %-5s %08x" % (pc, kind, ea))
        return 0
    per, owners = summarize(hits, function_starts())
    for ea in sorted(per):
        fns = sorted(owners[ea])
        print("%08x %s fns=%d %s" % (ea, dict(per[ea]), len(fns), " ".join("%x" % f for f in fns[:6])))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
