#!/usr/bin/env python3
"""Replace the offset uses of a string-pool placeholder by the literals they point at.

    python tools/lit_pool.py src/Event/mt_evtMenu.c DAT_006a0000          # plan
    python tools/lit_pool.py src/Event/mt_evtMenu.c DAT_006a0000 --accept # apply, check, bisect (tools/lit_accept.py)

`(const char *)(DAT_006a0000 - 0x1410)`, `(const char *)DAT_006a0000 - 8`, `(const char *)&DAT_006a0000[0x10]` and
`DAT_006a0000 + 0x1a58` are not one string with an offset: the placeholder only anchors a pool, every offset is a separate
literal of the original source (tools/lit_inline.py handles the whole-name case). A site qualifies when its target is a
NUL-terminated string in .rodata that no function outside this file's unit reads (retail's code is scanned with
tools/data_access_map.py); a target another unit reads is a real `const char[]` global (docs/naming.md) and keeps its spelling.
The placeholder's extern goes away once no use of it is left. tools/lit_accept.py bisects what the checks reject.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
import data_access_map as dam  # noqa: E402
import lit_inline as L  # noqa: E402
import lit_accept as A  # noqa: E402

BS = chr(92)
CONST = r"(0[xX][0-9a-fA-F]+|\d+)"
CAST = r"\([ \t]*(?:const[ \t]+)?(?:char|u8|s8)[ \t]*\*[ \t]*\)[ \t]*"


def patterns(name: str):
    """(regex, kind): kind says how groups encode the offset."""
    return [
        (re.compile(CAST + r"\([ \t]*%s[ \t]*([+-])[ \t]*%s[ \t]*\)" % (name, CONST)), "signed"),
        (re.compile(CAST + r"&[ \t]*%s\[[ \t]*%s[ \t]*\]" % (name, CONST)), "index"),
        (re.compile(CAST + r"%s[ \t]*([+-])[ \t]*%s\b(?![ \t]*[\[(])" % (name, CONST)), "signed"),
        (re.compile(r"(?<![\w&)])%s[ \t]*([+-])[ \t]*%s\b(?![ \t]*[\[(])" % (name, CONST)), "signed"),
    ]


def sites(text: str, name: str) -> list[tuple[int, int, int]]:
    """[(start, end, target address)] of every offset use of NAME, longest forms first, no overlaps."""
    base = int(name[-8:], 16)
    found: list[tuple[int, int, int]] = []
    for pat, kind in patterns(name):
        for m in pat.finditer(text):
            if any(a <= m.start() < b for a, b, _ in found):
                continue
            if kind == "index":
                target = base + int(m.group(1), 0)
            else:
                delta = int(m.group(2), 0)
                target = base - delta if m.group(1) == "-" else base + delta
            line_start = text.rfind("\n", 0, m.start()) + 1
            before = text[line_start:m.start()]
            if "//" in before or "/*" in before:
                continue
            found.append((m.start(), m.end(), target))
    return sorted(found)


_readers: dict[int, set[int]] | None = None


def readers(lo: int, hi: int) -> dict[int, set[int]]:
    """Function start of every retail code access, per accessed address in [lo, hi)."""
    global _readers
    if _readers is None:
        image = (REPO / "image.bin").read_bytes()
        hits = dam.scan(image, lo, hi, dam.gp_value())
        starts = dam.function_starts()
        import bisect
        _readers = {}
        for pc, _kind, ea, _w in hits:
            fn = starts[bisect.bisect_right(starts, pc) - 1]
            _readers.setdefault(ea, set()).add(fn)
    return _readers


def unit_functions(file: str) -> set[int]:
    data = json.loads((REPO / "build" / "verify.json").read_text())
    return {r["addr"] if isinstance(r["addr"], int) else int(r["addr"], 16) for r in data["results"]
            if r["file"].replace(BS, "/") == file}


def plan(text: str, file: str, name: str) -> list[tuple[str, bytes]]:
    mine = unit_functions(file)
    base = int(name[-8:], 16)
    out: dict[int, bytes] = {}
    for _a, _b, target in sites(text, name):
        raw = L.read_string(target)
        if raw is None or not L.RODATA[0] <= target < L.RODATA[1]:
            continue
        outside = {fn for fn in readers(base - 0x4000, base + 0x4000).get(target, set()) if fn not in mine}
        if outside:
            continue
        out[target] = raw
    return [("%s%+#x" % (name, target - base), target, raw) for target, raw in sorted(out.items())]


def apply_factory(name: str):
    def apply(text: str, chosen: list) -> str:
        targets = {c[1]: c[2] for c in chosen}
        for start, end, target in reversed(sites(text, name)):
            if target in targets:
                text = text[:start] + L.escape(targets[target]) + text[end:]
        rest = [m for m in re.finditer(r"\b%s\b" % name, text) if not L.DECL.match(text, text.rfind("\n", 0, m.start()) + 1)]
        if not rest:
            text = L.DECL.sub(lambda m: "" if m.group(2) == name else m.group(0), text)
        return text
    return apply


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    file, name = argv[0], argv[1]
    raw = (REPO / file).read_bytes()
    text = raw.decode("latin-1").replace("\r\n", "\n")
    names = plan(text, file, name)
    for label, _t, s in names:
        print(label, L.escape(s)[:80])
    if "--accept" in argv:
        return 0 if A.accept(file, names, apply_factory(name), "pool strings") >= 0 else 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
