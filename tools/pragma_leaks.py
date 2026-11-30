#!/usr/bin/env python3
"""Find pragma state that stays in force over functions it was probably not meant for.

For every first-party source file (not rw/, cri/, sce/, lib/, crt0, libc) this tracks
`#pragma push/pop/reset` and every b210 optimisation knob down the file, finds the
non-default state in force at each `// FUN_` marker, and groups consecutive markers
that share a setting into spans. A span is reported when it
  * runs to the end of the file (never closed or popped), or
  * covers two or more functions, or
  * is `schedule on` (retail game code has no filled delay slots: docs/matching-levers.md K.1).
An unbalanced `push` at end of file is reported as well.

With --measure, each reported span is neutralised in a scratch copy of the file (the
setting line is replaced by the default value; nothing under src/ is written) and every
function under it is scored before and after, so a leak that is inflating or hiding a
residual shows as an nd change.

Pragma semantics, measured on b210 (docs/notes/prototype-unification-3.md, batch 8): every knob keeps a stack of its
previous values. `on`/`off` push the old value, `reset` pops it (an empty stack means the default);
`#pragma push`/`pop` save and restore the knob values (and the optimization level) only, not those stacks. So `on ... off ...
reset` re-exposes `on`. `optimization_level N` (and `optimization_level reset`, which re-applies the popped level, 2 when none)
sets EVERY knob to that level's defaults and leaves the knobs' own stacks alone: `opt_loop_invariants on` followed by
`optimization_level 2` is off again, and a later `reset` of that knob pops whatever its stack holds.

Knob defaults assumed (b210 -O2): schedule off, opt_propagation on, opt_common_subs on,
opt_dead_assignments on, peephole on, opt_loop_invariants off, opt_lifetimes off,
opt_pulloutconstants on, opt_strength_reduction on, opt_rebuildconditionals off ... see
DEFAULTS. A knob not in DEFAULTS is tracked but never forced.

Usage:
  python tools/pragma_leaks.py                       # list spans
  python tools/pragma_leaks.py --measure --json build/pragma_leaks.json [--jobs 4] [--files A.c B.c]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lever_lib as L  # noqa: E402

DEFAULTS = {
    "schedule": "off", "opt_propagation": "on", "opt_common_subs": "on", "opt_dead_assignments": "on",
    "peephole": "on", "opt_loop_invariants": "off", "opt_lifetimes": "off", "opt_pulloutconstants": "on",
    "opt_strength_reduction": "on", "opt_unroll_loops": "off", "no_branch_likely": "off",
    "opt_rebuildconditionals": "off", "optimization_level": "2", "tailcall": "off",
}
IGNORED = {"alias", "warn_illpragma", "intrinsic", "once", "pack", "options", "section", "cplusplus", "c9x", "dont_inline",
           "inline_depth", "optimize_for_size", "auto_inline", "scheduling", "opt_cse"}
PRAGMA = re.compile(r"^\s*#\s*pragma\s+(\w+)\s*(.*?)\s*$")
THIRD = ("src/rw/", "src/cri/", "src/sce/", "src/lib/")
THIRD_FILES = {"src/crt0.c", "src/libc_core.c", "src/libcdvd.c"}


def first_party_files():
    out = []
    for p in sorted((L.REPO / "src").rglob("*.c")):
        rel = p.relative_to(L.REPO).as_posix()
        if L.is_generated(p) or rel.startswith(THIRD) or rel in THIRD_FILES or "libgcc" in rel:
            continue
        out.append(p)
    return out


def analyse(path):
    """-> (spans, eof_unbalanced_pushes, markers) for one file."""
    markers, text, newline, lines, code = L.file_index(path)
    marker_lines = {m["line"] - 1: m for m in markers if m["name"]}  # 0-based marker line
    state, last_set, stack = {}, {}, []
    level_stack = []  # (level, set line) pushed by optimization_level N, popped by optimization_level reset
    knob_stacks = {}  # knob -> [(previous value or None, previous set line or None)], shared by push/pop
    per_marker = []  # (marker, {knob: (value, set_line)})
    events = []
    for i, line in enumerate(code):
        if i in marker_lines:
            per_marker.append((marker_lines[i], {k: (v, last_set.get(k, i)) for k, v in state.items()
                                                 if k in DEFAULTS and v != DEFAULTS[k]}))
        m = PRAGMA.match(line)
        if not m:
            continue
        name, arg = m.group(1), m.group(2)
        if name in IGNORED:
            continue
        if name == "push":
            stack.append((dict(state), dict(last_set)))
        elif name == "pop":
            if stack:
                state, last_set = stack.pop()
            events.append((i, "pop"))
        elif name == "optimization_level" or (name == "reset" and arg == "optimization_level"):
            # b210 (docs/notes/prototype-unification-4.md, pragma lab): a level pragma re-applies that level's defaults to EVERY
            # knob (a bare `opt_X on` before it is gone, and so is one before `optimization_level reset`), leaves each knob's own
            # reset stack alone, and keeps a stack of levels of its own that `#pragma push/pop` do save and restore.
            if arg == "reset" or name == "reset":
                prev = level_stack.pop() if level_stack else (None, None)
            else:
                level_stack.append((state.get("optimization_level"), last_set.get("optimization_level")))
                prev = (arg.split()[0], i)
            state, last_set = {}, {}
            if prev[0] is not None and prev[0] != DEFAULTS["optimization_level"]:
                state["optimization_level"] = prev[0]
                last_set["optimization_level"] = prev[1]
            events.append((i, f"optimization_level {arg}"))
        elif name == "reset" or arg == "reset":
            knob = arg if name == "reset" else name
            ks = knob_stacks.get(knob)
            prev = ks.pop() if ks else (None, None)
            for table, value in ((state, prev[0]), (last_set, prev[1])):
                if value is None:
                    table.pop(knob, None)
                else:
                    table[knob] = value
            events.append((i, f"reset {knob}"))
        elif arg:
            knob_stacks.setdefault(name, []).append((state.get(name), last_set.get(name)))
            state[name] = arg.split()[0] if name == "optimization_level" else arg
            last_set[name] = i
            events.append((i, f"{name} {arg}"))
    # final state at EOF
    eof_state = {k: (v, last_set.get(k)) for k, v in state.items() if k in DEFAULTS and v != DEFAULTS[k]}
    spans = []
    open_span = {}
    for mk, st in per_marker:
        for knob in list(open_span):
            if knob not in st or st[knob][0] != open_span[knob]["value"] or st[knob][1] != open_span[knob]["set_line"]:
                spans.append(open_span.pop(knob))
        for knob, (value, set_line) in st.items():
            if knob not in open_span:
                open_span[knob] = dict(knob=knob, value=value, set_line=set_line + 1, functions=[], eof=False)
            open_span[knob]["functions"].append(mk)
    for knob, span in open_span.items():
        span["eof"] = knob in eof_state and eof_state[knob][0] == span["value"] and eof_state[knob][1] == span["set_line"] - 1
        spans.append(span)
    return spans, len(stack), per_marker


def suspect(span):
    return span["eof"] or len(span["functions"]) >= 2 or (span["knob"] == "schedule" and span["value"] == "on")


def score_file(env, path, text, tag_names):
    """Compile TEXT as PATH and score every named marker: {name: Score}."""
    import tempfile as _t
    markers = L.file_index(path)[0]
    mm = {m["name"]: m["addr"] for m in markers if m["name"]}
    out = {}
    with _t.TemporaryDirectory(prefix="p3leak_") as td:
        obj, log = L.compile_text(path, text, env.cfg, td)
        if obj is None:
            return {n: L.Score(error=L._first_error(log)) for n in tag_names}
        for n in tag_names:
            out[n] = L.score_symbol(env, obj, n, mm[n], env.window(mm[n]), mm)
    return out


def neutralise(path, span):
    """File text with the span's setting line replaced by the knob default (knob default pragma)."""
    markers, text, newline, lines, code = L.file_index(path)
    new = list(lines)
    i = span["set_line"] - 1
    m = PRAGMA.match(code[i])
    if not m:
        return None
    default = DEFAULTS[span["knob"]]
    new[i] = f"#pragma {span['knob']} {default}"
    return newline.join(new)


def measure_span(env, path, span, nonmatching_only=True):
    names = [m["name"] for m in span["functions"]]
    targets = [m for m in span["functions"] if (m["nonmatching"] or not nonmatching_only)]
    if not targets:
        return []
    text = neutralise(path, span)
    if text is None:
        return [dict(name=m["name"], addr=f"{m['addr']:08x}", error="setting line is not a plain pragma") for m in targets]
    tn = [m["name"] for m in targets]
    before = score_file(env, path, L.file_index(path)[1].replace("\n", L.file_index(path)[2]), tn)
    after = score_file(env, path, text, tn)
    rows = []
    for m in targets:
        b, a = before[m["name"]], after[m["name"]]
        rows.append(dict(name=m["name"], addr=f"{m['addr']:08x}",
                         before=None if b.get("error") else dict(nd=b["nd"], edits=b["edits"], insns=f"{b['obj_insns']}/{b['retail_insns']}"),
                         after=None if a.get("error") else dict(nd=a["nd"], edits=a["edits"], insns=f"{a['obj_insns']}/{a['retail_insns']}"),
                         error=b.get("error") or a.get("error")))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--measure", action="store_true")
    ap.add_argument("--json")
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--files", nargs="*")
    ap.add_argument("--all-spans", action="store_true", help="also measure non-suspect spans")
    args = ap.parse_args()
    env = L.Env.get()
    files = [Path(f).resolve() for f in args.files] if args.files else first_party_files()
    report = []
    tasks = []
    for path in files:
        spans, unbalanced, _ = analyse(path)
        rel = path.relative_to(L.REPO).as_posix()
        picked = [s for s in spans if args.all_spans or suspect(s)]
        if not picked and not unbalanced:
            continue
        entry = dict(file=rel, unbalanced_push_at_eof=unbalanced, spans=[])
        for s in picked:
            nm = sum(1 for m in s["functions"] if m["nonmatching"])
            entry["spans"].append(dict(knob=s["knob"], value=s["value"], set_line=s["set_line"], to_eof=s["eof"],
                                       functions=len(s["functions"]), nonmatching=nm, _span=s))
            if args.measure:
                tasks.append((path, entry["spans"][-1]))
        report.append(entry)
    if args.measure:
        def run(task):
            path, sp = task
            try:
                return sp, measure_span(env, path, sp["_span"])
            except Exception as err:  # keep going; report per span
                return sp, [dict(error=str(err))]
        with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
            for sp, rows in pool.map(run, tasks):
                sp["measured"] = rows
    for e in report:
        for sp in e["spans"]:
            sp.pop("_span", None)
    for e in report:
        for sp in e["spans"]:
            tag = "TO-EOF" if sp["to_eof"] else f"{sp['functions']} fn"
            print(f"{e['file']}:{sp['set_line']}: {sp['knob']} {sp['value']} [{tag}, {sp['nonmatching']} NONMATCHING]")
            for r in sp.get("measured", []):
                if r.get("error") and not r.get("before"):
                    print(f"    {r.get('name')}: {r['error']}")
                else:
                    print(f"    {r['name']} @ {r['addr']}: nd {r['before']['nd']} -> {r['after']['nd']}, "
                          f"edits {r['before']['edits']} -> {r['after']['edits']}, insns {r['before']['insns']} -> {r['after']['insns']}")
        if e["unbalanced_push_at_eof"]:
            print(f"{e['file']}: {e['unbalanced_push_at_eof']} unbalanced #pragma push at EOF")
    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
