#!/usr/bin/env python3
"""Expand a unit with `#include "x.c"` parts into one text, and cut it back into its parts.

A branch that edited the unit before it was split into parts cannot merge by line: the text
moved. Merge on the expanded text instead (docs/tu_split.md, section 5):

    git show BASE:src/Camp/h_camp.c  > /tmp/base.c
    git show THEIRS:src/Camp/h_camp.c > /tmp/theirs.c
    python tools/unit_parts.py expand src/Camp/h_camp.c -o /tmp/ours.c
    git merge-file /tmp/ours.c /tmp/base.c /tmp/theirs.c        # resolve conflicts in /tmp/ours.c
    python tools/unit_parts.py split src/Camp/h_camp.c --text /tmp/ours.c

  expand UNIT [-o OUT]            the unit text with every part spliced in at its include line
  split UNIT --text FILE          cut FILE back into UNIT and its parts, each part starting at its
                                  current first function (the cut rule below), keeping each part's banner
  split UNIT --text FILE --part src/Camp/_x.c:0x1230c0 ...
                                  the same with explicit parts (a new split): the include lines go at the
                                  end of the unit text, in the order given, and the parts get a banner

Cut rule: a part starts on the first line after the closing brace of the function that precedes the
part's first function (so the declarations and pragmas leading into that function belong to the part).
Line endings of the unit are kept for the parts. The compiled object of the unit does not change.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lever_lib as L  # noqa: E402
import srcunits as SU  # noqa: E402
import verify  # noqa: E402


def read(path: Path) -> tuple[list[str], str]:
    """(lines without the final line terminator, the file's newline)."""
    raw = Path(path).read_bytes().decode("latin-1")
    nl = "\r\n" if "\r\n" in raw else "\n"
    lines = raw.split(nl)
    if lines and lines[-1] == "":
        lines.pop()
    return lines, nl


def write(path: Path, lines: list[str], nl: str) -> None:
    Path(path).write_bytes((nl.join(lines) + nl).encode("latin-1"))


def expand(unit: Path) -> tuple[list[str], str]:
    """(lines, newline) of the unit with its parts spliced in, recursively."""
    unit = Path(unit).resolve()
    lines, nl = read(unit)
    at = {line: part for line, part in SU.include_parts(unit)}
    out: list[str] = []
    for i, text in enumerate(lines):
        part = at.get(i + 1)
        if part is None:
            out.append(text)
        else:
            out.extend(expand(part)[0][len(banner_of(part)):])  # the banner is the part's, not code
    return out, nl


def banner_of(part: Path) -> list[str]:
    """The leading banner of a part: through the first empty line (the generator ends it with one)."""
    lines, _nl = read(part)
    for i, text in enumerate(lines):
        if text.strip() == "":
            return lines[:i + 1]
    return []


def default_banner(rel: str, addr: int, unit: Path) -> list[str]:
    name = Path(rel).name
    return [
        "/*",
        f" * {name}: part of the {unit.name} translation unit, included by it (docs/tu_split.md).",
        " * One compile unit with one pooled-literal set: retail's pool holds one `__FILE__` literal per part,",
        " * and this part starts at or before the first user of its own. Cut at the function at",
        f" * {addr:#x}, the first function of the part; moving the cut moves text between two files.",
        " */",
        "",
    ]


def cut_lines(lines: list[str], nl: str, tmp: Path, firsts: list[int]) -> list[int]:
    """0-based start line in LINES of each part whose first function address is in FIRSTS."""
    write(tmp, lines, nl)
    marks = [m for m in verify.scan_markers(tmp, follow_parts=False) if m["name"]]
    cuts = []
    for addr in firsts:
        idx = next((i for i, m in enumerate(marks) if m["addr"] == addr), None)
        if idx is None or idx == 0:
            sys.exit(f"unit_parts: no function {addr:#x} (or it is the first) in the text")
        site = L.find_function(tmp, function=marks[idx - 1]["name"])
        cuts.append(site.end + 1)
    if cuts != sorted(cuts):
        sys.exit("unit_parts: the parts' first functions are not in address order")
    return cuts


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("expand")
    e.add_argument("unit")
    e.add_argument("-o", "--out")
    s = sub.add_parser("split")
    s.add_argument("unit")
    s.add_argument("--text", required=True, help="the expanded text to cut")
    s.add_argument("--part", action="append", default=[], metavar="PATH:ADDR")
    args = ap.parse_args()

    unit = Path(args.unit).resolve()
    if args.cmd == "expand":
        lines, nl = expand(unit)
        if args.out:
            write(Path(args.out), lines, nl)
        else:
            sys.stdout.write(nl.join(lines) + nl)
        return

    text_lines, nl = read(Path(args.text))
    unit_lines, unit_nl = read(unit)
    nl = unit_nl
    if args.part:
        specs = []
        for spec in args.part:
            path, _sep, addr = spec.rpartition(":")
            specs.append((REPO_PATH(path), int(addr, 16), None))
    else:
        specs = []
        for _line, part in SU.include_parts(unit):
            first = next((m["addr"] for m in verify.scan_markers(part, follow_parts=False) if m["name"]), None)
            if first is None:
                sys.exit(f"unit_parts: {part} has no function; give --part explicitly")
            specs.append((part, first, banner_of(part)))
    if not specs:
        sys.exit("unit_parts: the unit has no parts; give --part PATH:ADDR")
    scratch = unit.with_name(f".permute_unit_parts_{unit.name}")
    try:
        cuts = cut_lines(text_lines, nl, scratch, [a for _p, a, _b in specs])
    finally:
        scratch.unlink(missing_ok=True)
    bounds = [0] + cuts + [len(text_lines)]
    head = text_lines[:bounds[1]]
    for k, (path, addr, banner) in enumerate(specs):
        body = text_lines[bounds[k + 1]:bounds[k + 2]]
        lines = (banner if banner is not None else default_banner(SU.rel(path), addr, unit)) + body
        write(Path(path), lines, nl)
    # the includes follow the head directly, so that expand() returns the text it was given
    head += [f'#include "{SU.include_name(p)}"' for p, _a, _b in specs]
    write(unit, head, nl)
    print(f"wrote {unit.name} ({len(head)} lines) and {len(specs)} part(s)")


def REPO_PATH(path: str) -> Path:
    p = Path(path)
    return p.resolve() if p.is_absolute() else (SU.REPO / p).resolve()


if __name__ == "__main__":
    main()
