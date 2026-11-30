#!/usr/bin/env python3
"""Parallel front end for tools/verify.py: same report, units compiled in a process pool.

    python tools/verify_par.py [-j N] [--json PATH] [FILE.c ...]

Same inputs, same JSON (`summary`, `summary_first_party`, `results` in census order) and the same
`inputs changed during verification` refusal as `tools/verify.py`; only the per-unit compiles run
concurrently (default 6 workers: the compiles are independent, each unit writes its own object).
A full report that takes about six minutes serially takes about one. Verify the identity of the two
front ends with `tools/report_cmp.py` before trusting this one on a new machine.
"""
from __future__ import annotations

import argparse
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
import verify as V  # noqa: E402

_CTX: dict = {}


def _init(boundaries, objdir):
    V.TC.reset_tables()
    V.SU.invalidate()
    V.TC.compiler_table()
    V.TC.flag_table()
    cfg = V.load_config()
    sizes = V.json.loads((V.TOOLS / "slus21621_functions.json").read_text())
    _CTX.update(cfg=cfg, retail=V.RetailElf(cfg["retail_elf"], expect_sha1=sizes.get("sha1")),
                boundaries=boundaries, objdir=Path(objdir))


def _one(unit):
    return unit, V.verify_file(Path(unit), _CTX["cfg"], _CTX["retail"], _CTX["boundaries"], _CTX["objdir"])


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("files", nargs="*")
    ap.add_argument("--json", metavar="PATH")
    ap.add_argument("-j", type=int, default=6)
    args = ap.parse_args()

    explicit = [Path(name).resolve() for name in args.files]
    try:
        before = V.input_snapshot(explicit)
        V.load_config()
        V.TC.reset_tables()
        V.SU.invalidate()
        V.TC.compiler_table()
        V.TC.flag_table()
    except (OSError, V.VerificationInputError, V.TC.ToolchainError) as error:
        sys.exit(f"verify_par: {error}; refusing to write a partial report")
    sizes = V.json.loads((V.TOOLS / "slus21621_functions.json").read_text())

    source_units = V.SU.unit_sources()
    if args.files:
        files = []
        for path in explicit:
            unit = V.SU.unit_of(path)
            if unit not in files:
                files.append(unit)
    else:
        files = source_units

    bounds = {int(a, 16) for a in sizes["windows"]}
    for address, window in sizes["windows"].items():
        if window:
            bounds.add(int(address, 16) + window)
    marker_counts = {}
    for cpath in dict.fromkeys([*source_units, *files]):
        markers = V.scan_markers(cpath)
        marker_counts[cpath] = len(markers)
        bounds.update(mk["addr"] for mk in markers)
    boundaries = sorted(bounds)

    with tempfile.TemporaryDirectory(prefix="p3verify_") as td:
        try:
            all_results = []
            with ProcessPoolExecutor(max_workers=max(1, args.j), initializer=_init,
                                     initargs=(boundaries, td)) as pool:
                for unit, rows in pool.map(_one, [str(f) for f in files], chunksize=1):
                    expected = marker_counts[Path(unit)]
                    if len(rows) != expected:
                        raise V.ResultCountError(
                            f"{V.SU.rel(Path(unit))}: marker census counted {expected}, but verification "
                            f"returned {len(rows)} result rows; the source may have changed during the run")
                    all_results.extend(rows)
            V.check_snapshot(before, V.input_snapshot(explicit))
        except (OSError, V.VerificationInputError) as error:
            sys.exit(f"verify_par: {error}; refusing to write a partial report")

    def third_party(rel_file):
        norm = rel_file.replace("\\", "/")
        if norm.startswith("src/"):
            norm = norm[len("src/"):]
        return norm in {"crt0.c", "libc_core.c", "libcdvd.c"} or norm.startswith(("rw/", "cri/", "sce/"))

    counts, fp_counts = {}, {}
    for r in all_results:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
        if not third_party(r["file"]):
            fp_counts[r["status"]] = fp_counts.get(r["status"], 0) + 1
    print(f"functions scanned: {len(all_results)}")
    for st, n in sorted(counts.items(), key=lambda kv: -kv[1]):
        print(f"  {st:<18} {n}")
    fp_total = sum(fp_counts.values())
    fp_match = fp_counts.get("MATCH", 0)
    print(f"first-party functions scanned: {fp_total}")
    print(f"  MATCH              {fp_match} ({100 * fp_match / fp_total:.1f}%)" if fp_total else "")
    for st in ("STUB", "NONMATCHING", "STALE_NONMATCHING", "MISMATCH", "SIZE_MISMATCH", "WRONG_SYMBOL",
               "NO_SYMBOL", "COMPILE_ERROR", "UNKNOWN_ADDR"):
        if fp_counts.get(st):
            print(f"  {st:<18} {fp_counts[st]}")
    bad = [r for r in all_results if r["status"] not in ("MATCH", "STUB", "NONMATCHING")]
    if args.json:
        V.write_report(args.json, dict(summary=counts, summary_first_party=fp_counts, results=all_results))
        print(f"report: {args.json}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
