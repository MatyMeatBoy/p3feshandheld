#!/usr/bin/env python3
"""Check on the real compiler that b210 does not thread jumps through a test.

b210 chains a branch to an unconditional branch (matching-levers C.5) and nothing more. A jump-threading compiler turns "assign a constant in an arm, test it at the join" into a direct branch from the arm to
the test's target and drops the store. b210 does not: the store and the test stay, also for the result of an inline
function with early returns (the `return 1` is materialised and tested at the call) and for a `break` followed by a
re-test of the loop condition (the break lands on a recomputed compare). So a direct jump in retail (a branch from
inside one region straight into another) is a jump the source wrote, and no structured spelling reproduces it.

Each probe is a pair: the structured form and the same flow written with the direct jump. The lab compiles both with the
flags of src/Kosaka/Field/k_event.c and fails when a structured form is not longer than its twin, i.e. when the compiler
threaded it. Recorded for K_FldEvent_UpdateFldEventTask (0x001C8620): the attack test's jump into the swing
(0x001C8DCC -> 0x001CA5A8) and the required-flag loop's exits (0x001C9DD8, 0x001C9DF0 -> 0x001CA404).

usage: python tools/jump_thread_lab.py [--dump]      exit status 1 on any disagreement (needs the compiler of the gate)
"""
from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lever_lib as L  # noqa: E402

HOST = L.REPO / "src" / "Kosaka" / "Field" / "k_event.c"

PRELUDE = """
typedef int s32;
typedef unsigned int u32;
typedef unsigned short u16;
typedef struct Work { s32 state; void* target; s32 prompt; } Work;
extern u16 pad;
extern s32 check1(void);
extern s32 check2(void);
extern s32 getFlag(s32 id);
extern void handled(Work* work);
extern void swing(Work* work);
extern void rest(Work* work);
"""

# name -> (what the structured form is, structured body, direct-jump body). Every function is `void NAME(Work* work, s32 state)`
# with a pending flag zeroed at the top and the flow inside one case of a switch, as in the field event task.
SHELL = """
%(helpers)s
void %(name)s(Work* work, s32 state)
{
    s32 pending = 0;
    s32 now;
    s32 ids[3];
    u32 i;
    u32 count;

    handled(work);
    switch (state) {
    case 0:
        handled(work);
        break;
    case 1:
%(body)s
        break;
    case 2:
        check1();
        break;
    case 3:
        check2();
        break;
    case 4:
        check2();
        check1();
        break;
    }
    handled(work);
}
"""

CHECKS = """
            if (check1() == 1) {
                handled(work);
                break;
            }
            if (check2() == 1) {
                handled(work);
                break;
            }
            if (pending != 1) {
                break;
            }
"""

PROBES = {
    # a state value assigned per arm and tested at the join
    "state": ("", """
        if (pad & 0x40) {
            if (work->target != 0) {
                pending = 2;
            } else {
                pending = 1;
            }
        }
        if (pending != 2) {""" + CHECKS + """
        }
        swing(work);
""", """
        if (pad & 0x40) {
            if (work->target != 0) {
                goto into;
            }
            pending = 1;
        }
        {""" + CHECKS + """
        }
into:
        swing(work);
"""),
    # a flag of the block, set in one arm
    "flag": ("", """
        now = 0;
        if (pad & 0x40) {
            if (work->target != 0) {
                now = 1;
            } else {
                pending = 1;
            }
        }
        if (now == 0) {""" + CHECKS + """
        }
        swing(work);
""", None),
    # an inline predicate with an early return
    "inline": ("""
static inline s32 %(name)s_keepsPress(Work* work, s32* pending)
{
    if (pad & 0x40) {
        if (work->target != 0) {
            return 0;
        }
        *pending = 1;
    }
    return 1;
}
""", """
        if (%(name)s_keepsPress(work, &pending) != 0) {""" + CHECKS + """
        }
        swing(work);
""", None),
    # a second test of the condition that guards the block
    "retest": ("", """
        if (!(pad & 0x40) || work->target == 0) {
            if (pad & 0x40) {
                pending = 1;
            }""" + CHECKS + """
        }
        swing(work);
""", None),
    # a loop left by break, then the loop test again
    "loopbreak": ("", """
        count = work->prompt;
        for (i = 0; i < count; i++) {
            if (getFlag(ids[i]) == 0) {
                break;
            }
        }
        if (i < count) {
            swing(work);
            break;
        }
        rest(work);
""", """
        count = work->prompt;
        for (i = 0; i < count; i++) {
            if (getFlag(ids[i]) == 0) {
                goto out;
            }
        }
        if (i < count) {
            goto out;
        }
        rest(work);
        break;
out:
        swing(work);
"""),
}


def build():
    """-> (source text, {probe: (structured function, direct function)})."""
    parts, names = [PRELUDE], {}
    direct_of = {}
    for probe, (helpers, structured, direct) in PROBES.items():
        if direct is not None:
            direct_of[probe] = "direct_" + probe
            parts.append(SHELL % dict(helpers="", name=direct_of[probe], body=direct))
    for probe, (helpers, structured, direct) in PROBES.items():
        name = "structured_" + probe
        parts.append(SHELL % dict(helpers=helpers % dict(name=name), name=name, body=structured % dict(name=name)))
        # the three attack-test forms share the direct twin of "state"
        names[probe] = (name, direct_of.get(probe, direct_of["state"]))
    return "\n".join(parts), names


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dump", action="store_true", help="print every function's instructions")
    args = ap.parse_args()
    text, names = build()
    env = L.Env.get()
    with tempfile.TemporaryDirectory(prefix="jtlab_") as td:
        obj, log = L.compile_text(HOST, text, env.cfg, td)
        if obj is None:
            raise SystemExit("compile error: " + "; ".join(x for x in log.split("\n") if x.strip())[:600])
        code = {}
        for structured, direct in names.values():
            for fn in (structured, direct):
                if fn not in code:
                    code[fn] = L.decode(obj.function(fn)[0], 0)
    bad = 0
    for probe, (structured, direct) in names.items():
        ns, nd = len(code[structured]), len(code[direct])
        threaded = ns <= nd
        bad += threaded
        print("%-10s structured %3d instructions, direct jump %3d: %s"
              % (probe, ns, nd, "THREADED (the model is wrong)" if threaded else "not threaded (+%d)" % (ns - nd)))
    # the direct loop exit keeps the second test on the loop's own compare: sltu; bnez back; bnez forward
    ins = code[names["loopbreak"][1]]
    pair = any(a.startswith("sltu") and b.startswith("bnez") and d.startswith("bnez")
               for a, b, d in zip(ins, ins[1:], ins[3:]))
    print("direct loop exit: the re-test %s the loop's compare" % ("reuses" if pair else "does NOT reuse"))
    bad += not pair
    if args.dump:
        for fn, ins in code.items():
            print("==", fn, len(ins))
            for k, s in enumerate(ins):
                print("%04x  %s" % (k * 4, s))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
