"""Write config/name_dupes_allowlist.txt from build/leftover.json + build/classify.json.

One line per (file, legacy name) the tree still spells: `file legacy canonical reason`.
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
import srcunits as SU  # noqa: E402

leftover = json.load(open(REPO / "build/leftover.json"))
classify = {(c["unit"], c["name"]): c for c in json.load(open(REPO / "build/classify.json"))}


def short(text, n=110):
    text = " ".join((text or "").split())
    return text if len(text) <= n else text[: n - 3] + "..."


#: (unit, legacy name) -> reason, for pairs the classify step does not know (set by hand after a gate)
MANUAL = {
    ("src/Battle/btlMain.c", "FUN_002bfc50"):
        "retail passes one argument to func_002bfc50 (void in btlEffect.c); the defuse gate links same-named call sites to the definition and rejects arity 1!=0",
    ("src/Main/Battle/Result/br_data.c", "func_00308930"):
        "the unit declares `u16 func_00308930(void)` and retail passes no unit argument; FUN_00308930 is defined with one parameter (datCalc.c), the defuse gate rejects arity 0!=1",
}


def reason(unit, name, canonical):
    if (unit, name) in MANUAL:
        return MANUAL[(unit, name)]
    row = classify.get((unit, name))
    prefix = "Fcl lane, pure renames only: " if unit.startswith("src/Event/Fcl/") else ""
    if row is None:
        return prefix + "spelled in a part of a unit whose real prototype rejects it"
    unify = row.get("unify") or ""
    if "STATUS" in unify.upper() or ("status change" in unify and " 0 status" not in unify):
        return prefix + "dropping the unit's own declaration of %s changes the status of a MATCH function (%s)" % (
            canonical, short(unify.split("e.g. ")[-1], 40))
    if unify.startswith("unify drops") and "compile error" in unify:
        return prefix + "the real prototype of %s rejects the unit's call sites (%s)" % (canonical, short(row.get("first_other") or unify.split(": ", 2)[-1], 90))
    if row.get("real_type") and row.get("local_type"):
        return prefix + "the unit declares %s as `%s`, the real prototype is `%s`" % (
            canonical, short(row["local_type"], 50), short(row["real_type"], 60))
    if row.get("first_other"):
        return prefix + "the real prototype of %s rejects the unit's call sites (%s)" % (canonical, short(row["first_other"], 90))
    if unify.startswith("rename compiles") or row.get("compiles"):
        return prefix + "renaming changes the status of a MATCH function"
    return prefix + "the unit also declares %s under its own raw type" % canonical


lines = []
by_name_units = {}
for (unit, name), _row in classify.items():
    by_name_units.setdefault(name, set()).add(unit)
for r in leftover:
    name = r["name"]
    canonical = r["canonical"][0]
    for f in r["files"]:
        if f.startswith("include/"):
            units = sorted(by_name_units.get(name, ()))
            why = "legacy declaration kept for the unit(s) that still spell it: %s" % ", ".join(
                u.rsplit("/", 1)[-1] for u in units[:4]) + (" ..." if len(units) > 4 else "")
        else:
            unit = SU.unit_of(REPO / f).resolve().relative_to(REPO).as_posix()
            why = reason(unit, name, canonical)
        lines.append((f, name, canonical, why))
lines.sort()
head = """# One name per address: the few (file, legacy spelling) pairs that cannot take the canonical name yet.
#
#   file  legacy-name  canonical-name  reason
#
# `legacy-name` was a second registered name for the address of `canonical-name` (tools/name_dupes.py). The
# file still spells it because the real prototype of `canonical-name` (an included header, or the unit's
# own other declaration) does not fit the unit's raw-int/K&R view of the call, or because the unit is in
# src/Event/Fcl (another lane: pure renames only). `python tools/name_dupes.py --gate` fails when a line is stale
# (the file no longer spells the name: delete the line), and when a file not listed here spells a listed
# legacy name. The list may only shrink: fix the prototype (docs/notes/one-name-per-address.md has the list of
# prototype debt), rename the uses, delete the line.
"""
open(REPO / "config/name_dupes_allowlist.txt", "w", newline="").write(
    head + "".join("%s %s %s %s\n" % x for x in lines))
print(len(lines), "allowlist lines")
