"""Formerly registered extra names that src/ or include/ still spell.

Reads the registry lines deleted since BASE (default 71b4ff599) and the one name now registered at each
address, then lists every file that still uses a deleted name. -> build/leftover.json
usage: leftover.py [BASE]
"""
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
import name_dupes as D  # noqa: E402

base = sys.argv[1] if len(sys.argv) > 1 else "71b4ff599"
diff = subprocess.run(["git", "diff", base, "HEAD", "--", "config/symbol_addrs.txt", "config/symbols_recovered.txt"],
                      cwd=REPO, capture_output=True).stdout.decode("latin-1")
gone = {}
for line in diff.split(chr(10)):
    if line.startswith("-") and not line.startswith("---"):
        parsed = D.parse_entry(line[1:].rstrip(chr(13)))
        if parsed:
            gone[parsed[0]] = parsed[1]
table = D.by_address(D.read_registry(REPO))
registered = {n for names in table.values() for n in names}
gone = {n: a for n, a in gone.items() if n not in registered}   # a name that is still registered is not gone
canon = {a: sorted(table[a]) for a in set(gone.values()) if a in table}
uses = D.count_uses(set(gone), REPO)
rows = []
for name, addr in sorted(gone.items(), key=lambda kv: (kv[1], kv[0])):
    info = uses[name]
    if info["code"] + info["comment"]:
        rows.append({"name": name, "addr": "%08x" % addr, "canonical": canon.get(addr, []),
                     "code": info["code"], "comment": info["comment"], "files": info["files"]})
json.dump(rows, open(REPO / "build/leftover.json", "w"), indent=1)
print("deleted names:", len(gone), "still spelled:", len(rows), "uses:", sum(r["code"] + r["comment"] for r in rows))
real = [r for r in rows if not D.pattern_address(r["name"])]
print("real-named leftovers (cannot resolve without a registration):", [(r["name"], r["files"]) for r in real])
