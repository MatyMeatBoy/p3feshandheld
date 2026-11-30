"""Drop the registry lines of the extras at the given addresses (all of them if none given).

A real-named extra that is still spelled in src/ or include/ keeps its line (it cannot resolve without it).
usage: python tools/namefold/regdrop.py [ADDR ...]
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
import name_dupes as D  # noqa: E402

report = D.census(REPO)
want = {a.lower().removeprefix("0x").zfill(8) for a in sys.argv[1:]}
rows = [r for r in report["addresses"] if not want or r["addr"] in want]
mapping, lines = D.plan_renames({"addresses": rows})
uses = D.count_uses(set(mapping), REPO)
keep = {n for n in mapping if uses[n]["code"] + uses[n]["comment"] and not D.pattern_address(n)}
drop = [x for x in lines if x[2] not in keep]
D.edit_registry(REPO, drop)
print("dropped", len(drop), "kept", sorted(keep))
