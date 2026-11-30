#!/usr/bin/env python3
"""Dump b210's frontend IR (the IRO_* optimiser passes) for one translation unit.

    python tools/irdump.py UNIT.c [--candidate CAND.c] [-o OUT.log] [--func NAME [--after PASS]]

UNIT is a translation unit (not an `#include`d part).  CAND is a whole-file copy of UNIT with edits
(default: UNIT itself); it is compiled as a scratch file beside UNIT with UNIT's compiler and flags
(tools/toolchain.py, the same command verify.py runs, -DNON_MATCHING included) under gdb, with the
compiler's IR-dump gates set: 0x00637374 after its clear at 0x004d1272 and 0x006365e8 at each
function entry (0x004d13a0).  b210 writes the whole unit's dump next to the scratch source; it is
moved to OUT (default build/irdump/<unit>.log).  Port of P4's tools/b210_irdump.py.

--func NAME lists the passes dumped for NAME with their line numbers in OUT; --after PASS also prints
NAME's IR after the first pass whose name starts with PASS (e.g. `--after IRO_ExpressionPropagation`,
`--after IRO_CommonSubs`).  An existing OUT is reused when --func is given without a recompile
(--reuse).  Needs a gdb that runs the Windows compiler (GDB env var, default `gdb`).

docs/matching-levers.md F.14 says what to look for.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))

GDB = os.environ.get("GDB", "gdb")
B210 = "mwcc-b210"


def dump(unit: Path, candidate: Path, out: Path) -> None:
    import lever_lib as L
    import srcunits as SU
    import toolchain

    if unit in SU.parts():
        sys.exit(f"{unit} is a part of another unit; pass the unit that includes it")
    if toolchain.unit_compiler_id(unit) != B210:
        sys.exit(f"{unit} is not built with {B210}; the dump gates are b210 addresses")
    scratch = unit.with_name(".ird_" + unit.name)
    shutil.copyfile(candidate, scratch)
    work = REPO / "build" / "irdump"
    work.mkdir(parents=True, exist_ok=True)
    try:
        cmd = toolchain.compile_command(scratch, L.Env.get().cfg, work / "ird.o", unit=unit)
        q = lambda s: '"' + str(s).replace("\\", "/") + '"'
        script = [
            "set pagination off", "set confirm off",
            "file " + q(cmd[0]), "set args " + " ".join(q(a) for a in cmd[1:]),
            "break *0x004d1279", "commands", "silent", "set *(unsigned char *)0x00637374 = 1", "continue", "end",
            "break *0x004d13a0", "commands", "silent", "set *(unsigned char *)0x006365e8 = 1", "continue", "end",
            "run", "quit", "",
        ]
        (work / "ird.gdb").write_text("\n".join(script), encoding="utf-8", newline="\n")
        r = subprocess.run([GDB, "--batch", "--nx", "--quiet", "--command", str(work / "ird.gdb")],
                           cwd=REPO, capture_output=True, text=True, timeout=900)
        log = scratch.with_suffix(".log")
        if not log.exists():
            sys.exit("no IR dump written; gdb said:\n" + (r.stdout + r.stderr)[-2000:])
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(log), str(out))
    finally:
        try:
            scratch.unlink()
        except OSError:
            pass


def passes(out: Path, func: str) -> list[tuple[int, str]]:
    head = f"Dumping function {func} after "
    found = []
    with out.open(encoding="latin-1") as fh:
        for no, line in enumerate(fh, 1):
            if line.startswith(head):
                found.append((no, line[len(head):].rstrip()))
    return found


def show(out: Path, start: int, previous: int | None) -> None:
    """Print the pass's own trace (the column-0 lines b210 writes after the previous dump's last IR node,
    e.g. `Found expression propagation at 418 from 295`), then the IR dumped after the pass."""
    with out.open(encoding="latin-1") as fh:
        lines = fh.readlines()
    if previous is not None:
        last_node = previous
        for i in range(previous, start - 1):
            text = lines[i]
            if text[:1] == " " and text.strip()[:1].isdigit():
                last_node = i + 1
        trace = [t for t in lines[last_node:start - 1] if t.strip()]
        if trace:
            sys.stdout.write("-- trace of the pass --\n")
            sys.stdout.writelines(trace)
            sys.stdout.write("-- IR after the pass --\n")
    for line in lines[start:]:
        if line.startswith("Dumping function "):
            break
        sys.stdout.write(line)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("unit")
    ap.add_argument("--candidate")
    ap.add_argument("-o", "--out")
    ap.add_argument("--func")
    ap.add_argument("--after")
    ap.add_argument("--reuse", action="store_true", help="read an existing OUT instead of recompiling")
    a = ap.parse_args(argv)
    unit = Path(a.unit).resolve()
    out = Path(a.out) if a.out else REPO / "build" / "irdump" / (unit.stem + ".log")
    if not (a.reuse and out.exists()):
        dump(unit, Path(a.candidate or a.unit).resolve(), out)
        print("wrote", out)
    if a.func:
        found = passes(out, a.func)
        if not found:
            print(f"{a.func}: not in the dump")
            return 1
        if a.after:
            hit = [k for k, (_no, name) in enumerate(found) if name.startswith(a.after)]
            if not hit:
                print(f"{a.func}: no pass starting with {a.after}")
                return 1
            k = hit[0]
            show(out, found[k][0], found[k - 1][0] if k else None)
        else:
            for no, name in found:
                print(f"{no:9d}  {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
