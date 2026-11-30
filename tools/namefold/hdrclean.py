"""Drop the header declarations of legacy names no source spells any more (from build/leftover.json),
then verify the units that include those headers.  usage: hdrclean.py"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fam  # noqa: E402
import greedy as G  # noqa: E402

rows = json.load(open(REPO / "build/leftover.json"))
base = G.load_base("build/base_full.json")
touched = set()
for r in rows:
    src = [f for f in r["files"] if not f.startswith("include/")]
    if src:
        continue
    for f in r["files"]:
        if f.startswith(G.PURE_ONLY):
            continue
        path = REPO / f
        lines = G.read(path).split(G.NL)
        drop = set()
        for i, text in enumerate(lines, 1):
            if G.re.search(G.WORD % G.re.escape(r["name"]), text):
                span = G.decl_span(lines, i, r["name"])
                if span:
                    drop |= span
        if drop:
            G.write(path, G.NL.join(t for i, t in enumerate(lines, 1) if i not in drop))
            touched.add(f)
            print("dropped", len(drop), "line(s) of", r["name"], "from", f)
if touched:
    units = fam.includers_closure(sorted(touched))
    rows_v = G.verify(units)
    bad = G.bad_rows(rows_v, base)
    print("verified", len(units), "unit(s); status differences", len(bad))
    for b in bad[:10]:
        print("  ", b)
    sys.exit(1 if bad else 0)
