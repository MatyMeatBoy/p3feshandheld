#!/usr/bin/env python3
"""Find and drop the declarations of placeholder globals that no code of a unit uses.

A Ghidra export leaves `extern u32 DAT_007ce5d8;` and tentative definitions (`u32 DAT_006af180;`) in a unit whether or not
the unit ever reads the object. Such a line names nothing: no function of the unit touches the object, so it is neither a
role to name nor an object to fold, and it produces no code and no relocation (a tentative definition that nothing uses
is the one case that can reach the link, hence the link check below).

    python tools/dead_decls.py FILE.c                 # list the dead lines of FILE.c's unit
    python tools/dead_decls.py FILE.c --apply         # delete them, check, restore the file when a check fails
    python tools/dead_decls.py FILE.c --apply --commit "{stem}: drop {n} dead declarations"
    python tools/dead_decls.py --prefix src/Kosaka/   # census: the dead lines of every unit under a path prefix

A *declaration line* is one line holding `[extern] [qualifiers] TYPE NAME[dims] [__attribute__((..))] [= init];` with one
declarator, NAME a placeholder (`DAT_`/`D_` + eight hex digits, or a gp spelling such as `iGpffffb668`). It is *dead* when
no other line of any file of the unit (the unit's `.c` and its parts, tools/srcunits.py) mentions the name; comments do
not count as mentions. A name that a header under include/ mentions on a line that is not a declaration (a macro or an
inline body that may expand in the unit) is never dead. Nothing is removed from include/, and a line declaring several
names, or spanning several lines, is left alone.

After `--apply` the unit must keep every `tools/verify.py` row of build/verify.json (`python tools/verify.py --json
build/verify.json` first), `tools/link_report.py --explain` must say "nothing to explain", and the literal and reloc audits
must stay clean (tools/lit_accept.py `check`, the same acceptance as the string-literal inlining); when one fails the file
is restored and the run exits 1. With `--commit` the file is committed (`{n}` and `{stem}` are filled in). Commit one file
per commit; a full `python configure.py --force-split && ninja -j2` stays the last word.

This tool replaced tools/dead_externs.py (extern-only, one file per run, no tentative definitions, no census); its checks
and its gp spellings are kept here.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))

PLACEHOLDER = r"(?:DAT_[0-9a-fA-F]{8}|D_[0-9a-fA-F]{8}|[a-z]{1,2}Gp[0-9a-f]{8}|gp0x[0-9a-fA-F]{8}|s_\w*_[0-9a-fA-F]{8}|PTR_\w*[0-9a-fA-F]{8})"
NAME = re.compile(r"\b%s\b" % PLACEHOLDER)
# one declarator on one line; the type words may not start with a statement keyword (`return D_x;` is a use)
DECL = re.compile(
    r"^\s*(?:extern\s+)?(?:(?:const|volatile|static|unsigned|signed|struct)\s+)*"
    r"(?!(?:return|goto|else|case|break|do|sizeof)\b)[A-Za-z_]\w*\s*\**\s*\**\s*(?:const\s*)?"
    r"\b%s\b\s*(?:\[[^\]]*\]\s*)*(?:__attribute__\(\((?:[^()]|\([^()]*\))*\)\)\s*)?(?:=\s*[^;]*)?;\s*(?://.*)?$" % PLACEHOLDER
)


def strip_comments(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), text, flags=re.S)
    return re.sub(r"//[^\n]*", "", text)


def is_decl(line: str) -> bool:
    return bool(DECL.match(line.rstrip("\r"))) and len(NAME.findall(line)) == 1


def dead_in_texts(texts: dict, blocked: frozenset = frozenset()) -> dict:
    """texts: {key: file text} of the files of one unit -> {key: [line index, ...]} of the dead declaration lines."""
    lines = {k: strip_comments(t).split("\n") for k, t in texts.items()}
    live = set(blocked)
    for ls in lines.values():
        for line in ls:
            if is_decl(line):
                continue
            live.update(NAME.findall(line))
    dead = {}
    for k, ls in lines.items():
        for i, line in enumerate(ls):
            if is_decl(line):
                name = NAME.search(line).group(0)
                if name not in live:
                    dead.setdefault(k, []).append(i)
    return dead


_header_live = None


def header_live() -> frozenset:
    """Placeholders a header mentions outside a declaration line (macro or inline bodies): never dead."""
    global _header_live
    if _header_live is None:
        names = set()
        for p in (REPO / "include").rglob("*.h"):
            for line in strip_comments(p.read_bytes().decode("latin-1")).split("\n"):
                if NAME.search(line) and not is_decl(line):
                    names.update(NAME.findall(line))
        _header_live = frozenset(names)
    return _header_live


def unit_texts(source: Path) -> dict:
    import srcunits as SU

    return {f: f.read_bytes().decode("latin-1").replace("\r\n", "\n") for f in SU.unit_files(SU.unit_of(source))}


def unit_dead(source: Path) -> dict:
    """-> {path: [line index, ...]} of the dead declaration lines of every file of source's unit."""
    return dead_in_texts(unit_texts(source), header_live())


def drop_lines(text: str, indexes) -> str:
    drop = set(indexes)
    return "\n".join(l for i, l in enumerate(text.split("\n")) if i not in drop)


def rel(path: Path) -> str:
    return (path.relative_to(REPO) if path.is_absolute() else path).as_posix()


def apply_file(path: Path, indexes) -> str:
    """Rewrite path without the lines (line endings kept); -> the original bytes' text for a restore."""
    raw = path.read_bytes().decode("latin-1")
    crlf = "\r\n" in raw
    text = raw.replace("\r\n", "\n")
    out = drop_lines(text, indexes)
    path.write_bytes((out.replace("\n", "\r\n") if crlf else out).encode("latin-1"))
    return raw


def accept(frel: str) -> tuple[bool, str]:
    import lit_accept as A

    return A.check(frel, A.baseline())


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("file", nargs="?", help="a unit or a part (src/.../x.c)")
    ap.add_argument("--apply", action="store_true", help="delete the dead lines of FILE and check")
    ap.add_argument("--commit", metavar="MESSAGE", help="with --apply: commit the file after the checks pass")
    ap.add_argument("--prefix", help="census: every unit under this path prefix")
    args = ap.parse_args(argv)

    import srcunits as SU

    if args.prefix is not None:
        total = 0
        for unit in sorted(SU.unit_sources()):
            if not rel(unit).startswith(args.prefix):
                continue
            for f, idx in sorted(unit_dead(unit).items()):
                print(f"{rel(f)} {len(idx)}")
                total += len(idx)
        print(total, "dead declaration line(s)")
        return 0
    if not args.file:
        ap.print_usage()
        return 2
    path = (REPO / args.file) if not Path(args.file).is_absolute() else Path(args.file)
    dead = unit_dead(path)
    mine = dead.get(path, [])
    others = {rel(f): len(i) for f, i in dead.items() if f != path}
    texts = path.read_bytes().decode("latin-1").replace("\r\n", "\n").split("\n")
    print(len(mine), "dead declaration line(s) in", rel(path))
    for i in mine:
        print(f"  {i + 1}: {texts[i].strip()[:110]}")
    for f, n in others.items():
        print(f"  ({n} more in {f}, a file of the same unit)")
    if not args.apply or not mine:
        return 0
    original = apply_file(path, mine)
    ok, why = accept(rel(path))
    if not ok:
        path.write_bytes(original.encode("latin-1"))
        print("restored:", why[:240])
        return 1
    print(rel(path), "dropped", len(mine))
    if args.commit:
        message = args.commit.replace("{n}", str(len(mine))).replace("{stem}", path.stem)
        subprocess.run(["git", "add", rel(path)], cwd=REPO)
        subprocess.run(["git", "commit", "-q", "-m", message], cwd=REPO)
        print(subprocess.run(["git", "log", "--oneline", "-1"], cwd=REPO, capture_output=True, text=True).stdout.strip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
