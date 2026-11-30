#!/usr/bin/env python3
"""What-if replay of b210's colouring for a captured snapshot under a renumbering of virtual registers.

`tools/ra_sim.py` replays the simplify order of a snapshot; this tool asks what the colours would be if some vregs had
other numbers (a declaration moved, a local hoisted), without compiling. The graph, degrees and spill scores stay as
captured, so it answers questions about *numbering*, not about liveness changes.

Model (docs/matching-levers.md F.10 refinement): repeated passes over the unpushed nodes in ascending (re)number; a node is
pushed when its current degree is below K; a pass that pushes nothing pushes the lowest `spill_score / current degree`
(ties: highest number). Colouring takes the reverse push order, lowest free colour, enabling the fallback registers
($s0.., $fp) one at a time when a node has none.

Usage:
  python tools/ra_whatif.py SNAP [--class gpr|fpr] [--key "51=66,62=50.5"] [--show 32,34,51]
  python tools/ra_whatif.py SNAP --trace 6 [--key ...]       # the last passes: current degree / physical neighbours / score
  python tools/ra_whatif.py SNAP --moves --want "34=s0,32=s1,51=s2" [--free 45,46,51,62]
        # every single renumbering of a --free vreg that raises the number of --want colours reached

SNAP is a snapshots directory (the last colour attempt of the class is used) or one `*-after_colorgraph_assignment.json`.
Read the PCode (`tools/regalloc_order.py --pcode`) to know which vreg is which variable. A renumbering is only a
proposal: a declared local's number follows its declaration, a temporary's follows the code that creates it; confirm with
`tools/probe_subs.py` / `tools/verify.py`.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys

GPR = {2: "v0", 3: "v1", 4: "a0", 5: "a1", 6: "a2", 7: "a3", 8: "t0", 9: "t1", 10: "t2", 11: "t3",
       12: "t4", 13: "t5", 14: "t6", 15: "t7", 24: "t8", 25: "t9", 16: "s0", 17: "s1", 18: "s2",
       19: "s3", 20: "s4", 21: "s5", 22: "s6", 23: "s7", 30: "fp"}
GPR_BY_NAME = {v: k for k, v in GPR.items()}


def load(path: str, cls: str):
    want = 0 if cls == "gpr" else 1
    best = path if os.path.isfile(path) else None
    if best is None:
        for f in sorted(glob.glob(os.path.join(path, "*-after_colorgraph_assignment.json"))):
            with open(f) as fh:
                if json.load(fh)["register_allocation"]["class"]["id"] == want:
                    best = f
    if best is None:
        sys.exit(f"no colour snapshot of class {cls} in {path}")
    with open(best) as fh:
        return json.load(fh)["register_allocation"], best


class Graph:
    def __init__(self, doc):
        self.nodes = {n["array_index"]: n for n in doc["nodes"]}
        self.phys = doc["class"]["physical_slots"]
        flags = {i: int(self.nodes[i]["flags_raw_u16"], 0) for i in self.nodes}
        self.act = {i for i in self.nodes if i >= self.phys and flags[i] & 2}
        self.nb = {i: {int(x.rsplit("-", 1)[1]) for x in self.nodes[i]["neighbors"]} for i in self.nodes}
        res = doc["resources"]
        self.mask0 = int(res["allocatable"]["ordinary_mask_recomputed_u32"], 0)
        self.fallback = list(res["fallback"]["physical_ids_i32"])
        self.cursor0 = int(res["fallback"]["cursor_start_u16"])
        self.k = bin(self.mask0).count("1") + len(self.fallback)
        self.score = {i: self.nodes[i]["spill_score_i32"] for i in self.act}
        self.precolour = {i: self.nodes[i]["assigned_color_i16"] for i in self.nodes if i < self.phys}
        self.captured = {i: self.nodes[i]["assigned_color_i16"] for i in self.nodes}

    def push_order(self, key, trace=None):
        num = {i: key.get(i, i) for i in self.act}
        cur = {i: sum(1 for j in self.nb[i] if j < self.phys or j in self.act) for i in self.act}
        rem, out = set(self.act), []

        def remove(i):
            out.append(i)
            rem.discard(i)
            for j in self.nb[i]:
                if j in rem:
                    cur[j] -= 1

        while rem:
            start = {i: cur[i] for i in rem}
            pushed = []
            for i in sorted(rem, key=lambda x: num[x]):
                if i in rem and cur[i] < self.k:
                    pushed.append((i, cur[i], False))
                    remove(i)
            if not pushed:
                i = min(rem, key=lambda x: (self.score[x] / cur[x], -num[x]))
                pushed.append((i, cur[i], True))
                remove(i)
            if trace is not None:
                trace.append((pushed, start))
        return out

    def colour(self, order):
        colours = dict(self.precolour)
        mask, cursor = self.mask0, self.cursor0
        for i in reversed(order):
            while True:
                avail = mask
                for j in self.nb[i]:
                    c = colours.get(j, -1)
                    if c is not None and c >= 0:
                        avail &= ~(1 << c)
                c = next((b for b in range(self.phys) if avail & (1 << b)), None)
                if c is not None:
                    colours[i] = c
                    break
                if cursor < len(self.fallback):
                    mask |= 1 << self.fallback[cursor]
                    cursor += 1
                    continue
                colours[i] = -1
                break
        return colours

    def run(self, key):
        order = self.push_order(key)
        return order, self.colour(order)


def parse_key(text: str) -> dict:
    key = {}
    for item in filter(None, text.split(",")):
        v, n = item.split("=")
        key[int(v.lstrip("v"))] = float(n)
    return key


def parse_want(text: str, cls: str) -> dict:
    want = {}
    for item in filter(None, text.split(",")):
        v, r = item.split("=")
        r = r.lstrip("$")
        want[int(v.lstrip("v"))] = (GPR_BY_NAME[r] if cls == "gpr" else int(r.lstrip("f")))
    return want


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("snap")
    ap.add_argument("--class", dest="cls", choices=["gpr", "fpr"], default="gpr")
    ap.add_argument("--key", default="", help="vreg=new_number,... (fractions allowed)")
    ap.add_argument("--show", default="", help="vregs to print (default: the call-crossing ones)")
    ap.add_argument("--trace", type=int, default=0, help="print the last N simplify passes")
    ap.add_argument("--moves", action="store_true", help="search single renumberings of --free toward --want")
    ap.add_argument("--want", default="", help="target colours, vreg=reg,... (s0, fp, f31)")
    ap.add_argument("--free", default="", help="vregs --moves may renumber (default: every --want vreg)")
    a = ap.parse_args()
    doc, path = load(a.snap, a.cls)
    g = Graph(doc)
    name = (lambda c: GPR.get(c, str(c))) if a.cls == "gpr" else (lambda c: f"f{c}")
    base_order, base_col = g.run({})
    ok = all(base_col.get(i) == g.captured.get(i) for i in g.act if g.captured.get(i, -1) >= 0)
    print(f"{os.path.basename(path)}: {len(g.act)} nodes, K={g.k}, identity replay "
          f"{'reproduces' if ok else 'DIFFERS from'} the captured colours")
    key = parse_key(a.key)
    order, col = g.run(key)
    if a.trace:
        trace = []
        g.push_order(key, trace)
        for p, (pushed, start) in enumerate(trace[-a.trace:]):
            print("pass:", " ".join(f"v{i}(d{d}{'*' if s else ''})" for i, d, s in pushed))
            print("   unpushed at start:", " ".join(
                f"v{i}:d{start[i]}/ph{sum(1 for j in g.nb[i] if j < g.phys)}/s{g.score[i]}" for i in sorted(start)))
    if a.moves:
        want = parse_want(a.want, a.cls)
        free = [int(x) for x in a.free.split(",") if x] or list(want)

        def hits(colours):
            return sum(1 for v, c in want.items() if colours.get(v) == c)

        base = hits(col)
        print(f"--want reached: {base}/{len(want)} with --key")
        numbers = sorted(set(float(i) for i in g.act))
        found = []
        for v in free:
            for p in [n - 0.5 for n in numbers] + [numbers[-1] + 1]:
                if abs(p - key.get(v, v)) < 1:
                    continue
                trial = dict(key)
                trial[v] = p
                h = hits(g.run(trial)[1])
                if h > base:
                    found.append((h, v, p))
        runs = []  # collapse consecutive positions of one vreg with the same score into a range
        for h, v, p in sorted(found, key=lambda x: (-x[0], x[1], x[2])):
            if runs and runs[-1][0] == h and runs[-1][1] == v and p - runs[-1][3] <= 1.0:
                runs[-1][3] = p
            else:
                runs.append([h, v, p, p])
        for h, v, lo, hi in runs[:40]:
            span = f"{lo}" if lo == hi else f"{lo} .. {hi}"
            print(f"  {h}/{len(want)}  v{v} -> {span}")
        if not found:
            print("  no single renumbering improves")
        return 0
    show = [int(x.lstrip("v")) for x in a.show.split(",") if x] or [i for i in order if len(g.nb[i]) >= 26]
    for i in show:
        pos = order.index(i) if i in order else -1
        print(f"  v{i:<4d} push {pos:4d} deg {len(g.nb[i]):4d} score {g.score.get(i, 0):4d}  "
              f"{name(base_col.get(i, -1))} -> {name(col.get(i, -1))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
