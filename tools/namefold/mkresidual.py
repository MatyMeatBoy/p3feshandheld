import json, sys
sys.path.insert(0, "tools")
import srcunits as SU
from pathlib import Path
REPO = Path(".").resolve()
rows = json.load(open("build/leftover.json"))
ents = []
seen = set()
for r in rows:
    for f in r["files"]:
        if f.startswith("include/"):
            continue
        u = SU.unit_of(REPO / f).resolve().relative_to(REPO).as_posix()
        if (u, r["name"]) in seen:
            continue
        seen.add((u, r["name"]))
        ents.append({"unit": u, "name": r["name"], "canonical": r["canonical"][0], "why": "leftover"})
open("build/greedy_residual.jsonl", "w").write("".join(json.dumps(e) + chr(10) for e in ents))
print(len(ents))
