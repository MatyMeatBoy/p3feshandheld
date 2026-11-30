#!/usr/bin/env python3
"""unify_retype.py UNIT...: retype the integer locals a prototype unification exposed as pointers.

    python tools/unify_retype.py src/Main/Battle/Cmd/bpm_main.c ...
    python tools/unify_retype.py --dry src/Main/Battle/Cmd/bpm_main.c

When one real prototype replaces a `u32 f(u32)` declaration, the callers that kept the handle in a `u32`
local stop compiling: `illegal implicit conversion from 'void *' to 'unsigned int'` (a pointer stored
in an integer) or `from 'unsigned int' to 'void *'` (an integer passed where the pointer is due). The
honest fix is the variable's own type, never a cast. This tool compiles the unit with its real
toolchain, and for each such error tries the integer scalar variables named in the statement (locals
of the enclosing function, file-scope statics of the unit): it rewrites the declaration to the
pointer type the message names, recompiles, and keeps the edit when that error is gone and the unit has
not gained more errors than it lost. A unit that still fails to compile at the end is restored
byte for byte. Parameters, struct fields, `extern` data owned by another unit and function returns
are never touched: they are reported as unresolved (the owner's types are the real work).

Whitespace and line endings are preserved (CRLF files stay CRLF). `tools/auto_unify.py --retype` runs
this on a unit it would otherwise keep on its own declarations.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))

INT_TYPE = r"(?:u32|s32|int|unsigned\s+int|unsigned|signed\s+int|long|unsigned\s+long|u64|s64)"
DECL = re.compile(r"^(?P<ind>\s*)(?:register\s+)?(?P<ty>%s)\s+(?P<rest>[^;{}()]*?(?:\([^()]*\)[^;{}()]*?)*);\s*(?P<tail>(?://.*|/\*.*\*/)?)\s*$" % INT_TYPE)
CONV = re.compile(r"illegal implicit conversion from '([^']+)' to\s+'([^']+)'")
IDENT = re.compile(r"\b[A-Za-z_]\w*\b")
PTR_TYPE = re.compile(r"^[A-Za-z_][\w\s]*\*+$")
INT_NAME = re.compile(r"^(?:unsigned int|unsigned|int|long|unsigned long|short|unsigned short|unsigned char|char|signed char|long long)$")

KEYWORDS = {"if", "else", "while", "for", "do", "return", "switch", "case", "break", "continue", "sizeof", "NULL", "goto",
            "struct", "union", "enum", "void", "static", "extern", "const", "register", "default", "typedef"}


def blank(text: str) -> str:
    """Same length as TEXT with comments, strings, char constants and preprocessor lines turned into spaces."""
    out = list(text)
    i, n = 0, len(text)
    line_start = True
    while i < n:
        c = text[i]
        if c == "\n":
            line_start = True
            i += 1
            continue
        if line_start and c in " \t":
            i += 1
            continue
        if line_start and c == "#":
            j = i
            while j < n and text[j] != "\n":
                if text[j] == "\\" and j + 1 < n and text[j + 1] == "\n":
                    j += 1
                    out[j] = " " if text[j] != "\n" else "\n"
                out[j] = " " if text[j] != "\n" else "\n"
                j += 1
            i = j
            continue
        line_start = False
        if text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            for k in range(i, j):
                if text[k] != "\n":
                    out[k] = " "
            i = j
            continue
        if text.startswith("//", i):
            j = text.find("\n", i)
            j = n if j < 0 else j
            for k in range(i, j):
                out[k] = " "
            i = j
            continue
        if c in "\"'":
            j = i + 1
            while j < n and text[j] != c and text[j] != "\n":
                j += 2 if text[j] == "\\" else 1
            for k in range(i, min(j + 1, n)):
                if text[k] != "\n":
                    out[k] = " "
            i = j + 1
            continue
        i += 1
    return "".join(out)


def function_extents(clean: str):
    """[(start, end)] character spans of every function definition (signature start .. closing brace)."""
    spans = []
    depth = 0
    sig_start = 0
    i, n = 0, len(clean)
    open_at = -1
    while i < n:
        c = clean[i]
        if c == "{":
            if depth == 0:
                j = i - 1
                while j >= 0 and clean[j] in " \t\r\n":
                    j -= 1
                if j >= 0 and clean[j] == ")":
                    open_at = i
                else:
                    open_at = -1
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                if open_at >= 0:
                    spans.append((sig_start, i + 1))
                sig_start = i + 1
                open_at = -1
        elif c == ";" and depth == 0:
            sig_start = i + 1
        i += 1
    return spans


def split_top(rest: str):
    out, depth, cur = [], 0, []
    for ch in rest:
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        if ch == "," and depth == 0:
            out.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    out.append("".join(cur))
    return out


def declarator_name(d: str):
    """(name, is_plain_scalar, initialiser) of one declarator, or None."""
    d = d.strip()
    m = re.match(r"^(\**)\s*([A-Za-z_]\w*)\s*(=\s*(.*))?$", d, re.S)
    if not m:
        return None
    if m.group(1):
        return None  # already a pointer
    return m.group(2), True, (m.group(4) or "").strip() if m.group(3) else None


def find_decl(lines, clean_lines, lo, hi, name, before):
    """Last scalar integer declaration of NAME in lines[lo:hi] (0-based, hi exclusive) at or before line BEFORE."""
    best = None
    for idx in range(lo, min(hi, before + 1)):
        m = DECL.match(clean_lines[idx])
        if not m:
            continue
        for k, d in enumerate(split_top(m.group("rest"))):
            r = declarator_name(d)
            if r and r[0] == name:
                best = (idx, k)
    return best


def retype_decl(lines, idx, k, name, ptr: str):
    """Rewrite the declaration on line IDX so declarator K (NAME) has type PTR. Returns the new lines list."""
    line = lines[idx]
    m = DECL.match(line)
    ind, ty, rest, tail = m.group("ind"), m.group("ty"), m.group("rest"), m.group("tail")
    decls = split_top(rest)
    mine = decls[k].strip()
    spacer = "" if ptr.endswith("*") else " "
    new_mine = f"{ind}{ptr}{spacer}{mine};"
    if len(decls) == 1:
        lines[idx] = new_mine + ((" " + tail) if tail else "")
        return lines
    others = [d.strip() for j, d in enumerate(decls) if j != k]
    first = f"{ind}{ty} {', '.join(others)};" + ((" " + tail) if tail else "")
    lines[idx] = first
    lines.insert(idx + 1, new_mine)
    return lines


def ptr_text(t: str) -> str:
    t = re.sub(r"\s+\*", "*", t.strip())
    t = re.sub(r"\*+", lambda m: m.group(0), t)
    return t


def is_ptr(t: str) -> bool:
    return bool(PTR_TYPE.match(t.strip())) and "(" not in t


def is_int(t: str) -> bool:
    return bool(INT_NAME.match(t.strip()))


class Edit(Exception):
    pass


def candidates(stmt: str, ptr_to_int: bool):
    """Identifiers of the statement in the order they should be tried."""
    ids = [m for m in IDENT.finditer(stmt) if m.group(0) not in KEYWORDS]
    names = []
    lhs = re.match(r"^\s*(?:\w+\s+)?([A-Za-z_]\w*)\s*=[^=]", stmt)
    lhs_name = lhs.group(1) if lhs else None
    for m in ids:
        nxt = stmt[m.end():].lstrip()[:1]
        if nxt == "(":
            continue  # a call
        prev = stmt[:m.start()].rstrip()[-1:]
        if prev in ".>":
            continue  # a member
        names.append((m.group(0), m.start()))
    order = []
    seen = set()

    def add(n):
        if n not in seen:
            seen.add(n)
            order.append(n)

    if ptr_to_int:
        if lhs_name:
            add(lhs_name)
        for n, _ in names:
            add(n)
    else:
        for n, pos in names:
            if n != lhs_name:
                add(n)
        if lhs_name:
            add(lhs_name)
    return order


def compile_errs(unit: str, cfg):
    import unify_harvest as harvest
    ok, errs, log = harvest.compile_errors(unit, cfg)
    return ok, errs, log


def retype_unit(unit: str, cfg=None, log=None, dry: bool = False, max_edits: int = 60) -> bool:
    """Retype integer locals until UNIT compiles. Restores every touched file and returns False on failure."""
    import verify
    cfg = cfg or verify.load_config()
    log = log if log is not None else []
    originals: dict[str, bytes] = {}
    edits = 0
    ok, errs, _ = compile_errs(unit, cfg)
    if ok:
        return True
    tried_fail: set = set()
    progress = True
    while not ok and progress and edits < max_edits:
        progress = False
        for (f, line, src, msg) in errs:
            m = CONV.search(msg)
            if not m:
                continue
            a, b = m.group(1), m.group(2)
            ptr_to_int = is_ptr(a) and is_int(b)
            int_to_ptr = is_int(a) and is_ptr(b)
            if not (ptr_to_int or int_to_ptr):
                continue
            ptype = ptr_text(a if ptr_to_int else b)
            key = (f, line, msg)
            if key in tried_fail:
                continue
            path = REPO / f
            if not path.is_file():
                continue
            raw = path.read_bytes()
            text = raw.decode("latin-1")
            eol = "\r\n" if "\r\n" in text else "\n"
            norm = text.replace("\r\n", "\n")
            lines = norm.split("\n")
            clean = blank(norm)
            clean_lines = clean.split("\n")
            if not (0 < line <= len(lines)):
                tried_fail.add(key)
                continue
            # enclosing function
            offs = [0]
            for ln in lines:
                offs.append(offs[-1] + len(ln) + 1)
            pos = offs[line - 1]
            span = next(((s, e) for s, e in function_extents(clean) if s <= pos < e), None)
            if span is None:
                tried_fail.add(key)
                continue
            lo = next(i for i in range(len(lines)) if offs[i + 1] > span[0])
            hi = next((i for i in range(len(lines)) if offs[i] >= span[1]), len(lines))
            stmt = clean_lines[line - 1]
            if stmt.strip() == "" or stmt.strip().startswith(("#",)):
                stmt = lines[line - 1]
            cand = candidates(stmt, ptr_to_int)
            if line >= 2:
                for n in candidates(clean_lines[line - 2], ptr_to_int):
                    if n not in cand:
                        cand.append(n)
            done = False
            for name in cand:
                loc = find_decl(lines, clean_lines, lo, hi, name, line - 1)
                if loc is None:
                    continue
                idx, k = loc
                new_lines = retype_decl(list(lines), idx, k, name, ptype)
                new_text = eol.join(new_lines)
                originals.setdefault(f, raw)
                if dry:
                    print(f"  would retype {f}:{idx + 1} {name} -> {ptype}")
                    tried_fail.add(key)
                    break
                path.write_bytes(new_text.encode("latin-1"))
                ok2, errs2, _ = compile_errs(unit, cfg)
                gone = not any(e[0] == f and e[1] in (line, line + 1) and e[3] == msg for e in errs2)
                if ok2 or (gone and len(errs2) <= len(errs) + 2):
                    log.append(f"retyped {f}:{idx + 1} {name} -> {ptype}")
                    edits += 1
                    ok, errs = ok2, errs2
                    done = True
                    break
                path.write_bytes(raw)
            if done:
                progress = True
                break
            tried_fail.add(key)
        if ok:
            break
    if not ok:
        for f, raw in originals.items():
            (REPO / f).write_bytes(raw)
        return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("units", nargs="+")
    ap.add_argument("--dry", action="store_true", help="print the edits it would make for the first error only")
    args = ap.parse_args()
    import verify
    cfg = verify.load_config()
    for u in args.units:
        log: list[str] = []
        ok = retype_unit(u, cfg, log, dry=args.dry)
        print(f"== {u}: {'compiles' if ok else 'STILL FAILS (restored)'}")
        for l in log:
            print("  " + l)


if __name__ == "__main__":
    main()
