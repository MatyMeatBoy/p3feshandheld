#!/usr/bin/env python3
"""Put the C body of every NONMATCHING / STUB function behind `#ifdef NON_MATCHING`.

    python tools/guard_nonmatching.py src/Main/Battle/Cmd/bp_list.c [more.c ...]
    python tools/guard_nonmatching.py --check FILE      # list what would change
    python tools/guard_nonmatching.py --unguard FILE    # after a function matched

Before:

    // FUN_0024a6a0 NONMATCHING
    void foo(int a)
    {
        ...
    }

After:

    // FUN_0024a6a0 NONMATCHING
    #ifdef NON_MATCHING
    void foo(int a)
    {
        ...
    }
    #else
    void foo(int a);
    INCLUDE_ASM("Main/Battle/Cmd/bp_list", foo);
    #endif

and `#include "include_asm.h"` is added after the file's first include.  The prototype is
what keeps later code that names `foo` compiling if NON_MATCHING is not defined.
The marker stays above the whole construct. The analysis and initial link builds
compile with -DNON_MATCHING; the linker gets the retail window instead of that C.
Re-running on a converted file is a no-op. For a function with no useful C draft,
use the plain INCLUDE_ASM form documented in docs/linking.md.

When the function finally matches, drop `NONMATCHING` from its marker and run
`--unguard`: it unwraps every function that still has an INCLUDE_ASM fallback but whose
marker no longer says NONMATCHING or STUB, so the linked image takes the C instead
(decomp_lint M005 flags the half-done state).  See docs/linking.md.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
import verify as V  # noqa: E402

INCLUDE_LINE = '#include "include_asm.h"'


def unit_folder(src: Path) -> str:
    rel = src.resolve().relative_to(REPO / "src").with_suffix("").as_posix()
    return rel


def function_span(lines: list[str], code: list[str], marker_line: int) -> tuple[int, int] | None:
    """(first header line, closing brace line), 0-based, of the function after a marker."""
    j = marker_line  # 1-based marker line == 0-based index of the line after it
    while j < len(lines) and (not code[j].strip() or code[j].strip().startswith("#")):
        j += 1
    start = j
    depth = 0
    seen = False
    k = start
    while k < len(lines):
        depth += code[k].count("{") - code[k].count("}")
        if "{" in code[k]:
            seen = True
        if seen and depth <= 0:
            return start, k
        k += 1
    return None


def prototype(lines: list[str], code: list[str], start: int) -> str:
    """The declaration of the function whose header begins at line `start` (0-based).

    ANSI headers are copied as written; K&R headers (`int f(a, b) int a; ... {`) become
    `int f();`."""
    header = []
    for k in range(start, len(lines)):
        header.append(code[k])
        if "{" in code[k]:
            break
    text = " ".join(" ".join(header).split("{", 1)[0].split())
    # The linked build defines the function as a global symbol (the placeholder), so a
    # `static` here would make callers reference a local that nothing defines.
    text = " ".join(word for word in text.split() if word not in ("static", "inline"))
    head, _, rest = text.partition("(")
    params, _, tail = rest.rpartition(")")
    if tail.strip():  # K&R: declarations between ')' and '{'
        return f"{head.strip()}();"
    return f"{head.strip()}({params.strip()});"


def guard(src: Path, apply: bool) -> list[str]:
    raw = src.read_bytes().decode("utf-8", errors="replace")
    parts = raw.splitlines(keepends=True)          # same line splitting as verify.scan_markers
    lines = [p.rstrip("\r\n") for p in parts]
    ends = [p[len(l):] for p, l in zip(parts, lines)]
    eol = max(set(ends), key=ends.count) if ends else "\n"
    eol = eol or "\n"
    code = V.sanitize_c_lines(lines)
    markers = V.scan_markers(src, follow_parts=False)
    todo = [m for m in markers if m["name"] and (m["nonmatching"] or m["stub"]) and m.get("asm") is None]
    folder = unit_folder(src)
    done = []

    def insert(at: int, new: list[str]) -> None:
        if at > 0 and ends[at - 1] == "":    # the file's last line had no newline
            ends[at - 1] = eol
        lines[at:at] = new
        ends[at:at] = [eol] * len(new)

    for m in sorted(todo, key=lambda m: -m["line"]):
        span = function_span(lines, code, m["line"])
        if span is None:
            raise SystemExit(f"guard_nonmatching: {src}: cannot find the end of {m['name']}")
        a, b = span
        insert(b + 1, ["#else", prototype(lines, code, a),
                       f'INCLUDE_ASM("{folder}", {m["name"]});', "#endif"])
        insert(a, ["#ifdef NON_MATCHING"])
        done.append(m["name"])
    if not done:
        return []
    if INCLUDE_LINE not in lines:
        for i, line in enumerate(lines):
            if line.lstrip().startswith("#include"):
                insert(i + 1, [INCLUDE_LINE])
                break
        else:
            insert(0, [INCLUDE_LINE])
    if apply:
        src.write_bytes("".join(l + e for l, e in zip(lines, ends)).encode("utf-8"))
    return list(reversed(done))


def unguard(src: Path, apply: bool) -> list[str]:
    """Remove the NON_MATCHING wrapper from functions that no longer carry the tag."""
    raw = src.read_bytes().decode("utf-8", errors="replace")
    parts = raw.splitlines(keepends=True)
    lines = [p.rstrip("\r\n") for p in parts]
    ends = [p[len(l):] for p, l in zip(parts, lines)]
    code = V.sanitize_c_lines(lines)
    done = []
    todo = [m for m in V.scan_markers(src, follow_parts=False)
            if m["name"] and m.get("asm") is not None and not (m["nonmatching"] or m["stub"])]
    for m in sorted(todo, key=lambda m: -m["line"]):
        span = function_span(lines, code, m["line"])
        if span is None:
            raise SystemExit(f"guard_nonmatching: {src}: cannot find the end of {m['name']}")
        a, b = span
        tail = [lines[b + 1].strip() if b + 1 < len(lines) else ""]
        end = b + 1
        while end < len(lines) and lines[end].strip() != "#endif":
            end += 1
        head = a - 1
        while head >= 0 and not lines[head].strip():
            head -= 1
        if lines[head].strip() != "#ifdef NON_MATCHING" or tail[0] != "#else" or end >= len(lines):
            raise SystemExit(f"guard_nonmatching: {src}: {m['name']} is not wrapped the way "
                             f"this tool writes it; unwrap it by hand")
        del lines[b + 1:end + 1], ends[b + 1:end + 1]
        del lines[head], ends[head]
        done.append(m["name"])
    if not done:
        return []
    if not any(l.startswith("INCLUDE_ASM") for l in lines) and INCLUDE_LINE in lines:
        i = lines.index(INCLUDE_LINE)
        del lines[i], ends[i]
    if apply:
        src.write_bytes("".join(l + e for l, e in zip(lines, ends)).encode("utf-8"))
    return list(reversed(done))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--check", action="store_true", help="only list the functions that would change")
    ap.add_argument("--unguard", action="store_true",
                    help="remove the wrapper of functions whose marker is no longer NONMATCHING/STUB")
    args = ap.parse_args()
    for name in args.files:
        src = Path(name) if Path(name).is_absolute() else REPO / name
        action = unguard if args.unguard else guard
        done = action(src, apply=not args.check)
        verb = "unguarded" if args.unguard else "guarded"
        print(f"{src.relative_to(REPO).as_posix()}: {len(done)} function(s) {'would be ' if args.check else ''}{verb}"
              + (": " + ", ".join(done) if done else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
