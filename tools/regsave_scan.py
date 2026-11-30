#!/usr/bin/env python3
"""Compare a function's frame and saved-register set with retail's, and read unit signatures.

Mode 1 (default): compile FILE once and, for each NONMATCHING function (or the
named ones, or every function with --all), compare the prologue with retail:
frame size, which callee-saved GPRs and FPRs are saved, where `$ra` sits, and
how many branches/calls have a filled delay slot. Only rows that differ are
printed, one line each, then a summary.

Mode 2 (--retail FILE... | --report JSON): read retail bytes only, no compile, and
flag unit signatures that are not source shapes (docs/matching-levers.md
section K): `sd` saves of $s registers (ee-gcc), `movz`/`movn` (other build),
branch-likely, filled delay slots (scheduled unit).

Why: a short or aliased frame and a wrong saved set leave the instruction count
exact while every later offset moves, so the word score looks like a register
wall. Fix the frame and saved set first (levers C.1, F.1-F.3).

Usage:
  python tools/regsave_scan.py src/Event/Fcl/fclShopMisc.c                 # NONMATCHING functions in the file
  python tools/regsave_scan.py src/Camp/h_camp.c FUN_00136750              # named function(s)
  python tools/regsave_scan.py FILE --all
  python tools/regsave_scan.py --retail src/Camp/h_camp.c                  # unit signatures from retail only
  python tools/regsave_scan.py --report build/baseline_complete.json --status NONMATCHING --limit 400
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lever_lib as L  # noqa: E402

SAVE = re.compile(r"^(sq|sd) (\$\w+), (-?(?:0x[0-9a-fA-F]+|\d+))\(\$sp\)$")
FSAVE = re.compile(r"^(swc1|sdc1|swc2|sqc2) (\$f\d+|\$vf\d+), (-?(?:0x[0-9a-fA-F]+|\d+))\(\$sp\)$")
FRAME = re.compile(r"^addiu \$sp, \$sp, (-?(?:0x[0-9a-fA-F]+|\d+))$")
SAVED = {"$s0", "$s1", "$s2", "$s3", "$s4", "$s5", "$s6", "$s7", "$fp", "$ra"}
CTI = re.compile(r"^(j|jal|jr|jalr|b\w*)\b")
LIKELY = re.compile(r"^(beql|bnel|blezl|bgtzl|bltzl|bgezl|bc1tl|bc1fl)\b")


def num(text):
    return int(text, 16) if "0x" in text else int(text)


def prologue(insns):
    """-> dict(frame, saves {reg: off}, fsaves {reg: off}, ops) from the opening instructions."""
    info = dict(frame=0, saves={}, fsaves={}, ops=set())
    for text in insns[:40]:
        m = FRAME.match(text)
        if m and not info["frame"] and num(m.group(1)) < 0:
            info["frame"] = -num(m.group(1))
            continue
        m = SAVE.match(text)
        if m and m.group(2) in SAVED:
            info["saves"][m.group(2)] = num(m.group(3))
            if m.group(2) != "$ra":
                info["ops"].add(m.group(1))
            continue
        m = FSAVE.match(text)
        if m:
            info["fsaves"][m.group(2)] = num(m.group(3))
            continue
        if CTI.match(text):
            break
    return info


def words_of(data):
    return [int.from_bytes(data[o:o + 4], "little") for o in range(0, len(data) - len(data) % 4, 4)]


def signatures(insns, words):
    """Unit signatures: filled delay slots, sd saves of $s regs, movz/movn, branch-likely."""
    filled = cti = 0
    for i, text in enumerate(insns[:-1]):
        if CTI.match(text):
            cti += 1
            filled += words[i + 1] != 0
    return dict(cti=cti, filled=filled,
                likely=sum(1 for t in insns if LIKELY.match(t)),
                movzn=sum(1 for t in insns if t.startswith(("movz ", "movn "))),
                sd_saves="sd" in prologue(insns)["ops"])


def fmt_set(d):
    return ",".join(r.lstrip("$") for r in sorted(d, key=lambda r: (len(r), r))) or "-"


def compare_row(a, b):
    notes = []
    if a["frame"] != b["frame"]:
        notes.append(f"frame obj 0x{a['frame']:x} vs retail 0x{b['frame']:x} ({a['frame'] - b['frame']:+d})")
    for label, x, y in (("gpr", a["saves"], b["saves"]), ("fpr", a["fsaves"], b["fsaves"])):
        if set(x) != set(y):
            notes.append(f"{label} saves obj [{fmt_set(x)}] vs retail [{fmt_set(y)}]")
    if a["saves"].get("$ra") != b["saves"].get("$ra"):
        notes.append(f"$ra slot obj {a['saves'].get('$ra')} vs retail {b['saves'].get('$ra')}")
    return notes


def scan_compiled(args, env):
    source = Path(args.files[0]).resolve()
    markers = L.verify.scan_markers(source)
    wanted = set(args.files[1:])
    chosen = [m for m in markers if m["name"] and not m["stub"]
              and (m["name"] in wanted if wanted else (args.all or m["nonmatching"]))]
    if not chosen:
        L.die("no matching functions (give names, or use --all)")
    with tempfile.TemporaryDirectory(prefix="p3regsave_") as td:
        obj, log = L.verify.compile_object(source, env.cfg, td)
        if obj is None:
            L.die(log.strip()[:600])
        rows = diff = 0
        for m in chosen:
            try:
                body, _ = obj.function(m["name"])
            except KeyError:
                continue
            retail = L.trim_zero_tail(env.retail.bytes_at(m["addr"], env.window(m["addr"])), len(body))
            ia, ib = L.decode(body), L.decode(retail)
            notes = compare_row(prologue(ia), prologue(ib))
            sa, sb = signatures(ia, words_of(body)), signatures(ib, words_of(retail))
            if sa["filled"] != sb["filled"]:
                notes.append(f"filled delay slots obj {sa['filled']} vs retail {sb['filled']} "
                             f"(unit signature, section K.1)")
            rows += 1
            if notes:
                diff += 1
                print(f"{m['name']} @ {m['addr']:08x}: " + "; ".join(notes))
        print(f"\n{rows} function(s) compared, {diff} differ in frame, saved set or delay slots")


def scan_retail(entries, env, limit=None):
    flagged, total = [], 0
    counts = dict(sd_saves=0, movzn=0, likely=0, filled=0)
    for addr, name, window in entries[:limit]:
        data = env.retail.bytes_at(addr, window)
        sig = signatures(L.decode(data, addr), words_of(data))
        total += 1
        tags = [k for k in ("sd_saves", "movzn", "likely") if sig[k]]
        if sig["filled"]:
            tags.append(f"filled={sig['filled']}/{sig['cti']}")
        for k in counts:
            counts[k] += bool(sig[k])
        if tags:
            flagged.append((addr, name, tags))
    for addr, name, tags in flagged:
        print(f"{addr:08x} {name}: " + " ".join(tags))
    print(f"\n{total} retail window(s): {counts['sd_saves']} with sd saves of $s regs (ee-gcc), "
          f"{counts['movzn']} with movz/movn, {counts['likely']} with branch-likely, "
          f"{counts['filled']} with filled delay slots")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("files", nargs="*", help="FILE [FUNC ...] (default mode) or FILE... with --retail")
    ap.add_argument("--all", action="store_true", help="every function, not just NONMATCHING")
    ap.add_argument("--retail", action="store_true", help="retail-only unit signatures for the files' markers")
    ap.add_argument("--report", help="verify.py --json report to take windows from")
    ap.add_argument("--status", default="NONMATCHING")
    ap.add_argument("--limit", type=int)
    args = ap.parse_args()
    env = L.Env.get()
    if args.report:
        data = json.loads(Path(args.report).read_text())
        entries = [(int(r["addr"], 16), r["name"], env.window(int(r["addr"], 16)))
                   for r in data["results"] if r["status"] == args.status]
        scan_retail(entries, env, args.limit)
    elif args.retail:
        entries = []
        for f in args.files:
            for m in L.verify.scan_markers(Path(f).resolve()):
                if m["name"] and not m["stub"]:
                    entries.append((m["addr"], m["name"], env.window(m["addr"])))
        scan_retail(entries, env, args.limit)
    elif args.files:
        scan_compiled(args, env)
    else:
        ap.error("give FILE [FUNC ...], --retail FILE..., or --report JSON")


if __name__ == "__main__":
    main()
