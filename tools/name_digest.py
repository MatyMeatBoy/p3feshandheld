#!/usr/bin/env python3
"""Compact body digest for reviewing `inferred` names, one module at a time.

A reason has to be written from what the function actually does, and reading a
whole file to find that out is slow. This prints, per inferred name: address,
signature, the callees it uses, its string literals and the first body lines.

    python tools/name_digest.py src/h_cdvd.c
    python tools/name_digest.py src/h_cdvd.c --full 12
    python tools/name_digest.py --prefix H_Cdvd_
    python tools/name_digest.py src/Event/mt_evtMenu.c --matched   # only MATCH functions

`--matched` keeps the functions whose status `tools/verify.py` reports as MATCH
(the most reliable place to start: their behaviour is confirmed by the bytes).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import name_audit as N  # noqa: E402

CALL = re.compile(r"\b([A-Za-z_]\w*)\s*\(")
KEYWORDS = {"if", "for", "while", "switch", "return", "sizeof", "do", "else", "case",
            "break", "continue", "goto"}


def matched_addrs(report):
    """Addresses whose status is MATCH in a verify.py JSON report."""
    if not report:
        return set()
    path = Path(report)
    if not path.is_file():
        return set()
    return {int(r["addr"], 16) for r in json.loads(path.read_text())["results"]
            if r["status"] == "MATCH"}


def digest(path=None, prefix=None, full=6, matched=None):
    found = N.collect()
    funcs = N.src_functions()
    rows = []
    for name, (addr, source, _evidence, _kind) in found.items():
        if source != "inferred":
            continue
        info = funcs.get(addr)
        if path and (not info or Path(info[1]).resolve() != Path(path).resolve()):
            continue
        if prefix and not name.startswith(prefix):
            continue
        if matched is not None and addr not in matched:
            continue
        rows.append((addr, name, info))
    for addr, name, info in sorted(rows):
        if not info:
            print(f"{addr:08X} {name}  (data; no body)")
            continue
        _n, _p, body, _line = info
        lines = []
        for line in body.splitlines():
            if lines and re.match(r"^\s*//\s*FUN_[0-9A-Fa-f]{8}", line):
                break
            lines.append(line.rstrip())
        sig = lines[0].strip() if lines else ""
        trimmed = "\n".join(lines)
        calls = []
        for m in CALL.finditer(trimmed):
            c = m.group(1)
            if c not in KEYWORDS and c != name and c not in calls:
                calls.append(c)
        lits = [m.group(1) for m in N.STRLIT.finditer(trimmed)]
        print(f"{addr:08X} {name}")
        print(f"    sig: {sig[:110]}")
        if calls:
            print(f"    calls: {', '.join(calls[:8])[:150]}")
        if lits:
            print(f"    strings: {', '.join('\"%s\"' % l[:40] for l in lits[:4])[:150]}")
        tail = [l for l in lines[1:] if l.strip() and l.strip() not in ("{", "}")][:full]
        for line in tail:
            print(f"      | {line.strip()[:110]}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path", nargs="?", help="source file (all inferred names in it)")
    ap.add_argument("--prefix", help="only names starting with this")
    ap.add_argument("--full", type=int, default=6, help="body lines to show (default 6)")
    ap.add_argument("--matched", metavar="REPORT",
                    help="only functions MATCH in this verify.py JSON report")
    args = ap.parse_args(argv)
    matched = matched_addrs(args.matched) if args.matched else None
    digest(args.path, args.prefix, args.full, matched)
    return 0


if __name__ == "__main__":
    sys.exit(main())
