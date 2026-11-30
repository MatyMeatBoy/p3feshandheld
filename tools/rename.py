#!/usr/bin/env python3
"""Rename address-spelled placeholder functions to real names, with provenance, one file at a time.

The naming campaign (docs/naming.md) gives a placeholder function (`FUN_00123456`, `func_00123456`) a real name
only when there is evidence for it. This tool is the mechanical half: it applies a reviewed plan to src/ and
include/, checks that nothing but names moved, registers the evidence and commits.

    python tools/verify.py --json build/verify.json          # the baseline the rows are compared with
    python tools/rename.py PLAN.json FILE.c --commit "{stem}: {n} names from task-name strings"
    python tools/rename.py PLAN.json FILE.c --dry-run         # what would change, and what is skipped

PLAN.json is a list; every entry names one function by its marker address:

    {"addr": "003c2350", "new": "comuTimerCreateRevMailSeqTask", "file": "src/comuTimerSequence.c",
     "source": "inferred", "reason": "inferred: creates the \\"RevMailSeq\\" task with kwlnTaskCreate"}

`file` is the file that defines the function; one run handles the entries of one file (`FILE.c`), so a commit is
one file. `source` is a docs/naming.md class (default `inferred`) and `reason` is the evidence column of the new
config/name_sources.txt line; a name that already has a line there (a registered name the definition did not use
yet) gets none. A reason names no placeholder function: it would go stale at the next rename.

What a run does, in order, and where it stops (restoring only the files it touched):

 1. every identifier that spells the address as `FUN_`/`func_` (any hex case, nothing after the digits) becomes the
    new name in code, `#define` bodies and comments of src/ and include/; `// FUN_XXXXXXXX` markers and strings
    never change (tools/name_dupes.py's identifier scanner);
 2. the new name must not be in use already unless the registry (config/symbol_addrs.txt,
    config/symbols_recovered.txt) registers it at this very address;
 3. an entry whose placeholder is referenced from a file listed in config/rename_exclude.txt (a lane that is
    editing it right now) is skipped, not renamed: the skip report names the entry and the files, and is written
    to build/rename_skipped.json;
 4. every touched .c file is verified through its including unit (tools/verify.py) and compared with the baseline
    report: a MATCH row must stay MATCH at the same normalized_diff. A rename that joins two spellings can expose
    a prototype conflict (the old spellings had two declarations): that shows up here or in the defuse gate, and
    is a prototype job, not a naming one;
 5. the name_sources lines are appended, then `name_audit.py --gate`, `name_dupes.py --gate` and
    `defuse_check.py --gate` must pass;
 6. with --commit the touched files and name_sources.txt are committed; `{n}` and `{stem}` in the message become
    the number of names and the file's stem.

Exit status: 0 done (or nothing to do), 1 a check failed (the touched files are restored), 2 a bad plan.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

REPO = Path(__file__).resolve().parents[1]
EXCLUDE_FILE = REPO / "config" / "rename_exclude.txt"
SOURCES = REPO / "config" / "name_sources.txt"
SKIP_REPORT = REPO / "build" / "rename_skipped.json"
BASELINE = REPO / "build" / "verify.json"
IDENT = re.compile(r"^[A-Za-z_]\w*$")
C_KEYWORDS = {
    "if", "else", "for", "while", "do", "switch", "case", "default", "return", "break", "continue", "goto", "sizeof",
    "typedef", "struct", "union", "enum", "static", "extern", "const", "volatile", "void", "char", "short", "int",
    "long", "float", "double", "signed", "unsigned", "register", "auto", "inline",
}
# the placeholder spelling of an address: FUN_/func_, any hex case, nothing after the eight digits
PLACEHOLDER = re.compile(r"^(?:FUN|func)_([0-9A-Fa-f]{8})$")
MARKER = re.compile(r"(?m)^[ \t]*//[ \t]*FUN_([0-9A-Fa-f]{8})\b")


class PlanError(ValueError):
    """The plan is malformed: a bad identifier, a repeated name or a repeated address."""


def load_plan(path):
    plan = json.loads(Path(path).read_text(encoding="utf-8"))
    news, addrs = {}, {}
    for entry in plan:
        entry["addr"] = entry["addr"].lower().removeprefix("0x").zfill(8)
        entry.setdefault("source", "inferred")
        if not IDENT.match(entry["new"]) or entry["new"] in C_KEYWORDS:
            raise PlanError(f"bad identifier {entry['new']!r}")
        if entry["new"] in news:
            raise PlanError(f"duplicate new name {entry['new']}: {news[entry['new']]} and {entry['addr']}")
        if entry["addr"] in addrs:
            raise PlanError(f"duplicate address {entry['addr']}")
        news[entry["new"]] = entry["addr"]
        addrs[entry["addr"]] = entry["new"]
    return plan


def read_exclude(path=EXCLUDE_FILE):
    """Path fragments of the files a lane is editing right now (one per line, `#` comments)."""
    out = []
    if Path(path).is_file():
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            line = line.split("#", 1)[0].strip()
            if line:
                out.append(line)
    return out


def is_excluded(rel, exclude):
    return any(fragment in rel for fragment in exclude)


def scan(plan, texts, exclude, registered=frozenset()):
    """Decide what the plan renames.

    texts: {relative path: file text}. registered: {(name, address)} of the registry. Returns
    (plan kept, mapping {placeholder spelling: new name}, skipped [{addr, new, files}], collisions [(file, name)])."""
    import name_dupes as D

    want = {p["addr"]: p["new"] for p in plan}
    news = {p["new"]: int(p["addr"], 16) for p in plan}
    spellings, users = {}, {}
    collisions = []
    for rel, text in texts.items():
        for _start, _end, name, region in D.iter_identifiers(text):
            if region == "marker":
                continue
            if region == "code" and name in news and (name, news[name]) not in registered:
                collisions.append((rel, name))
            m = PLACEHOLDER.match(name)
            if m and m.group(1).lower() in want:
                spellings[name] = want[m.group(1).lower()]
                if is_excluded(rel, exclude):
                    users.setdefault(want[m.group(1).lower()], set()).add(rel)
    kept, skipped = [], []
    for entry in plan:
        if entry["new"] in users:
            skipped.append({"addr": entry["addr"], "new": entry["new"], "files": sorted(users[entry["new"]])})
        else:
            kept.append(entry)
    keep_names = {p["new"] for p in kept}
    mapping = {old: new for old, new in spellings.items() if new in keep_names}
    return kept, mapping, skipped, collisions


def source_texts(root=REPO):
    import name_dupes as D

    out = {}
    for path in D.source_files(root):
        out[path.relative_to(root).as_posix()] = path.read_bytes().decode("latin-1")
    return out


def rewrite(texts, mapping):
    """-> {relative path: new text} for the files the mapping changes, and the count per spelling."""
    import name_dupes as D

    changed, counts = {}, {}
    for rel, text in texts.items():
        new, found = D.rename_in_text(text, mapping)
        if found:
            changed[rel] = new
            for name, n in found.items():
                counts[name] = counts.get(name, 0) + n
    return changed, counts


def run(args, **kw):
    return subprocess.run(args, cwd=REPO, capture_output=True, text=True, **kw)


def markers(text):
    return {m.group(1).lower() for m in MARKER.finditer(text)}


def rows_for(report, addrs):
    out = {}
    for row in report["results"]:
        addr = row["addr"]
        addr = f"{addr:08x}" if isinstance(addr, int) else addr.lower()
        if addr in addrs:
            out[addr] = (row["status"], row.get("normalized_diff"))
    return out


def check_units(files, baseline_path=BASELINE):
    """Verify each touched .c through its including unit; -> list of problems (empty: status-identical)."""
    baseline = json.loads(Path(baseline_path).read_text(encoding="utf-8"))
    problems = []
    for rel in files:
        text = (REPO / rel).read_bytes().decode("latin-1")
        addrs = markers(text)
        if not addrs:
            continue
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "verify.json"
            run([sys.executable, "tools/verify.py", "--json", str(out), rel])
            if not out.is_file():
                problems.append(f"{rel}: verify.py wrote no report")
                continue
            new = rows_for(json.loads(out.read_text(encoding="utf-8")), addrs)
        old = rows_for(baseline, addrs)
        if len(new) < len(old):
            problems.append(f"{rel}: {len(old) - len(new)} rows missing (compile error?)")
            continue
        for addr, (status, nd) in old.items():
            if status == "MATCH" and new.get(addr) != ("MATCH", nd):
                problems.append(f"{rel}: {addr} {status} nd{nd} -> {new.get(addr)}")
    return problems


def register(applied):
    """Append the name_sources lines of the names that have none yet. -> the lines."""
    raw = SOURCES.read_bytes().decode("latin-1")
    eol = "\r\n" if "\r\n" in raw else "\n"
    if not raw.endswith("\n"):
        raw += eol
    have = {line.split(" ", 1)[0] for line in raw.splitlines() if line and not line.startswith("#")}
    lines = [f"{p['new']} {p['addr']} {p['source']} {p['reason']}" for p in applied if p["new"] not in have]
    SOURCES.write_bytes((raw + "".join(line + eol for line in lines)).encode("latin-1"))
    return lines


GATES = (
    ["tools/name_audit.py", "--gate"],
    ["tools/name_dupes.py", "--gate"],
    ["tools/defuse_check.py", "--gate"],
)


def restore(files):
    if files:
        run(["git", "checkout", "-q", "--", *files, "config/name_sources.txt"])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("plan", help="PLAN.json (see the module docstring)")
    ap.add_argument("file", help="the defining file whose entries this run renames, e.g. src/comuTimerSequence.c")
    ap.add_argument("--dry-run", action="store_true", help="print what would change and what is skipped; write nothing")
    ap.add_argument("--commit", metavar="MESSAGE", help="commit the result; {n} and {stem} are filled in")
    ap.add_argument("--baseline", default=str(BASELINE), help="verify.py JSON report the rows are compared with")
    ap.add_argument("--exclude-file", default=str(EXCLUDE_FILE))
    args = ap.parse_args(argv)

    rel = Path(args.file).as_posix()
    if rel.startswith(str(REPO.as_posix())):
        rel = Path(args.file).resolve().relative_to(REPO).as_posix()
    try:
        plan = [p for p in load_plan(args.plan) if p.get("file", rel) == rel]
    except PlanError as exc:
        print(f"rename: bad plan: {exc}", file=sys.stderr)
        return 2
    exclude = read_exclude(args.exclude_file)
    if is_excluded(rel, exclude):
        print(f"rename: {rel} is in the exclude list, nothing renamed")
        return 0
    if not plan:
        print(f"rename: no entry for {rel}")
        return 0

    import name_dupes as D

    texts = source_texts()
    registered = {(e.name, e.addr) for e in D.read_registry()}
    kept, mapping, skipped, collisions = scan(plan, texts, exclude, registered)
    if collisions:
        print("rename: a new name is already in use:", sorted(set(collisions))[:10], file=sys.stderr)
        return 2
    for s in skipped:
        print(f"SKIPPED (referenced from a file a lane is editing): {s['addr']} {s['new']} {s['files']}")
    SKIP_REPORT.parent.mkdir(exist_ok=True)
    SKIP_REPORT.write_text(json.dumps(skipped, indent=1), encoding="utf-8")
    for entry in kept:
        if not any(n == entry["new"] for n in mapping.values()):
            print(f"no placeholder spelling of {entry['addr']} in src/ or include/ ({entry['new']})")
    if not kept:
        print("everything skipped")
        return 0
    changed, counts = rewrite(texts, mapping)
    print(f"{len(mapping)} spellings -> {len({*mapping.values()})} names; {sum(counts.values())} occurrences in {len(changed)} files")
    for path in changed:
        print("  ", path)
    if args.dry_run:
        return 0
    for path, text in changed.items():
        (REPO / path).write_bytes(text.encode("latin-1"))
    touched = sorted(changed)
    try:
        problems = check_units([p for p in touched if p.endswith(".c")], args.baseline)
    except Exception as exc:  # a crashed check must not leave a half-renamed tree
        restore(touched)
        print(f"rename: the unit check crashed ({exc!r}); files restored", file=sys.stderr)
        return 1
    if problems:
        for line in problems:
            print("CHECK FAILED:", line)
        restore(touched)
        return 1
    print("rows unchanged in", len([p for p in touched if p.endswith('.c')]), "units")
    lines = register(kept)
    print(f"name_sources: +{len(lines)}")
    for gate in GATES:
        result = run([sys.executable, *gate])
        print(gate[0], "rc", result.returncode)
        if result.returncode:
            print(result.stdout.strip()[-600:])
            restore(touched)
            return 1
    if args.commit:
        message = args.commit.replace("{n}", str(len(kept))).replace("{stem}", Path(rel).stem)
        run(["git", "add", "-A", *touched, "config/name_sources.txt"])
        body = "\n".join(f"{p['addr']} {p['new']}" for p in kept[:80])
        result = run(["git", "commit", "-q", "-m", message, "-m", body])
        print(result.stdout.strip(), result.stderr.strip())
        print(run(["git", "log", "--oneline", "-1"]).stdout.strip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
