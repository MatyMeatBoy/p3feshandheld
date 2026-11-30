#!/usr/bin/env python3
"""Reduce one function of a unit to a header-free file and print its b210 colouring order.

`tools/regalloc_order.py` needs a standalone source (no `#include`) and the debugger run of a whole unit takes
many minutes. This tool builds that source from the real unit:

  1. preprocesses the unit with the compiler and flags that `tools/verify.py` uses for it (including
     `-DNON_MATCHING`, so a `#ifdef NON_MATCHING` body is the one reduced),
  2. replaces every top-level function body by its prototype, except FUNC and the `static inline` helpers
     (the VU/idiom macros and helpers the function expands),
  3. writes the result to build/rareduce/<tag>.c, checks that it compiles, and (unless --no-regalloc) runs
     `tools/regalloc_order.py` on it. A reduced unit snapshots in about a minute.

Usage:
  python tools/rareduce.py SRC.c FUNC [--tag TAG] [--pcode] [--no-regalloc] [--debugger DIR]
  python tools/rareduce.py src/Graphics/Model/mdlEffect.c FlashAgedBoxEmitQuads --pcode

Then read the colour snapshot with tools/ra_sim.py (push order of every node, model replay):
  python tools/ra_sim.py "<debugger>/build/regalloc-order-<tag>/variants/<tag>/snapshots" --class fpr

The compiled reduced file is also usable for quick edits: copy it, change the function, rerun regalloc_order.
Statics other than inline helpers are dropped; a function that needs one must keep it (`--keep NAME,NAME`).
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
REPO = TOOLS.parent
sys.path.insert(0, str(TOOLS))

BS = chr(92)


def preprocess(src: Path) -> str:
    import toolchain
    import verify
    cfg = verify.load_config()
    binary, flags = toolchain.mwcc_invocation(src, cfg)
    proc = subprocess.run([binary, *flags, "-E", str(src)], cwd=str(REPO), capture_output=True, text=True)
    lines = proc.stdout.split("\n")
    while lines and (lines[0].startswith("###") or lines[0].startswith("#   ")):
        lines.pop(0)          # the "MWCIncludes not found" usage warning goes to stdout
    if proc.returncode or not lines:
        sys.exit(proc.stdout[-2000:] + proc.stderr[-2000:])
    return "\n".join(lines)


def _skip_comment_or_string(text: str, i: int) -> int | None:
    """Index after the comment/string/char literal starting at text[i], or None when none starts there."""
    two = text[i:i + 2]
    if two == "/*":
        k = text.find("*/", i + 2)
        return len(text) if k < 0 else k + 2
    if two == "//":
        k = text.find("\n", i)
        return len(text) if k < 0 else k + 1
    c = text[i]
    if c in "\"'":
        j = i + 1
        while j < len(text) and text[j] != c:
            if text[j] == BS:
                j += 1
            j += 1
        return j + 1
    return None


def active_pragmas(source: Path, func: str) -> str:
    """The `#pragma` lines in force at FUNC's definition (the preprocessed text drops them): a push/pop walk of the file."""
    lines = source.read_text(encoding="latin-1").splitlines()
    stack: list[list[str]] = [[]]
    definition = re.compile(r"^[A-Za-z_][^;]*%s\s*\(" % re.escape(func))
    for line in lines:
        text = line.strip()
        if text.startswith("#pragma"):
            body = text[len("#pragma"):].strip()
            if body == "push":
                stack.append(list(stack[-1]))
            elif body == "pop":
                if len(stack) > 1:
                    stack.pop()
            elif body and not body.startswith("intrinsic"):
                name = body.split()[0]
                stack[-1] = [p for p in stack[-1] if p.split()[0] != name] + [body]
        elif definition.match(line) and not text.endswith(";") and not text.startswith("//"):
            break
    return "".join("#pragma %s" % p + chr(10) for p in stack[-1])


def prune(src: str, func: str, keep: set[str], pragmas: str = "") -> str:
    """Replace every top-level function body but FUNC's, inline helpers and `keep` by its prototype."""
    n = len(src)
    pieces: list[str] = []
    pos = 0
    while pos < n:
        j = pos
        end = None
        while j < n:
            skip = _skip_comment_or_string(src, j)
            if skip is not None:
                j = skip
                continue
            if src[j] in ";{":
                end = j
                break
            j += 1
        if end is None:
            pieces.append(src[pos:])
            break
        if src[end] == ";":
            pieces.append(src[pos:end + 1])
            pos = end + 1
            continue
        head = src[pos:end]
        depth, k = 0, end
        while k < n:
            skip = _skip_comment_or_string(src, k)
            if skip is not None:
                k = skip
                continue
            if src[k] == "{":
                depth += 1
            elif src[k] == "}":
                depth -= 1
                if depth == 0:
                    k += 1
                    break
            k += 1
        text = re.sub(r"/\*.*?\*/", " ", head, flags=re.S).strip()
        is_func = text.endswith(")") or re.search(r"\)\s*(__attribute__\s*\(\(.*?\)\))?\s*$", text, re.S)
        if is_func and not re.search(r"\b(struct|union|enum)\b[^()]*$", text):
            names = re.findall(r"(\w+)\s*\(", text)
            name = names[-1] if names else ""
            if name == func:
                pieces.append("\n" + pragmas + src[pos:k])
            elif name in keep or re.search(r"\b(__)?inline\b", text):
                pieces.append(src[pos:k])
            elif not re.search(r"\bstatic\b", text):
                pieces.append(re.sub(r"\s+", " ", text) + ";\n")
            pos = k
        else:                                    # struct/union/enum/initialiser body: keep through its ';'
            e = src.find(";", k)
            e = n if e < 0 else e + 1
            pieces.append(src[pos:e])
            pos = e
    return "".join(pieces)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("source", type=Path)
    ap.add_argument("function")
    ap.add_argument("--tag", default=None)
    ap.add_argument("--keep", default="", help="extra function names to keep with their bodies")
    ap.add_argument("--pcode", action="store_true")
    ap.add_argument("--no-regalloc", action="store_true")
    ap.add_argument("--debugger", default=None)
    args = ap.parse_args()
    src = args.source if args.source.is_absolute() else REPO / args.source
    tag = args.tag or re.sub(r"\W", "_", args.function)
    pragmas = active_pragmas(src, args.function)
    reduced = prune(preprocess(src), args.function, {k for k in args.keep.split(",") if k}, pragmas)
    if pragmas:
        print("pragmas in force at " + args.function + ":")
        print(pragmas, end="")
    out = REPO / "build" / "rareduce"
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{tag}.c"
    path.write_text(reduced, encoding="latin-1")
    print(f"reduced {src.name}: {len(reduced)} bytes -> {path.relative_to(REPO)}")
    import toolchain
    import verify
    cfg = verify.load_config()
    binary, flags = toolchain.mwcc_invocation(src, cfg)
    probe = subprocess.run([binary, "-O2", "-c", str(path), "-o", str(out / f"{tag}.o")], cwd=str(REPO),
                           capture_output=True, text=True)
    if probe.returncode:
        sys.exit("the reduced file does not compile (a dropped static is needed? use --keep):\n" + probe.stdout[-1500:])
    if args.no_regalloc:
        return 0
    cmd = [sys.executable, str(TOOLS / "regalloc_order.py"), args.function, str(path), "--tag", tag]
    if args.pcode:
        cmd.append("--pcode")
    if args.debugger:
        cmd += ["--debugger", args.debugger]
    return subprocess.run(cmd, cwd=str(REPO)).returncode


if __name__ == "__main__":
    sys.exit(main())
