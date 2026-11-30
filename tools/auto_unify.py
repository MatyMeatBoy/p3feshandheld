#!/usr/bin/env python3
"""Prototype-unification driver: collapse one function's declarations into one, verify, commit or revert.

Usage (run from a clean tree for the single-candidate modes; `python tools/decl_census.py` ranks the work):

    python tools/auto_unify.py [--limit N] [--commits M] [--addr A ...] [--min-units K] [--dry]   # next candidates by conflicting TUs
    python tools/auto_unify.py --implicit              # functions called with no prototype somewhere
    python tools/auto_unify.py --vendor --retry        # SDK functions whose real prototype is a rw shim header
    python tools/auto_unify.py --group ADDR... [--header include/X.h] [--auto-keep] [--keep FILE...] [--no-commit]
                                                       # several addresses, on top of hand edits already in the tree

`--group` writes the definition's prototype (or `--header`'s owner) into the header, renames every spelling, verifies every affected unit and
runs protos_lint on every touched unit; with `--auto-keep` a unit that fails to compile, would move a status or would be left with an
implicit call keeps its own text and is listed, so it can be fixed by hand (tools/unify_prep.py renames a family inside one unit,
tools/unify_harvest.py lists its compile errors). `build/state_base.json` is the status baseline: refresh it from a full verify report
after every merge (`cp build/full.json build/state_base.json; rm -f build/auto_state.json`).

For each candidate (a first-party function with a C definition, ranked by the number of conflicting
translation units) it
  1. writes the definition's prototype into the header that pairs with the definition's file,
  2. deletes every other declaration (file scope and block scope), renames second spellings in code,
     adds the header include where a unit still names the function without seeing it,
  3. verifies every unit that names the function or includes the header,
  4. commits (one function per commit) when no MATCH moved, nothing stopped compiling and no
     NONMATCHING got markedly worse; otherwise reverts and records why in build/proto_deferred.json.
State (gitignored, under build/): auto_state.json (status and nd of every function as of the last accepted commit),
proto_deferred.json (why a candidate was deferred; tools/gen_deferred_doc.py renders it for the playbook).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
import decl_census as dc  # noqa: E402

BUILD = REPO / "build"
BUILD.mkdir(exist_ok=True)
STATE = BUILD / "auto_state.json"
DEFERRED = BUILD / "proto_deferred.json"
BASELINE = BUILD / "state_base.json"
CACHE = BUILD / ".decl_census_cache.pkl"
GHIDRA = re.compile(r"\b(?:param_\d+|[a-z]?[iufspcb]Var\d+|in_\w+|unaff_\w+|local_\w+)\b")


_CEN = None


def get_census() -> dc.Census:
    """One census for the whole run: a full scan once, then only the files that changed are re-read."""
    global _CEN
    if _CEN is None:
        _CEN = dc.Census(REPO, BASELINE)
        _CEN.scan(cache=CACHE)
    else:
        _CEN.refresh()
    return _CEN


def sh(args, **kw):
    return subprocess.run(args, capture_output=True, text=True, cwd=REPO, **kw)


def git_clean() -> bool:
    out = sh(["git", "status", "--porcelain", "--", "src", "include", "docs", "config"]).stdout
    return not out.strip()


def load_json(path: Path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else default


def norm(p) -> str:
    return str(p).replace("\\", "/")


def key_of(r: dict) -> str:
    return f"{r['addr']}|{norm(r.get('source') or r['file'])}"


def load_state() -> dict:
    st = load_json(STATE, None)
    if st is None:
        st = {}
        for r in json.loads(BASELINE.read_text(encoding="utf-8"))["results"]:
            if isinstance(r.get("addr"), str):
                st[key_of(r)] = [r["status"], r.get("normalized_diff")]
        save_state(st)
    return st


def save_state(st: dict):
    STATE.write_text(json.dumps(st), encoding="utf-8")


# ----------------------------------------------------------------------------- editing

def line_span(text: str, a: int, b: int):
    """Widen [a, b) to whole lines when only whitespace shares them; else keep it tight.

    A deletion that would leave two blank lines in a row, or a blank line right after `{`, takes the
    following blank line with it."""
    nl = chr(10)
    ls = text.rfind(nl, 0, a) + 1
    le = text.find(nl, b)
    le = len(text) if le < 0 else le + 1
    if text[ls:a].strip() or text[b:le].strip():
        return a, b, False
    if ls == 0:
        prev_line = ""
    else:
        pe = ls - 1
        ps = text.rfind(nl, 0, pe) + 1
        prev_line = text[ps:pe].strip()
    ne = text.find(nl, le)
    nxt = text[le:ne + 1] if ne >= 0 else ""
    if (ls == 0 or prev_line in ("", "{")) and nxt and nxt.strip() == "":
        le += len(nxt)
    return ls, le, True


def decl_spans(c: dc.Census, rel: str, addr: str):
    """[(a, b, name)] of every non-definition declaration at ADDR in REL (file and block scope)."""
    text, clean = c.files[rel], c.clean[rel]
    out = []
    for start, end, item, kind in dc.protos.top_level_items(text, clean):
        cl = clean[start:end]
        lead = len(cl) - len(cl.lstrip())
        if kind == "stmt":
            p = dc.parse_function(cl, False, c.td)
            if p and c.symbols.resolve(p.name) == addr:
                out.append((start + lead, end, p.name))
            elif "(" not in cl:
                # `extern code FUN_x;`: a function symbol declared as a function-pointer variable
                m = re.match(r"\s*extern\s+(\w+)\s+(\w+)\s*;\s*$", cl)
                if m and m.group(1) in c.td.fnptr and c.symbols.resolve(m.group(2)) == addr:
                    out.append((start + lead, end, m.group(2)))
        elif kind == "block" and "extern" in cl:
            brace = cl.find("{")
            if brace < 0:
                continue
            for m in dc.EXTERN_STMT.finditer(cl[brace:]):
                p = dc.parse_function("extern" + m.group(1) + ";", False, c.td)
                if p and c.symbols.resolve(p.name) == addr:
                    a = start + brace + m.start()
                    out.append((a, a + (m.end() - m.start()), p.name))
    return out


HEADER_OVERRIDE = None


def header_for(def_file: str, census: dc.Census | None = None):
    """The include/ header that pairs with the definition's file; for a part, the unit's header."""
    if HEADER_OVERRIDE is not None:
        return REPO / HEADER_OVERRIDE
    files = [def_file]
    if census is not None:
        files += sorted(census.tus.get(def_file, ()))
    for f in files:
        base = os.path.splitext(f)[0]
        if base.startswith("src/"):
            base = "include/" + base[4:]
        for cand in (base, os.path.join(os.path.dirname(base), os.path.basename(base).lstrip("_"))):
            p = REPO / (cand + ".h")
            if p.is_file():
                return p
    return None


def reach(c: dc.Census, src: str) -> set:
    seen, stack = set(), [src]
    while stack:
        f = stack.pop()
        if f in seen:
            continue
        seen.add(f)
        stack.extend(c.edges.get(f, ()))
    return seen


def guard_name(rel: str) -> str:
    base = os.path.splitext(rel[len("include/"):])[0]
    return re.sub(r"\W", "_", base).upper() + "_H"


def new_header_text(rel: str, eol: str) -> str:
    g = guard_name(rel)
    return eol.join([f"#ifndef {g}", f"#define {g}", "", '#include "Utils.h"', "", "#endif"])


def ensure_type_includes(c: dc.Census, hrel: str, proto: str, def_unit_files: set, log: list[str]) -> list[str]:
    """Add #include lines to the header for the project types the prototype names.

    A type is taken from a header the definition's own unit already includes. Returns the
    (header-relative) includes added; a type no header defines goes to LOG."""
    have = reach(c, hrel)
    added = []
    text = (REPO / hrel).read_bytes().decode("latin-1")
    for name in sorted(set(re.findall(r"\b[A-Za-z_]\w*\b", proto))):
        files = c.typedef_files.get(name)
        if not files or name in ("u8", "s8", "u16", "s16", "u32", "s32", "u64", "s64", "f32", "f64"):
            continue
        if any(f in have for f in files):
            continue
        cands = [f for f in files if f.endswith(".h") and f in def_unit_files and f != hrel]
        cands = cands or [f for f in files if f.endswith(".h") and f != hrel]
        if not cands:
            log.append(f"type {name} is only defined in a .c file")
            continue
        inc = sorted(cands, key=lambda f: (len(f), f))[0]
        added.append(inc[len("include/"):])
        have |= reach(c, inc)
    if added:
        eol = "\r\n" if "\r\n" in text else "\n"
        lines = text.split(eol)
        # after the last #include of the leading block, else after the guard's #define
        last = -1
        for i, l in enumerate(lines[:40]):
            if re.match(r'\s*#\s*include\s*[<"]', l):
                last = i
            elif re.match(r"\s*#\s*define\s+\w+\s*$", l) and last < 0 and i < 6:
                last = i
        for k, inc in enumerate(added):
            lines.insert(last + 1 + k, f'#include "{inc}"')
        (REPO / hrel).write_bytes(eol.join(lines).encode("latin-1"))
    return added


def insert_prototype(htext: str, proto: str) -> str:
    nl = "\r\n" if "\r\n" in htext else "\n"
    lines = htext.split(nl)
    last_endif = max((i for i, l in enumerate(lines) if re.match(r"\s*#\s*endif", l)), default=-1)
    guarded = any(re.match(r"\s*#\s*ifndef\s+\w+", l) for l in lines[:12])
    at = last_endif if (guarded and last_endif >= 0) else len(lines)
    # keep a blank line before the guard's #endif, and none doubled
    while at > 0 and lines[at - 1].strip() == "":
        at -= 1
    lines.insert(at, proto)
    if at + 1 < len(lines) and lines[at + 1].strip() != "" and guarded:
        lines.insert(at + 1, "")
    return nl.join(lines)


def canonical(entry: dict, census: dc.Census) -> str | None:
    """The one spelling: the definition's name, unless that is a placeholder and exactly one real
    name is registered for the address (then the definition takes the real name too)."""
    d = entry["definition"]
    if not dc.PLACEHOLDER.match(d["name"]):
        return d["name"]
    real = [n for n in census.symbols.names_at.get(entry["addr"], []) if not dc.PLACEHOLDER.match(n)]
    real = [n for n in real if n in entry["names"]]
    if not real:
        return d["name"]          # every spelling is a placeholder: the definition's wins
    return real[0] if len(real) == 1 else None


def build_proto(entry: dict, canon: str) -> str | None:
    d = entry["definition"]
    if not d or not d.get("proto"):
        return None
    proto = d["proto"]
    if GHIDRA.search(proto):
        return None
    m = re.match(r"^(.*?)\b(\w+)\((.*)\)$", proto, re.S)
    if not m or m.group(2) != d["name"]:
        return None
    return f"{m.group(1)}{canon}({m.group(3)});"


def apply_unify(c: dc.Census, entry: dict, header: Path, proto: str, canon: str, log: list[str]) -> dict:
    addr = entry["addr"]
    names = set(entry["names"])
    edits: dict[str, list] = {}
    decl_files = {g.split(":")[0] for dgrp in entry["declarations"] for g in dgrp["files"]}
    for n in entry["names"]:
        decl_files |= set(c.name_files.get(n, ()))
    for rel in sorted(decl_files):
        if c.is_vendor_file(rel) or rel in KEEP_FILES:
            continue
        for a, b, name in decl_spans(c, rel, addr):
            la, lb, whole = line_span(c.files[rel], a, b)
            edits.setdefault(rel, []).append((la, lb, ""))
            prev = c.files[rel][:la].rstrip("\r\n").rsplit("\n", 1)[-1].strip()
            if prev.startswith("//") or prev.endswith("*/"):
                log.append(f"comment above a deleted declaration: {rel}:{c.files[rel].count(chr(10), 0, a) + 1}: {prev[:80]}")
    spans_of = {rel: [(x, y) for x, y, _ in es] for rel, es in edits.items()}
    for n in sorted(names - {canon}):
        for rel in sorted(c.name_files.get(n, ())):
            if c.is_vendor_file(rel) or rel in KEEP_FILES:
                continue
            for m in re.finditer(r"\b" + re.escape(n) + r"\b", c.clean[rel]):
                a, b = m.span()
                if any(x <= a < y for x, y in spans_of.get(rel, ())):
                    continue
                edits.setdefault(rel, []).append((a, b, canon))
            # macro bodies are blanked in the clean text: rename them in the raw text
            raw = c.files[rel]
            for ma, mb in c.macro_bodies(rel):
                for m in re.finditer(r"\b" + re.escape(n) + r"\b", raw[ma:mb]):
                    edits.setdefault(rel, []).append((ma + m.start(), ma + m.end(), canon))
    hrel = header.relative_to(REPO).as_posix()
    in_header = edits.pop(hrel, None)
    replaced = False
    if in_header:
        # replace the first declaration in place (keeping its position among its neighbours)
        htext0 = c.files[hrel]
        spans = sorted(decl_spans(c, hrel, addr))
        a, b, _name = spans[0]
        rest = [(x, y, "") for x, y, _n in spans[1:]]
        new_text = htext0[:a] + proto + htext0[b:]
        # apply the deletions of the other declarations (shift-safe: later spans first)
        edits_h = [(a, b, proto)] + [(line_span(htext0, x, y)[0], line_span(htext0, x, y)[1], "") for x, y, _n in spans[1:]]
        text = htext0
        for ea, eb, rep_ in sorted(edits_h, key=lambda e: -e[0]):
            text = text[:ea] + rep_ + text[eb:]
        (REPO / hrel).write_bytes(text.encode("latin-1"))
        replaced = True
    for rel, es in edits.items():
        text = c.files[rel]
        for a, b, rep in sorted(es, key=lambda e: -e[0]):
            text = text[:a] + rep + text[b:]
        (REPO / rel).write_bytes(text.encode("latin-1"))
    if not replaced:
        htext = header.read_bytes().decode("latin-1")
        header.write_bytes(insert_prototype(htext, proto).encode("latin-1"))
    return dict(files=sorted(set(edits) | {hrel}), names=sorted(names), edits=len(edits),
                header_replaced=replaced)


def add_includes(c2: dc.Census, header_name: str, hrel: str, names: set[str], log: list[str]) -> list[str]:
    units = set()
    for n in names:
        for rel in c2.name_files.get(n, ()):
            for u in c2.tus.get(rel, ({rel} if rel.endswith(".c") else set())):
                units.add(u)
    changed = []
    for u in sorted(units):
        if c2.is_vendor_file(u) or u in c2.tus.get(hrel, set()):
            continue
        text, clean = c2.files[u], c2.clean[u]
        m0 = re.search(r"\S", clean)
        first_code = m0.start() if m0 else len(text)
        incs = [m for m in re.finditer(r'^[ \t]*#[ \t]*include[ \t]*[<"][^\n]*', text, re.M)
                if m.start() < first_code and not m.group(0).rstrip().endswith('.c"')]
        if not incs:
            log.append(f"{u}: no leading include block; include not added")
            continue
        at = incs[-1].end()
        cr = "\r" if text[at - 1:at] == "\r" else ""
        # the matched line keeps its own ending; the new line gets the same one
        text = text[:at] + "\n" + f'#include "{header_name}"' + cr + text[at:]
        (REPO / u).write_bytes(text.encode("latin-1"))
        changed.append(u)
    return changed


# ---------------------------------------------------------------------------- verifying

JOBS = 1


def verify_units(units: list[str], out: Path) -> dict:
    # a batch touches many units: compile them in a process pool (tools/verify_par.py writes the same report)
    if JOBS > 1 and len(units) >= 6:
        cmd = [sys.executable, "tools/verify_par.py", "-j", str(JOBS), *units, "--json", str(out)]
    else:
        cmd = [sys.executable, "tools/verify.py", *units, "--json", str(out)]
    if out.is_file():
        out.unlink()
    r = sh(cmd)
    if not out.is_file():
        raise RuntimeError("verify produced no report: " + r.stderr[-500:])
    return json.loads(out.read_text(encoding="utf-8"))


def first_error(detail: str) -> str:
    lines = [l for l in str(detail).splitlines() if l.startswith("#") and "MWCIncludes" not in l]
    keep = []
    for i, l in enumerate(lines):
        if "Error:" in l:
            keep = lines[max(0, i - 2):i + 4]
            break
    return " | ".join(x.lstrip("# ").strip() for x in keep)[:400]


def first_diff(file_rel: str, name: str) -> str:
    r = sh([sys.executable, "tools/fndiff.py", file_rel, name])
    rows = [l for l in r.stdout.splitlines() if re.match(r"\s+\d+ !", l)]
    return " // ".join(" ".join(x.split()) for x in rows[:2])


REDECL = re.compile(r"identifier '(\w+)\(")
LAST_REDECL: set = set()


def evaluate(report: dict, state: dict):
    """-> (fatal reasons, nd notes, stale notes, new state entries)."""
    fatal, notes, stale, entries = [], [], [], {}
    comp = {}
    LAST_REDECL.clear()
    seen_detail = set()
    for r in report["results"]:
        if r["status"] == "COMPILE_ERROR":
            comp.setdefault(norm(r["file"]), first_error(r.get("detail", "")))
            det = str(r.get("detail", ""))
            if det not in seen_detail:
                seen_detail.add(det)
                LAST_REDECL.update(REDECL.findall(det))
            continue
        k = key_of(r)
        entries[k] = [r["status"], r.get("normalized_diff")]
        old = state.get(k)
        if old is None:
            continue
        ost, ond = old
        nst, nnd = r["status"], r.get("normalized_diff")
        if ost == nst:
            if nst == "NONMATCHING" and ond is not None and nnd is not None and nnd != ond:
                if nnd > ond:   # a NONMATCHING function must not get worse (improvements are only noted)
                    fatal.append(dict(kind="nd", addr=r["addr"], name=r["name"], file=norm(r["file"]),
                                      old=ond, new=nnd))
                else:
                    notes.append(f"{r['name']} nd {ond} -> {nnd} ({norm(r.get('source') or r['file'])})")
            continue
        if ost == "NONMATCHING" and nst in ("STALE_NONMATCHING", "MATCH"):
            stale.append(f"{r['name']} ({norm(r.get('source') or r['file'])}) nd {ond} -> 0")
            continue
        fatal.append(dict(kind="status", addr=r["addr"], name=r["name"], file=norm(r["file"]),
                          old=ost, new=nst, nd=nnd))
    for f, err in comp.items():
        fatal.append(dict(kind="compile", file=f, error=err))
    return fatal, notes, stale, entries


# ------------------------------------------------------------------------------- driver

SHIM_HEADERS = ("include/rw/rwplcore.h", "include/rw/rwcore.h", "include/rw/rpworld.h", "include/rw/rtanim.h",
                "include/rw/rphanim.h", "include/rw/rpusrdat.h", "include/rw/rprandom.h", "include/rw/rtquat.h",
                "include/rw/rt2danim.h")


def vendor_candidates(census: dc.Census, deferred: dict, min_units: int, only):
    """SDK functions (vendor definition) whose real prototype is a shim-header declaration."""
    data = census.build()
    out = []
    for e in data["vendor"]:
        if only and e["addr"] not in only:
            continue
        if e["addr"] in deferred or e["addr"] in SKIP_ADDRS or e["n_conflicting_units"] < min_units:
            continue
        # first-party units only: a vendor file naming it is not counted
        grp = None
        for g in e["declarations"]:
            for f in g["files"]:
                if f.split(":")[0] in SHIM_HEADERS:
                    grp = (g, f.split(":")[0])
                    break
            if grp:
                break
        if not grp or grp[0]["kinds"]:
            continue
        g, hdr = grp
        name = g["name"]
        if census.symbols.addr_of.get(name) != e["addr"]:
            continue
        if not (set(e["kinds"]) - {"ghidra_names"}):
            continue
        e = dict(e)
        e["_vendor"] = dict(header=hdr, proto=g["proto"].rstrip(";") + ";", canon=name)
        out.append(e)
    out.sort(key=lambda e: (-e["n_conflicting_units"], e["addr"]))
    return out


def implicit_candidates(census: dc.Census, deferred: dict, min_units: int, only):
    """Functions with a C definition that some unit calls with no prototype in scope."""
    census.assign_addresses()
    by_addr: dict = {}
    for d in census.decls:
        if d.addr:
            by_addr.setdefault(d.addr, []).append(d)
    declared: dict = {}
    for d in census.decls:
        declared.setdefault(d.file, set()).add(d.name)
    fnptr_vars: dict = {}
    for rel, clean in census.clean.items():
        for m in re.finditer(r"\bextern\s+(\w+)\s+(\w+)\s*;", clean):
            if m.group(1) in census.td.fnptr:
                fnptr_vars.setdefault(rel, set()).add(m.group(2))
    names = set(census.symbols.func_names) | {d.name for d in census.decls if d.kind in ("def", "asm")}
    call = re.compile(r"(?<![\w.>])([A-Za-z_]\w*)\s*\(")
    implicit: dict = {}
    for u in sorted(f for f in census.files if f.endswith(".c") and not any(f in o for o in census.edges.values())):
        if census.is_vendor_file(u) or u.startswith(dc.SKIP_PREFIXES):
            continue
        files = reach(census, u)
        vis = set()
        for f in files:
            vis |= declared.get(f, set()) | fnptr_vars.get(f, set())
        for f in files:
            if not f.endswith(".c"):
                continue
            seen = set()
            for m in call.finditer(census.clean[f]):
                n = m.group(1)
                if n in seen or n not in names or n in vis:
                    continue
                seen.add(n)
                a = census.symbols.resolve(n)
                if a:
                    implicit.setdefault(a, set()).add(u)
    out = []
    for addr, units in implicit.items():
        if only and addr not in only:
            continue
        if addr in deferred or addr in SKIP_ADDRS or len(units) < min_units:
            continue
        decls = by_addr.get(addr, [])
        defs = [d for d in decls if d.kind == "def" and not d.static]
        if not defs or census.is_vendor_file(defs[0].file):
            continue
        e = census.entry_for(addr, decls)
        if not e["definition"] or e["definition"]["proto"] is None or e["asm_only"]:
            continue
        e["n_conflicting_units"] = len(units)
        e["_implicit_units"] = sorted(units)
        out.append(e)
    out.sort(key=lambda e: (-e["n_conflicting_units"], e["addr"]))
    return out


def candidates(census: dc.Census, deferred: dict, min_units: int, only: list[str] | None):
    data = census.build()
    out = []
    for e in data["conflicts"]:
        if only and e["addr"] not in only:
            continue
        if e["addr"] in deferred or e["addr"] in SKIP_ADDRS:
            continue
        d = e["definition"]
        if not d or d["proto"] is None or d["static"] or e["asm_only"]:
            continue
        if e["n_conflicting_units"] < min_units:
            continue
        if not set(e["kinds"]) & {"return", "param_count", "param_types", "knr", "names"}:
            continue
        out.append(e)
    out.sort(key=lambda e: (-e["n_conflicting_units"], e["addr"]))
    return out


def ownerless_candidates(census: dc.Census, deferred: dict, min_units: int, only: list[str] | None):
    """Non-static functions defined in a .c and declared only locally in other .c files (no header declaration), whose
    declarations all agree: the prototype is moved into the owner header and the local copies go."""
    census.assign_addresses()
    by_addr: dict = {}
    for d in census.decls:
        if d.addr:
            by_addr.setdefault(d.addr, []).append(d)
    out = []
    for addr, ds in by_addr.items():
        if only and addr not in only:
            continue
        if addr in deferred or addr in SKIP_ADDRS:
            continue
        defs = [d for d in ds if d.kind == "def" and not d.static]
        if len(defs) != 1 or defs[0].sig is None:
            continue
        if defs[0].file.startswith(("src/rw/", "src/sce/", "src/cri/", "src/lib/", "src/libc", "src/libcdvd")):
            continue
        if any(d.file.startswith("include/") for d in ds if d.kind == "decl"):
            continue
        local = sorted({d.file for d in ds if d.kind == "decl" and d.file.startswith("src/") and d.file != defs[0].file})
        if len(local) < min_units:
            continue
        e = census.entry_for(addr, ds)
        if e["vendor"] or not e["definition"] or e["definition"]["proto"] is None or e["asm_only"]:
            continue
        e = dict(e)
        e["n_conflicting_units"] = len(local)
        e["kinds"] = e.get("kinds") or ["names"]
        out.append(e)
    out.sort(key=lambda e: (-e["n_conflicting_units"], e["addr"]))
    return out


def fcl_units_naming(names: set[str]) -> list[str]:
    """src/Event/Fcl units that name the function: not edited (deferred lane), but verified."""
    pat = "|".join(re.escape(n) for n in sorted(names))
    r = sh(["rg", "-l", "-w", pat, "src/Event/Fcl", "include/Event/Fcl"])
    files = [norm(l) for l in r.stdout.splitlines() if l.strip()]
    units = sorted(f for f in files if f.endswith(".c") and f.startswith("src/Event/Fcl/"))
    if any(f.endswith(".h") for f in files):
        # a header only Fcl units include: verify every Fcl unit
        units = sorted({norm(p.relative_to(REPO)) for p in (REPO / "src/Event/Fcl").glob("*.c")})
    return units


def defer(deferred: dict, e: dict, reason: str, detail):
    deferred[e["addr"]] = dict(name=e["name"], definition=e["definition"], kinds=e["kinds"],
                               units=e["n_conflicting_units"], reason=reason, detail=detail,
                               when=time.strftime("%Y-%m-%d %H:%M"))
    DEFERRED.write_text(json.dumps(deferred, indent=1), encoding="utf-8")


KEEP_FAILED = False
KEEP_FILES: set = set()
AUTO_KEEP = False
RETYPE = False
KEEP_STATUS = False
DRY_NOFIX = False
SKIP_ADDRS = {"004c32a0"}   # RwMatrixInvert is handled outside the unifier


def revert():
    if KEEP_FAILED:
        return
    sh(["git", "checkout", "--", "src", "include", "docs", "config"])
    sh(["git", "clean", "-fdq", "--", "src", "include"])


BY_ADDR: dict = {}
IN_PROGRESS: set = set()


def process(e: dict, state: dict, deferred: dict, dry: bool, census_ref=None, depth: int = 0) -> str:
    res = process_once(e, state, deferred, dry, census_ref)
    if not res.startswith("DEFER") or depth >= 2 or dry:
        return res
    names = sorted(LAST_REDECL)
    if not names:
        return res
    # a newly included header collides with another function's local declarations: unify those first
    cens = census_ref
    landed_any = False
    IN_PROGRESS.add(e["addr"])
    for n in names:
        a = cens.symbols.resolve(n) if cens is not None else None
        g = BY_ADDR.get(a) if a else None
        if g is None or g["addr"] in IN_PROGRESS or g["addr"] in deferred:
            continue
        sub = process(g, state, deferred, dry, census_ref, depth + 1)
        print(f"        dep {sub}", flush=True)
        landed_any = landed_any or sub.startswith("LAND")
    IN_PROGRESS.discard(e["addr"])
    if not landed_any:
        return res
    deferred.pop(e["addr"], None)
    return process_once(e, state, deferred, dry, census_ref)


def apply_entry(e: dict, deferred: dict, census_ref):
    """Edit the tree for one function. -> (plan, None) or (None, skip message)."""
    addr = e["addr"]
    d = e["definition"]
    tag = f"{addr} {e['name']} ({e['n_conflicting_units']} TUs)"
    vend = e.get("_vendor")
    header = (REPO / vend["header"]) if vend else header_for(d["file"], census_ref)
    created = False
    if header is None:
        # create include/<path of the definition's unit>.h (the header that will own its prototypes)
        unit = sorted(census_ref.tus.get(d["file"], {d["file"]}))[0] if census_ref is not None else d["file"]
        base = os.path.splitext(unit)[0]
        if not base.startswith("src/"):
            defer(deferred, e, "no-header", f"no include/ header pairs with {d['file']}")
            return None, f"SKIP  {tag}: no header for {d['file']}"
        rel_new = "include/" + base[len("src/"):].lstrip("_") + ".h"
        header = REPO / rel_new
        eol = "\r\n" if "\r\n" in (REPO / unit).read_bytes().decode("latin-1") else "\n"
        header.parent.mkdir(parents=True, exist_ok=True)
        header.write_bytes(new_header_text(rel_new, eol).encode("latin-1"))
        created = True
    c = get_census()
    c.assign_addresses()
    canon = vend["canon"] if vend else canonical(e, c)
    if canon is None:
        defer(deferred, e, "rename-definition", f"definition is {d['name']}; real names {e['names']} are ambiguous")
        return None, f"SKIP  {tag}: no single canonical name"
    proto = vend["proto"] if vend else build_proto(e, canon)
    if proto is None:
        defer(deferred, e, "no-proto", "definition prototype has Ghidra parameter names or cannot be parsed")
        return None, f"SKIP  {tag}: definition has Ghidra parameter names"
    fcl_units = fcl_units_naming(set(e["names"]))
    log: list[str] = []
    before_units = set()
    for n in e["names"]:
        for rel in c.name_files.get(n, ()):
            before_units |= c.tus.get(rel, ({rel} if rel.endswith(".c") else set()))
    try:
        info = apply_unify(c, e, header, proto, canon, log)
    except Exception as ex:  # noqa: BLE001
        revert()
        defer(deferred, e, "edit-failed", str(ex))
        return None, f"SKIP  {tag}: edit failed: {ex}"
    hrel = header.relative_to(REPO).as_posix()
    hname = hrel[len("include/"):]
    c1 = get_census()
    unit_files = set()
    for u in c1.tus.get(d["file"], {d["file"]}):
        unit_files |= reach(c1, u)
    type_incs = [] if vend else ensure_type_includes(c1, hrel, proto, unit_files, log)
    if type_incs:
        log.append("header includes added: " + ", ".join(type_incs))
    if created:
        log.append("header created: " + hrel)
    c2 = get_census()
    added = add_includes(c2, hname, hrel, set(info["names"]), log)
    if added:
        c2 = get_census()
    units = set(before_units) | set(added)
    units |= c2.tus.get(hrel, set())
    for f in info["files"]:
        units |= c2.tus.get(f, ({f} if f.endswith(".c") else set()))
    units |= set(fcl_units)
    units = {u for u in units if u.endswith(".c") and not c2.is_vendor_file(u)}
    return dict(e=e, tag=tag, canon=canon, proto=proto, hname=hname, info=info, added=added, units=units,
                named=(set(before_units) | set(added)), log=log), None


INT_CAST = re.compile(r"^\(\s*(?:u8|s8|u16|s16|u32|s32|u64|s64|int|unsigned|unsigned int|long|uintptr_t)\s*\)\s*")


def split_args(s: str):
    out, depth, cur = [], 0, []
    for ch in s:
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


def strip_arg_casts(line: str, names) -> str:
    """Drop integer casts on the arguments of the calls to NAMES in one source line."""
    for name in names:
        pos = 0
        while True:
            m = re.search(r"\b" + re.escape(name) + r"\s*\(", line[pos:])
            if not m:
                break
            start = pos + m.end()
            depth, i = 1, start
            while i < len(line) and depth:
                depth += (line[i] == "(") - (line[i] == ")")
                i += 1
            if depth:
                break
            end = i - 1
            args = split_args(line[start:end])
            new = []
            for a in args:
                lead = a[:len(a) - len(a.lstrip())]
                body = a.lstrip()
                while True:
                    m2 = INT_CAST.match(body)
                    if not m2:
                        break
                    body = body[m2.end():]
                new.append(lead + body)
            line = line[:start] + ",".join(new) + line[end:]
            pos = start + 1
    return line


def autofix_casts(units: list, names, log: list):
    """Remove integer casts at the call sites the compiler rejected. Returns the files edited."""
    import unify_harvest as harvest
    import verify
    cfg = verify.load_config()
    edited = set()
    for u in units:
        ok, errs, _log = harvest.compile_errors(u, cfg)
        if ok:
            continue
        for f, line, src, msg in errs:
            if "implicit conversion" not in msg:
                continue
            path = REPO / f
            if not path.is_file():
                continue
            text = path.read_bytes().decode("latin-1")
            eol = "\r\n" if "\r\n" in text else "\n"
            lines = text.split(eol)
            if not (0 < line <= len(lines)):
                continue
            new = strip_arg_casts(lines[line - 1], names)
            if new != lines[line - 1]:
                lines[line - 1] = new
                path.write_bytes(eol.join(lines).encode("latin-1"))
                edited.add(f)
                log.append(f"cast removed: {f}:{line}")
    return sorted(edited)


def describe(fatal) -> str:
    return "; ".join(
        (f"{f['name']} {f['old']}->{f['new']}" if f["kind"] == "status" else
         f"{f['name']} nd {f['old']}->{f['new']}" if f["kind"] == "nd" else
         f"{f['kind']} {f['file']}: {f['error'][:90]}") for f in fatal[:3])


def commit_message(plans, notes, stale, extra_msg=None) -> str:
    lines = []
    if extra_msg:
        lines += [extra_msg, ""]
    else:
        pl = plans[0]
        lines += [f"{pl['canon']}: one prototype in {pl['hname']} ({pl['proto'].rstrip(';')})", ""]
    for pl in plans:
        info, e, canon = pl["info"], pl["e"], pl["canon"]
        if extra_msg:
            lines.append(f"{canon}: {pl['proto'].rstrip(';')} in {pl['hname']}")
        lines.append(f"{len(e['declarations'])} distinct declarations in {info['edits']} files collapse to one"
                     + (f"; spellings renamed: {', '.join(n for n in info['names'] if n != canon)}"
                        if len(info["names"]) > 1 else "") + ".")
        if pl["added"]:
            lines.append("Include added: " + ", ".join(pl["added"]))
        if pl["log"]:
            lines.append("Review: " + "; ".join(pl["log"][:4]))
    if notes:
        lines.append("NONMATCHING nd moved: " + "; ".join(notes[:8]))
    if stale:
        lines.append("NONMATCHING now matches (tag not flipped): " + "; ".join(stale))
    return "\n".join(lines)


def process_once(e: dict, state: dict, deferred: dict, dry: bool, census_ref=None) -> str:
    plan, skip = apply_entry(e, deferred, census_ref)
    if plan is None:
        return skip
    tag, canon = plan["tag"], plan["canon"]
    units = sorted(plan["units"])
    report = verify_units(units, BUILD / "auto_check.json")
    fatal, notes, stale, entries = evaluate(report, state)
    if fatal and all(f["kind"] == "compile" for f in fatal) and not DRY_NOFIX:
        bad = sorted({f["file"] for f in fatal})
        fixed = autofix_casts(bad, set(plan["info"]["names"]), plan["log"])
        if fixed:
            report = verify_units(units, BUILD / "auto_check.json")
            fatal, notes, stale, entries = evaluate(report, state)
    if not fatal:
        for u, n, a in lint_excess(units):
            fatal.append(dict(kind="lint", file=u, error=f"{n} calls with no prototype, baseline allows {a}"))
    if fatal:
        for f in fatal[:4]:
            if f["kind"] == "status":
                f["diff"] = first_diff(f["file"], f["name"])
        revert()
        kinds = sorted({f["kind"] for f in fatal})
        defer(deferred, e, "+".join(kinds), fatal[:12])
        return f"DEFER {tag}: " + describe(fatal)
    if dry:
        revert()
        return f"OK(dry) {tag}"
    state.update(entries)
    save_state(state)
    sh(["git", "add", "-A", "src", "include"])
    r = sh(["git", "commit", "-q", "-m", commit_message([plan], notes, stale)])
    if r.returncode:
        return f"FAIL  {tag}: commit failed {r.stderr[-200:]}"
    sha = sh(["git", "rev-parse", "--short", "HEAD"]).stdout.strip()
    extra = ""
    if notes:
        extra += f" nd:{len(notes)}"
    if stale:
        extra += f" STALE:{len(stale)} {stale}"
    if plan["log"]:
        extra += f" review:{len(plan['log'])}"
    return f"LAND  {tag} {sha} units={len(units)}{extra}"



def lint_excess(units: list[str]) -> list:
    """[(unit, count, allowed)] for units whose calls with no prototype exceed the protos_lint baseline."""
    base_f = REPO / "config" / "protos_lint_baseline.json"
    base = json.loads(base_f.read_text(encoding="utf-8")) if base_f.is_file() else {}
    base = base.get("units", base) if isinstance(base, dict) else {}
    import protos_lint
    roots = set(protos_lint.first_party_units())
    units = [u for u in units if norm(u) in roots]
    if not units:
        return []
    r = sh([sys.executable, "tools/protos_lint.py", *units])
    out = []
    for m in re.finditer(r"^(\S+): (\d+) call\(s\) with no prototype", r.stdout, re.M):
        u, n = norm(m.group(1)), int(m.group(2))
        if n > base.get(u, 0):
            out.append((u, n, base.get(u, 0)))
    return out


def process_group(entries: list, state: dict, deferred: dict, census_ref, message: str, no_commit: bool):
    """Unify several functions in one commit on top of hand edits already in the tree.

    Nothing is reverted on failure: the compile errors and status changes are printed so the hand
    edits can be completed."""
    plans = []
    for e in entries:
        plan, skip = apply_entry(e, deferred, census_ref)
        if plan is None:
            print("  ", skip)
            continue
        plans.append(plan)
        print("   applied", plan["tag"], flush=True)
    units = set()
    for pl in plans:
        units |= pl["units"]
    dirty = sh(["git", "diff", "--name-only", "--", "src", "include"]).stdout.split()
    c3 = get_census()
    for f in dirty:
        f = norm(f)
        units |= c3.tus.get(f, ({f} if f.endswith(".c") else set()))
    units = sorted(u for u in units if u.endswith(".c") and not c3.is_vendor_file(u))
    print(f"   verifying {len(units)} units", flush=True)
    report = verify_units(units, BUILD / "auto_check.json")
    fatal, notes, stale, entries_ = evaluate(report, state)
    kept = []
    rounds = 0
    owners = set()
    for pl in plans:
        owners.add(norm(pl["e"].get("definition", {}).get("file", "")))
    retyped = []
    while fatal and AUTO_KEEP and rounds < 8 and all(
            f["kind"] == "compile" or (KEEP_STATUS and f["kind"] == "status" and norm(f["file"]) not in owners)
            for f in fatal):
        rounds += 1
        bad = sorted({f["file"] for f in fatal})
        c4 = get_census()
        for u in bad:
            if RETYPE and u not in retyped and any(f["kind"] == "compile" and f["file"] == u for f in fatal):
                import unify_retype
                import verify as _verify
                rlog: list = []
                if unify_retype.retype_unit(u, _verify.load_config(), rlog):
                    retyped.append(u)
                    for l in rlog:
                        print("   " + l, flush=True)
                    print(f"   retyped {u}", flush=True)
                    continue
            files = [f for f, us in c4.tus.items() if u in us and f.endswith(".c")] or [u]
            for f in files:
                sh(["git", "checkout", "--", f])
            kept.append(u)
            print(f"   keep (restored) {u}", flush=True)
        report = verify_units(units, BUILD / "auto_check.json")
        fatal, notes, stale, entries_ = evaluate(report, state)
    # a unit whose declaration was dropped but whose prototype is not in scope compiles with an implicit call:
    # the status check cannot see it, protos_lint can
    if not fatal:
        excess = lint_excess(units)
        if excess and AUTO_KEEP:
            c5 = get_census()
            for u, n, a in excess:
                files = [f for f, us in c5.tus.items() if u in us and f.endswith(".c")] or [u]
                for f in files:
                    sh(["git", "checkout", "--", f])
                kept.append(u)
                print(f"   keep (restored, {n} undeclared calls vs {a}) {u}", flush=True)
            report = verify_units(units, BUILD / "auto_check.json")
            fatal, notes, stale, entries_ = evaluate(report, state)
        elif excess:
            for u, n, a in excess:
                fatal.append(dict(kind="lint", file=u, error=f"{n} calls with no prototype, baseline allows {a}"))
    if kept:
        for pl in plans:
            pl["log"].append("units keeping their own declaration: " + ", ".join(kept))
    if fatal:
        for f in fatal[:6]:
            if f["kind"] == "status":
                f["diff"] = first_diff(f["file"], f["name"])
        print("FATAL:")
        for f in fatal[:40]:
            print("  ", f)
        return False
    print(f"   clean: nd moves {notes}; stale {stale}")
    if no_commit:
        return True
    state.update(entries_)
    save_state(state)
    sh(["git", "add", "-A", "src", "include"])
    r = sh(["git", "commit", "-q", "-m", commit_message(plans, notes, stale, message)])
    print("   committed" if r.returncode == 0 else "   commit failed " + r.stderr[-200:])
    return r.returncode == 0


def run_batch(entries: list, state: dict, deferred: dict, census_ref, depth: int = 0) -> int:
    """Unify several functions in ONE verify and ONE commit; when the batch fails, only the functions whose
    named units failed are retried alone (everything else lands as a smaller batch). -> functions landed."""
    if not entries:
        return 0
    if len(entries) == 1:
        t0 = time.time()
        try:
            res = process(entries[0], state, deferred, False, census_ref)
        except Exception as ex:  # noqa: BLE001
            revert()
            res = f"ERROR {entries[0]['addr']} {entries[0]['name']}: {ex!r}"
        print(f"{'  ' * depth}[{time.time() - t0:5.0f}s] {res}", flush=True)
        return 1 if res.startswith("LAND") else 0
    t0 = time.time()
    plans = []
    try:
        for e in entries:
            plan, skip = apply_entry(e, deferred, census_ref)
            if plan is None:
                print(f"{'  ' * depth}   {skip}", flush=True)
                continue
            plans.append(plan)
        if not plans:
            return 0
        units = sorted(set().union(*(p["units"] for p in plans)))
        report = verify_units(units, BUILD / "auto_check.json")
        fatal, notes, stale, entries_ = evaluate(report, state)
        if not fatal:
            for u, n, a in lint_excess(units):
                fatal.append(dict(kind="lint", file=u, error=f"{n} calls with no prototype, baseline allows {a}"))
    except Exception as ex:  # noqa: BLE001
        revert()
        print(f"{'  ' * depth}ERROR batch of {len(entries)}: {ex!r}", flush=True)
        fatal, plans, units = [dict(kind="error", file="", error=repr(ex))], plans or [], []
        if len(entries) == 1:
            return 0
    if not fatal:
        state.update(entries_)
        save_state(state)
        head = f"{len(plans)} ownerless prototypes moved to their owner headers ({', '.join(p['canon'] for p in plans[:4])}{', ...' if len(plans) > 4 else ''})"
        sh(["git", "add", "-A", "src", "include"])
        r = sh(["git", "commit", "-q", "-m", commit_message(plans, notes, stale, head)])
        sha = sh(["git", "rev-parse", "--short", "HEAD"]).stdout.strip()
        print(f"{'  ' * depth}[{time.time() - t0:5.0f}s] LAND batch of {len(plans)} {sha} units={len(units)}"
              + (f" nd:{len(notes)}" if notes else "") + (f" STALE:{stale}" if stale else "")
              + ("" if r.returncode == 0 else " COMMIT FAILED " + r.stderr[-200:]), flush=True)
        return len(plans) if r.returncode == 0 else 0
    bad = {norm(f["file"]) for f in fatal if f.get("file")}
    revert()
    named = [p for p in plans if p["named"] & bad]
    rest = [p for p in plans if not (p["named"] & bad)]
    print(f"{'  ' * depth}[{time.time() - t0:5.0f}s] batch of {len(entries)} failed ({describe(fatal)[:160]}): "
          f"{len(named)} implicated, {len(rest)} clear", flush=True)
    if not named or len(named) == len(plans):
        half = max(1, len(entries) // 2)
        return (run_batch(entries[:half], state, deferred, census_ref, depth + 1)
                + run_batch(entries[half:], state, deferred, census_ref, depth + 1))
    n = run_batch([p["e"] for p in rest], state, deferred, census_ref, depth + 1)
    for p in named:
        n += run_batch([p["e"]], state, deferred, census_ref, depth + 1)
    return n


def make_batches(cands: list, size: int) -> list:
    """Chunks of SIZE candidates, same owner file together (their local declarations sit in the same units)."""
    order: dict = {}
    for e in cands:
        f = (e.get("definition") or {}).get("file", "")
        order.setdefault(f, []).append(e)
    flat = []
    for f, es in sorted(order.items(), key=lambda kv: (-sum(x["n_conflicting_units"] for x in kv[1]), kv[0])):
        flat.extend(es)
    return [flat[i:i + size] for i in range(0, len(flat), size)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=10, help="candidates to try")
    ap.add_argument("--commits", type=int, default=10, help="stop after this many commits")
    ap.add_argument("--addr", nargs="*")
    ap.add_argument("--min-units", type=int, default=2)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--implicit", action="store_true", help="functions called with no prototype in some unit")
    ap.add_argument("--vendor", action="store_true", help="process SDK functions declared in the rw shim headers")
    ap.add_argument("--ownerless", action="store_true", help="functions defined in a .c and only declared locally in other .c files: move the prototype to the owner header")
    ap.add_argument("--retry", action="store_true", help="forget deferrals that failed to compile")
    ap.add_argument("--group", nargs="*", help="unify these addresses in one commit, on top of hand edits")
    ap.add_argument("--message", help="commit message headline for --group")
    ap.add_argument("--no-commit", action="store_true")
    ap.add_argument("--auto-keep", action="store_true", help="group mode: units that fail to compile keep their old text")
    ap.add_argument("--keep", nargs="*", default=[], help="files whose declarations/spellings stay (deferred)")
    ap.add_argument("--header", help="group mode: the include/ header that owns the group's prototypes (instead of the file-paired one)")
    ap.add_argument("--retype", action="store_true", help="group mode: retype integer locals that hold pointers before keeping a unit (tools/unify_retype.py)")
    ap.add_argument("--keep-status", action="store_true", help="group mode: a unit whose status moves keeps its own text too (never the owner)")
    ap.add_argument("--batch", type=int, default=0, help="unify this many candidates per verify and commit (failures are bisected)")
    ap.add_argument("--jobs", type=int, default=1, help="compile units of a verify in this many processes (tools/verify_par.py)")
    ap.add_argument("--keep-failed", action="store_true", help="leave a failed candidate's edits in the tree")
    args = ap.parse_args()
    global HEADER_OVERRIDE, KEEP_FAILED
    if args.header:
        HEADER_OVERRIDE = args.header
    KEEP_FAILED = args.keep_failed
    KEEP_FILES.update(norm(k) for k in args.keep)
    global AUTO_KEEP, RETYPE, KEEP_STATUS, JOBS
    JOBS = args.jobs
    AUTO_KEEP = args.auto_keep
    RETYPE = args.retype
    KEEP_STATUS = args.keep_status
    if args.group is None and not git_clean():
        sys.exit("working tree has uncommitted src/include/docs/config changes")
    state = load_state()
    deferred = load_json(DEFERRED, {})
    census = get_census()
    if args.retry:
        for k in [k for k, v in deferred.items() if v["reason"].startswith("compile")]:
            deferred.pop(k)
    if args.ownerless:
        cands = ownerless_candidates(census, deferred, args.min_units, args.addr)
    elif args.implicit:
        cands = implicit_candidates(census, deferred, args.min_units, args.addr)
    elif args.vendor:
        cands = vendor_candidates(census, deferred, args.min_units, args.addr)
    else:
        cands = candidates(census, deferred, args.min_units, args.addr)
    all_c = candidates(census, {}, 1, None)
    all_c += vendor_candidates(census, {}, 1, None)
    BY_ADDR.update({c["addr"]: c for c in all_c})
    if args.group is not None:
        all_c = candidates(census, {}, 1, None)
        BY_ADDR.update({c["addr"]: c for c in all_c})
        ents = [BY_ADDR[a] for a in args.group if a in BY_ADDR]
        missing = [a for a in args.group if a not in BY_ADDR]
        if missing:
            print("no conflict entry for", missing)
        ok = process_group(ents, state, deferred, census, args.message, args.no_commit)
        sys.exit(0 if ok else 1)
    print(f"{len(cands)} candidates; trying {args.limit}", flush=True)
    landed = tried = 0
    if args.batch > 1 and not args.dry:
        for batch in make_batches(cands[:args.limit], args.batch):
            if landed >= args.commits:
                break
            if (BUILD / "stop").exists():
                print("stop file found: stopping between batches", flush=True)
                break
            tried += len(batch)
            print(f"batch of {len(batch)}: " + ", ".join(f"{e['name']}({e['n_conflicting_units']})" for e in batch), flush=True)
            landed += run_batch(batch, state, deferred, census)
            census = get_census()
        print(f"landed {landed} of {tried}")
        return
    for e in cands:
        if tried >= args.limit or landed >= args.commits:
            break
        tried += 1
        t0 = time.time()
        try:
            res = process(e, state, deferred, args.dry, census)
        except Exception as ex:  # noqa: BLE001
            revert()
            res = f"ERROR {e['addr']} {e['name']}: {ex!r}"
        print(f"[{time.time() - t0:5.0f}s] {res}", flush=True)
        if res.startswith("LAND"):
            landed += 1
    print(f"landed {landed} of {tried}")


if __name__ == "__main__":
    main()
