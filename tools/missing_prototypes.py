#!/usr/bin/env python3
"""Find functions called by a body that have no visible prototype.

An `sd` surplus before a `jal` in the fndiff is often not a wide local: a callee
with no declaration in scope takes default argument promotion, so stack-passed
arguments (the fifth and later; EE argument registers are $a0-$a3 and $t0-$t3)
are stored 64 bits wide, and `f32` arguments are promoted to double. The same
missing declaration makes a callee's return type default to `int` (a `cvt.s.w`
round trip after a float-returning call). See docs/matching-levers.md B.5 and B.6.

For each function in FILE (NONMATCHING ones by default, `--all` for every one, or
the names given) this lists the identifiers it calls, subtracts those declared in
the file or in any quoted `#include` reachable from it (prototypes, definitions,
function-like `#define`s), and prints what is left. Old-style declarations
(`extern T f();`) are reported separately: they hide the argument count too (lint
S004). When the callee is defined somewhere under src/ the real signature is shown.
Callees are ranked by how many arguments the call passes, because up to four
arguments travel in registers and a missing prototype is then usually free.

Usage:
  python tools/missing_prototypes.py src/Event/Fcl/fclShopMisc.c
  python tools/missing_prototypes.py FILE FUNC [FUNC ...]
  python tools/missing_prototypes.py FILE --all

This is a source scan (no compile); header declarations are counted. A hit is a
lead: take the signature from the real definition, not from a sibling's guess.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lever_lib as L  # noqa: E402

KEYWORDS = {"if", "while", "for", "switch", "return", "sizeof", "else", "do", "case", "defined",
            "typeof", "__asm__", "asm", "volatile", "__attribute__"}
INCLUDE = re.compile(r'^\s*#\s*include\s+"([^"]+)"', re.M)
CALL = re.compile(r"(?<![.\w>])([A-Za-z_]\w*)\s*\(")


def strip_comments(text):
    return "\n".join(L.verify.sanitize_c_lines(text.split("\n")))


def included_texts(path, seen=None):
    """File text plus every quoted include reachable from it (sanitised)."""
    seen = seen if seen is not None else set()
    path = Path(path)
    if path in seen or not path.is_file():
        return []
    seen.add(path)
    raw = path.read_bytes().decode("latin-1").replace("\r\n", "\n")
    out = [strip_comments(raw)]
    for inc in INCLUDE.findall(raw):
        for base in (path.parent, L.REPO / "include"):
            cand = (base / inc).resolve()
            if cand.is_file():
                out += included_texts(cand, seen)
                break
    return out


DECL_ANY = re.compile(r"(?m)^([^\n;{}()#=]*[\s\*])([A-Za-z_]\w*)\s*\(([^;{}]*)\)\s*[;{]")
DEFINE_ANY = re.compile(r"(?m)^\s*#\s*define\s+([A-Za-z_]\w*)\b")


def declaration_index(texts):
    """{name: 'proto' | 'oldstyle' | 'macro'} for everything visible in TEXTS (one pass each)."""
    index = {}
    for text in texts:
        for m in DEFINE_ANY.finditer(text):
            index[m.group(1)] = "macro"
        for m in DECL_ANY.finditer(text):
            prefix, name, params = m.group(1), m.group(2), m.group(3).strip()
            if not prefix.strip() or re.search(r"\b(return|else|case)\b", prefix):
                continue
            if index.get(name) in ("macro", "proto"):
                continue
            index[name] = "oldstyle" if params in ("", "...") else "proto"
    return index


def call_args(body, start):
    """Number of top-level arguments of the call whose '(' is at body[start]."""
    depth, args, seen = 0, 0, False
    for k in range(start, len(body)):
        c = body[k]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
            if depth == 0:
                return args + 1 if seen else 0
        elif c == "," and depth == 1:
            args += 1
        elif depth >= 1 and not c.isspace() and k > start:
            seen = True
    return args + 1 if seen else 0


def find_definitions(names):
    """Real signatures from definitions under src/ (first hit per name), in one regex pass per file."""
    found = {}
    if not names:
        return found
    alt = re.compile(r"\b(" + "|".join(re.escape(n) for n in sorted(names)) + r")\s*\(")
    for path in sorted((L.REPO / "src").rglob("*.c")):
        if len(found) == len(names):
            break
        if L.is_generated(path):
            continue
        text = path.read_bytes().decode("latin-1").replace("\r\n", "\n")
        hits = {m.group(1) for m in alt.finditer(text)} - set(found)
        if not hits:
            continue
        clean = strip_comments(text)
        for n in hits:
            m = re.search(r"(?m)^([A-Za-z_][^\n;{}()=]*[\s\*])\b" + re.escape(n) + r"\s*\(([^;{}]*)\)\s*\n*\{", clean)
            if m:
                found[n] = " ".join((m.group(1) + n + "(" + m.group(2) + ")").split())
    return found


WIDE_OR_NARROW = re.compile(
    r"^(?:static\s+|extern\s+|inline\s+)*(f32|float|f64|double|u64|s64|long long|u8|s8|u16|s16|char|short|bool)\b")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file")
    ap.add_argument("functions", nargs="*")
    ap.add_argument("--all", action="store_true", help="every function, not just NONMATCHING")
    ap.add_argument("--all-calls", action="store_true",
                    help="also list register-only calls whose real return type is int-compatible")
    args = ap.parse_args()

    path = Path(args.file).resolve()
    index = declaration_index(included_texts(path))
    markers = [m for m in L.verify.scan_markers(path, follow_parts=False) if m["name"] and not m["stub"]]
    chosen = [m for m in markers if (m["name"] in args.functions if args.functions
                                     else (args.all or m["nonmatching"]))]
    if not chosen:
        L.die("no matching functions (give names, or use --all)")

    report = []
    for m in chosen:
        site = L.find_function(path, m["name"])
        body = strip_comments(site.region)
        local_decls = {x for x in re.findall(r"\b([A-Za-z_]\w*)\s*\(", "\n".join(
            ln for ln in body.split("\n") if re.match(r"^\s*(extern|static)\b", ln)))}
        calls = {}
        for c in CALL.finditer(body):
            name = c.group(1)
            if name in KEYWORDS or name == m["name"] or name in local_decls:
                continue
            args_n = call_args(body, c.end() - 1)
            calls[name] = max(calls.get(name, 0), args_n)
        for name, args_n in calls.items():
            state = index.get(name)
            if state in ("proto", "macro"):
                continue
            report.append((m["name"], name, args_n, state))

    defs = find_definitions({r[1] for r in report})
    rows = []
    for fn, name, args_n, state in report:
        real = defs.get(name)
        ret = WIDE_OR_NARROW.match(real) if real else None
        costly = args_n > 4 or bool(ret)
        if costly or args.all_calls:
            rows.append((fn, name, args_n, state, real, ret, costly))
    rows.sort(key=lambda r: (not r[6], -r[2], r[0], r[1]))
    for fn, name, args_n, state, real, ret, costly in rows:
        why = "old-style declaration (no parameter types)" if state == "oldstyle" else "no declaration in scope"
        cost = []
        if args_n > 4:
            cost.append("stack args stored 64-bit wide")
        if ret:
            cost.append(f"return type {ret.group(1)} would default to int")
        print(f"{fn}: calls {name} with {args_n} arg(s): {why}" + (f"; COSTS: {', '.join(cost)}" if cost else ""))
        if real:
            print(f"    real signature: {real}")
    hidden = len(report) - len(rows)
    print(f"\n{len(chosen)} function(s) scanned, {len(report)} call(s) without a prototype, "
          f"{len(rows)} listed" + (f" ({hidden} register-only int calls hidden; --all-calls shows them)" if hidden else ""))


if __name__ == "__main__":
    main()
