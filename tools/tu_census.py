#!/usr/bin/env python3
"""Translation-unit census over the whole first-party image.

Answers, per source file, whether it is one retail TU, several concatenated, a part
of a larger TU, or a unity build with `__FILE__` parts, using the evidence rules in
docs/tu_split.md:

  * a pooled string literal is emitted once per TU, so two functions using the same
    literal are in one TU (interval union of the sharers = forced clusters);
  * a `*.c` file-name literal is a `__FILE__` anchor and names the source file whose
    text starts at or before its first user;
  * first-use order violations inside one file mark `static const char[]` initialisers
    (not boundaries) but a *pool jump* between two of our files is a candidate boundary.

Output: build/tu_census.json, plus a readable summary on stdout.

Usage: python tools/tu_census.py [--lo 0x100000] [--hi 0x2E0000]
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify  # noqa: E402
import tu_pools  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--lo", type=lambda s: int(s, 0), default=0x100000)
    ap.add_argument("--hi", type=lambda s: int(s, 0), default=0x5A2000)
    ap.add_argument("--out", default="build/tu_census.json")
    args = ap.parse_args()

    cfg = verify.load_config()
    retail = verify.RetailElf(cfg["retail_elf"])

    # one pass over the splat text for the whole first-party range
    funcs = tu_pools.parse_asm(args.lo, args.hi, 0)
    print(f"parsed {len(funcs)} functions {args.lo:#x}..{args.hi:#x}")

    strings = {}

    def lit(a):
        if a not in strings:
            strings[a] = tu_pools.string_at(retail, a)
        return strings[a]

    pooled = {a: {r for r in refs if lit(r)} for a, (_n, refs) in funcs.items()}
    users = collections.defaultdict(list)
    for a in sorted(pooled):
        for r in pooled[a]:
            users[r].append(a)
    shared = {r: u for r, u in users.items() if len(u) > 1}

    # forced clusters: interval union of the sharers' function ranges
    spans = sorted((min(u), max(u)) for u in shared.values())
    merged = []
    for s, e in spans:
        if merged and s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    print(f"{len(users)} pooled literals, {len(shared)} shared, {len(merged)} forced clusters")

    # file-name literals
    filenames = []
    for r, u in sorted(users.items()):
        s = lit(r)
        if not s or not s.endswith((".c", ".cpp", ".h")):
            continue
        filenames.append({"literal": f"{r:#x}", "name": s, "first": f"{min(u):#x}",
                          "last": f"{max(u):#x}", "users": len(u)})
    print(f"{len(filenames)} file-name literals")

    # map our functions to files
    report = json.load(open(REPO / "build" / "verify.json"))
    by_file = collections.defaultdict(list)
    addr_file = {}
    for r in report["results"]:
        f = (r.get("source") or r["file"]).replace("\\", "/")
        a = int(r["addr"], 16)
        by_file[f].append(a)
        addr_file[a] = f
    for f in by_file:
        by_file[f].sort()

    def cluster_of(addr):
        for i, (s, e) in enumerate(merged):
            if s <= addr <= e:
                return i
        return None

    files = {}
    for f, addrs in sorted(by_file.items()):
        lo, hi = addrs[0], addrs[-1]
        # clusters this file's functions fall in
        cl = {cluster_of(a) for a in addrs}
        cl.discard(None)
        # which other files share those clusters
        neighbours = set()
        for i in cl:
            s, e = merged[i]
            for a in funcs:
                if s <= a <= e and a in addr_file and addr_file[a] != f:
                    neighbours.add(addr_file[a])
        anchors = [x for x in filenames if lo <= int(x["first"], 16) <= hi]
        anchors_here = [x for x in anchors if Path(f).name == x["name"]
                        or f.endswith("/" + x["name"])]
        # pool jumps inside the file: a later function whose lowest literal is below
        # the highest already seen (static initialisers, but also cross-unit pools)
        seen, last, jumps = set(), 0, 0
        for a in addrs:
            new = sorted(pooled.get(a, set()) - seen)
            if new:
                if last and new[0] < last:
                    jumps += 1
                last = max(last, new[-1] if new else last)
            seen |= pooled.get(a, set())
        files[f] = {
            "functions": len(addrs),
            "lo": f"{lo:#x}",
            "hi": f"{hi:#x}",
            "clusters": sorted(cl),
            "neighbour_files": sorted(neighbours),
            "anchors_inside": anchors,
            "anchors_own": anchors_here,
            "pool_jumps": jumps,
        }

    out = {"lo": f"{args.lo:#x}", "hi": f"{args.hi:#x}",
           "functions": len(funcs), "literals": len(users), "shared": len(shared),
           "clusters": [[f"{s:#x}", f"{e:#x}"] for s, e in merged],
           "filenames": filenames, "files": files}
    (REPO / args.out).write_text(json.dumps(out, indent=1))
    print(f"wrote {args.out}: {len(files)} source files")

    # summary
    unity = [f for f, v in files.items() if len(v["anchors_own"]) > 1]
    shared_tu = [f for f, v in files.items() if v["neighbour_files"]]
    print(f"unity builds (2+ own anchors): {len(unity)}")
    for f in unity[:20]:
        print("  ", f, [a["name"] for a in files[f]["anchors_own"]])
    print(f"files sharing a forced cluster with another file: {len(shared_tu)}")
    for f in shared_tu[:20]:
        print("  ", f, files[f]["neighbour_files"][:4])


if __name__ == "__main__":
    main()
