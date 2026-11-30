#!/usr/bin/env python3
"""Replace string placeholders by their literals: `extern const char D_005D5898[];` -> "H_CutInDraw" at the use sites.

A string the code passes around (`kwlnTaskCreate(parent, D_005D5898, ...)`, `printf(D_005D3CB0, i)`) is a C string
literal in the original source: the compiler pooled it into .rodata, and our `D_xxxxxxxx` extern only exists because
we reference retail's copy by address. The truthful source has the literal at the use site and no global (no name to
invent, no registry line). docs/naming.md ("String literals") has the rules; this tool plans and applies the rewrite.

    python tools/lit_inline.py FILE.c                   # the plan: names that qualify, their text
    python tools/lit_inline.py FILE.c --apply           # rewrite FILE.c (line endings kept)
    python tools/lit_inline.py FILE.c --names D_a,D_b   # restrict to these placeholders

A name qualifies when
  * its address is in .rodata (0x5a0000-0x700000) and retail's bytes there are one NUL-terminated string (printable
    ASCII, or any byte: bytes >= 0x80 and control characters are written as 3-digit octal escapes);
  * every use is a plain token, `(const char *)D_x` (the cast goes away), or `D_x + n` / `D_x - n` with a constant (the
    literal at that address: a placeholder with offsets is a pool of separate literals), never `&D_x`, `D_x[3]` or a use in
    a comment; an extern typed `u8`/`s8` qualifies only when all its bytes up to the NUL are printable;
  * no *other* translation unit or header refers to the same address. A literal is local to its unit, so a string that
    two units read is a real `const char[]` global: name it and register it once (symbols_recovered.txt, name_sources.txt,
    one declaration in the owner's header) instead of inlining it;
  * the unit is not already using the text at another retail address (mwcc pools equal literals of a unit into one
    copy; tools/lit_accept.py catches that through link_report --explain and drops the name).

Always run tools/lit_accept.py on the file after an apply: it keeps only the names that verify, link_report --explain,
literal_audit and reloc_audit accept.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import srcunits  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
IMAGE = (REPO / "image.bin").read_bytes()
BASE = 0x100000
RODATA = (0x5A0000, 0x700000)
SDATA = (0x7C0000, 0x7D2CF0)  # small data: strings of at most -G bytes the compiler pooled into .sdata
GP_VALUE = 0x7D2CF0                      # `_gp`: a gp-relative placeholder is GP_VALUE plus its signed offset
NAME = r"(?:DAT_|D_|s_\w*?_)[0-9a-fA-F]{8}|(?:[a-z]*Gp(?:0x)?|gp0x)ffff[0-9a-fA-F]{4}"
DECL = re.compile(r"^[ \t]*extern[ \t]+(?:const[ \t]+)?(?:unsigned[ \t]+)?(char|u8|s8)[ \t]+(" + NAME + r")[ \t]*(\[[ \t]*\d*[ \t]*\])?[ \t]*;[ \t]*(?://[^\n]*)?\n", re.M)
CONST = r"(0[xX][0-9a-fA-F]+|\d+)"
PLACEHOLDER = re.compile(r"\b(?:(?:D_|DAT_|s_\w*?_)([0-9a-fA-F]{8})|(?:[a-z]*Gp(?:0x)?|gp0x)(ffff[0-9a-fA-F]{4}))\b")


def name_address(name: str) -> int:
    """The retail address a placeholder name spells: its eight digits, or _gp plus the signed gp offset."""
    m = re.fullmatch(r"(?:[a-z]*Gp(?:0x)?|gp0x)(ffff[0-9a-fA-F]{4})", name)
    if m:
        return GP_VALUE + int(m.group(1), 16) - (1 << 32)
    return int(name[-8:], 16)

BS = chr(92)

_refs: dict[str, set[str]] = {}


def other_units(addr_hex: str, this_file: str) -> list[str]:
    """Units and headers (other than this file's unit) that spell the placeholder of this address."""
    if not _refs:
        for p in srcunits.all_sources():
            text = Path(p).read_bytes().decode("latin-1")
            unit = str(srcunits.unit_of(p)).replace(BS, "/")
            for m in PLACEHOLDER.finditer(text):
                _refs.setdefault("%08x" % name_address(m.group()), set()).add(unit)
        for p in (REPO / "include").rglob("*.h"):
            text = p.read_bytes().decode("latin-1")
            for m in PLACEHOLDER.finditer(text):
                _refs.setdefault("%08x" % name_address(m.group()), set()).add("H:" + p.relative_to(REPO).as_posix())
    me = str(srcunits.unit_of(Path(this_file))).replace(BS, "/")
    return sorted(u for u in _refs.get(addr_hex.lower(), ()) if u != me and not u.endswith("/" + Path(me).name))


def read_string(addr: int, maxlen: int = 400) -> bytes | None:
    off = addr - BASE
    end = IMAGE.find(b"\0", off, off + maxlen)
    if end < 1:
        return None
    return IMAGE[off:end]


def escape(raw: bytes) -> str:
    out = []
    for c in raw:
        ch = chr(c)
        if ch == BS:
            out.append(BS + BS)
        elif ch == '"':
            out.append(BS + '"')
        elif c == 10:
            out.append(BS + "n")
        elif c == 9:
            out.append(BS + "t")
        elif 32 <= c < 127:
            out.append(ch)
        else:
            out.append(BS + "%03o" % c)
    return '"' + "".join(out) + '"'


def use_patterns(name: str):
    cast = r"\([ \t]*(?:const[ \t]+)?(?:char|u8|s8)[ \t]*\*[ \t]*\)[ \t]*"
    return [
        re.compile(cast + r"\([ \t]*%s[ \t]*([+-])[ \t]*%s[ \t]*\)" % (name, CONST)),
        re.compile(cast + r"%s\b(?![ \t]*[\[+-])" % name),
        re.compile(cast + r"&[ \t]*%s\b(?![ \t]*[\[+-])" % name),
        re.compile(r"\b%s[ \t]*([+-])[ \t]*%s\b(?![ \t]*\[)" % (name, CONST)),
        re.compile(r"(?<![\w)\]])&[ \t]*%s\b(?![ \t]*[\[+-])" % name),
    ]


def literal_at(base: int, sign: str | None, const: str | None) -> bytes | None:
    delta = int(const, 0) if const else 0
    return read_string(base - delta if sign == "-" else base + delta)


def plan(text: str, this_file: str, only: set[str] | None = None) -> list[tuple[str, bytes]]:
    result = []
    for m in DECL.finditer(text):
        kind, name = m.group(1), m.group(2)
        scalar = m.group(3) is None
        if only is not None and name not in only:
            continue
        addr = name_address(name)
        if not (RODATA[0] <= addr < RODATA[1] or SDATA[0] <= addr < SDATA[1]):
            continue
        raw = read_string(addr)
        if raw is None or other_units("%08x" % addr, this_file):
            continue
        if kind != "char" and not all(32 <= c < 127 for c in raw):
            continue  # a u8 table that merely starts with printable bytes
        decls = [d for d in DECL.finditer(text) if d.group(2) == name]
        if scalar and not all(32 <= c < 127 for c in raw):
            continue                        # a scalar whose address is passed: only a printable string qualifies
        spans = []
        bad = False
        for pat in use_patterns(name):
            for u in pat.finditer(text):
                if any(a <= u.start() < b for a, b in spans):
                    continue
                if literal_at(addr, u.group(1) if u.lastindex and u.lastindex >= 2 else None, u.group(2) if u.lastindex and u.lastindex >= 2 else None) is None:
                    bad = True
                spans.append((u.start(), u.end()))
        plain = 0
        for u in re.finditer(r"\b%s\b" % name, text):
            if any(d.start() <= u.start() < d.end() for d in decls) or any(a <= u.start() < b for a, b in spans):
                continue
            pre = text[max(0, u.start() - 1):u.start()]
            post = text[u.end():u.end() + 2]
            line_start = text.rfind("\n", 0, u.start()) + 1
            before = text[line_start:u.start()]
            if pre == "&" or post.startswith("[") or post.lstrip().startswith(("+", "-", "[")) or "//" in before or "/*" in before:
                bad = True
            plain += 1
        if scalar and plain:
            bad = True                      # a scalar object read by value is a variable, only its address may be a string
        if not bad and (plain or spans):
            result.append((name, raw))
    return result


def apply(text: str, names: list[tuple[str, bytes]]) -> str:
    for name, raw in names:
        text = DECL.sub(lambda m: "" if m.group(2) == name else m.group(0), text)
        base = name_address(name)

        def sub(m, base=base):
            sign = m.group(1) if m.lastindex and m.lastindex >= 2 else None
            const = m.group(2) if m.lastindex and m.lastindex >= 2 else None
            return escape(literal_at(base, sign, const))

        for pat in use_patterns(name):
            text = pat.sub(sub, text)
        lit = escape(raw)
        text = re.sub(r"\b%s\b" % name, lambda m: lit, text)
    return text


def main(argv: list[str]) -> int:
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 2
    path = Path(argv[0])
    only = set(argv[argv.index("--names") + 1].split(",")) if "--names" in argv else None
    raw = path.read_bytes()
    crlf = b"\r\n" in raw
    text = raw.decode("latin-1").replace("\r\n", "\n")
    names = plan(text, str(path.resolve()), only)
    print(len(names), "names")
    for name, s in names:
        print(name, escape(s)[:80])
    if "--apply" in argv:
        text = apply(text, names)
        path.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("latin-1"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
