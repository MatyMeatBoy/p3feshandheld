"""Apply one family of name_dupes addresses, verify the affected units, compare with the baseline.

usage: python tools/namefold/fam.py [--base build/base_full.json] [--dry] ADDR [ADDR...]
       python tools/namefold/fam.py --verify-only FILE...   (units; no rename)
Prints the touched files, the verify status differences, and any compile errors.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
import name_dupes as D  # noqa: E402
import srcunits as SU  # noqa: E402

INC = re.compile(r'^[ \t]*#[ \t]*include[ \t]+"([^"]+)"', re.M)


def includers_closure(touched):
    """Every .c unit that (transitively) includes one of the touched files, plus the touched .c files."""
    files = D.source_files(REPO)
    edges = {}  # included path -> set(includer path)
    for path in files:
        text = path.read_bytes().decode("latin-1")
        for name in INC.findall(text):
            for base in (path.parent, REPO / "src", REPO / "include"):
                cand = (base / name)
                if cand.is_file():
                    edges.setdefault(cand.resolve(), set()).add(path.resolve())
                    break
    seen = set()
    todo = [(REPO / t).resolve() for t in touched]
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.add(p)
        todo.extend(edges.get(p, ()))
    units = set()
    for p in seen:
        if p.suffix == ".c":
            units.add(SU.unit_of(p).resolve())
    return sorted(units)


def run_verify(units, out):
    rels = [os.path.relpath(u, REPO).replace(chr(92), "/") for u in units]
    cmd = [sys.executable, "tools/verify.py", "--json", out] + rels
    subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    return rels


def load(path):
    d = json.load(open(path))
    return {(r["file"].replace(chr(92), "/"), r["addr"]): (r["status"], r.get("name"), r.get("detail")) for r in d["results"]}


def compare(base_path, new_path):
    base, new = load(base_path), load(new_path)
    bad = 0
    for key, (status, name, detail) in sorted(new.items()):
        b = base.get(key)
        if b is None:
            print("  new row", key, status)
            bad += 1
        elif b[0] != status:
            print("  STATUS", key, b[0], "->", status, (detail or "")[:120])
            bad += 1
    errors = [k for k, v in new.items() if v[0] in ("COMPILE_ERROR",)]
    return bad, errors, len(new)


def main(argv):
    base = "build/base_full.json"
    dry = False
    verify_only = False
    args = []
    it = iter(argv)
    for a in it:
        if a == "--base":
            base = next(it)
        elif a == "--dry":
            dry = True
        elif a == "--verify-only":
            verify_only = True
        else:
            args.append(a)
    if verify_only:
        units = [REPO / a for a in args]
        touched = []
    else:
        report = D.census(REPO)
        rows = [r for r in report["addresses"] if r["addr"] in {a.lower().removeprefix("0x").zfill(8) for a in args}]
        if dry:
            mapping, _l = D.plan_renames({"addresses": rows})
            print(len(rows), "addresses", len(mapping), "names")
            return 0
        result = D.apply_plan(report, args, REPO)
        touched = result["files"]
        print("renamed", sum(result["renamed"].values()), "uses in", len(touched), "files")
        for t in touched:
            print("  ", t)
        units = includers_closure(touched)
    if not units:
        print("no units affected")
        return 0
    out = "build/fam.json"
    rels = run_verify(units, out)
    print("verified", len(rels), "unit(s)")
    bad, errors, n = compare(base, out)
    print("rows", n, "status differences", bad, "compile errors", len(errors))
    for e in errors:
        print("  COMPILE_ERROR", e)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
