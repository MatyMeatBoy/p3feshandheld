#!/usr/bin/env python3
"""The initialised tables the C defines equal retail's bytes.

`tools/data_define.py` writes a retail table as a `static` of its unit, with the address in a trailing comment:

    static const FclShopListEntry sFclShopWeaponJourneyRegularStockRow1Entries[7] = // 006a99d0
    static const RwV3d sFclShopStart = { 0.0f, 60.0f, -100.0f }; // 0067f5b8

`verify.py` compares what a MATCH function reads of such an object by relocation and the literal audit compares the strings and
floats it reads, but neither looks into a table that is only reached through another table (a list entry array behind a stock
row behind the shop entry). This audit does: for every `static` definition of src/ whose trailing comment names a retail
address, it takes the object as the compiler laid it out (the unit's object file under build/obj, so run `ninja` first),
resolves each relocated word to the retail address of its target (another audited static, a registered name, an address-spelled
name) and compares the bytes with the retail image at that address. A table whose bytes differ, whose size is not the retail
extent the comment implies, or whose pointers cannot be resolved is reported.

    python tools/data_audit.py            # report
    python tools/data_audit.py --gate     # exit 1 on a mismatch
    python tools/data_audit.py FILE.c ... # these files' tables only

Zero-initialised objects (no initialiser) and objects of a unit without an object file are skipped and counted.
"""
from __future__ import annotations

import argparse
import re
import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
BASE = 0x100000
R_MIPS_32 = 2
DEFINITION = re.compile(r"(?m)^static [^\n;=(]*?\b(\w+)(?:\[[^\]\n]*\])*[ \t]*=[^\n]*?//[ \t]*(?:0x)?([0-9a-fA-F]{8})[ \t]*$")
DEFINITION_ONE_LINE = re.compile(r"(?m)^static [^\n;=(]*?\b(\w+)(?:\[[^\]\n]*\])*[ \t]*=[^\n]*;[ \t]*//[ \t]*(?:0x)?([0-9a-fA-F]{8})[ \t]*$")


def definitions(path: Path) -> list[tuple[str, int]]:
    text = path.read_bytes().decode("latin-1").replace("\r\n", "\n")
    found = {}
    for pattern in (DEFINITION, DEFINITION_ONE_LINE):
        for m in pattern.finditer(text):
            found[m.group(1)] = int(m.group(2), 16)
    return sorted(found.items())


def audit(files=None, out=sys.stdout):
    import srcunits as SU
    import symnames as SN
    import verify as V

    image = (REPO / "image.bin").read_bytes()
    SN.reset() if hasattr(SN, "reset") else None
    by_unit: dict[Path, list[tuple[Path, str, int]]] = {}
    for path in (files or SU.all_sources()):
        path = Path(path).resolve()
        for name, addr in definitions(path):
            by_unit.setdefault(SU.unit_of(path), []).append((path, name, addr))
    checked = skipped = problems = 0
    for unit, defs in sorted(by_unit.items()):
        obj_path = REPO / "build" / "obj" / (SU.rel(unit) + ".o")
        if not obj_path.is_file():
            skipped += len(defs)
            continue
        obj = V.ObjectFile(str(obj_path))
        addr_of = {name: addr for _p, name, addr in defs}
        by_pos = {}
        for s in obj.symbols:
            if s["name"] in addr_of and s["shndx"] not in (0, 0xFFF1):
                by_pos[(s["shndx"], s["value"])] = s["name"]
        for path, name, addr in defs:
            syms = [s for s in obj.symbols if s["name"] == name and s["shndx"] not in (0, 0xFFF1) and s["size"]]
            if not syms:
                skipped += 1
                continue
            sym = syms[0]
            sec = obj.sh[sym["shndx"]]
            if sec["type"] == 8:                     # NOBITS: no initialiser
                skipped += 1
                continue
            body = bytearray(obj.data[sec["offset"] + sym["value"]: sec["offset"] + sym["value"] + sym["size"]])
            retail = image[addr - BASE: addr - BASE + sym["size"]]
            rel_path = SU.rel(path)
            ok = True
            for rel in obj.section_reloc_records(sec["idx"]):
                off = rel["offset"] - sym["value"]
                if not 0 <= off < sym["size"]:
                    continue
                target = rel["symbol_record"]
                tname = target.get("name", "")
                addend = struct.unpack_from("<I", body, off)[0]
                if rel["r_type"] != R_MIPS_32:
                    out.write(f"{rel_path}: {name}: relocation {rel['type']} at +{off:#x}\n")
                    ok = False
                    continue
                if tname in addr_of:
                    value = addr_of[tname] + addend
                elif target.get("sym_type") == 3 and (target.get("shndx"), addend) in by_pos:     # a section symbol + offset
                    value = addr_of[by_pos[(target.get("shndx"), addend)]]
                elif tname.startswith("@") and target.get("shndx") not in (0, 0xFFF1, None):
                    # a string literal the compiler pooled: its text must be the text retail's word points at
                    tsec = obj.sh[target["shndx"]]
                    start = tsec["offset"] + target["value"] + addend
                    end = obj.data.index(bytes(1), start)
                    text = obj.data[start:end]
                    pointer = struct.unpack_from("<I", retail, off)[0]
                    there = image[pointer - BASE:pointer - BASE + len(text) + 1]
                    if there != text + bytes(1):
                        out.write(f"{rel_path}: {name}: the string at +{off:#x} is {text!r}, retail's is {there!r}"+chr(10))
                        ok = False
                        continue
                    value = pointer
                else:
                    known = SN.name_address(tname) if tname else None
                    if known is None:
                        out.write(f"{rel_path}: {name}: cannot resolve `{tname}` at +{off:#x}\n")
                        ok = False
                        continue
                    value = known + addend
                struct.pack_into("<I", body, off, value & 0xFFFFFFFF)
            checked += 1
            if ok and bytes(body) != retail:
                first = next(i for i in range(min(len(body), len(retail))) if body[i] != retail[i])
                out.write(f"{rel_path}: {name} @{addr:08x}: {sym['size']} bytes differ from retail, first at +{first:#x}\n")
                ok = False
            if not ok:
                problems += 1
    out.write(f"data audit: {checked} table(s) compared with retail, {problems} problem(s), {skipped} skipped\n")
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("files", nargs="*")
    ap.add_argument("--gate", action="store_true", help="exit 1 on a mismatch")
    args = ap.parse_args(argv)
    problems = audit([Path(f) for f in args.files] or None)
    return 1 if (args.gate and problems) else 0


if __name__ == "__main__":
    sys.exit(main())
