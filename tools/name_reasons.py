#!/usr/bin/env python3
"""Write `inferred:` reasons into config/name_sources.txt.

    python tools/name_reasons.py build/reasons.json            # apply
    python tools/name_reasons.py build/reasons.json --check    # report only

The JSON is `{name: "reason"}`; the line is rewritten as

    name <addr> inferred inferred: <reason>

and only when its source is `inferred` and its evidence column is empty, so a
hand-written reason is never overwritten. Names that are missing from the file, or
that are no longer `inferred`, are reported instead of guessed at.
"""
from __future__ import annotations

import argparse
import io
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SOURCES = REPO / "config" / "name_sources.txt"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("reasons", help="JSON {name: reason}")
    ap.add_argument("--check", action="store_true", help="report, do not write")
    args = ap.parse_args(argv)

    reasons = json.loads(Path(args.reasons).read_text(encoding="utf-8"))
    lines = io.open(SOURCES, encoding="utf-8", newline="").read().split("\n")
    index = {}
    for i, line in enumerate(lines):
        parts = line.split(None, 3)
        if len(parts) >= 2 and not line.startswith("#"):
            index[parts[0]] = (i, parts)

    applied = already = missing = wrong_class = 0
    for name, reason in reasons.items():
        if name not in index:
            print(f"  missing from {SOURCES.name}: {name}")
            missing += 1
            continue
        i, parts = index[name]
        if parts[2] != "inferred":
            print(f"  skipped (source {parts[2]}): {name}")
            wrong_class += 1
            continue
        if len(parts) > 3 and parts[3].strip():
            already += 1
            continue
        lines[i] = f"{name} {parts[1]} inferred inferred: {reason}"
        applied += 1
    if not args.check:
        io.open(SOURCES, "w", encoding="utf-8", newline="").write("\n".join(lines))
    verb = "would apply" if args.check else "applied"
    print(f"{verb} {applied}, already had a reason {already}, "
          f"missing {missing}, not inferred {wrong_class}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
