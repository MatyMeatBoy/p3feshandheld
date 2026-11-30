#!/usr/bin/env python3
"""Replace or score a whole function definition in a C file, keeping the file's line endings.

    python tools/fn_splice.py put   src/Battle/btlVoice.c FUN_002E7330 cand.c
    python tools/fn_splice.py score src/Battle/btlVoice.c FUN_002E7330 func_002e7330 cand.c [more.c | dir/ ...]

A function is the text from its `// FUN_XXXXXXXX` marker line (any case, trailing text such as
NONMATCHING allowed) to the first closing brace in column 0 after it.  An unrecovered stub
(`INCLUDE_ASM(...);` right under the marker) is one statement, and the old guarded form
(`#ifdef NON_MATCHING` ... `#endif`) runs to its `#endif`, so either can be replaced by a body.  A candidate file holds the
whole replacement: the marker line, the signature and the body.  If it does not start with a
`//` marker line, the file's own marker line is kept in front of it.  Pragmas that surround the
function (`#pragma push` ... `#pragma pop`) are outside this span and stay as they are.

`put` writes the first candidate into the file.  `score` splices every candidate in turn, runs
tools/fnalign.py on FUNC, prints `candidate  edit-instructions  (retail objects)` best first
(`ERR:` rows did not compile) and always restores the file.  Run one `score` at a time per file:
it edits the file in place because fnalign compiles the unit at its real path.

tools/probe_subs.py and build-time probes replace the body only; use this tool when the signature,
a parameter type or the declarations in front of the body are what changes.  Candidates that
differ only in a body are fine too, and a directory of candidates scores in one call.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


class SpliceError(Exception):
    pass


def function_span(raw: str, marker: str) -> tuple[int, int, str]:
    """(start, end, marker line) of the definition whose marker is `// <marker>`."""
    found = re.search(r"^// " + re.escape(marker) + r"(?![0-9A-Za-z_])[^\r\n]*\r?\n", raw, re.M | re.I)
    if not found:
        raise SpliceError(f"no `// {marker}` marker line")
    rest = raw[found.end():]
    if rest.startswith("INCLUDE_ASM("):  # an unrecovered stub is one statement
        newline = rest.find("\n")
        end = len(raw) if newline < 0 else found.end() + newline + 1
        return found.start(), end, found.group(0)
    if rest.startswith("#ifdef NON_MATCHING"):  # the old guarded form runs to its #endif
        guard = re.search(r"^#endif[^\r\n]*\r?\n?", rest, re.M)
        if not guard:
            raise SpliceError(f"no #endif after the NON_MATCHING guard of `// {marker}`")
        return found.start(), found.end() + guard.end(), found.group(0)
    close = re.search(r"^}[ \t]*\r?$", rest, re.M)
    if not close:
        raise SpliceError(f"no closing brace in column 0 after `// {marker}`")
    end = found.end() + close.end()
    if raw[end:end + 1] == "\n":
        end += 1
    return found.start(), end, found.group(0)


def splice(raw: str, marker: str, candidate: str) -> str:
    """`raw` with the definition of `marker` replaced by `candidate`; line endings follow the span."""
    start, end, marker_line = function_span(raw, marker)
    eol = "\r\n" if "\r\n" in raw[start:end] else "\n"
    text = candidate.replace("\r\n", "\n")
    if not text.startswith("//"):
        text = marker_line.replace("\r\n", "\n").rstrip("\n") + "\n" + text
    if not text.endswith("\n"):
        text += "\n"
    return raw[:start] + text.replace("\n", eol) + raw[end:]


def read(path: Path) -> str:
    return path.read_bytes().decode("latin-1")


def write(path: Path, raw: str) -> None:
    path.write_bytes(raw.encode("latin-1"))


def resolve(file: str) -> Path:
    path = Path(file)
    return path if path.is_absolute() else REPO / path


def candidates(paths: list[str]) -> list[Path]:
    out: list[Path] = []
    for item in paths:
        path = Path(item)
        out += sorted(path.glob("*.c")) if path.is_dir() else [path]
    return out


def put(args: argparse.Namespace) -> int:
    path = resolve(args.file)
    raw = read(path)
    start, end, _ = function_span(raw, args.marker)
    new = splice(raw, args.marker, Path(args.candidate).read_text())
    write(path, new)
    print(f"put {args.marker}: {end - start} -> {len(new) - len(raw) + end - start} bytes")
    return 0


def score(args: argparse.Namespace) -> int:
    path = resolve(args.file)
    original = read(path)
    rows: list[tuple[str, str, str]] = []
    try:
        for candidate in candidates(args.candidates):
            write(path, splice(original, args.marker, candidate.read_text()))
            run = subprocess.run(
                [sys.executable, str(REPO / "tools" / "fnalign.py"), str(path), args.function],
                capture_output=True, text=True, cwd=REPO,
            )
            out = run.stdout + run.stderr
            edits = re.search(r"edit instructions: (\d+)", out)
            sizes = re.search(r"retail (\d+) instrs\s+object (\d+) instrs", out)
            if edits:
                rows.append((candidate.stem, edits.group(1), f"({sizes.group(1)}, {sizes.group(2)})" if sizes else ""))
            else:
                lines = [line for line in out.strip().splitlines() if line.strip()]
                rows.append((candidate.stem, "ERR: " + (lines[-1][:80] if lines else "no output"), ""))
    finally:
        write(path, original)
    rows.sort(key=lambda row: (not row[1].isdigit(), int(row[1]) if row[1].isdigit() else 0))
    for row in rows:
        print(*row)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p_put = sub.add_parser("put", help="replace the definition with a candidate file")
    p_put.add_argument("file")
    p_put.add_argument("marker", help="FUN_XXXXXXXX of the marker line")
    p_put.add_argument("candidate")
    p_put.set_defaults(handler=put)
    p_score = sub.add_parser("score", help="splice each candidate, run fnalign, restore the file")
    p_score.add_argument("file")
    p_score.add_argument("marker")
    p_score.add_argument("function", help="function name fnalign should compare")
    p_score.add_argument("candidates", nargs="+", help="candidate files or directories of *.c")
    p_score.set_defaults(handler=score)
    args = parser.parse_args()
    try:
        return args.handler(args)
    except SpliceError as error:
        print(f"fn_splice: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
