#!/usr/bin/env python3
"""Find Persona 4 *siblings* (not exact twins) for P3 functions that are not yet MATCH.

p4_donors.py finds P4 functions whose bytes equal the P3 function's once addresses are
masked; those are ported already. This tool looks for the next tier: P4 functions that
are matched C in the P4 decomp and whose instruction stream is *similar* to the P3
function (same engine code, edited between the games: extra fields, changed constants,
an added branch). Their C bodies are far better drafts than an m2c decompilation.

Similarity is the Jaccard index of opcode-skeleton 4-grams (register fields and
immediates are dropped), restricted to P4 functions within +-30% of the P3 size.

    python tools/p4_siblings.py --p4-root <Persona4 checkout> \
        --report build/merged344.json --out build/p4_siblings.json [--min 0.6]

Each output row: P3 address/name/file/size/nd, then up to three P4 candidates with
address, size, similarity and the P4 source file holding the matched C body.
"""
from __future__ import annotations

import argparse
import json
import re
import struct
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
MARKER_RE = re.compile(r"^\s*//\s*FUN_([0-9A-Fa-f]{8})\b", re.MULTILINE)
VENDOR = ("src/cri", "src/rw", "src/sce", "src/lib/", "src/libc_core", "src/libcdvd", "src/_moddi3")


def load(image: Path, functions: Path):
    data = json.loads(functions.read_text())
    return image.read_bytes(), {int(a, 16): s for a, s in data["windows"].items()}


def skeleton(img: bytes, addr: int, size: int) -> list[str]:
    out = []
    for i in range(size // 4):
        w = struct.unpack_from("<I", img, addr - 0x100000 + 4 * i)[0]
        op = w >> 26
        if op == 0:
            out.append(f"S{w & 0x3f}")
        elif op == 0x1C:
            out.append(f"M{w & 0x3f}")
        elif op in (0x10, 0x11, 0x12, 0x13):
            out.append(f"C{op}.{(w >> 21) & 0x1f}.{w & 0x3f}")
        elif op == 1:
            out.append(f"R{(w >> 16) & 0x1f}")
        else:
            out.append(f"I{op}")
    return out


def grams(seq: list[str], n: int = 4) -> frozenset:
    return frozenset(tuple(seq[i:i + n]) for i in range(max(0, len(seq) - n + 1)))


def marker_sources(root: Path) -> dict[int, str]:
    sources: dict[int, str] = {}
    for path in sorted((root / "src").rglob("*.c")):
        text = path.read_text(encoding="utf-8", errors="replace")
        for m in MARKER_RE.finditer(text):
            sources.setdefault(int(m.group(1), 16), path.relative_to(root).as_posix())
    return sources


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--p4-root", required=True, type=Path)
    ap.add_argument("--report", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--min", type=float, default=0.6, help="minimum Jaccard similarity (default 0.6)")
    ap.add_argument("--all", action="store_true", help="include vendor code (CRI/RW/SCE)")
    args = ap.parse_args()

    p3i, p3w = load(REPO / "image.bin", REPO / "tools/slus21621_functions.json")
    p4i, p4w = load(args.p4_root / "image.bin", args.p4_root / "tools/slus21782_functions.json")
    p4m = {int(a, 16) for a in json.loads((args.p4_root / "progress/metrics.json").read_text())["matching"]["addresses"]}
    p4src = marker_sources(args.p4_root)

    by_size: dict[int, list] = defaultdict(list)
    for a, s in p4w.items():
        if a in p4m and s >= 32:
            by_size[s // 16].append((a, s, grams(skeleton(p4i, a, s))))

    rows = []
    for r in json.loads(args.report.read_text())["results"]:
        if r["status"] != "NONMATCHING":
            continue
        src = (r.get("source") or r["file"]).replace("\\", "/")
        if not args.all and src.startswith(VENDOR):
            continue
        a = int(r["addr"], 16)
        s = p3w.get(a)
        if not s or s < 32:
            continue
        g = grams(skeleton(p3i, a, s))
        if not g:
            continue
        lo, hi = int(s * 0.7) // 16, int(s * 1.3) // 16
        best = []
        for b in range(lo, hi + 1):
            for pa, ps, pg in by_size.get(b, ()):
                inter = len(g & pg)
                if not inter:
                    continue
                j = inter / len(g | pg)
                if j >= args.min:
                    best.append((j, pa, ps))
        if best:
            best.sort(reverse=True)
            rows.append(dict(p3=r["addr"], name=r["name"], file=src, size=s, nd=r.get("normalized_diff"),
                             p4=[dict(addr=f"{pa:08x}", size=ps, sim=round(j, 3), src=p4src.get(pa))
                                 for j, pa, ps in best[:3]]))
    rows.sort(key=lambda x: -x["p4"][0]["sim"])
    args.out.write_text(json.dumps(rows, indent=1))
    print(f"{len(rows)} P3 functions with a P4 sibling >= {args.min}")
    for lo in (0.95, 0.9, 0.8, 0.7, 0.6):
        print(f"  best similarity >= {lo}: {sum(1 for x in rows if x['p4'][0]['sim'] >= lo)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
