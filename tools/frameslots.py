#!/usr/bin/env python3
"""Map a candidate's stack offsets to retail's: which local sits where.

Aligns the object's and retail's instruction streams with registers and `$sp`
displacements masked, then, for every aligned pair that differs only in an `$sp`
displacement, records object offset -> retail offset. A frame-layout difference
then reads as "this local is at 0x40, retail has it at 0x50". Pairs that map one
object offset to two retail offsets (or two object offsets to one retail slot)
are flagged. An object slot that maps to several retail slots (`split`) means two
locals share one slot in the object but not in retail: the frame is too short
(docs/matching-levers.md C.1). The reverse (`merged`) means retail shares a slot that
the object keeps apart.

Usage:
  python tools/frameslots.py src/Camp/h_camp.c FUN_00136750
  python tools/frameslots.py FILE FUNC --candidate body.c     # splice a definition, do not write FILE

Offsets are reported as written in the instructions (`addiu $rX, $sp, N` address
takes included). Saved-register slots and the `$ra` slot are included; compare
with tools/regsave_scan.py for the saved set itself.
"""
from __future__ import annotations

import argparse
import collections
import difflib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lever_lib as L  # noqa: E402
import fnalign  # noqa: E402

SP_DISP = re.compile(r"(-?(?:0x[0-9a-fA-F]+|\d+))\(\$sp\)")
SP_ADDR = re.compile(r"^addiu (\$\w+), \$sp, (-?(?:0x[0-9a-fA-F]+|\d+))$")


def sp_offset(text):
    m = SP_DISP.search(text)
    if m:
        return int(m.group(1), 16) if "0x" in m.group(1).lower() else int(m.group(1))
    m = SP_ADDR.match(text)
    if m and not text.startswith("addiu $sp"):
        return int(m.group(2), 16) if "0x" in m.group(2).lower() else int(m.group(2))
    return None


def shape(text):
    """Instruction with registers and numeric operands masked (kept: mnemonic, `$sp` base)."""
    mnemonic, _, rest = text.partition(" ")
    rest = SP_DISP.sub("S($sp)", rest)
    rest = re.sub(r"\$(?!sp\b)\w+", "R", rest)
    rest = re.sub(r"-?(?:0x[0-9a-fA-F]+|\d+)", "N", rest)
    return f"{mnemonic} {rest}"


def slot_map(retail_text, object_text):
    pairs = collections.Counter()
    sm = difflib.SequenceMatcher(None, [shape(t) for t in retail_text], [shape(t) for t in object_text],
                                 autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != "equal":
            continue
        for i, j in zip(range(i1, i2), range(j1, j2)):
            a, b = sp_offset(object_text[j]), sp_offset(retail_text[i])
            if a is not None and b is not None and not object_text[j].startswith("addiu $sp"):
                pairs[(a, b)] += 1
    return pairs


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file")
    ap.add_argument("function")
    ap.add_argument("--candidate", help="file with a replacement definition to splice in")
    ap.add_argument("--addr", help="retail address (hex); default: from the marker")
    args = ap.parse_args()

    env = L.Env.get()
    source = Path(args.file).resolve()
    addr = int(args.addr, 16) if args.addr else L.find_function(source, args.function).addr
    cand = None
    if args.candidate:
        cand = Path(args.candidate).read_bytes().decode("latin-1").replace("\r\n", "\n").rstrip("\n")
    body, rels = fnalign.compile_function(source, args.function, cand, env)
    retail = L.trim_zero_tail(env.retail.bytes_at(addr, env.window(addr)), len(body))
    r_text, o_text = L.decode(retail, addr), L.decode(body, 0)

    def frame(text):
        for t in text[:6]:
            m = re.match(r"^addiu \$sp, \$sp, -(0x[0-9a-fA-F]+|\d+)$", t)
            if m:
                return int(m.group(1), 16) if m.group(1).startswith("0x") else int(m.group(1))
        return 0

    fo, fr = frame(o_text), frame(r_text)
    print(f"{args.function} @ {addr:#010x}: frame object 0x{fo:x}, retail 0x{fr:x}"
          + (f"  (object {fo - fr:+d})" if fo != fr else ""))
    pairs = slot_map(r_text, o_text)
    by_obj, by_ret = collections.defaultdict(dict), collections.defaultdict(dict)
    for (a, b), n in pairs.items():
        by_obj[a][b] = n
        by_ret[b][a] = n
    print(f"\n{'object':>8}  ->  retail (aligned uses)")
    for a in sorted(by_obj):
        targets = by_obj[a]
        mark = "" if len(targets) == 1 and next(iter(targets)) == a else "  <- moved" if len(targets) == 1 else "  <- split"
        print(f"{a:#8x}  ->  " + ", ".join(f"{b:#x} x{n}" for b, n in sorted(targets.items())) + mark)
    aliased = {b: sorted(v) for b, v in by_ret.items() if len(v) > 1}
    for b, objs in sorted(aliased.items()):
        print(f"\nALIAS: retail slot {b:#x} is used by object offsets "
              + ", ".join(f"{a:#x}" for a in objs) + " (two locals share it; frame likely too short)")
    if not pairs:
        print("(no aligned stack accesses)")


if __name__ == "__main__":
    main()
