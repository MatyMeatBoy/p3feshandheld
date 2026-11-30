#!/usr/bin/env python3
"""Replay b210's simplify order for a register-allocation snapshot and compare it with what the compiler did.

Model (measured on a 278-node function, replays it exactly; docs/matching-levers.md F.10):
  * K = number of colours the class can use (ordinary mask + fallback registers; 25 for the GPRs);
  * repeated passes over the not yet pushed nodes in ascending virtual-register number; a node is pushed when
    its CURRENT degree (physical neighbours always count, virtual ones only while unpushed) is below K, and every
    push lowers its neighbours' degrees at once, so a later node of the same pass can qualify;
  * a pass that pushes nothing pushes the node with the lowest `spill_score / current degree` (ties: the highest
    vreg number);
  * colouring takes the nodes in the reverse of the push order and gives each the lowest free colour, so the
    LAST node pushed is coloured first (`$s0` for a call-crossing GPR).

Input is a `*-after_colorgraph_assignment.json` snapshot written by tools/regalloc_order.py (or tools/rareduce.py),
or the snapshots directory (the last colour attempt of the chosen class is used). Output: the push order with
degree, spill score, owner flag and assigned register, and whether the model reproduces it.

Usage:
  python tools/ra_sim.py SNAPSHOT.json|SNAPSHOT_DIR [--class gpr|fpr] [--nodes 47,48,82] [--all] [--debugger DIR]
  python tools/ra_sim.py "<debugger>/build/regalloc-order-<tag>/variants/<tag>/snapshots" --class fpr --nodes 40,41

--nodes prints just those vregs (push position, degree, colour) so a source change can be reasoned about:
a value must be numbered above the nodes whose removal frees it, or colour later than it.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import subprocess
import sys
from pathlib import Path

DEFAULT_DEBUGGER = Path(__file__).resolve().parents[2] / "mwccps2-debugger"   # a sibling checkout; P3_MWCC_DEBUGGER overrides
GPR_NAMES = {2: "v0", 3: "v1", 4: "a0", 5: "a1", 6: "a2", 7: "a3", 8: "t0", 9: "t1", 10: "t2", 11: "t3",
             12: "t4", 13: "t5", 14: "t6", 15: "t7", 24: "t8", 25: "t9", 16: "s0", 17: "s1", 18: "s2",
             19: "s3", 20: "s4", 21: "s5", 22: "s6", 23: "s7", 30: "s8"}


def find_snapshot(path: Path, want: int) -> Path:
    if path.is_file():
        return path
    best = None
    for f in sorted(glob.glob(str(path / "*-after_colorgraph_assignment.json"))):
        doc = json.loads(Path(f).read_text())["register_allocation"]
        if doc["class"]["id"] == want:
            best = Path(f)
    if best is None:
        sys.exit(f"no colour snapshot of class {want} in {path}")
    return best


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("snapshot", type=Path)
    ap.add_argument("--class", dest="cls", choices=["gpr", "fpr"], default="gpr")
    ap.add_argument("--nodes", default="", help="comma separated vreg numbers to print")
    ap.add_argument("--all", action="store_true", help="print every pushed node, not only the persistent ones")
    ap.add_argument("--debugger", type=Path, default=Path(os.environ.get("P3_MWCC_DEBUGGER", DEFAULT_DEBUGGER)))
    args = ap.parse_args()
    snap = find_snapshot(args.snapshot, 0 if args.cls == "gpr" else 1)
    doc = json.loads(snap.read_text())["register_allocation"]
    nodes = {n["array_index"]: n for n in doc["nodes"]}
    proc = subprocess.run([sys.executable, str(args.debugger / "decomp" / "register_allocation.py"), str(snap),
                           "--allow-mismatch"], capture_output=True, text=True)
    rep = json.loads(proc.stdout)
    order = [int(n.rsplit("-", 1)[1]) for n in rep["replay"]["work_list_order"]]
    colour = {int(a["id"].rsplit("-", 1)[1]): a["assigned_color_i16"] for a in rep["assignments"]}
    res = doc["resources"]
    k = bin(int(res["allocatable"]["ordinary_mask_recomputed_u32"], 0)).count("1") + \
        len(res["fallback"]["physical_ids_i32"])
    flags = lambda i: int(nodes[i]["flags_raw_u16"], 0)
    name = (lambda c: GPR_NAMES.get(c, c)) if args.cls == "gpr" else (lambda c: f"f{c}")
    push = list(reversed(order))
    act = {i for i in nodes if i >= doc["class"]["physical_slots"] and flags(i) & 2}
    nb = {i: {int(x.rsplit("-", 1)[1]) for x in nodes[i]["neighbors"]} for i in nodes}
    phys = doc["class"]["physical_slots"]
    cur = {i: sum(1 for j in nb[i] if j < phys or j in act) for i in act}
    rem, out = set(act), []

    def remove(i: int) -> None:
        out.append(i)
        rem.discard(i)
        for j in nb[i]:
            if j in rem:
                cur[j] -= 1

    while rem:
        pushed = False
        for i in sorted(rem):
            if i in rem and cur[i] < k:
                remove(i)
                pushed = True
        if not pushed:
            remove(min(rem, key=lambda i: (nodes[i]["spill_score_i32"] / cur[i], -i)))
    print(f"snapshot {snap.name}: class {doc['class']['label']}, {len(act)} simplified nodes, K={k}, "
          f"model {'MATCHES' if out == push else 'DIFFERS from'} the compiler's push order")
    if out != push:
        d = next(a for a in range(min(len(out), len(push))) if out[a] != push[a])
        print(f"  first difference at push {d}: model {out[d:d + 6]} compiler {push[d:d + 6]}")
    want = {int(x) for x in args.nodes.split(",") if x}
    print("push order: vreg  degree  spill_score  flags  colour   (the last pushed node is coloured first)")
    for pos, i in enumerate(push):
        n = nodes[i]
        if want and i not in want:
            continue
        if not want and not args.all and len(n["neighbors"]) < 20:
            continue
        print(f"  {pos:4d}  v{i:<4d} {len(n['neighbors']):4d} {n['spill_score_i32']:5d}  {n['flags_raw_u16']}  "
              f"${name(colour.get(i, -1))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
