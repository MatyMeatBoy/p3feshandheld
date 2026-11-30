#!/usr/bin/env python3
"""Instruction-level diff of one function against retail.

Usage:
  python tools/fndiff.py src/Battle/btlUnit.c btlUnitDestroyMoveToUnitPacket
  python tools/fndiff.py src/foo.c FunctionName --addr 00281ab0   # override marker

Compiles the file exactly like tools/verify.py (the unit's own compiler and
flags from config/compilers.txt / config/cflags.txt), extracts the function, and
prints a side-by-side MIPS disassembly (object vs retail) with relocations
annotated and differing lines marked with '!'. Relocated fields are masked
from the comparison, mirroring verify.py.
"""

from pathlib import Path
import argparse
import json
from dataclasses import dataclass
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify import (REPO, TOOLS, ObjectFile, RetailElf, check_literal_relocs, load_config,
                    mask_bytes, scan_markers, window_for)
import toolchain as TC

try:
    from capstone import Cs, CS_ARCH_MIPS, CS_MODE_MIPS64, CS_MODE_LITTLE_ENDIAN
    _md = Cs(CS_ARCH_MIPS, CS_MODE_MIPS64 | CS_MODE_LITTLE_ENDIAN)

    def dis(word_bytes, pc):
        for ins in _md.disasm(word_bytes, pc):
            return f"{ins.mnemonic} {ins.op_str}"
        return "??"
except ImportError:
    def dis(word_bytes, pc):
        return ""


@dataclass
class FunctionDiff:
    addr: int
    body: bytes
    retail: bytes
    relocs: list

    @property
    def mask(self):
        return mask_bytes(max(len(self.body), len(self.retail)), self.relocs)


def load_function_diff(file, function, addr=None):
    """Compile one real unit and load its object and retail windows for comparison."""
    cfg = load_config()
    sizes = json.loads((TOOLS / "slus21621_functions.json").read_text())
    retail = RetailElf(cfg["retail_elf"], expect_sha1=sizes.get("sha1"))

    import srcunits
    cpath = srcunits.unit_of(Path(file).resolve())  # a part is compiled through its unit
    if addr is None:
        mk = next((m for m in scan_markers(cpath) if m["name"] == function), None)
        if not mk:
            sys.exit(f"no // FUN_ marker found for {function} in {file}")
        addr = mk["addr"]

    bounds = {int(a, 16) for a in sizes["windows"]}
    for c in sorted((REPO / "src").rglob("*.c")):
        for m in scan_markers(c):
            bounds.add(m["addr"])
    window = window_for(addr, sorted(bounds))
    if window is None:
        sys.exit(f"no retail window for {function} at {addr:#010x}")

    with tempfile.TemporaryDirectory(prefix="p3fndiff_") as td:
        opath = Path(td) / "out.o"
        ok, log = TC.compile_unit(cpath, cfg, opath, cwd=REPO)
        if not ok:
            sys.exit(log)
        obj = ObjectFile(opath)
        try:
            body, rels = obj.function(function)
        except KeyError:
            sys.exit(f"symbol not present in object: {function}")
        tgt = retail.bytes_at(addr, window)
        check_literal_relocs(obj, body, rels, tgt, retail)
    return FunctionDiff(addr, body, tgt, rels)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("function")
    ap.add_argument("--addr", help="retail address (hex), else taken from marker")
    args = ap.parse_args()

    diff = load_function_diff(args.file, args.function, int(args.addr, 16) if args.addr else None)
    addr, body, tgt, rels = diff.addr, diff.body, diff.retail, diff.relocs
    window = len(tgt)
    mask = diff.mask
    rel_at = {}
    for r in rels:
        tag = f"{r['type']}:{r['symbol']}"
        if r["r_type"] == 8:
            tag += " (value ok)" if r.get("literal_ok") else f" (value {r.get('literal_value')} != retail {r.get('retail_literal_value')})"
        rel_at.setdefault(r["offset"] & ~3, []).append(tag)

    print(f"{args.function} @ {addr:#010x}  obj {len(body)}B  window {window}B")
    print(f"{'off':>6} {'':1} {'object':<34} {'retail':<34} reloc")
    ndiff = 0
    for o in range(0, max(len(body), len(tgt)), 4):
        ob = body[o:o+4]
        tb = tgt[o:o+4]
        differ = any((ob[i] if i < len(ob) else None) != (tb[i] if i < len(tb) else None)
                     for i in range(4) if not mask[o+i] if o+i < len(mask))
        if differ:
            ndiff += 1
        if o >= len(body) and not any(tb):
            continue  # zero padding tail
        odis = f"{ob.hex():<9} {dis(ob, addr+o)}" if len(ob) == 4 else ob.hex()
        tdis = f"{tb.hex():<9} {dis(tb, addr+o)}" if len(tb) == 4 else tb.hex()
        markc = "!" if differ else " "
        relinfo = ",".join(rel_at.get(o, []))
        print(f"{o:6} {markc} {odis:<34} {tdis:<34} {relinfo}")
    print(f"\ndiffering words (reloc-masked): {ndiff}")


if __name__ == "__main__":
    main()
