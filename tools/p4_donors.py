#!/usr/bin/env python3
"""List P3 functions that are not yet MATCH but whose Persona 4 twin is matched C.

A twin is a P4 function whose retail bytes equal the P3 function's bytes once
address-bearing fields (J/JAL targets, LUI immediates, GP-relative and
LUI-paired low immediates) are masked. Both games were built with MWCCPS2
3.0.1b210, so the P4 C body is a worked solution for the P3 window: porting it
with P3 symbol names and declarations usually reproduces the P3 bytes.

    python tools/p4_donors.py --p4-root <Persona4 checkout> \
        --p3-report build/report.json --out build/p4_donors.json

The P4 checkout must contain image.bin, config/target.json,
tools/slus21782_functions.json, progress/metrics.json and
tools/map_shared_p3.py (whose normalisation this reuses).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
MARKER_RE = re.compile(r"^\s*//\s*FUN_([0-9A-Fa-f]{8})\b", re.MULTILINE)


def load_mapper(p4_root: Path):
    spec = importlib.util.spec_from_file_location("map_shared_p3", p4_root / "tools" / "map_shared_p3.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def marker_sources(root: Path) -> dict[int, list[str]]:
    sources: dict[int, list[str]] = defaultdict(list)
    for path in sorted((root / "src").rglob("*.c")):
        text = path.read_text(encoding="utf-8", errors="replace")
        rel = path.relative_to(root).as_posix()
        for m in MARKER_RE.finditer(text):
            sources[int(m.group(1), 16)].append(rel)
    return sources


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--p4-root", type=Path, required=True)
    ap.add_argument("--p3-report", type=Path, required=True, help="verify.py --json report")
    ap.add_argument("--out", type=Path, default=REPO / "build" / "p4_donors.json")
    args = ap.parse_args()

    mapper = load_mapper(args.p4_root)
    p4_root = args.p4_root.resolve()
    target = json.loads((p4_root / "config" / "target.json").read_text())
    _, p4_windows = mapper.load_windows(p4_root / "tools" / "slus21782_functions.json", "SLUS_217.82")
    _, p3_windows = mapper.load_windows(REPO / "tools" / "slus21621_functions.json", "SLUS_216.21")
    p4_image = (p4_root / "image.bin").read_bytes()
    p3_image = (REPO / "image.bin").read_bytes()
    p4_matched = {int(a, 16) for a in json.loads((p4_root / "progress" / "metrics.json").read_text())["matching"]["addresses"]}

    report = json.loads(args.p3_report.read_text())
    p3_status = {int(r["addr"], 16): r for r in report["results"]}

    p3_gp = mapper.load_gp(REPO / "config" / "symbols_recovered.txt")
    _, matches = mapper.compare_functions(
        p3_image, p3_windows, p4_image, p4_windows,
        p3_base=0x00100000, p4_base=int(target["elf"]["load_vram"], 0),
        p3_gp=p3_gp, p4_gp=int(target["elf"]["gp"], 0),
    )
    p3_src = marker_sources(REPO)
    p4_src = marker_sources(p4_root)

    rows = []
    stats = defaultdict(int)
    for m in matches:
        p4a = int(m["p4_address"], 16)
        for p3s in m["p3_addresses"]:
            p3a = int(p3s, 16)
            row = p3_status.get(p3a)
            status = row["status"] if row else "UNOWNED"
            stats[f"shared_{status}"] += 1
            if status == "MATCH":
                continue
            donor_ok = p4a in p4_matched
            stats[f"candidate_p4_{'matched' if donor_ok else 'asm'}"] += 1
            rows.append({
                "p3": p3s,
                "p4": m["p4_address"],
                "size": m["size"],
                "match_type": m["match_type"],
                "unique": m["unique"],
                "p3_status": status,
                "p3_nd": (row or {}).get("normalized_diff"),
                "p3_files": p3_src.get(p3a, []),
                "p4_matched": donor_ok,
                "p4_files": p4_src.get(p4a, []),
                "references": m["references"] if m["unique"] else [],
            })
    rows.sort(key=lambda r: (not r["p4_matched"], r["p3_files"][:1], r["p3"]))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps({"stats": dict(stats), "rows": rows}, indent=1))
    print(json.dumps(dict(stats), indent=1))
    print(f"wrote {len(rows)} rows to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
