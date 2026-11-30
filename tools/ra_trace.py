#!/usr/bin/env python3
"""Trace the simplify model of tools/ra_sim.py pass by pass for chosen virtual registers.

For each pass it prints which of the chosen nodes were pushed, their current degree, and, whenever a pass pushed nothing
(a spill pick), the ratio `spill_score / current degree` of every chosen node still unpushed, so a source change can be
reasoned about: which node becomes the pick, which node waits on which neighbours.

Usage:
  python tools/ra_trace.py SNAPSHOT.json|SNAPSHOT_DIR --nodes 32,33,34,35,36,37,38 [--class gpr|fpr] [--debugger DIR]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ra_sim  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("snapshot", type=Path)
    ap.add_argument("--class", dest="cls", choices=["gpr", "fpr"], default="gpr")
    ap.add_argument("--nodes", required=True)
    ap.add_argument("--debugger", type=Path,
                    default=Path(os.environ.get("P3_MWCC_DEBUGGER", ra_sim.DEFAULT_DEBUGGER)))
    args = ap.parse_args()
    snap = ra_sim.find_snapshot(args.snapshot, 0 if args.cls == "gpr" else 1)
    doc = json.loads(snap.read_text())["register_allocation"]
    nodes = {n["array_index"]: n for n in doc["nodes"]}
    res = doc["resources"]
    k = bin(int(res["allocatable"]["ordinary_mask_recomputed_u32"], 0)).count("1") + \
        len(res["fallback"]["physical_ids_i32"])
    flags = lambda i: int(nodes[i]["flags_raw_u16"], 0)
    phys = doc["class"]["physical_slots"]
    act = {i for i in nodes if i >= phys and flags(i) & 2}
    nb = {i: {int(x.rsplit("-", 1)[1]) for x in nodes[i]["neighbors"]} for i in nodes}
    cur = {i: sum(1 for j in nb[i] if j < phys or j in act) for i in act}
    want = {int(x) for x in args.nodes.split(",") if x}
    rem = set(act)
    npass = 0
    order = []

    def remove(i: int) -> None:
        order.append(i)
        rem.discard(i)
        for j in nb[i]:
            if j in rem:
                cur[j] -= 1

    print(f"K={k}; chosen nodes: initial degree (score) "
          + " ".join(f"v{i}={cur[i]}({nodes[i]['spill_score_i32']})" for i in sorted(want) if i in cur))
    while rem:
        npass += 1
        pushed = []
        for i in sorted(rem):
            if i in rem and cur[i] < k:
                remove(i)
                pushed.append(i)
        if pushed:
            hit = [i for i in pushed if i in want]
            if hit:
                print(f"pass {npass}: pushed {len(pushed)} nodes; chosen: "
                      + " ".join(f"v{i}" for i in hit)
                      + f"; remaining chosen cur: "
                      + " ".join(f"v{i}={cur[i]}" for i in sorted(want & rem)))
            continue
        pick = min(rem, key=lambda i: (nodes[i]["spill_score_i32"] / cur[i], -i))
        cand = " ".join(f"v{i}:{nodes[i]['spill_score_i32']}/{cur[i]}={nodes[i]['spill_score_i32'] / cur[i]:.3f}"
                        for i in sorted(want & rem))
        left = sorted(rem)
        print(f"pass {npass}: SPILL PICK v{pick} ({len(rem)} left: {left[:14]}{'...' if len(left) > 14 else ''}); "
              f"chosen: {cand}")
        remove(pick)
    print("push order of chosen:", " ".join(f"v{i}" for i in order if i in want))
    return 0


if __name__ == "__main__":
    sys.exit(main())
