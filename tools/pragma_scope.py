#!/usr/bin/env python3
"""Pragma scope gate: every optimisation pragma must act only on the functions it is written around.

b210 keeps a stack of previous values per knob; `on`/`off` push, `reset` pops, `#pragma push`/`pop` save and restore the knob
values (and the optimisation level) but NOT those stacks, and `optimization_level N` / `optimization_level reset` re-apply that level's
defaults to every knob (tools/pragma_sim.py, docs/notes/prototype-unification-4.md: measured on a micro file, 450 random pragma
sequences agree with the model). So a bare `opt_X on` ... `reset` pair is fine, but a stray `reset`, a `reset` left after a
`push`/`on`/`pop` block, or a bare `on` that nobody closes makes a later function compile under a setting nobody wrote for it.

This tool simulates every unit (a unit file and the `.c` parts it includes, in include order: pragma state flows from one part into the
next) with two models side by side:
  real     the b210 model above;
  lexical  the way the text reads: a setting is open until its own `reset`, or the `pop` of the `push` it sits in, or an
           `optimization_level` pragma; a `reset` closes the innermost open setting of that knob.
and reports

  leak        a C function that the real model compiles under a state the text does not give it (a stale `reset` re-exposing a
              dead setting): fix by deleting the `reset`, or by making the intent explicit (`#pragma opt_X off`, or a push/pop
              around the function that needs the setting);
  open        a setting still open at the end of its file when a part follows, or one that covers two or more functions to the end
              of the file: close it with `#pragma push` / `#pragma pop` around the functions that need it;
  unbalanced  `#pragma push` without `pop` at the end of the unit, or `pop` without `push`.

Reviewed exceptions live in config/pragma_scope_allowlist.txt (`file:line | kind | reason`, the line is the pragma line the
finding is keyed to); there is no baseline.

usage: python tools/pragma_scope.py [--gate] [FILE.c ...]     list findings (default: every first-party unit); --gate fails on any
       python tools/pragma_scope.py --json build/pragma_scope.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lever_lib as L  # noqa: E402
import pragma_leaks as PL  # noqa: E402
import srcunits as SU  # noqa: E402

REPO = L.REPO
DEFAULTS = PL.DEFAULTS
PRAGMA = PL.PRAGMA
IGNORED = PL.IGNORED
ALLOWLIST = REPO / "config" / "pragma_scope_allowlist.txt"


def expand(path, out):
    """(file, 0-based line, sanitized text, marker or None, event) in include order; event is 'enter'/'exit' around a part."""
    path = Path(path).resolve()
    markers, _text, _nl, _lines, code = L.file_index(path)
    mk = {m["line"] - 1: m for m in markers if m["name"]}
    incs = {ln - 1: part for ln, part in SU.include_parts(path)}
    for i, line in enumerate(code):
        if i in incs:
            out.append((path, i, "", None, ("enter", incs[i])))
            expand(incs[i], out)
            out.append((path, i, "", None, ("exit", incs[i])))
            continue
        out.append((path, i, line, mk.get(i), None))
    return out


def rel(path):
    try:
        return Path(path).resolve().relative_to(REPO).as_posix()
    except ValueError:
        return Path(path).resolve().as_posix()


class Sim:
    def __init__(self):
        self.real = {}      # knob -> (value, origin)
        self.level = None   # (value, origin)
        self.kst = {}       # knob -> [previous real entry]
        self.lst = []
        self.ps = []        # (real, level, lexical stacks): what `#pragma push` saves
        self.lex = {}       # knob -> [origin, ...] open settings, innermost last
        self.lexval = {}    # origin -> value
        self.reported = set()  # origins already reported as open

    def snapshot(self):
        return (dict(self.real), self.level, {k: list(v) for k, v in self.lex.items()})

    def lexical_top(self, knob):
        st = self.lex.get(knob)
        return st[-1] if st else None

    def event(self, name, arg, loc):
        if name == "push":
            self.ps.append(self.snapshot())
        elif name == "pop":
            if not self.ps:
                return "pop-without-push"
            self.real, self.level, self.lex = self.ps.pop()
        elif name == "optimization_level" or (name == "reset" and arg == "optimization_level"):
            if arg == "reset" or name == "reset":
                self.level = self.lst.pop() if self.lst else None
            else:
                self.lst.append(self.level)
                self.level = (arg.split()[0], loc)
            self.real = {}
            self.lex = {}
        elif name == "reset" or arg == "reset":
            knob = arg if name == "reset" else name
            ks = self.kst.get(knob)
            if ks:
                prev = ks.pop()
                if prev is None:
                    self.real.pop(knob, None)
                else:
                    self.real[knob] = prev
            else:
                self.real.pop(knob, None)
            if self.lex.get(knob):
                self.lex[knob].pop()
        elif arg and name in DEFAULTS:
            self.kst.setdefault(name, []).append(self.real.get(name))
            self.real[name] = (arg, loc)
            self.lex.setdefault(name, []).append(loc)
            self.lexval[loc] = arg
        return None

    def real_state(self):
        st = {k: v for k, v in self.real.items() if k in DEFAULTS and v[0] != DEFAULTS[k]}
        if self.level is not None and self.level[0] != DEFAULTS["optimization_level"]:
            st["optimization_level"] = self.level
        return st

    def lexical_state(self):
        st = {}
        for k, stack in self.lex.items():
            if stack and self.lexval[stack[-1]] != DEFAULTS.get(k):
                st[k] = (self.lexval[stack[-1]], stack[-1])
        if self.level is not None and self.level[0] != DEFAULTS["optimization_level"]:
            st["optimization_level"] = self.level
        return st


def _vals(sim, knob):
    r = sim.real.get(knob)
    x = sim.lexical_top(knob)
    rv = r[0] if r else DEFAULTS.get(knob)
    xv = sim.lexval[x] if x is not None else DEFAULTS.get(knob)
    return rv, xv


def scan_unit(unit):
    """-> list of findings for one unit (see the module docstring)."""
    seq = expand(unit, [])
    sim = Sim()
    findings = []
    covered = {}    # origin -> [marker addr] (open settings, for the 'covers two or more functions' rule)
    last_line = {}
    div = {}        # knob -> dict(line, file, fns, real, lexical): real and lexical disagree since this pragma
    def close(knob):
        d = div.pop(knob, None)
        if d and d["fns"]:
            findings.append(dict(kind="leak", file=d["file"], line=d["line"], function=None, knob=knob, functions=d["fns"],
                                 detail=f"{len(d['fns'])} function(s) ({', '.join(d['fns'][:4])}{', ...' if len(d['fns']) > 4 else ''}) compile with {knob} {d['real']}",
                                 wanted=d["lexical"]))
    for (path, i, line, mk, ev) in seq:
        if ev is not None:
            kind, part = ev
            if kind == "enter":
                _end_of_file(sim, findings, path, "a part follows", covered, i + 1)
            else:
                _end_of_file(sim, findings, part, "it runs into the code after the part", covered, i + 1)
            continue
        last_line[path] = i
        if mk is not None:
            for knob, d in div.items():
                d["fns"].append(f"{mk['addr']:08x}")
            for knob, (v, origin) in sim.lexical_state().items():
                if isinstance(origin, tuple):
                    covered.setdefault(origin, []).append(mk["addr"])
        m = PRAGMA.match(line)
        if not m:
            continue
        name, arg = m.group(1), m.group(2)
        if name in IGNORED:
            continue
        res = sim.event(name, arg, (path, i + 1))
        if res == "pop-without-push":
            findings.append(dict(kind="unbalanced", file=rel(path), line=i + 1, function=None, knob=None, detail="#pragma pop without a push", wanted=None))
        for knob in list(DEFAULTS):
            rv, xv = _vals(sim, knob)
            if rv != xv:
                if knob not in div:
                    div[knob] = dict(line=i + 1, file=rel(path), fns=[], real=rv, lexical=xv)
                else:
                    div[knob]["real"], div[knob]["lexical"] = rv, xv
            elif knob in div:
                close(knob)
    for knob in list(div):
        close(knob)
    _end_of_file(sim, findings, Path(unit).resolve(), None, covered, last_line.get(Path(unit).resolve(), 0) + 1)
    if sim.ps:
        findings.append(dict(kind="unbalanced", file=rel(unit), line=0, function=None, knob=None,
                             detail=f"{len(sim.ps)} #pragma push without a pop at the end of the unit", wanted=None))
    return findings


def _end_of_file(sim, findings, path, why, covered, line):
    """A file ends (or hands over to a part) with settings still open (non-default, lexical)."""
    for knob, (v, origin) in sim.lexical_state().items():
        if not isinstance(origin, tuple) or origin[0] != path:
            continue
        fns = sorted(set(covered.get(origin, [])))
        if (why is None and len(fns) < 2) or origin in sim.reported:
            continue
        sim.reported.add(origin)
        findings.append(dict(kind="open", file=rel(origin[0]), line=origin[1], function=None, knob=knob,
                             detail=f"{knob} {v} is never closed" + (f" ({why})" if why else f" and covers {len(fns)} functions to the end of the file"),
                             wanted=None))


def first_party_units(only=None):
    if only:
        out = []
        for o in only:
            p = Path(o).resolve()
            try:
                u = SU.unit_of(p)
            except Exception:
                u = p
            if u not in out:
                out.append(u)
        return out
    units = []
    for u in SU.unit_sources():
        r = rel(u)
        if r.startswith(PL.THIRD) or r in PL.THIRD_FILES or "libgcc" in r:
            continue
        if L.is_generated(u):
            continue
        units.append(u)
    return units


def load_allowlist():
    out = {}
    if ALLOWLIST.exists():
        for t in ALLOWLIST.read_text(encoding="utf-8").splitlines():
            t = t.strip()
            if not t or t.startswith("#"):
                continue
            parts = [p.strip() for p in t.split("|")]
            if len(parts) >= 3:
                out[(parts[0], parts[1])] = parts[2]
    return out


def key(f):
    return (f"{f['file']}:{f['line']}", f["kind"])


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("files", nargs="*")
    ap.add_argument("--gate", action="store_true")
    ap.add_argument("--json")
    args = ap.parse_args()
    allow = load_allowlist()
    all_f = []
    for u in first_party_units(args.files):
        all_f.extend(scan_unit(u))
    bad = [f for f in all_f if key(f) not in allow]
    for f in all_f:
        tag = "allowed" if key(f) in allow else f["kind"].upper()
        print(f"{f['file']}:{f['line']}: {tag}: {f['detail']}" + (f" (the text gives {f['wanted']})" if f.get("wanted") else ""))
    if args.json:
        Path(args.json).write_text(json.dumps(all_f, indent=1))
    print(f"pragma scope gate: {len(bad)} finding(s) outside {ALLOWLIST.relative_to(REPO).as_posix()}"
          f" ({len(all_f) - len(bad)} reviewed)")
    if args.gate and bad:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
