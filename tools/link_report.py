#!/usr/bin/env python3
"""What keeps code out of the linked image: the verdicts of `ninja` (docs/linking.md).

    python tools/link_report.py              # summary, units that do not link, demoted functions
    python tools/link_report.py --units      # also every unit that links, with its function counts
    python tools/link_report.py --json       # the same data as JSON
    python tools/link_report.py --explain src/h_snd.c    # why this unit's functions are demoted
    python tools/link_report.py --splat-edges            # marker addresses inside a splat block
    python tools/link_report.py --retail 7cb538 32       # retail's bytes at an address (hex)

Reads build/elig/<unit>.json (one per candidate unit, written by the eligibility edge) and
build/plan.json (which of the eligible units the plan kept).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ELIG = REPO / "build" / "elig"
PLAN = REPO / "build" / "plan.json"


def stale_verdicts() -> list[Path]:
    """Eligibility files written by an older build.py schema (no `funcs[].asm`)."""
    stale = []
    for path in sorted(ELIG.rglob("*.json")):
        try:
            verdict = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            stale.append(path)
            continue
        funcs = verdict.get("funcs") or []
        if any("asm" not in f for f in funcs):
            stale.append(path)
    return stale


def require_current_verdicts() -> None:
    """A verdict from another schema crashes the summary; say what to run instead."""
    stale = stale_verdicts()
    if not stale:
        return
    shown = ", ".join(str(p.relative_to(REPO)) for p in stale[:5])
    more = f" (+{len(stale) - 5} more)" if len(stale) > 5 else ""
    raise SystemExit(
        f"link_report: {len(stale)} eligibility file(s) were written by an older "
        "build.py schema: " + shown + more + chr(10) +
        "  They are build artifacts: run `python configure.py --no-split` and then "
        "`ninja` to regenerate them, and re-run this report.")

def load() -> tuple[list[dict], dict]:
    verdicts = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(ELIG.rglob("*.json"))]
    try:
        plan = json.loads(PLAN.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        plan = {}
    if plan.get("units"):      # a verdict of a unit that was split or renamed away is stale
        current = set(plan["units"])
        verdicts = [v for v in verdicts if v["src"] in current]
    return verdicts, plan


def summarize(verdicts: list[dict], plan: dict) -> dict:
    kept = {o["src"] for o in plan.get("cobjs", [])}
    out = {"units": len(verdicts), "eligible": 0, "kept_by_plan": len(kept), "not_linked": [], "demoted": [],
           "units_linked": [], "dropped": plan.get("dropped", [])}
    for v in verdicts:
        if not v["eligible"]:
            if v.get("reason") != "not a candidate":
                out["not_linked"].append({"unit": v["src"], "reason": v["reason"]})
            continue
        out["eligible"] += 1
        funcs = v["funcs"]
        row = {"unit": v["src"], "c": sum(1 for f in funcs if not f["asm"]),
               "retail_bytes": sum(1 for f in funcs if f["asm"]), "runs": len(v.get("runs", [])),
               "notes": v.get("notes", [])}
        out["units_linked"].append(row)
        for f in funcs:
            if "demoted" in f:
                out["demoted"].append({"unit": v["src"], "function": f["name"], "address": f"{f['addr']:08x}",
                                       "reason": f["demoted"]})
    return out


def explain(unit: str) -> int:
    """The evidence behind a unit's demotions: for each static whose references disagree, the retail
    address each function's references imply and who votes for it; and every reference of a kept
    function that lands elsewhere than retail's.  Rebuilds the unit's analysis object (a compile)."""
    import collections
    import struct

    sys.path.insert(0, str(REPO / "tools"))
    import build as B
    import verify as V

    c = B.cfg()
    retail = V.RetailElf(c["retail_elf"])
    gp, _defs, resolvable = B.symbol_context()
    src = B.source_path(unit)
    markers = V.scan_markers(src)
    obj, why = B.link_shape_object(c, src, markers)
    if obj is None:
        print(f"{unit}: no object ({why})")
        return 1
    real = [m for m in markers if m["name"]]
    s16 = B._s16
    symbols = {}
    for sym in obj.symbols:
        if sym["name"]:
            symbols.setdefault(sym["name"], (sym.get("shndx", 0), sym["value"]))
    data_sections = {sec["idx"]: sec for sec in obj.sh if B._is_owned_data_section(sec)}
    votes = collections.defaultdict(lambda: collections.defaultdict(list))
    for m in real:
        try:
            body, rels = obj.function(m["name"])
        except KeyError:
            continue
        window = retail.bytes_at(m["addr"], len(body))
        pending = collections.defaultdict(list)
        for r in rels:
            name, off, kind = r["symbol"], r["offset"], r["r_type"]
            if not name or name not in symbols or off + 4 > len(window):
                continue
            shndx, value = symbols[name]
            if shndx not in data_sections or kind == 4:
                continue
            wc = struct.unpack_from("<I", body, off)[0]
            wr = struct.unpack_from("<I", window, off)[0]
            if kind == 5:
                pending[name].append((wc, wr))
            elif kind == 6:
                for hc, hr in pending[name]:
                    addr = (((hr & 0xFFFF) << 16) + s16(wr)) - (((hc & 0xFFFF) << 16) + s16(wc))
                    votes[shndx][(addr - value) & 0xFFFFFFFF].append(m["name"])  # modulo 2**32, as the linker adds
                pending[name] = []
            elif kind in (7, 8):
                votes[shndx][gp + (s16(wr) - s16(wc)) - value].append(m["name"])
    print(f"{unit}:")
    defined = {sym["name"] for sym in obj.symbols if sym["name"] and sym.get("shndx", 0) != 0}
    names, external = B._resolvable_info(resolvable)
    unresolved = collections.defaultdict(set)
    for m in real:
        try:
            _body, rels = obj.function(m["name"])
        except KeyError:
            continue
        for r in rels:
            name = r["symbol"]
            if name and name not in defined and name not in resolvable and B.name_address(name) is None:
                unresolved[name].add(m["name"])
    for name, who in sorted(unresolved.items()):
        print(f"  no address for `{name}` (used by {', '.join(sorted(who)[:6])}): register it in "
              f"config/symbols_recovered.txt, or fix the name; tools/infer_symbols.py proposes addresses")
    conflicts = False
    for shndx, by_base in votes.items():
        if len(by_base) < 2:
            continue
        conflicts = True
        names = [sym["name"] for sym in obj.symbols if sym["shndx"] == shndx and sym["name"]]
        print(f"  static section {data_sections[shndx]['name']} ({', '.join(names[:3])}; "
              f"{data_sections[shndx]['size']} bytes): its references imply different retail addresses")
        for base, who in sorted(by_base.items(), key=lambda kv: -len(kv[1])):
            print(f"    {base:#x}: {len(who)} reference(s) from {', '.join(sorted(set(who))[:6])}")
    placements, notes, why_data = {}, [], []
    ok, _sections = B.plan_data_sections(obj, real, retail, gp, resolvable, placements_out=placements,
                                         notes_out=notes, why_out=why_data)
    if not ok:
        print(f"  data: {'; '.join(why_data)}")
    else:
        details: list = []
        B.reference_audit(obj, real, retail, gp, placements, external, details=details)
        for name, text in details:
            print(f"  reference: {text}")
        if not details and not conflicts:
            print("  nothing to explain: every reference of every kept function agrees with retail")
    for note in notes:
        print(f"  note: {note}")
    return 0


def splat_edges() -> int:
    """Marker addresses that are not the start of a splat block.  Harmless in the middle of a unit's
    run; fatal at the start or end of one (`splat block: a run of the unit ...`)."""
    sys.path.insert(0, str(REPO / "tools"))
    import build as B
    import srcunits as SU
    import verify as V

    starts = B.splat_block_starts()
    windows = B.load_windows_map()
    owners: dict[int, str] = {}
    for path in SU.unit_sources():
        for m in V.scan_markers(path):
            if m["name"]:
                owners[m["addr"]] = f"{path.relative_to(REPO).as_posix()}: {m['name']}"
    inside = sorted(a for a in owners if a in windows and a not in starts)
    print(f"{len(inside)} marked function(s) start inside a splat block "
          f"(add `name = 0xADDR; // type:func` to config/symbol_addrs.txt, then configure.py --force-split):")
    for a in inside:
        print(f"  {a:#08x}  {owners[a]}")
    return 0


def retail_dump(address: str, count: int) -> int:
    """Retail's bytes at `address`: the word view and the text view of what a static holds."""
    sys.path.insert(0, str(REPO / "tools"))
    import build as B
    import verify as V

    retail = V.RetailElf(B.cfg()["retail_elf"])
    base = int(address, 16)
    data = retail.bytes_at(base, count)
    for off in range(0, len(data), 16):
        chunk = data[off:off + 16]
        text = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        print(f"{base + off:08x}  {chunk.hex(' '):<47}  {text}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--units", action="store_true", help="list every unit that links")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--explain", metavar="UNIT", help="the evidence behind one unit's demotions")
    ap.add_argument("--splat-edges", action="store_true", help="marker addresses that start inside a splat block")
    ap.add_argument("--retail", nargs="+", metavar="ADDR [BYTES]", help="retail's bytes at a hex address")
    args = ap.parse_args()
    if args.retail:
        return retail_dump(args.retail[0], int(args.retail[1], 0) if len(args.retail) > 1 else 64)
    if args.explain:
        return explain(args.explain)
    if args.splat_edges:
        return splat_edges()
    require_current_verdicts()
    verdicts, plan = load()
    if not verdicts:
        sys.exit("link_report: no verdicts under build/elig; run `python configure.py && ninja` first")
    data = summarize(verdicts, plan)
    if args.json:
        print(json.dumps(data, indent=1))
        return 0
    c = sum(r["c"] for r in data["units_linked"])
    asm = sum(r["retail_bytes"] for r in data["units_linked"])
    print(f"{data['units']} candidate units: {data['eligible']} eligible ({data['kept_by_plan']} kept by the plan), "
          f"{len(data['not_linked'])} not linked")
    print(f"functions of eligible units: {c} from C, {asm} from retail's bytes "
          f"({len(data['demoted'])} of them matched functions demoted by the link checks)")
    if data["dropped"]:
        print("\nset aside by the plan (overlapping runs):")
        for d in data["dropped"]:
            print(f"  {d['src']}: {d['reason']}")
    if data["not_linked"]:
        print("\nunits that do not link:")
        for row in data["not_linked"]:
            print(f"  {row['unit']}: {row['reason']}")
    if data["demoted"]:
        print("\ndemoted functions (matched, linked from retail's bytes):")
        for row in data["demoted"]:
            print(f"  {row['unit']} {row['function']} @{row['address']}: {row['reason']}")
    if args.units:
        print("\nunits that link (C / retail bytes / runs):")
        for row in sorted(data["units_linked"], key=lambda r: r["unit"]):
            note = f"  [{len(row['notes'])} data note(s)]" if row["notes"] else ""
            print(f"  {row['unit']}: {row['c']} / {row['retail_bytes']} / {row['runs']}{note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
