#!/usr/bin/env python3
"""Run pinned m2c on one retail function with project C context.

    python tools/m2c_decompile.py src/Battle/btlVoice.c func_002e3d50
    python tools/m2c_decompile.py - func_002e3d50          # no C context (see below)
    python tools/m2c_decompile.py src/x.c func_00123456 --stack-structs

The draft is written to build/m2c/<function>.c (or -o) and the assembly m2c read to
build/m2c/<function>.s.

Jump tables.  The split assembly has no `.rodata`, so a function with a `switch` that mwcc
compiled to a jump table (`lui $4, %hi(jtbl_007B6EF0)` ... `jr $3`) used to fail with "Found
jr instruction ..., but the corresponding jump table is not provided", and its case bodies had
no labels.  The extractor now reads each `jtbl_XXXXXXXX` the function references out of the
retail executable (program headers of `retail_elf` from tools/verify_config.local.json,
P3_RETAIL_ELF, or build/SLUS_216.21 as the fallback; override with --elf), sizes the table
from the `sltiu $1, $r, N` bound in front of the table load (or, without one, by scanning for
words that land inside the function), appends `glabel jtbl_...` / `.word .Lxxxxxxxx` lines and
puts an `.Lxxxxxxxx:` label in front of every case target the split assembly left unlabelled.
Entries 0..N-1 that point at the shared exit (the `default:`) are real entries, so the printed
switch lists them as cases; read them as "falls to the end".

C context.  The C file is preprocessed with clang/cpp and handed to m2c with --context so the
draft uses project types and prototypes.  Units whose headers contain K&R declarations m2c's
parser rejects (src/Yajima/y_misc.c is one) fail at that step; pass `-` as the C file, or
--no-context, to decompile without context.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LABEL_RE = re.compile(r"^\s*(?:glabel|dlabel)\s+(\S+)")
JTBL_RE = re.compile(r"%hi\((jtbl_[0-9A-Fa-f]{8})\)")
ADDR_RE = re.compile(r"^\s*/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s")
LOCAL_LABEL_RE = re.compile(r"^\s*(\.L[0-9A-Fa-f]{8}):")
BOUND_RE = re.compile(r"\bsltiu\s+\$1,\s*\$\w+,\s*(0x[0-9A-Fa-f]+|\d+)")


def find_m2c(explicit: Path | None) -> Path:
    candidates: list[Path] = []
    if explicit is not None:
        candidates.append(explicit)
    if os.environ.get("M2C"):
        candidates.append(Path(os.environ["M2C"]))
    candidates.append(REPO / "tools" / "vendor" / "m2c" / "m2c.py")
    executable = shutil.which("m2c")
    if executable:
        candidates.append(Path(executable))
    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()
    raise SystemExit(
        "m2c is not installed; run `python tools/setup_m2c.py`, or set M2C to m2c.py"
    )


def preprocess_context(c_file: Path, output: Path, explicit: str | None) -> None:
    preprocessor = explicit or os.environ.get("M2C_CPP")
    if preprocessor is None:
        preprocessor = shutil.which("clang") or shutil.which("cpp")
    if preprocessor is None:
        raise SystemExit(
            "no C preprocessor found; install clang/cpp or set M2C_CPP"
        )
    command = [
        preprocessor,
        "-E",
        "-P",
        "-nostdinc",
        "-I",
        str(REPO / "include"),
        "-I",
        str(REPO),
        str(c_file),
        "-o",
        str(output),
    ]
    subprocess.run(command, cwd=REPO, check=True)
    context = output.read_text(errors="replace")
    context = re.sub(r"\(\s*\.\.\.\s*\)", "()", context)
    output.write_text(context)


def find_retail_elf(explicit: Path | None) -> Path | None:
    """The retail executable: --elf, P3_RETAIL_ELF, tools/verify_config*.json, build/SLUS_216.21."""
    candidates: list[Path] = []
    if explicit is not None:
        candidates.append(explicit)
    if os.environ.get("P3_RETAIL_ELF"):
        candidates.append(Path(os.environ["P3_RETAIL_ELF"]))
    for name in ("verify_config.local.json", "verify_config.json"):
        config = REPO / "tools" / name
        if config.is_file():
            value = json.loads(config.read_text()).get("retail_elf")
            if value:
                candidates.append(Path(value))
    candidates.append(REPO / "build" / "SLUS_216.21")
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


class Image:
    """Virtual-address reads from the loadable segments of a 32-bit little-endian ELF."""

    def __init__(self, data: bytes):
        if data[:4] != b"\x7fELF":
            raise ValueError("not an ELF")
        e_phoff = struct.unpack_from("<I", data, 0x1C)[0]
        e_phentsize, e_phnum = struct.unpack_from("<HH", data, 0x2A)
        self.data = data
        self.segments: list[tuple[int, int, int]] = []
        for index in range(e_phnum):
            p_type, p_offset, p_vaddr, _, p_filesz, *_ = struct.unpack_from(
                "<IIIIIIII", data, e_phoff + index * e_phentsize
            )
            if p_type == 1 and p_filesz:
                self.segments.append((p_vaddr, p_filesz, p_offset))

    def word(self, address: int) -> int | None:
        for vaddr, size, offset in self.segments:
            if vaddr <= address and address + 4 <= vaddr + size:
                return struct.unpack_from("<I", self.data, offset + address - vaddr)[0]
        return None


def function_range(lines: list[str]) -> tuple[int, int]:
    """First address and end of the function, from the `/* off addr bytes */` comments."""
    addresses = [int(match.group(1), 16) for match in map(ADDR_RE.match, lines) if match]
    if not addresses:
        raise SystemExit("assembly carries no address comments; cannot place jump tables")
    return min(addresses), max(addresses) + 8  # the last instruction and its delay slot


def jump_tables(lines: list[str], image: Image) -> dict[str, list[int]]:
    """Case targets of every jtbl_XXXXXXXX the function loads, keyed by symbol."""
    low, high = function_range(lines)
    counts: dict[str, int | None] = {}
    bound: int | None = None
    for line in lines:
        found = BOUND_RE.search(line)
        if found:
            bound = int(found.group(1), 0)
        match = JTBL_RE.search(line)
        if match and match.group(1) not in counts:
            counts[match.group(1)] = bound  # the nearest `sltiu $1, $r, N` before the load
            bound = None
    starts = sorted(int(name[5:], 16) for name in counts)
    tables: dict[str, list[int]] = {}
    for name, count in counts.items():
        start = int(name[5:], 16)
        later = [other for other in starts if other > start]
        limit = (min(later) - start) // 4 if later else None
        targets: list[int] = []
        while count is None or len(targets) < count:
            if limit is not None and len(targets) >= limit:
                break
            word = image.word(start + 4 * len(targets))
            if word is None or not low <= word < high:
                break
            targets.append(word)
        if targets:
            tables[name] = targets
    return tables


def add_jump_tables(lines: list[str], image: Image) -> list[str]:
    """Label every case target and append the `.rodata` tables m2c wants."""
    tables = jump_tables(lines, image)
    if not tables:
        return lines
    wanted = {f".L{target:08X}" for targets in tables.values() for target in targets}
    present = {f".L{match.group(1)[2:].upper()}" for match in map(LOCAL_LABEL_RE.match, lines) if match}
    out: list[str] = []
    for line in lines:
        match = ADDR_RE.match(line)
        if match:
            label = f".L{int(match.group(1), 16):08X}"
            if label in wanted and label not in present:
                out.append(f"  {label}:\n")
                present.add(label)
        out.append(line)
    for name, targets in sorted(tables.items()):
        out.append(f"\n.section .rodata\nglabel {name}\n")
        out.extend(f"    .word .L{target:08X}\n" for target in targets)
    return out


def extract_function(function: str, asm_files: list[Path], output: Path,
                     image: Image | None = None) -> Path:
    body: list[str] = []
    found = False
    for asm_file in asm_files:
        with asm_file.open(errors="replace") as source:
            for line in source:
                label = LABEL_RE.match(line)
                if not found:
                    if label and label.group(1) == function:
                        found = True
                        body.append(line)
                    continue
                if label:
                    break
                body.append(line)
        if found:
            break
    if not found:
        searched = ", ".join(
            str(path.relative_to(REPO)) if path.is_relative_to(REPO) else str(path)
            for path in asm_files
        )
        raise SystemExit(f"function {function!r} was not found in {searched}")

    if image is not None:
        body = add_jump_tables(body, image)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(".set noat\n.set noreorder\n.text\n" + "".join(body))
    return output


def run(args: argparse.Namespace) -> Path:
    use_context = not args.no_context and str(args.c_file) != "-"
    c_file = args.c_file.resolve()
    if use_context and not c_file.is_file():
        raise SystemExit(f"C source does not exist: {c_file}")

    asm_files = [path.resolve() for path in args.asm]
    if not asm_files:
        asm_files = sorted((REPO / "asm").glob("code*.s"))
    if not asm_files:
        raise SystemExit("no split assembly found; run `python configure.py --split-only` first")

    work_dir = REPO / "build" / "m2c"
    work_dir.mkdir(parents=True, exist_ok=True)
    context = work_dir / f"{args.function}.ctx.c"
    assembly = work_dir / f"{args.function}.s"
    output = args.output.resolve() if args.output else work_dir / f"{args.function}.c"

    if use_context:
        preprocess_context(c_file, context, args.cpp)
    image = None
    elf = find_retail_elf(args.elf)
    if elf is not None:
        image = Image(elf.read_bytes())
    else:
        sys.stderr.write(
            "m2c_decompile: retail executable not found; jump tables are not emitted "
            "(set P3_RETAIL_ELF or pass --elf)\n"
        )
    extract_function(args.function, asm_files, assembly, image)

    m2c = find_m2c(args.m2c)
    command = [
        sys.executable if m2c.suffix == ".py" else str(m2c),
        *([str(m2c)] if m2c.suffix == ".py" else []),
        "--target",
        "mipsee-mwcc-c",
        *(["--context", str(context)] if use_context else []),
        "--globals=used",
        "-f",
        args.function,
    ]
    if args.stack_structs:
        command.append("--stack-structs")
    command.append(str(assembly))

    result = subprocess.run(
        command,
        cwd=REPO,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if result.returncode:
        sys.stderr.write(result.stdout)
        sys.stderr.write(result.stderr)
        raise SystemExit(result.returncode)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(result.stdout)
    if result.stderr:
        sys.stderr.write(result.stderr)
    print(f"wrote {output}")
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("c_file", type=Path,
                        help="source file supplying declarations, or - for no context")
    parser.add_argument("function", help="assembly label to decompile")
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument("--asm", type=Path, action="append", default=[])
    parser.add_argument("--m2c", type=Path, help="path to an external m2c.py or executable")
    parser.add_argument("--cpp", help="C preprocessor command (or set M2C_CPP)")
    parser.add_argument("--elf", type=Path, help="retail executable that holds the jump tables")
    parser.add_argument("--no-context", action="store_true",
                        help="skip the C context (same as passing - for the C file)")
    parser.add_argument("--stack-structs", action="store_true")
    run(parser.parse_args())


if __name__ == "__main__":
    main()
