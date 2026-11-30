#!/usr/bin/env python3
"""Run the lever tools over every small first-party NONMATCHING function.

For each target in a verify.py --json report (status NONMATCHING, normalized_diff <=
--max-nd, first-party paths only) this runs, in-process and without writing src/:

* pragma_sweep   - every single scoped pragma from pragma_sweep.DEFAULT_KNOBS, and
                   every pair of different knobs when the function window is
                   <= --pairs-max-window bytes;
* unset:<knob> - the same function with a pragma that is already in force turned
                   back to its default (a wrap that does not pay is dead weight);
* probe_variants --decl-orders - permutations of the leading uninitialised
                   local declarations (up to --decl-orders of them);
* regsave_scan   - frame size, saved GPR/FPR set, $ra slot and delay-slot count;
* missing_prototypes - calls with no visible prototype that would cost stack-arg
                   width or a return-type default.

Variants are compiled with `tools/lever_lib.score_candidates` (batched copies of
the function in the real unit; the report says so). A variant is a HIT when it
reaches EXACT or lowers nd. Edits-only improvements are listed separately. Each
hit carries its Megami status: declaration order is ALLOWED; a pragma is
CONDITIONAL (needs a per-function `measured:` comment with the symptom and the
before/after nd, one pragma per function unless a contiguous run needs it) and
lint-H003 knobs need an explicit waiver; `schedule on` is BANNED in game units.
A shrunken object (instruction count more than ~3% under retail's) is flagged:
its nd is not comparable.

Usage:
  python tools/lever_census.py --report build/merged3.json --jobs 6 \\
      --json build/census_hits.json --md build/census_hits.md
  options: --max-nd 40  --decl-orders 24  --batch 16  --pairs-max-window 1500  --limit N  --files A.c B.c

CPU: one compiler process per job; start with --jobs 4-6 on a shared machine.
Confirm any hit by hand with tools/verify.py on the whole file before landing it.
"""
from __future__ import annotations

import argparse
import itertools
import json
import re
import sys
import tempfile
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lever_lib as L  # noqa: E402
import missing_prototypes as MP  # noqa: E402
import pragma_leaks as PL  # noqa: E402
import pragma_sweep as PS  # noqa: E402
import probe_variants as PV  # noqa: E402
import regsave_scan as RS  # noqa: E402

THIRD_PREFIXES = ("src/rw/", "src/cri/", "src/sce/", "src/lib/")
THIRD_FILES = {"src/crt0.c", "src/libc_core.c", "src/libcdvd.c"}


def norm(f):
    return f.replace("\\", "/")


def is_first_party(f):
    f = norm(f)
    return not (f.startswith(THIRD_PREFIXES) or f in THIRD_FILES or "libgcc" in f)


def megami_status(label):
    """(status, note) for a variant label from pragma_sweep / probe_variants."""
    if label.startswith("decl_"):
        return "ALLOWED", "declaration order"
    if label.startswith("unset:"):
        return "ALLOWED", "removes a pragma that is in force at this function"
    knobs = [tuple(p.split("=")) for p in label.split("+")]
    if ("schedule", "on") in knobs:
        return "BANNED", "schedule on in a game unit (retail game code has no filled delay slots)"
    note = "needs a per-function `measured:` comment (symptom, nd before/after)"
    if any(k in PS.LINT_H003 for k in knobs):
        note += "; lint H003 knob, needs an explicit waiver"
    if len(knobs) > 1:
        note += "; pair of pragmas"
    return "CONDITIONAL", note


def file_checks(env, path, targets):
    """Per-file regsave rows and missing-prototype rows for the target functions."""
    out = {t["name"]: dict(regsave=[], protos=[]) for t in targets}
    with tempfile.TemporaryDirectory(prefix="p3census_") as td:
        obj, log = L.verify.compile_object(path, env.cfg, td)
        if obj is not None:
            for t in targets:
                try:
                    body, _ = obj.function(t["name"])
                except KeyError:
                    continue
                retail = L.trim_zero_tail(env.retail.bytes_at(t["addr"], env.window(t["addr"])), len(body))
                ia, ib = L.decode(body), L.decode(retail)
                notes = RS.compare_row(RS.prologue(ia), RS.prologue(ib))
                sa, sb = RS.signatures(ia, RS.words_of(body)), RS.signatures(ib, RS.words_of(retail))
                if sa["filled"] != sb["filled"]:
                    notes.append(f"filled delay slots obj {sa['filled']} vs retail {sb['filled']}")
                out[t["name"]]["regsave"] = notes
    index = MP.declaration_index(MP.included_texts(path))
    for t in targets:
        site = L.find_function(path, t["name"])
        body = MP.strip_comments(site.region)
        local = {x for x in re.findall(r"\b([A-Za-z_]\w*)\s*\(", "\n".join(
            ln for ln in body.split("\n") if re.match(r"^\s*(extern|static)\b", ln)))}
        calls = {}
        for c in MP.CALL.finditer(body):
            name = c.group(1)
            if name in MP.KEYWORDS or name == t["name"] or name in local:
                continue
            calls[name] = max(calls.get(name, 0), MP.call_args(body, c.end() - 1))
        for name, n in calls.items():
            state = index.get(name)
            if state not in ("proto", "macro"):
                out[t["name"]]["protos"].append(dict(callee=name, args=n, state=state or "undeclared"))
    return out


def sweep_target(env, path, t, args):
    """Score baseline + pragma singles/pairs + decl orders for one function."""
    site = L.find_function(path, t["name"])
    window = env.window(site.addr)
    force = PS.pragmas_in_force(site)
    live = [k for k in PS.DEFAULT_KNOBS if force.get(k[0]) != k[1]]
    cands = {"baseline": site.region}
    combos = [(k,) for k in live]
    pairs = window <= args.pairs_max_window
    if pairs:
        combos += [(a, b) for a, b in itertools.combinations(live, 2) if a[0] != b[0]]
    for combo in combos:
        cands[PS.label_of(combo)] = PS.wrap(site.region, combo)
    # removing a pragma that is already in force (a wrap that no longer pays) is a variant too
    inforce = [(k, v) for k, v in force.items() if k in PL.DEFAULTS and v != PL.DEFAULTS[k]]
    for k, v in inforce:
        cands[f"unset:{k}"] = PS.wrap(site.region, ((k, PL.DEFAULTS[k]),))
    if len(inforce) > 1:
        cands["unset:all"] = PS.wrap(site.region, tuple((k, PL.DEFAULTS[k]) for k, _ in inforce))
    decls = PV.decl_orders(site.region, args.decl_orders) if args.decl_orders else {}
    cands.update(decls)
    started = time.time()
    results = L.score_candidates(site, cands, jobs=1, batch=args.batch)
    base = results["baseline"]
    row = dict(file=norm(str(path.relative_to(L.REPO))), name=t["name"], addr=f"{site.addr:08x}", window=window,
               report_nd=t["nd"], pragmas_in_force=force, candidates=len(cands), pairs_tried=pairs,
               decl_orders_tried=len(decls), seconds=round(time.time() - started, 1), hits=[], edits_only=[])
    if base.get("error"):
        row["error"] = base["error"]
        return row
    row["baseline"] = dict(nd=base["nd"], edits=base["edits"], insns=f"{base['obj_insns']}/{base['retail_insns']}",
                           exact=base["exact"])
    if base["exact"]:
        row["note"] = "baseline already EXACT in this tree (function matches; tag is stale)"
        return row
    floor = base["retail_insns"] * 0.97 - 2
    for label, s in results.items():
        if label == "baseline" or s.get("error"):
            continue
        shrunk = s["obj_insns"] < floor
        rec = dict(variant=label, nd=s["nd"], edits=s["edits"], insns=f"{s['obj_insns']}/{s['retail_insns']}",
                   exact=s["exact"], shrunk=shrunk)
        rec["megami"], rec["megami_note"] = megami_status(label)
        if s["exact"] or s["nd"] < base["nd"]:
            row["hits"].append(rec)
        elif s["edits"] < base["edits"] and s["nd"] <= base["nd"]:
            row["edits_only"].append(rec)
    row["hits"].sort(key=lambda r: (not r["exact"], r["nd"], r["edits"]))
    row["edits_only"].sort(key=lambda r: (r["edits"], r["nd"]))
    row["best_nd"] = min([base["nd"]] + [h["nd"] for h in row["hits"]])
    return row


def proto_pass(rows, jobs):
    """Try an `extern <real signature>;` before each target that calls an undeclared callee with a costly signature."""
    def run(r):
        todo = [p for p in r.get("protos", []) if p.get("real") and p["state"] == "undeclared"]
        if not todo or "baseline" not in r:
            return
        site = L.find_function(L.REPO / r["file"], r["name"])
        decls = []
        for p in todo:
            real = re.sub(r"\s+", " ", p["real"]).strip()
            if real not in decls:
                decls.append(real)
        cands = {"baseline": site.region}
        nl = chr(10)
        cands["proto:all"] = nl.join(f"extern {d};" for d in decls) + nl + site.region
        for d in decls:
            cands[f"proto:{re.search(r'(\w+)\s*\(', d).group(1)}"] = f"extern {d};" + nl + site.region
        res = L.score_candidates(site, cands, jobs=1, batch=0)
        base = res["baseline"]
        r["proto_variants"] = []
        for label, sc in res.items():
            if label == "baseline":
                continue
            if sc.get("error"):
                r["proto_variants"].append(dict(variant=label, error=sc["error"]))
            else:
                r["proto_variants"].append(dict(variant=label, nd=sc["nd"], edits=sc["edits"], exact=sc["exact"],
                                                insns=f"{sc['obj_insns']}/{sc['retail_insns']}", megami="ALLOWED",
                                                megami_note="prototype copied from the real definition (check it against every caller)"))
    with ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
        list(pool.map(run, rows))


def markdown(rows, protos_global):
    hits = [r for r in rows if r.get("hits")]
    out = ["# Lever census hits", "",
           f"{len(rows)} target function(s); {len(hits)} with at least one variant that reaches EXACT or lowers nd.", ""]
    out += ["## Variants that reach EXACT or lower nd", "",
            "| function | file | nd now | best variant | nd | edits | status | note |", "|---|---|---|---|---|---|---|---|"]
    for r in sorted(hits, key=lambda r: (not r["hits"][0]["exact"], r["hits"][0]["nd"])):
        h = r["hits"][0]
        flag = " (SHRUNK object: nd not comparable)" if h["shrunk"] else ""
        out.append(f"| `{r['name']}` @ {r['addr']} | {r['file']} | {r['baseline']['nd']} | `{h['variant']}` | "
                   f"{'**EXACT**' if h['exact'] else h['nd']} | {h['edits']} | {h['megami']} | {h['megami_note']}{flag} |")
        for h2 in r["hits"][1:4]:
            out.append(f"| | | | `{h2['variant']}` | {'**EXACT**' if h2['exact'] else h2['nd']} | {h2['edits']} | {h2['megami']} | "
                       f"{h2['megami_note']}{' (SHRUNK)' if h2['shrunk'] else ''} |")
    eo = [r for r in rows if r.get("edits_only") and not r.get("hits")]
    out += ["", "## Fewer edits, same nd (no nd gain)", "", "| function | file | nd | edits now | best variant | edits | status |", "|---|---|---|---|---|---|---|"]
    for r in eo:
        h = r["edits_only"][0]
        out.append(f"| `{r['name']}` | {r['file']} | {r['baseline']['nd']} | {r['baseline']['edits']} | `{h['variant']}` | {h['edits']} | {h['megami']} |")
    out += ["", "## Frame, saved-set and delay-slot mismatches (cheap leads)", "", "| function | file | nd | mismatch |", "|---|---|---|---|"]
    for r in rows:
        for n in r.get("regsave", []):
            out.append(f"| `{r['name']}` | {r['file']} | {r.get('baseline', {}).get('nd', r['report_nd'])} | {n} |")
    pv = [(r, v) for r in rows for v in r.get("proto_variants", [])]
    if pv:
        out += ["", "## Adding the missing prototype (scored)", "", "| function | file | variant | nd now | nd | edits now | edits | note |", "|---|---|---|---|---|---|---|---|"]
        for r, v in pv:
            b = r.get("baseline", {})
            if v.get("error"):
                out.append(f"| `{r['name']}` | {r['file']} | `{v['variant']}` | {b.get('nd')} | - | {b.get('edits')} | - | {v['error']} |")
            else:
                out.append(f"| `{r['name']}` | {r['file']} | `{v['variant']}` | {b.get('nd')} | {'**EXACT**' if v['exact'] else v['nd']} | "
                           f"{b.get('edits')} | {v['edits']} | {v['megami_note']} |")
    out += ["", "## Calls without a visible prototype that cost something", "",
            "| function | file | callee | args | declaration | real signature |", "|---|---|---|---|---|---|"]
    for r in rows:
        for p in r.get("protos", []):
            out.append(f"| `{r['name']}` | {r['file']} | `{p['callee']}` | {p['args']} | {p['state']} | `{p.get('real', '?')}` |")
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--report")
    ap.add_argument("--protos-from", metavar="CENSUS_JSON",
                    help="re-read a finished census JSON and score `extern` prototypes for its costly calls")
    ap.add_argument("--max-nd", type=int, default=40)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--decl-orders", type=int, default=24)
    ap.add_argument("--pairs-max-window", type=int, default=1500)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--files", nargs="*")
    ap.add_argument("--json", default="build/census_hits.json")
    ap.add_argument("--md", default="build/census_hits.md")
    args = ap.parse_args()

    env = L.Env.get()
    if args.protos_from:
        rows = json.loads(Path(args.protos_from).read_text())
        proto_pass(rows, args.jobs)
        Path(args.json).write_text(json.dumps(rows, indent=1))
        Path(args.md).write_text(markdown(rows, {}))
        print(f"wrote {args.json} and {args.md}")
        return
    if not args.report:
        ap.error("--report or --protos-from is required")
    data = json.loads(Path(args.report).read_text())
    targets = []
    for r in data["results"]:
        if r["status"] != "NONMATCHING" or r.get("normalized_diff") is None or r["normalized_diff"] > args.max_nd:
            continue
        if not is_first_party(r["file"]) or not r.get("name"):
            continue
        if args.files and not any(norm(r["file"]).endswith(f) for f in args.files):
            continue
        targets.append(dict(file=norm(r["file"]), name=r["name"], addr=int(r["addr"], 16), nd=r["normalized_diff"]))
    targets.sort(key=lambda t: (t["nd"], t["file"]))
    if args.limit:
        targets = targets[:args.limit]
    by_file = defaultdict(list)
    for t in targets:
        by_file[t["file"]].append(t)
    print(f"{len(targets)} target(s) in {len(by_file)} file(s); jobs={args.jobs}", flush=True)

    checks = {}

    def per_file(item):
        f, ts = item
        try:
            return file_checks(env, L.REPO / f, ts)
        except Exception as err:
            return {t["name"]: dict(regsave=[], protos=[], error=str(err)) for t in ts}

    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        for res in pool.map(per_file, list(by_file.items())):
            checks.update(res)
    print("file checks done", flush=True)

    def run(t):
        path = L.REPO / t["file"]
        try:
            row = sweep_target(env, path, t, args)
        except SystemExit as err:
            row = dict(file=t["file"], name=t["name"], addr=f"{t['addr']:08x}", report_nd=t["nd"], error=str(err))
        except Exception as err:
            row = dict(file=t["file"], name=t["name"], addr=f"{t['addr']:08x}", report_nd=t["nd"], error=repr(err))
        row["regsave"] = checks.get(t["name"], {}).get("regsave", [])
        row["protos"] = checks.get(t["name"], {}).get("protos", [])
        print(f"  {t['name']} nd {t['nd']}: " + (f"{len(row.get('hits', []))} hit(s)" if "error" not in row else "ERROR " + row["error"][:80]),
              flush=True)
        return row

    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        rows = list(pool.map(run, targets))

    names = {p["callee"] for r in rows for p in r["protos"]}
    defs = MP.find_definitions(names)
    for r in rows:
        keep = []
        for p in r["protos"]:
            real = defs.get(p["callee"])
            ret = MP.WIDE_OR_NARROW.match(real) if real else None
            if p["args"] > 4 or ret:
                p["real"] = real
                p["costs"] = (["stack args stored 64-bit wide"] if p["args"] > 4 else []) + \
                             ([f"return type {ret.group(1)} defaults to int"] if ret else [])
                keep.append(p)
        r["protos"] = keep
    Path(args.json).write_text(json.dumps(rows, indent=1))
    Path(args.md).write_text(markdown(rows, defs))
    hits = sum(1 for r in rows if r.get("hits"))
    print(f"wrote {args.json} and {args.md}: {hits} function(s) with a hit, "
          f"{sum(1 for r in rows if 'error' in r)} error(s)")


if __name__ == "__main__":
    main()
