"""Compile every decomp translation unit for ARMv7 and report which build.

Usage: python census.py <decomp> <clang> [--json out.json]
A unit counts as compiling when clang -c succeeds with the decomp's headers.
Parts included by another unit (#include "../src/...c") are skipped.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import subprocess
import tempfile


def units(src):
    files = sorted(src.rglob("*.c"))
    parts = set()
    for f in files:
        for m in re.finditer(r'#include\s+"([^"]+\.c)"', f.read_text(encoding="utf-8", errors="replace")):
            parts.add((f.parent / m.group(1)).resolve())
    return [f for f in files if f.resolve() not in parts]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("decomp", type=Path)
    ap.add_argument("clang")
    ap.add_argument("--json", type=Path)
    args = ap.parse_args()
    src = args.decomp / "src"
    todo = units(src)
    out = Path(tempfile.mkdtemp())

    def build(f):
        r = subprocess.run([args.clang, "--target=arm-linux-gnueabihf", "-mcpu=cortex-a7", "-mfloat-abi=hard",
                            "-ffreestanding", "-fno-builtin", "-std=gnu99", "-w", "-ferror-limit=3",
                            "-DNON_MATCHING", "-DP3_PORT", "-I", str(args.decomp / "include"), "-I", str(args.decomp),
                            "-c", str(f), "-o", str(out / (str(abs(hash(f))) + ".o"))],
                           capture_output=True, text=True, errors="replace")
        first = next((l for l in r.stderr.splitlines() if "error:" in l), "")
        return f.relative_to(args.decomp).as_posix(), r.returncode == 0, first

    with ThreadPoolExecutor(16) as pool:
        results = list(pool.map(build, todo))
    ok = sum(1 for _, good, _ in results if good)
    errors = {}
    for _, good, first in results:
        if not good:
            key = re.sub(r"^.*?error: ", "", first)
            key = re.sub(r"'[^']*'", "'X'", key)
            errors[key] = errors.get(key, 0) + 1
    print(f"units={len(results)} compile={ok} ({ok * 100 / len(results):.1f}%)")
    for k, v in sorted(errors.items(), key=lambda kv: -kv[1])[:25]:
        print(f"{v:4d}  {k}")
    if args.json:
        args.json.write_text(json.dumps([{"unit": u, "ok": g, "error": e} for u, g, e in results], indent=1))


if __name__ == "__main__":
    main()
