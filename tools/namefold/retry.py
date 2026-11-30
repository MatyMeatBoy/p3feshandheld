"""Retry residual (unit, legacy name -> canonical) pairs from build/greedy_residual.jsonl.

usage: python tools/namefold/retry.py [--base build/base_full.json] [UNIT-substr ...]
Rewrites the jsonl with the pairs that still fail. A pair that verifies stays in the working tree. Commit the
tree before running this: a failing unit is rolled back to its state at the start of the pair, not to HEAD.
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import greedy as G  # noqa: E402

base_path = "build/base_full.json"
subs = []
it = iter(sys.argv[1:])
for a in it:
    if a == "--base":
        base_path = next(it)
    else:
        subs.append(a)
base = G.load_base(base_path)
path = REPO / "build/greedy_residual.jsonl"
entries = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
remaining = []
by_unit = {}
for e in entries:
    if subs and not any(s in e["unit"] for s in subs):
        remaining.append(e)
        continue
    by_unit.setdefault(e["unit"], []).append(e)
for unit, items in sorted(by_unit.items()):
    u = (REPO / unit).resolve()
    files = G.unit_files(u)
    for e in items:
        snap = {f: f.read_bytes() for f in files}
        G.apply_to(files, {e["name"]: e["canonical"]})
        rows = G.verify([u])
        how = "ok"
        ok = not G.bad_rows(rows, base)
        if not ok and G.unify(u, e["canonical"], e["name"], snap):
            rows = G.verify([u])
            ok = not G.bad_rows(rows, base)
            how = "unified"
        if ok:
            print("%-9s" % how, unit, e["name"], "->", e["canonical"])
            continue
        for f, data in snap.items():
            f.write_bytes(data)
        remaining.append(e)
        print("residual ", unit, e["name"], "->", e["canonical"])
    rows = G.verify([u])
    left = G.bad_rows(rows, base)
    print("unit", unit, "status differences:", len(left))
    if left:
        sys.exit(1)
path.write_text("".join(json.dumps(e) + "\n" for e in remaining))
print("remaining residual pairs:", len(remaining))
