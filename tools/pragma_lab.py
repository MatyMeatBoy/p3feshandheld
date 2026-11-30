#!/usr/bin/env python3
"""Check the b210 pragma model of tools/pragma_sim.py / pragma_scope.py against the real compiler on a micro file.

One probe function (a loop with an invariant `k * m`, which `opt_loop_invariants on` hoists) is compiled under random sequences of
`push` / `pop` / `opt_loop_invariants on|off|reset` / `optimization_level N|reset`, and each copy is classified as compiled with the
knob on or off. The same sequences run through the model:

  * `on` / `off` push the knob's previous value on a stack of its own, `reset` pops it (empty: the level's default);
  * `#pragma push` / `pop` save and restore the knob values and the optimisation level, NOT those stacks;
  * `optimization_level N` (and `optimization_level reset`, which re-applies the popped level, 2 when none) sets every knob to that
    level's defaults and leaves the stacks alone; levels have a stack of their own.

usage: python tools/pragma_lab.py [--seed N] [--count N]      exit status 1 on any disagreement (needs the compiler of the gate)
"""
from __future__ import annotations

import argparse
import random
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lever_lib as L  # noqa: E402

BODY = """
int NAME(int* p, int n, int k, int m)
{
    int i;
    for (i = 0; i < n; i++) {
        p[i] = k * m + arr[3] + (k << 2);
    }
    return n;
}
"""
HOST = L.REPO / "src" / "Kosaka" / "k_support.c"


def compile_copies(tokens):
    """Compile TOKENS (pragma lines, 'F' = one copy of the probe) -> [instruction tuple per copy]."""
    out, names = ["int arr[64];"], []
    for t in tokens:
        if t == "F":
            names.append(f"t{len(names)}")
            out.append(BODY.replace("NAME", names[-1]))
        else:
            out.append("#pragma " + t)
    env = L.Env.get()
    with tempfile.TemporaryDirectory(prefix="plab_") as td:
        obj, log = L.compile_text(HOST, "\n".join(out) + "\n", env.cfg, td)
        if obj is None:
            raise SystemExit("compile error: " + "; ".join(x for x in log.split("\n") if x.startswith("#"))[:300])
        return [tuple(L.decode(obj.function(n)[0], 0)) for n in names]


def model(tokens):
    """-> 'on'/'off' per F at level 2, 'skip' at another level (the probe differs there for other knobs)."""
    val, stack, saved, level, levels, out = "off", [], [], 2, [], []
    for t in tokens:
        if t == "F":
            out.append(val if level == 2 else "skip")
        elif t == "push":
            saved.append((val, level))
        elif t == "pop":
            val, level = saved.pop()
        elif t in ("on", "off"):
            stack.append(val)
            val = t
        elif t == "reset":
            val = stack.pop() if stack else "off"
        elif t.startswith("level "):
            arg = t.split()[1]
            if arg == "reset":
                level = levels.pop() if levels else 2
            else:
                levels.append(level)
                level = int(arg)
            val = "off"
    return out


def real(tokens, ref_on, ref_off):
    pragmas = []
    for t in tokens:
        if t in ("F", "push", "pop"):
            pragmas.append(t)
        elif t.startswith("level "):
            pragmas.append("optimization_level " + t.split()[1])
        else:
            pragmas.append(f"opt_loop_invariants {t}")
    sig = compile_copies(pragmas)
    out = []
    for s in sig:
        out.append("on" if s == ref_on else "off" if s == ref_off else "skip")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--count", type=int, default=150)
    args = ap.parse_args()
    ref_off = compile_copies(["opt_loop_invariants off", "F"])[0]
    ref_on = compile_copies(["opt_loop_invariants on", "F"])[0]
    if ref_on == ref_off:
        raise SystemExit("the probe does not tell opt_loop_invariants on from off")
    rng, bad = random.Random(args.seed), 0
    for _ in range(args.count):
        toks, depth = [], 0
        for _ in range(rng.randint(5, 10)):
            c = rng.choice(["push", "pop", "on", "off", "reset", "F", "F", "level 2", "level 2", "level reset", "level 0", "level 1"])
            if c == "pop" and depth == 0:
                c = "push"
            depth += (c == "push") - (c == "pop")
            toks.append(c)
        toks.append("F")
        want, got = model(toks), real(toks, ref_on, ref_off)
        # inside another level the copy is neither reference: only compare the level-2 copies
        if [w for w in want if w != "skip"] != [g for g, w in zip(got, want) if w != "skip"]:
            bad += 1
            print("DISAGREE", " ; ".join(toks), "\n  model", want, "\n  real ", got)
    print(f"pragma lab: {args.count} random sequences, {bad} disagreement(s) between the model and the compiler")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
