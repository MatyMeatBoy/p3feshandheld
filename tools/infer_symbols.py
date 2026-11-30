#!/usr/bin/env python3
"""Propose registrations for the names a unit references that nothing can resolve.

A matched function (verify.py MATCH) is byte-identical to retail with its relocation fields
masked, so retail's own instruction at each reference says where the target is: the `jal`
of a call, the `lui`/`addiu` pair or `gp` offset of an address.  When every reference to a
name that tools/symnames.py cannot resolve points at the same address, that address is the
name's.  This prints `name = 0x...; // type:func|data` lines (the format of
config/symbols_recovered.txt), with the evidence in the comment:

    python tools/infer_symbols.py                       # every link candidate
    python tools/infer_symbols.py src/h_pad.c ...       # these units
    python tools/infer_symbols.py --apply               # append the proposals to the table

A reference to name+4 or name+8 (an `ld` at the name and an `lwc1` at name+8, one object) carries that offset as its
addend, so it votes for the same lower address; a pooled float (`lwc1 $fN, lit(gp)`, R_MIPS_LITERAL) is value-checked
against retail's pool first, as verify.py does, so a function that loads one is no longer discarded.  The unit's own
declared size of the name is appended as `size:0x..`.

Only matched functions vote, a name whose references disagree is reported and skipped, and a
name a unit itself defines is never proposed.  Review the list: a typo in a callee's name is
registered like any other name.
"""
from __future__ import annotations

import argparse
import collections
import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
import build as B  # noqa: E402
import srcunits as SU  # noqa: E402
import symnames as SN  # noqa: E402
import verify as V  # noqa: E402


def s16(x: int) -> int:
    x &= 0xFFFF
    return x - 0x10000 if x & 0x8000 else x


def votes_for(obj, markers, retail, gp):
    """{name: [(address, kind, function, size)]} from the matched, non-fallback functions of a unit.

    `size` is the size of the symbol the unit declares for the name (0 when it declares none).  A
    reference to name+K (an `ld` at name, an `lwc1` at name+8, a `lw` at name+4) carries K as the REL addend
    in its instruction, so every reference votes for the lower address of the one object; the vote is
    retail's immediate minus the candidate's own addend."""
    out: dict[str, list] = collections.defaultdict(list)
    defined = {s["name"] for s in obj.symbols if s["name"] and s.get("shndx", 0) != 0}
    for m in markers:
        if not m["name"] or m.get("asm") is not None or m["nonmatching"] or m["stub"]:
            continue
        try:
            body, rels = obj.function(m["name"])
        except KeyError:
            continue
        win = retail.bytes_at(m["addr"], len(body))
        # A pooled float is `lwc1 $fN, lit(gp)` against the unit's own .lit4 pool (R_MIPS_LITERAL): it is masked
        # only after its value is checked against retail's pool, exactly as verify.py does before it compares.
        V.check_literal_relocs(obj, body, rels, win, retail)
        if V.compare(body, rels, win)[0] != 0:
            continue
        pending = collections.defaultdict(list)
        for r in rels:
            name, off, typ = r["symbol"], r["offset"], r["r_type"]
            size = (r.get("symbol_record") or {}).get("size", 0)
            if not name or name in defined or off + 4 > len(win):
                continue
            wc = struct.unpack_from("<I", body, off)[0]
            wr = struct.unpack_from("<I", win, off)[0]
            if typ == 4:        # jal
                addr = (((wr & 0x03FFFFFF) << 2) | ((m["addr"] + off) & 0xF0000000)) - ((wc & 0x03FFFFFF) << 2)
                out[name].append((addr, "func", m["name"], 0))
            elif typ == 5:
                pending[name].append((wc, wr, size))
            elif typ == 6:
                for hc, hr, hsize in pending[name]:
                    addr = (((hr & 0xFFFF) << 16) + s16(wr)) - (((hc & 0xFFFF) << 16) + s16(wc))
                    out[name].append((addr, "data", m["name"], hsize))
                pending[name] = []
            elif typ == 7 and gp is not None:
                out[name].append((gp + (s16(wr) - s16(wc)), "data", m["name"], size))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("units", nargs="*", help="src/**/*.c (default: every link candidate)")
    ap.add_argument("--apply", action="store_true", help="append the proposals to config/symbols_recovered.txt")
    args = ap.parse_args()
    c = B.cfg()
    B.init_tools()
    retail = V.RetailElf(c["retail_elf"])
    gp = SN.gp_value()
    units = [B.source_path(u) for u in args.units] if args.units else \
        [u for u in SU.unit_sources()
         if B.link_supported(u) and B.is_candidate(V.scan_markers(u))]
    votes: dict[str, list] = collections.defaultdict(list)
    for src in units:
        obj, _why = B.link_shape_object(c, src)
        if obj is None:
            continue
        for name, found in votes_for(obj, V.scan_markers(src), retail, gp).items():
            if SN.name_address(name) is None:
                votes[name] += [(a, k, f"{src.relative_to(REPO).as_posix()}:{fn}", sz) for a, k, fn, sz in found]
    lines, skipped = [], []
    for name, found in sorted(votes.items()):
        addrs = {a for a, _k, _f, _s in found}
        if len(addrs) != 1:
            skipped.append((name, sorted(hex(a) for a in addrs)))
            continue
        kinds = {k for _a, k, _f, _s in found}
        kind = "func" if kinds == {"func"} else "data"
        first = found[0]
        size = max(s for _a, _k, _f, s in found)
        extent = f" size:{size:#x}" if kind == "data" and size > 1 else ""
        lines.append(f"{name} = {first[0]:#010x}; // type:{kind}{extent} (inferred from {first[2]}, {len(found)} reference(s))")
    print("\n".join(lines))
    for name, addrs in skipped:
        print(f"# skipped {name}: references disagree {addrs}", file=sys.stderr)
    print(f"# {len(lines)} proposed, {len(skipped)} skipped", file=sys.stderr)
    if args.apply and lines:
        path = REPO / "config" / "symbols_recovered.txt"
        raw = path.read_bytes().decode("utf-8")
        eol = "\r\n" if "\r\n" in raw else "\n"
        if not raw.endswith("\n"):
            raw += eol
        path.write_bytes((raw + eol.join(lines) + eol).encode("utf-8"))
        print(f"# appended to {path.relative_to(REPO)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
