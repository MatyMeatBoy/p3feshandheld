#!/usr/bin/env python3
"""Effective optimisation-pragma state per `// FUN_` marker, with the b210 semantics measured in batch 8 of
docs/notes/prototype-unification-3.md:

  * every knob keeps a stack of its previous values: `on`/`off`/`optimization_level N` push the old value, `reset` pops
    it (an empty stack means the default), so `on ... off ... reset` leaves `on` in force;
  * `#pragma push`/`pop` save and restore the knob values (and the optimization level) only, not those stacks;
  * `optimization_level N` / `optimization_level reset` re-apply that level's defaults to every knob (a bare `opt_X on` before it is
    gone) and leave the knobs' own stacks alone; the levels have a stack of their own.

usage: python tools/pragma_sim.py FILE [ADDR]        non-default state of every marker (or of one)
       python tools/pragma_sim.py --cmp OLD NEW      per-marker state differences between two files (OLD may be git:REV:PATH)
       python tools/pragma_sim.py --origins OLD NEW  C functions whose state, or the pragma line that sets it, changed
A pragma edit is safe when --cmp shows only the intended functions and --origins shows no function whose pragma changed
owner (an explicit per-function region silently turned into a leak of its neighbour's pragma)."""
import difflib
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
import lever_lib as L
import pragma_leaks as PL

DEFAULTS = PL.DEFAULTS
PRAGMA = PL.PRAGMA
IGNORED = PL.IGNORED


def read_lines(path):
    raw = Path(path).read_bytes().decode('latin-1').replace(chr(13) + chr(10), chr(10))
    return raw.split(chr(10))


def sanitize(lines):
    import verify as V
    return V.sanitize_c_lines(lines)


def marker_lines(lines, code):
    out = []
    for i, t in enumerate(lines):
        m = re.match(r'^\s*//\s*(?:FUN_|func_)?([0-9A-Fa-f]{8})\b(.*)', t)
        if m and not re.match(r'^\s*//\s*[0-9A-Fa-f]{8}\s*$', '') :
            # a marker must be followed (after blanks, comments, pragmas) by code
            out.append((i, m.group(1).lower(), m.group(2).strip()))
    return out


def states(path):
    lines = read_lines(path)
    code = sanitize(lines)
    marks = {}
    for i, addr, rest in marker_lines(lines, code):
        k = i + 1
        while k < len(code) and (not code[k].strip() or code[k].lstrip().startswith('#')):
            k += 1
        marks.setdefault(k, (addr, i + 1))
    state, stacks, pstack, level_stack = {}, {}, [], []
    out = {}
    for i, line in enumerate(code):
        if i in marks:
            addr, ml = marks[i]
            out[addr] = ({k: v for k, v in state.items() if k in DEFAULTS and v[0] != DEFAULTS[k]}, ml, code[i].lstrip().startswith('INCLUDE_ASM'), i + 1)
        m = PRAGMA.match(line)
        if not m:
            continue
        name, arg = m.group(1), m.group(2)
        if name in IGNORED:
            continue
        if name == 'push':
            pstack.append(dict(state))
        elif name == 'pop':
            if pstack:
                state = pstack.pop()
        elif name == 'optimization_level' or (name == 'reset' and arg == 'optimization_level'):
            # a level pragma re-applies that level's defaults to every knob and leaves the knobs' own reset stacks alone
            # (pragma_leaks.py docstring; measured in docs/notes/prototype-unification-4.md)
            if arg == 'reset' or name == 'reset':
                prev = level_stack.pop() if level_stack else None
            else:
                level_stack.append(state.get('optimization_level'))
                prev = (arg.split()[0], i + 1)
            state = {}
            if prev is not None and prev[0] != DEFAULTS['optimization_level']:
                state['optimization_level'] = prev
        elif name == 'reset' or arg == 'reset':
            knob = arg if name == 'reset' else name
            st = stacks.get(knob)
            if st:
                prev = st.pop()
                if prev is None:
                    state.pop(knob, None)
                else:
                    state[knob] = prev
            else:
                state.pop(knob, None)
        elif arg and name in DEFAULTS:
            val = arg.split()[0] if name == 'optimization_level' else arg
            stacks.setdefault(name, []).append(state.get(name))
            state[name] = (val, i + 1)
    return out


def values(st):
    return {k: v[0] for k, v in st.items()}




def compare(old_path, new_path):
    lo, ln = read_lines(old_path), read_lines(new_path)
    sm = difflib.SequenceMatcher(None, lo, ln, autojunk=False)
    new_to_old = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for k in range(i2 - i1):
                new_to_old[j1 + k + 1] = i1 + k + 1
    so, sn = states(old_path), states(new_path)
    out = []
    for a in so:
        if a not in sn or so[a][2]:
            continue
        for knob in set(so[a][0]) | set(sn[a][0]):
            vo = so[a][0].get(knob)
            vn = sn[a][0].get(knob)
            if vo is None and vn is None:
                continue
            oo = vo[1] if vo else None
            on = new_to_old.get(vn[1]) if vn else None
            if (vo and vo[0]) != (vn and vn[0]) or oo != on:
                out.append((a, knob, vo, vn and (vn[0], on)))
    return out



if __name__ == '__main__':
    if sys.argv[1] == '--origins':
        for r in compare(sys.argv[2], sys.argv[3]):
            print('ORIGIN CHANGE', r)
        sys.exit(0)
    if sys.argv[1] == '--cmp':
        a, b = sys.argv[2], sys.argv[3]
        if a.startswith('git:'):
            rev, path = a[4:].split(':', 1)
            data = subprocess.run(['git', 'show', rev + ':' + path], capture_output=True).stdout
            tmp = Path(tempfile.mkdtemp()) / 'old.c'
            tmp.write_bytes(data)
            a = str(tmp)
        sa, sb = states(a), states(b)
        bad = 0
        for addr in sorted(set(sa) | set(sb)):
            va = values(sa[addr][0]) if addr in sa else None
            vb = values(sb[addr][0]) if addr in sb else None
            if va != vb:
                bad += 1
                print('DIFF', addr, va, '->', vb)
        print('markers', len(sa), len(sb), 'state differences:', bad)
    else:
        s = states(sys.argv[1])
        for addr, (st, ml, asm, dl) in s.items():
            if len(sys.argv) > 2 and addr != sys.argv[2].lower():
                continue
            if st or len(sys.argv) > 2:
                print(addr, ml, values(st))
