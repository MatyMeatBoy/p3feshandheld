"""Why does each leftover (unit, legacy name) pair not fold? Rename it alone in the unit, compile, record the errors.

usage: tools/namefold/classify.py [--out build/classify.json]
reads build/greedy_residual.jsonl, restores every file afterwards.
"""
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import name_dupes as D  # noqa: E402
import srcunits as SU  # noqa: E402
import errscan  # noqa: E402
import verify as V  # noqa: E402
import greedy as G  # noqa: E402

out = "build/classify.json"
if "--out" in sys.argv:
    out = sys.argv[sys.argv.index("--out") + 1]
entries = [json.loads(line) for line in (REPO / "build/greedy_residual.jsonl").read_text().splitlines() if line.strip()]
cfg = V.load_config()
BASE = G.load_base('build/base_full.json')
V.TC.reset_tables()
V.TC.compiler_table()
V.TC.flag_table()

result = []
for e in entries:
    u = (REPO / e["unit"]).resolve()
    files = [Path(p) for p in SU.unit_files(u)]
    before = {f: f.read_bytes() for f in files}
    uses = 0
    for f in files:
        t2, n = D.rename_in_text(before[f].decode("latin-1"), {e["name"]: e["canonical"]})
        if n:
            f.write_bytes(t2.encode("latin-1"))
            uses += sum(n.values())
    ok, log = errscan.compile_log(e["unit"], cfg)
    errs = [] if ok else errscan.parse(log)
    ustate = None
    if not ok:
        dropped = G.unify(u, e["canonical"], e["name"], before)
        if dropped:
            ok2, log2 = errscan.compile_log(e["unit"], cfg)
            if ok2:
                rows = G.verify([u])
                bad = G.bad_rows(rows, BASE)
                ustate = "unify drops %d decl: compiles, %d status change(s)" % (dropped, len(bad))
                if bad:
                    ustate += " e.g. %s %s->%s" % (bad[0][0][1], bad[0][1], bad[0][2])
            else:
                e2 = errscan.parse(log2)
                ustate = "unify drops %d decl: %d compile error(s): %s" % (dropped, len(e2), (e2[0]["src"] or "")[:60] + " | " + e2[0]["msg"][:100])
        else:
            ustate = "unify: no one-line legacy declaration to drop"
    for f, b in before.items():
        f.write_bytes(b)
    red = [x for x in errs if "redeclared" in x["msg"]]
    row = {"unit": e["unit"], "name": e["name"], "canonical": e["canonical"], "uses": uses,
           "compiles": ok, "errors": len(errs), "unify": ustate}
    if red:
        m = re.search(r"was declared as: '(.*?)' now declared as: '(.*?)'", red[0]["msg"])
        row["redeclared_line"] = red[0]["line"]
        row["redeclared_src"] = red[0]["src"]
        if m:
            row["real_type"], row["local_type"] = m.group(1), m.group(2)
    other = [x for x in errs if "redeclared" not in x["msg"]]
    if other:
        row["first_other"] = "%s: %s | %s" % (other[0]["line"], (other[0]["src"] or "")[:80], other[0]["msg"][:120])
    result.append(row)
    print(e["unit"], e["name"], "OK" if ok else "%d err" % len(errs), flush=True)
json.dump(result, open(REPO / out, "w"), indent=1)
