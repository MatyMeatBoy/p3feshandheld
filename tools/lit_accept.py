#!/usr/bin/env python3
"""Inline the string placeholders of one file and keep only what the checks accept.

    python tools/verify.py --json build/verify.json          # the baseline rows (current tree)
    python tools/lit_accept.py src/h_dbprt.c                  # plan (tools/lit_inline.py), apply, check, bisect

After the rewrite the unit must still pass, with its rows compared with build/verify.json:
  * tools/verify.py: every row of the unit keeps its status;
  * tools/link_report.py --explain FILE: "nothing to explain" (every reference of every kept function agrees with
    retail: this is what catches two retail copies of one text that mwcc pools into one literal);
  * tools/literal_audit.py --file FILE --gate and tools/reloc_audit.py --gate on the unit's report.
When the whole set fails the names are bisected and the offending ones keep their extern (listed as `drop`).
FILE may be a unit or one of its parts: the plan is made on the combined text of the whole unit (tools/lit_inline.py) and
every file of the unit is rewritten, and restored, together.
The file is rewritten in place with the accepted names, or left as it was when none is accepted. Commit one file per
commit; a full `python configure.py --force-split && ninja -j2` stays the last word.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lit_inline as L  # noqa: E402
import srcunits  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
BS = chr(92)
REPORT = "build/lit_accept.json"


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, cwd=REPO)


def baseline() -> dict:
    data = json.loads((REPO / "build" / "verify.json").read_text())
    return {(r["file"].replace(BS, "/"), str(r["addr"])): r["status"] for r in data["results"]}


def check(file: str, base: dict) -> tuple[bool, str]:
    run([sys.executable, "tools/verify.py", file, "--json", REPORT])
    try:
        data = json.loads((REPO / REPORT).read_text())
    except Exception:
        return False, "verify failed"
    for row in data["results"]:
        key = (row["file"].replace(BS, "/"), str(row["addr"]))
        if base.get(key) != row["status"]:
            return False, "status %s %s -> %s" % (key, base.get(key), row["status"])
    unit = srcunits.unit_of(REPO / file).relative_to(REPO).as_posix()
    out = run([sys.executable, "tools/link_report.py", "--explain", unit]).stdout
    if "nothing to explain" not in out:
        return False, "link_report: " + out[-300:]
    out = run([sys.executable, "tools/literal_audit.py", "--report", REPORT, "--file", file, "--gate"])
    if out.returncode != 0:
        return False, "literal_audit: " + (out.stdout + out.stderr)[-300:]
    out = run([sys.executable, "tools/reloc_audit.py", "--report", REPORT, "--gate"])
    if out.returncode != 0:
        return False, "reloc_audit: " + (out.stdout + out.stderr)[-300:]
    return True, ""


def write(file: str, text: str, crlf: bool) -> None:
    (REPO / file).write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("latin-1"))


def accept(file: str, names: list, apply, label: str = "names", files: list[str] | None = None) -> int:
    """Apply `apply(text, chosen)` to FILE for the largest subset of `names` the checks accept (bisecting); returns the count.
    FILES are the repo-relative paths a unit's names are rewritten in (a unity's parts): each is rewritten with the same names
    and restored together; the default is FILE alone."""
    base = baseline()
    files = list(files) if files else [file]
    crlf, orig = {}, {}
    for f in files:
        raw = (REPO / f).read_bytes()
        crlf[f] = b"\r\n" in raw
        orig[f] = raw.decode("latin-1").replace("\r\n", "\n")
    if not names:
        print(file, "nothing to do")
        return 0

    def attempt(chosen):
        for f in files:
            text = apply(orig[f], chosen)
            write(f, text, crlf[f])
        return check(file, base)

    def restore():
        for f in files:
            write(f, orig[f], crlf[f])

    ok, why = attempt(names)
    if ok:
        print(file, "all", len(names), label, "accepted")
        return len(names)
    print(file, "full set failed:", why[:200])
    good: list = []

    def solve(chunk):
        if not chunk:
            return
        if attempt(good + chunk)[0]:
            good.extend(chunk)
            return
        if len(chunk) == 1:
            print("  drop", chunk[0][0])
            return
        half = len(chunk) // 2
        solve(chunk[:half])
        solve(chunk[half:])

    solve(names)
    if good and attempt(good)[0]:
        print(file, "accepted", len(good), "of", len(names))
        return len(good)
    restore()
    print(file, "none accepted")
    return 0


def main(file: str) -> int:
    """Inline the strings of the whole unit FILE belongs to (parts included), see tools/lit_inline.py."""
    files, _texts, names = L.plan_unit(REPO / file)
    rel = [f.relative_to(REPO).as_posix() for f in files]
    return accept(file, names, L.apply, "strings", rel)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(0 if main(sys.argv[1]) >= 0 else 1)
