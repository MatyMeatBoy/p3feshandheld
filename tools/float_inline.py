#!/usr/bin/env python3
"""Replace float-constant placeholders by their literals: `extern float fGpffff8168;` ... `fGpffff8168 * x` -> `3.1415927f * x`.

A pooled float the code multiplies or adds (gp-relative `lwc1 $f0, off($gp)`, retail's literal pool) is a float literal of
the original source, exactly like a string (tools/lit_inline.py, docs/naming.md "Data: string literals are not globals").

    python tools/float_inline.py FILE.c            # the plan
    python tools/float_inline.py FILE.c --apply    # rewrite, then run the tools/lit_accept.py checks (bisecting)

A name qualifies when it is declared `extern float NAME;` / `extern f32 NAME;` (`D_`/`DAT_`/`xGp` spelling), its address
is in the pooled-literal zone (0x7ca000-0x7cb100), retail's four bytes there are a finite float, every use is an
rvalue (never assigned, `&NAME`, `++`, `NAME[...]`, a comment). Unlike a string, a float that several units read is
still a literal: the linker merges equal pooled literals, so 0.3f sits at one address in btlCamera, fclFacility and
sfl_data alike (measured over the tree: 36 of 119 pooled addresses are read by two or more unrelated units). The
literal is the shortest decimal that rounds back to the same float32.
"""
from __future__ import annotations

import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lit_accept as A  # noqa: E402
import srcunits  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
IMAGE = (REPO / "image.bin").read_bytes()
BASE = 0x100000
GP = 0x007D2CF0
ZONE = (0x7CA000, 0x7CB100)
NAME = r"(?:DAT_[0-9a-fA-F]{8}|D_[0-9a-fA-F]{8}|[a-z]{1,2}Gp[0-9a-f]{8})"
DECL = re.compile(r"^[ \t]*extern[ \t]+(?:const[ \t]+)?(?:float|f32)[ \t]+(%s)[ \t]*;[ \t]*(?://[^\n]*)?\n" % NAME, re.M)
ANY = re.compile(r"\b%s\b" % NAME)
_refs: dict[int, set[str]] = {}


def address(name: str) -> int:
    digits = int(name[-8:], 16)
    if "Gp" in name:
        return (GP + (digits - (1 << 32 if digits >= 1 << 31 else 0))) & 0xFFFFFFFF
    return digits


def other_units(addr: int, this_file: str) -> list[str]:
    if not _refs:
        for p in srcunits.all_sources():
            text = Path(p).read_bytes().decode("latin-1")
            unit = str(srcunits.unit_of(p)).replace(chr(92), "/")
            for m in ANY.finditer(text):
                _refs.setdefault(address(m.group(0)), set()).add(unit)
        for p in (REPO / "include").rglob("*.h"):
            for m in ANY.finditer(p.read_bytes().decode("latin-1")):
                _refs.setdefault(address(m.group(0)), set()).add("H:" + p.relative_to(REPO).as_posix())
    me = str(srcunits.unit_of(Path(this_file))).replace(chr(92), "/")
    return sorted(u for u in _refs.get(addr, ()) if u != me)


def literal(raw: bytes) -> str | None:
    value = struct.unpack("<f", raw)[0]
    if value != value or value in (float("inf"), float("-inf")):
        return None
    for digits in range(1, 10):
        text = "%.*g" % (digits, value)
        if struct.unpack("<f", struct.pack("<f", float(text)))[0] == value:
            break
    if "." not in text and "e" not in text and "inf" not in text:
        text += ".0"
    return text + "f"


def plan(text: str, this_file: str) -> list[tuple[str, str]]:
    result = []
    for m in DECL.finditer(text):
        name = m.group(1)
        addr = address(name)
        if not ZONE[0] <= addr < ZONE[1]:
            continue
        lit = literal(IMAGE[addr - BASE:addr - BASE + 4])
        if lit is None:
            continue
        decls = [d for d in DECL.finditer(text) if d.group(1) == name]
        uses, bad = 0, False
        for u in re.finditer(r"\b%s\b" % name, text):
            if any(d.start() <= u.start() < d.end() for d in decls):
                continue
            uses += 1
            pre = text[max(0, u.start() - 1):u.start()]
            post = text[u.end():u.end() + 3].lstrip()
            line_start = text.rfind("\n", 0, u.start()) + 1
            before = text[line_start:u.start()]
            if pre == "&" or post.startswith(("++", "--", "[")) or "//" in before or "/*" in before:
                bad = True
            if re.match(r"(?:[-+*/%&|^]|<<|>>)?=(?!=)", post):
                bad = True
        if uses and not bad and (name, lit) not in result:
            result.append((name, lit))
    return result


def apply(text: str, names: list[tuple[str, str]]) -> str:
    for name, lit in names:
        text = DECL.sub(lambda m: "" if m.group(1) == name else m.group(0), text)
        # a negative literal after a binary minus must not fuse into `--`; parenthesise it
        text = re.sub(r"\b%s\b" % name, lambda m: "(%s)" % lit if lit.startswith("-") else lit, text)
    return text


def main(argv: list[str]) -> int:
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 2
    path = REPO / argv[0]
    text = path.read_bytes().decode("latin-1").replace("\r\n", "\n")
    names = plan(text, str(path))
    print(len(names), "float constants")
    for n, lit in names:
        print(" ", n, lit)
    if "--apply" in argv:
        A.accept(argv[0], names, apply, "floats")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
