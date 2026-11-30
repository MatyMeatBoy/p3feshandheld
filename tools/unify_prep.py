#!/usr/bin/env python3
"""Hand-edit helpers for a unit that tools/auto_unify.py left on its own declarations.

    python tools/unify_prep.py rename --canon NAME --header "rw/rwcore.h" --spelling A --spelling B unit.c...
    python tools/unify_prep.py voidcast --callee RpSkyRenderStateSet --arg 2 unit.c...

`rename` puts a unit on one canonical name: it deletes single-line declarations of any listed spelling (a declaration needs a type
token before the name, so a statement call such as `FUN_00198590();` is never dropped), renames every use, and adds the owning header
include before the unit's first #include. `voidcast` adds `(void*)` to argument ARG of CALLEE calls the compiler rejects (the SDK idiom
`RpSkyRenderStateSet(2, (void*)0x44)`). Both finish by compiling the unit and printing the remaining errors, which are the real work:
retype the locals and fields that held handles in integers, never cast them.

Whitespace and line endings of the unit are preserved (CRLF files stay CRLF).
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def _decl_pattern(spellings):
    alt = "|".join(re.escape(s) for s in spellings)
    return re.compile(r"\s*(?:extern\s+)?(?:\w+[\s\*]+)+\**(?:%s)\s*\([^)]*\)\s*;\s*$" % alt)


def rename_family(text: str, spellings, canon: str, header: str | None) -> str:
    """Drop declarations of any spelling, rename the uses to CANON, ensure the include (text uses \\n)."""
    names = list(dict.fromkeys(list(spellings) + [canon]))
    decl = _decl_pattern(names)
    out = []
    for line in text.split("\n"):
        if decl.match(line) and not line.strip().startswith("return") and "=" not in line:
            continue
        out.append(line)
    text = "\n".join(out)
    for n in names:
        text = re.sub(r"\b%s\b" % re.escape(n), canon, text)
    if header:
        inc = '#include "%s"' % header
        if inc not in text:
            i = text.index("#include")
            text = text[:i] + inc + "\n" + text[i:]
    return text


def call_arg_span(text: str, open_paren: int, arg_index: int):
    """Span of argument ARG_INDEX (1-based) of the call whose '(' is at OPEN_PAREN, or None."""
    depth = 0
    starts = [open_paren + 1]
    i = open_paren + 1
    while i < len(text):
        c = text[i]
        if c in "([":
            depth += 1
        elif c in ")]":
            if depth == 0:
                break
            depth -= 1
        elif c == "," and depth == 0:
            starts.append(i + 1)
        i += 1
    if arg_index > len(starts):
        return None
    begin = starts[arg_index - 1]
    end = (starts[arg_index] - 1) if arg_index < len(starts) else i
    return begin, end


def wrap_arg(text: str, callee: str, arg_index: int, cast: str, around: int | None = None) -> str:
    """Wrap argument ARG_INDEX of the first CALLEE call at/above offset AROUND (default: the first call) in a cast."""
    key = callee + "("
    k = text.rfind(key, 0, around + 1) if around is not None else text.find(key)
    if k < 0:
        return text
    span = call_arg_span(text, k + len(callee), arg_index)
    if not span:
        return text
    b, e = span
    arg = text[b:e]
    core = arg.strip()
    if core.startswith(f"({cast})"):
        return text
    lead = arg[: len(arg) - len(arg.lstrip())]
    trail = arg[len(arg.rstrip()):]
    simple = re.fullmatch(r"\w+|0x[0-9a-fA-F]+", core) is not None
    new = f"{lead}({cast}){core}{trail}" if simple else f"{lead}({cast})({core}){trail}"
    return text[:b] + new + text[e:]


def _edit(path: Path, fn) -> None:
    raw = path.read_bytes().decode("latin-1")
    crlf = "\r\n" in raw
    text = fn(raw.replace("\r\n", "\n"))
    if crlf:
        text = text.replace("\n", "\r\n")
    path.write_bytes(text.encode("latin-1"))


def _compile_errors(unit: str):
    sys.path.insert(0, str(REPO / "tools"))
    import unify_harvest
    import verify
    return unify_harvest.compile_errors(unit, verify.load_config())


def voidcast_unit(unit: str, callee: str, arg_index: int, cast: str = "void*", rounds: int = 40) -> int:
    """Add the cast at every call the compiler rejects ('to <cast>' errors); returns casts added, or -1 when stuck."""
    added = 0
    want = f"'{cast.replace('*', ' *')}'"
    for _ in range(rounds):
        ok, errs, _log = _compile_errors(unit)
        if ok:
            return added
        progressed = False
        for f, line, _src, msg in errs:
            if want not in msg and f"'{cast}'" not in msg:
                continue
            path = REPO / f
            raw = path.read_bytes().decode("latin-1").replace("\r\n", "\n")
            lines = raw.split("\n")
            if not (0 < line <= len(lines)):
                continue
            limit = sum(len(l) + 1 for l in lines[:line]) - 1
            new = wrap_arg(raw, callee, arg_index, cast, around=limit)
            if new != raw:
                _edit(path, lambda t, n=new: n)
                added += 1
                progressed = True
                break
        if not progressed:
            return -1
    return added


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("rename")
    r.add_argument("--canon", required=True)
    r.add_argument("--header", help='owning header, e.g. "rw/rwcore.h"')
    r.add_argument("--spelling", action="append", default=[], help="a second name to retire (repeatable)")
    r.add_argument("units", nargs="+")
    v = sub.add_parser("voidcast")
    v.add_argument("--callee", required=True)
    v.add_argument("--arg", type=int, default=2, help="1-based argument position")
    v.add_argument("--cast", default="void*")
    v.add_argument("units", nargs="+")
    a = ap.parse_args(argv)
    for unit in a.units:
        if a.cmd == "rename":
            _edit(REPO / unit, lambda t: rename_family(t, a.spelling, a.canon, a.header))
            ok, errs, _log = _compile_errors(unit)
            print(f"== {unit}: {'compiles' if ok else str(len(errs)) + ' error(s)'}")
            for f, line, src, msg in errs[:20]:
                print(f"  {f}:{line}: {src[:100]}\n      {msg[:160]}")
        else:
            n = voidcast_unit(unit, a.callee, a.arg, a.cast)
            print(f"{unit}: " + ("STUCK" if n < 0 else f"{n} cast(s) added"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
