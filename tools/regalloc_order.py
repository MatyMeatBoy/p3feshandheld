#!/usr/bin/env python3
"""Print the b210 register-colouring order of a reduced C function, per variant.

Wraps the mwccps2-debugger experiment runner (https://github.com/Raikaru/mwccps2-debugger,
`mwccps2_experiment.py`) and its colorgraph replay (`decomp/register_allocation.py`): it compiles each
source file with the exact b210 compiler under GDB, captures the allocator state after `colorgraph`, and
prints, for the general-purpose class,

  * the colouring order (first coloured first) with each virtual register's physical register, and
  * a table of the call-crossing ("persistent") nodes: virtual number, interference degree, spill score,
    the owner flag (0x42 = declared local with an owner, 0x02 = frontend/codegen temporary) and register.

The model these numbers support is written up in docs/matching-levers.md F.10: persistent nodes are
pushed on the simplify stack in ascending virtual-register number after the lowest-score spill picks, and
coloured in the reverse order, so the highest virtual number gets $s0.

Usage:
  python tools/regalloc_order.py FUNC a.c [b.c ...] [--pcode] [--debugger DIR] [--flags "-O2"]

  * Every file must define FUNC with the same signature (the runner enforces it) and be standalone: copy the
    typedefs and extern prototypes the function needs (a reduced unit compiles in seconds; a whole P3 unit
    under GDB takes about a minute).
  * `--debugger DIR` (or env P3_MWCC_DEBUGGER) is the mwccps2-debugger checkout. The compiler is taken from
    tools/verify_config.local.json ("mwcc") unless P3_MWCC is set.
  * Snapshots are written under DIR/build/regalloc-order-<name>/ (ignored by that repository).

Read the PCode listing (`--pcode`) to see which virtual register is which value: `dmove rN, r2` after a call
is a declared local, `lw`/`addu` results are temporaries numbered in the order the C source creates them.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DEFAULT_DEBUGGER = Path(__file__).resolve().parents[2] / "mwccps2-debugger"   # a sibling checkout; P3_MWCC_DEBUGGER overrides
NAMES = {2: "v0", 3: "v1", 4: "a0", 5: "a1", 6: "a2", 7: "a3", 8: "t0", 9: "t1", 10: "t2", 11: "t3", 12: "t4",
         13: "t5", 14: "t6", 15: "t7", 24: "t8", 25: "t9", 16: "s0", 17: "s1", 18: "s2", 19: "s3", 20: "s4",
         21: "s5", 22: "s6", 23: "s7", 30: "s8"}


def compiler_path() -> str:
    if os.environ.get("P3_MWCC"):
        return os.environ["P3_MWCC"]
    cfg = json.loads((REPO / "tools" / "verify_config.local.json").read_text())
    return cfg["mwcc"]


def run_experiment(debugger: Path, tag: str, func: str, sources: list[Path], flags: list[str]) -> Path:
    exp = REPO / "build" / "regalloc_order" / tag
    if exp.exists():
        shutil.rmtree(exp)
    exp.mkdir(parents=True)
    variants = []
    for src in sources:
        name = re.sub(r"\W", "_", src.stem)
        shutil.copyfile(src, exp / f"{name}.c")
        variants.append({"name": name, "source": f"{name}.c", "function": func, "intent": name})
    (exp / "experiment.json").write_text(json.dumps(
        {"schema_version": 1, "name": tag, "question": tag, "compiler_flags": flags, "variants": variants}))
    out = debugger / "build" / f"regalloc-order-{tag}"
    if out.exists():
        shutil.rmtree(out)
    proc = subprocess.run([sys.executable, str(debugger / "mwccps2_experiment.py"), str(exp), "--compiler",
                           compiler_path(), "--output", str(out)], cwd=debugger, capture_output=True, text=True)
    if proc.returncode:
        sys.exit(proc.stdout[-3000:] + proc.stderr[-3000:])
    return out


def replay(debugger: Path, col: Path) -> dict:
    proc = subprocess.run([sys.executable, str(debugger / "decomp" / "register_allocation.py"), str(col),
                           "--allow-mismatch"], capture_output=True, text=True)
    return json.loads(proc.stdout)


def report(debugger: Path, snaps: Path, pcode: bool) -> None:
    for col in sorted(snaps.glob("*-after_colorgraph_assignment.json")):
        doc = json.loads(col.read_text())["register_allocation"]
        if doc["class"]["id"] != 0:
            continue
        seq = int(col.name[:6])
        rep = replay(debugger, col)
        order = rep["replay"]["work_list_order"]
        colour = {a["id"]: a["assigned_color_i16"] for a in rep["assignments"]}
        if pcode:
            pre = snaps / f"{seq - 1:06d}-before_register_allocation.pcode.txt"
            for line in pre.read_text().splitlines():
                if line.strip() and not re.search(r": jalr? ", line):
                    print(re.sub(r"  ; flags.*", "", line)[:150])
        persistent = []
        for node in doc["nodes"]:
            if node["array_index"] >= 32 and len(node["neighbors"]) >= 20:
                nid = node["id"]
                persistent.append((order.index(nid) if nid in order else 999, node["array_index"],
                                   len(node["neighbors"]), node["spill_score_i32"], node["flags_raw_u16"],
                                   NAMES.get(colour.get(nid), colour.get(nid))))
        persistent.sort()
        print(f"  [{seq}] persistent nodes, first coloured first: "
              + " | ".join(f"v{v} deg{d} score{s} flag{f} ${r}" for _, v, d, s, f, r in persistent))
        print("       full order: " + " ".join(
            f"v{int(n.rsplit('-', 1)[1])}=${NAMES.get(colour.get(n), colour.get(n))}" for n in order[:20]))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("function")
    ap.add_argument("sources", nargs="+", type=Path)
    ap.add_argument("--pcode", action="store_true")
    ap.add_argument("--debugger", type=Path, default=Path(os.environ.get("P3_MWCC_DEBUGGER", DEFAULT_DEBUGGER)))
    ap.add_argument("--flags", default="-O2")
    ap.add_argument("--tag", default=None)
    args = ap.parse_args()
    tag = args.tag or re.sub(r"\W", "_", args.function)
    out = run_experiment(args.debugger, tag, args.function, [s.resolve() for s in args.sources], args.flags.split())
    for variant in sorted((out / "variants").iterdir()):
        print("==", variant.name)
        report(args.debugger, variant / "snapshots", args.pcode)
    return 0


if __name__ == "__main__":
    sys.exit(main())
