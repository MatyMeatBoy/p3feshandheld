#!/usr/bin/env python3
"""Sweep scoped b210 pragmas on one function and report nd for each.

For every pragma (and, with --pairs, every pair of different knobs) the function's
definition is wrapped in `#pragma push` / `<pragma>` / ... / `#pragma pop` inside a
scratch copy of the real translation unit (the tracked file is never written),
compiled with the project flags and scored like tools/verify.py, plus the
instruction-aligned edit count and instruction counts. b210 reads pragma state at
the function's opening brace, so the wrap changes only this function. The
`baseline` row is the file as it stands.

Usage:
  python tools/pragma_sweep.py src/Event/Fcl/fclShopMisc.c FUN_00401170
  python tools/pragma_sweep.py FILE FUNC --pairs            # + every pair of different knobs
  python tools/pragma_sweep.py FILE FUNC --levels           # + optimization_level 1/3/4 (they can reset other knobs)
  python tools/pragma_sweep.py FILE FUNC --extra            # + tailcall, opt_rotateloops, opt_repositioncode, opt_foldconstants
  python tools/pragma_sweep.py FILE FUNC --knob 'opt_dead_code off'   # add a knob (repeatable); --only to use just these
  options: --jobs 4  --batch 16  --json out.json  --include-schedule

Read the table with docs/matching-levers.md section J in hand:
* A knob matters only when nd or edits fall and the instruction counts stay near
  retail's. A pragma on a body whose count is more than ~3% off retail's is
  meaningless; fix the structure first (the tool warns).
* Ties are information: record them. Wins are often two pragmas deep, so when a
  single only moves the first diff, re-run with that pragma in the file.
* `opt_common_subs off`, `optimization_level 0/1`, `schedule off` and
  `opt_rebuildconditionals` are lint-error H003 in P3 without a real `measured:`
  comment; `schedule on` is BANNED in game units (retail game code has no filled
  delay slots). The sweep reports them but flags them.
* A knob that is already in force at the marker (printed first) is skipped when the
  sweep would set the same value.
* Unknown pragma names are silently ignored by b210; the tool checks each spelling
  with `#pragma warn_illpragma on` first and drops any that are illegal.
"""
from __future__ import annotations

import argparse
import itertools
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lever_lib as L  # noqa: E402

DEFAULT_KNOBS = [
    ("opt_loop_invariants", "on"),
    ("opt_propagation", "off"),
    ("opt_common_subs", "off"),
    ("opt_lifetimes", "on"),
    ("opt_dead_assignments", "off"),
    ("opt_pulloutconstants", "off"),
    ("peephole", "off"),
    ("no_branch_likely", "on"),
    ("opt_strength_reduction", "off"),
    ("opt_unroll_loops", "off"),
]
EXTRA_KNOBS = [("tailcall", "on"), ("opt_rotateloops", "on"), ("opt_repositioncode", "on"),
               ("opt_foldconstants", "off")]
LEVEL_KNOBS = [("optimization_level", "1"), ("optimization_level", "3"), ("optimization_level", "4")]
SCHEDULE_KNOB = ("schedule", "on")

LINT_H003 = {("opt_common_subs", "off"), ("optimization_level", "0"), ("optimization_level", "1"),
             ("schedule", "off"), ("opt_rebuildconditionals", "on"), ("opt_rebuildconditionals", "off")}

PRAGMA = re.compile(r"^\s*#\s*pragma\s+(\w+)\s*(.*?)\s*$")


def pragmas_in_force(site):
    """Pragma state at the function's header, from push/pop/reset in the file text above it."""
    state, stack = {}, []
    code = L.verify.sanitize_c_lines(site.lines[:site.start])
    for line in code:
        m = PRAGMA.match(line)
        if not m:
            continue
        name, arg = m.group(1), m.group(2)
        if name == "alias":  # inert in b210 (docs/matching-levers.md 0.2); not codegen state
            continue
        if name == "push":
            stack.append(dict(state))
        elif name == "pop":
            state = stack.pop() if stack else state
        elif name == "reset" or arg == "reset":
            state.pop(name if name != "reset" else arg, None)
        elif arg:
            state[name] = arg
    return state


def legal_knobs(knobs, env):
    """Drop knobs the compiler reports as `illegal #pragma` (it ignores them silently otherwise)."""
    with tempfile.TemporaryDirectory(prefix="p3pragma_") as td:
        src = Path(td) / "probe.c"
        lines = ["#pragma warn_illpragma on"] + [f"#pragma {n} {v}" for n, v in knobs] + ["int f(int a){return a+1;}"]
        src.write_text("\n".join(lines) + "\n")
        proc = subprocess.run([env.cfg["mwcc"], "-O2", "-c", str(src), "-o", str(Path(td) / "p.o")],
                              cwd=td, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    bad = set()
    out = proc.stdout.splitlines()
    for i, line in enumerate(out):
        m = re.match(r"#\s+(\d+):\s*#pragma", line)
        if m and any("illegal #pragma" in x for x in out[i:i + 3]):
            bad.add(int(m.group(1)) - 2)  # 1-based line, minus the warn_illpragma line
    return [k for i, k in enumerate(knobs) if i not in bad], [knobs[i] for i in sorted(bad) if i < len(knobs)]


def label_of(combo):
    return "+".join(f"{n}={v}" for n, v in combo)


def wrap(region, combo):
    pragmas = "\n".join(f"#pragma {n} {v}" for n, v in combo)
    return f"#pragma push\n{pragmas}\n{region}\n#pragma pop"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file")
    ap.add_argument("function")
    ap.add_argument("--pairs", action="store_true")
    ap.add_argument("--levels", action="store_true")
    ap.add_argument("--extra", action="store_true")
    ap.add_argument("--include-schedule", action="store_true")
    ap.add_argument("--knob", action="append", default=[], metavar="'NAME VALUE'")
    ap.add_argument("--only", action="store_true", help="use only the --knob values")
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--batch", type=int, default=0)
    ap.add_argument("--json")
    args = ap.parse_args()

    env = L.Env.get()
    site = L.find_function(args.file, args.function)
    knobs = [] if args.only else list(DEFAULT_KNOBS)
    if args.extra and not args.only:
        knobs += EXTRA_KNOBS
    if args.levels and not args.only:
        knobs += LEVEL_KNOBS
    if args.include_schedule and not args.only:
        knobs.append(SCHEDULE_KNOB)
    for spec in args.knob:
        parts = spec.split()
        if len(parts) != 2:
            L.die(f"--knob needs 'NAME VALUE': {spec!r}")
        knobs.append((parts[0], parts[1]))
    knobs, dropped = legal_knobs(knobs, env)
    for n, v in dropped:
        print(f"note: `#pragma {n} {v}` is not a legal b210 pragma; dropped", file=sys.stderr)

    force = pragmas_in_force(site)
    print(f"{args.function} @ {site.addr:#010x}: pragmas in force at the marker: "
          + (", ".join(f"{k} {v}" for k, v in sorted(force.items())) or "none (file baseline)"))
    live = [k for k in knobs if force.get(k[0]) != k[1]]
    for n, v in knobs:
        if force.get(n) == v:
            print(f"note: `{n} {v}` already in force; skipped")

    cands = {"baseline": site.region}
    combos = [(k,) for k in live]
    if args.pairs:
        combos += [(a, b) for a, b in itertools.combinations(live, 2) if a[0] != b[0]]
    for combo in combos:
        cands[label_of(combo)] = wrap(site.region, combo)

    results = L.score_candidates(site, cands, jobs=args.jobs, batch=args.batch)
    base = results["baseline"]
    print(f"{len(cands) - 1} pragma combination(s) swept, {'batch ' + str(args.batch) if args.batch > 1 else 'isolated'}\n")
    print(L.format_table(results))

    if not base.get("error"):
        lo, hi = base["retail_insns"] * 0.97, base["retail_insns"] * 1.03
        if not lo - 2 <= base["obj_insns"] <= hi + 2:
            print(f"\nWARNING: baseline has {base['obj_insns']} instructions vs retail {base['retail_insns']} "
                  f"(outside ~3%): fix the structure before trusting any pragma result.")
        wins = [(k, v) for k, v in results.items()
                if k != "baseline" and not v.get("error") and (v["nd"], v["edits"]) < (base["nd"], base["edits"])]
        ties = sum(1 for k, v in results.items()
                   if k != "baseline" and not v.get("error") and (v["nd"], v["edits"]) == (base["nd"], base["edits"]))
        print(f"\n{len(wins)} better than baseline, {ties} tie, "
              f"{sum(1 for k, v in results.items() if k != 'baseline' and v.get('error'))} did not compile")
        flagged = [k for k, _ in wins if any(tuple(p.split("=")) in LINT_H003 for p in k.split("+"))
                   or "schedule=on" in k]
        for k in flagged:
            print(f"flag: `{k}` includes a lint-H003 knob or `schedule on`; needs the evidence in "
                  f"docs/matching-levers.md sections J and K.1 before it can land")
    if args.json:
        Path(args.json).write_text(json.dumps(results, indent=1))


if __name__ == "__main__":
    main()
