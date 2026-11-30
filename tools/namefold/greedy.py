"""Apply a family of name_dupes addresses unit by unit; keep a rename only where the unit stays status-identical.

usage: python tools/namefold/greedy.py [--base build/base_full.json] [--no-registry] [--defer-headers] ADDR [ADDR...]

1. Names with a use in include/ are deferred (printed) unless --headers: a header declaration is shared by
   every includer.
2. Everything else is applied at once; every affected unit is verified.
3. A unit that fails (compile error or any status change) is reset to HEAD and redone name by name; a rename
   that fails is retried after dropping the unit's own one-line `extern` redeclaration of the canonical name;
   a (unit, name) pair that still does not verify stays spelled the old way (the residual list).
4. The registry lines of the extras are deleted (placeholders resolve through their digits); a real-named
   extra that is still spelled somewhere keeps its line and is reported.
Residual pairs are appended to build/greedy_residual.jsonl.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import name_dupes as D  # noqa: E402
import srcunits as SU  # noqa: E402
import errscan  # noqa: E402
import verify as V  # noqa: E402

OUT = "build/greedy_v.json"
# a one-line declaration of NAME: `extern T NAME...;` or a K&R/prototype function declaration `T NAME(...);`
# (needs a type word before the name, so a call statement or `return NAME(...);` is never taken for one)
DECL_TAIL = r"\s*(?://.*|/\*.*\*/\s*)?$"


def is_decl(line, name):
    n = re.escape(name)
    extern = r"^\s*extern\b[^;{}=]*\b" + n + r"\b[^;{}=]*;"
    proto = (r"^\s*(?!return\b|else\b|goto\b|case\b|do\b)[A-Za-z_]\w*(?:[ \t]+\w+)*[ \t\*]+" + n +
             r"\s*\([^;{}=]*\)\s*;")
    return bool(re.match("(?:" + extern + "|" + proto + ")" + DECL_TAIL, line))


# src/Event/Fcl is another lane's: only pure name changes there, never a dropped declaration
PURE_ONLY = ("src/Event/Fcl/", "include/Event/Fcl/")
_cfg = None
NL = chr(10)
CR = chr(13)
WORD = chr(92) + "b%s" + chr(92) + "b"


def rel(p):
    return Path(p).resolve().relative_to(REPO).as_posix()


def verify(units):
    cmd = [sys.executable, "tools/verify.py", "--json", OUT] + [rel(u) for u in units]
    done = None
    for _attempt in range(4):   # another worktree's cleanup may kill a verify run: ask again
        (REPO / OUT).unlink(missing_ok=True)
        done = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
        if (REPO / OUT).is_file():
            break
    if not (REPO / OUT).is_file():
        raise RuntimeError("verify wrote no report: " + (done.stdout + done.stderr)[-600:])
    d = json.load(open(REPO / OUT))
    return {(r["file"].replace(chr(92), "/"), r["addr"]): (r["status"], r.get("detail")) for r in d["results"]}


def load_base(path):
    d = json.load(open(REPO / path))
    return {(r["file"].replace(chr(92), "/"), r["addr"]): r["status"] for r in d["results"]}


def bad_rows(rows, base):
    return [(key, base.get(key), status) for key, (status, _d) in rows.items() if base.get(key) != status]


def unit_files(unit):
    return [Path(p) for p in SU.unit_files(unit)]


def read(p):
    return Path(p).read_bytes().decode("latin-1")


def write(p, text):
    Path(p).write_bytes(text.encode("latin-1"))


def apply_to(files, mapping):
    n = 0
    for f in files:
        text = read(f)
        new, found = D.rename_in_text(text, mapping)
        if found:
            write(f, new)
            n += sum(found.values())
    return n


def git_reset(files):
    subprocess.run(["git", "checkout", "--"] + [rel(f) for f in files], cwd=REPO, check=True)


def compile_errors(unit):
    global _cfg
    if _cfg is None:
        _cfg = V.load_config()
        V.TC.reset_tables()
        V.TC.compiler_table()
        V.TC.flag_table()
    ok, log = errscan.compile_log(rel(unit), _cfg)
    return ok, ([] if ok else errscan.parse(log))


def new_lines(lines):
    return lines


def decl_span(lines, i, name):
    """Line numbers (1-based) of the declaration of `name` that starts at line i, or None.

    One line, or several (a prototype wrapped over lines): the declaration is everything up to the first line
    that ends the statement with `;`; a `{` or `=` anywhere means a definition or an initialiser, not ours."""
    n = re.escape(name)
    first = lines[i - 1].rstrip(CR)
    if is_decl(first, name):
        return {i}
    start = (r"^\s*(?:extern\b[^;{}=]*\b" + n + r"\b|(?!return\b|else\b|goto\b|case\b|do\b)"
             r"[A-Za-z_]\w*(?:[ \t]+\w+)*[ \t\*]+" + n + r")\s*\(")
    if not re.match(start, first) or ";" in first or "{" in first or "=" in first:
        return None
    span = {i}
    for j in range(i + 1, min(i + 9, len(lines) + 1)):
        text = lines[j - 1].rstrip(CR)
        if "{" in text or "=" in text:
            return None
        span.add(j)
        if ";" in text:
            tail = text.split(";", 1)[1]
            return span if re.match(r"\s*(?://.*|/\*.*\*/\s*)?$", tail) else None
    return None


def head_lines(path):
    out = subprocess.run(["git", "show", "HEAD:" + rel(path)], cwd=REPO, capture_output=True)
    return out.stdout.decode("latin-1").split(NL) if out.returncode == 0 else []


def unify(unit, canonical, legacy, ref=None):
    """Drop the one-line `extern ...;` declarations the rename turned into redeclarations of `canonical`.

    Only lines that spelled `legacy` at HEAD are candidates, so a declaration that already used the canonical
    name (the real prototype) is never the one removed.  -> number of lines deleted."""
    ok, _errors = compile_errors(unit)
    if ok:
        return 0
    drops = {}
    for path in unit_files(unit):
        old = ref[path].decode("latin-1").split(NL) if ref and path in ref else head_lines(path)
        new = read(path).split(NL)
        if len(old) != len(new):
            continue
        for i, (o, n) in enumerate(zip(old, new_lines(new)), 1):
            if re.search(WORD % re.escape(legacy), o):
                span = decl_span(new, i, canonical)
                if span:
                    drops.setdefault(path, set()).update(span)
    if any(rel(path).startswith(PURE_ONLY) for path in drops):
        return 0
    n = 0
    for path, nums in drops.items():
        lines = read(path).split(NL)
        write(path, NL.join(ln for i, ln in enumerate(lines, 1) if i not in nums))
        n += len(nums)
    return n


def main(argv):
    base_path = "build/base_full.json"
    registry = True
    headers = False
    keep_headers = False
    addrs = []
    it = iter(argv)
    for a in it:
        if a == "--base":
            base_path = next(it)
        elif a == "--no-registry":
            registry = False
        elif a == "--headers":
            headers = True
        elif a == "--keep-headers":
            keep_headers = True
        else:
            addrs.append(a)
    base = load_base(base_path)
    report = D.census(REPO)
    want = {a.lower().removeprefix("0x").zfill(8) for a in addrs}
    rows = [r for r in report["addresses"] if r["addr"] in want]
    mapping, lines = D.plan_renames({"addresses": rows})
    names_files = {}
    for row in rows:
        for item in row["names"]:
            if not item["canonical"]:
                names_files[item["name"]] = item["source_files"]
    deferred = set()
    if not headers and not keep_headers:
        deferred = {n for n, fl in names_files.items() if any(f.startswith("include/") for f in fl)}
    for n in sorted(deferred):
        print("DEFERRED (header use):", n, "->", mapping[n], [f for f in names_files[n] if f.startswith("include/")])
    active = {n: c for n, c in mapping.items() if n not in deferred}

    # headers are applied globally; sources by unit
    header_files = [] if keep_headers else sorted({f for n in active for f in names_files[n] if f.startswith("include/")})
    unit_names = {}
    for n in active:
        for f in names_files[n]:
            if f.startswith("include/"):
                continue
            unit_names.setdefault(SU.unit_of(REPO / f).resolve(), set()).add(n)
    if header_files:
        apply_to([REPO / f for f in header_files], active)
        print("headers renamed:", header_files)
        import fam as BI  # noqa: E402
        for u in BI.includers_closure(header_files):
            unit_names.setdefault(u, set())
    units = sorted(unit_names)
    for u in units:
        apply_to(unit_files(u), active)
    print("applied to", len(units), "unit(s)")
    result = verify(units) if units else {}
    bad = bad_rows(result, base)
    failing = sorted({SU.unit_of(REPO / k[0]).resolve() for k, _b, _s in bad})
    print("failing units:", len(failing))
    residual = []
    if failing and header_files:
        print("header names fail somewhere; stopping for manual work:", [rel(u) for u in failing])
        return 2
    for u in failing:
        files = unit_files(u)
        git_reset(files)
        snap = {f: f.read_bytes() for f in files}
        kept = set()
        for n in sorted(unit_names[u]):
            apply_to(files, {n: active[n]})
            rows_u = verify([u])
            ok = not bad_rows(rows_u, base)
            how = ""
            if not ok and unify(u, active[n], n, snap):
                rows_u = verify([u])
                ok = not bad_rows(rows_u, base)
                how = "unified"
            if ok:
                snap = {f: f.read_bytes() for f in files}
                kept.add(n)
                if how:
                    print("   unified", rel(u), n)
                continue
            first = bad_rows(rows_u, base)[0]
            for f, data in snap.items():
                f.write_bytes(data)
            residual.append({"unit": rel(u), "name": n, "canonical": active[n],
                             "why": "%s %s->%s" % (first[0][1], first[1], first[2])})
        print("  ", rel(u), "kept", sorted(kept), "residual", sorted(unit_names[u] - kept))
    if units:
        final = verify(units)
        left = bad_rows(final, base)
        print("final: rows", len(final), "status differences", len(left))
        for k, b, s in left[:10]:
            print("  ", k, b, s)
        if left:
            return 1
    if keep_headers:
        # a legacy declaration nobody spells any more goes; one a unit still spells stays
        left = D.count_uses(set(active), REPO, roots=("src",))
        touched = []
        for n in sorted(active):
            if left[n]["code"] + left[n]["comment"]:
                continue
            for f in names_files[n]:
                if not f.startswith("include/") or f.startswith(PURE_ONLY):
                    continue
                path = REPO / f
                hlines = read(path).split(NL)
                keep = [ln for ln in hlines if not (re.search(WORD % re.escape(n), ln) and is_decl(ln.rstrip(CR), n))]
                if len(keep) != len(hlines):
                    write(path, NL.join(keep))
                    touched.append(f)
        print("header declarations dropped from:", sorted(set(touched)))
        if touched:
            import fam as BI  # noqa: E402
            hu = BI.includers_closure(sorted(set(touched)))
            hr = verify(hu)
            hl = bad_rows(hr, base)
            print("header check: units", len(hu), "status differences", len(hl))
            for k, b, st in hl[:10]:
                print("  ", k, b, st)
            if hl:
                return 1
    with open(REPO / "build/greedy_residual.jsonl", "a") as fh:
        for r in residual:
            fh.write(json.dumps(r) + "\n")
    print("residual pairs:", len(residual))
    if registry:
        done = set(active)
        keep = set()
        left_uses = D.count_uses(done, REPO) if done else {}
        for n in done:
            info = left_uses[n]
            if info["code"] + info["comment"] and not D.pattern_address(n):
                keep.add(n)
        drop = [(f, ln, n, c) for f, ln, n, c in lines if n not in keep and n not in deferred]
        D.edit_registry(REPO, drop)
        print("registry lines dropped:", len(drop), "kept (real-named, still spelled):", sorted(keep))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
