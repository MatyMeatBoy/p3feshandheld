#!/usr/bin/env python3
"""Present an MWCCPS2-shaped command line but build with ee-gcc 2.96.

Part of the retail executable is not Metrowerks code.  The CRI ADX middleware
(and other vendor libraries) were compiled by ee-gcc; their callee-saved `$s`
registers are saved with `sd`, which MWCCPS2 never emits at any optimisation
level or in any build.  Those functions are byte-exact under

    ee-gcc 2.96-ee-001003-1   -O2 -G0

assembled with the GNU assembler (R5900, EABI64).  The assembler matters: GNU
`as` expands the `move` macro to `or` where retail has `daddu`, so the compiler
output is rewritten (`move rd,rs` -> `daddu rd,rs,$0`) before assembling.

The shim is invoked exactly like the MWCC driver,

    python tools/eegcc_shim.py -c <flags> -o <out.o> <in.c>

and accepts `-I`, `-D`, `-U` and `-f` flags; every other MWCC-only flag is
dropped.  `-O2 -G0 -ffunction-sections` are pinned here: `-G0` because small
objects must not be placed in `.sdata`, `-ffunction-sections` because
tools/verify.py finds a function by its symbol and section.

Configuration (see tools/toolchain.py): the ee-gcc root (the directory
containing `bin/` and `lib/`) is `compilers["ee-gcc2.96"]` in
tools/verify_config.local.json or P3_CC_EE_GCC2_96.  GNU `as`/`objcopy` come from
tools/asm.py (PATH, `P3_AS` / `P3_OBJCOPY`, or WSL Debian).

Environment quirks handled here:
  * ee-gcc is a 32-bit Linux binary.  On Windows it runs under WSL, and cc1
    fails with "Value too large for defined data type" when it reads source
    across the DrvFs `/mnt/c` mount, so the toolchain, the headers and the
    source are staged inside the WSL filesystem.
  * A repository path with spaces cannot survive a `cmd.exe -> wsl.exe ->
    bash -c` command line, so every invocation is a generated script at a
    space-free staged path.
  * Header trees are staged once per content digest, and each compile sees
    them through a fresh work directory with the same path strings an
    uncached copy would have (cc1 output can depend on those string lengths).
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import asm as assembler_tools  # noqa: E402
import toolchain as TC  # noqa: E402

TOOLS = Path(__file__).resolve().parent
REPO = TOOLS.parent
COMPILER_ID = "ee-gcc2.96"

# A staging root without spaces, reachable from both Windows and WSL.
STAGE_WIN = Path(os.environ.get("P3_GCC_STAGE") or Path(tempfile.gettempdir()) / "p3gcc_shim")
STAGE_WSL = "/mnt/" + str(STAGE_WIN).replace("\\", "/")[0].lower() + str(STAGE_WIN).replace("\\", "/")[2:]
WSL_DISTRO = os.environ.get("P3_WSL_DISTRO", "Debian")

GCC_FLAGS = ["-O2", "-G0", "-ffunction-sections"]
# Keep GCC's -G0 when assembling separately: without it GNU as turns large
# floating constants into $gp-relative .lit4 loads instead of immediates.
ASSEMBLER_FLAGS = ["-EL", "-march=r5900", "-mabi=eabi", "-G0"]
PASS_PREFIXES = ("-D", "-U", "-f")


def _config() -> dict:
    cfg: dict = {}
    for name in ("verify_config.json", "verify_config.local.json"):
        path = TOOLS / name
        if path.is_file():
            cfg.update(json.loads(path.read_text()))
    return cfg


def _die(message: str) -> "NoReturn":
    sys.stderr.write("eegcc_shim: %s\n" % message)
    raise SystemExit(1)


def _parse(argv: list[str]) -> tuple[Path, Path, list[str], list[str]]:
    out: Path | None = None
    source: Path | None = None
    includes: list[str] = []
    extra: list[str] = []
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "-o":
            i += 1
            out = Path(argv[i])
        elif arg == "-c":
            pass
        elif arg.startswith("-I"):
            includes.append(arg[2:] if len(arg) > 2 else argv[i + 1])
            if len(arg) == 2:
                i += 1
        elif arg.startswith(PASS_PREFIXES):
            extra.append(arg)
        elif arg.endswith(".c"):
            source = Path(arg)
        i += 1
    if out is None or source is None:
        _die("expected `-c <flags> -o <out.o> <in.c>`, got: %s" % " ".join(argv))
    return source, out, includes, extra


def _stage_toolchain(root: Path) -> Path:
    """Publish a complete compiler tree in the space-free Windows staging root."""
    root = root.resolve()
    parts = ("bin", "lib")
    digest = hashlib.sha256(str(root).encode("utf-8"))
    for part in parts:
        for path in sorted(p for p in (root / part).rglob("*") if p.is_file()):
            st = path.stat()
            digest.update(repr((path.relative_to(root).as_posix(), st.st_size, st.st_mtime_ns)).encode())
    # Use a new name so an incomplete directory left by the old installer cannot win.
    target = STAGE_WIN / ("toolchain-atomic-" + digest.hexdigest()[:20])
    if not target.is_dir():
        STAGE_WIN.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=".toolchain-stage-", dir=STAGE_WIN) as tmp:
            candidate = Path(tmp) / "install"
            for part in parts:
                shutil.copytree(root / part, candidate / part)
            for attempt in range(25):
                try:
                    candidate.rename(target)
                    break
                except OSError as error:
                    if target.is_dir():
                        break  # another compile published its complete copy first
                    if getattr(error, "winerror", None) not in (5, 32, 33) or attempt == 24:
                        raise
                    # Windows can deny the losing rename before the winner's
                    # destination is visible. Wait briefly, then check again.
                    time.sleep(0.01)
    return target


def _wsl_path(path: Path) -> str:
    text = str(path.resolve()).replace("\\", "/")
    return "/mnt/" + text[0].lower() + text[2:]


def _stage_includes(includes: list[str]) -> tuple[list[str], list[tuple[str, Path]], str]:
    """Plan the include layout cc1 sees inside WSL.

    Returns the -I directories relative to the staged root, the (relative,
    source) trees to copy there, and a digest of every file in them.  The
    project-relative layout is retained so includes containing `..` keep
    working.  The digest names a staged copy that later compiles reuse until
    a header changes: copying the trees across DrvFs costs far more than
    compiling."""
    staged: list[str] = []
    copies: list[tuple[str, Path]] = []
    digest = hashlib.sha256()
    for index, directory in enumerate(includes):
        path = Path(directory)
        if not path.is_absolute():
            path = REPO / path
        path = path.resolve()
        if not path.is_dir():
            continue          # like cc1: a missing -I directory is simply not searched
        try:
            relative = Path("project") / path.relative_to(REPO.resolve())
        except ValueError:
            relative = Path("external") / str(index)
        staged.append(relative.as_posix())
        if any(relative == Path(parent) or Path(parent) in relative.parents for parent, _ in copies):
            continue
        copies.append((relative.as_posix(), path))
        digest.update(relative.as_posix().encode() + b"\0")
        for file in sorted(item for item in path.rglob("*") if item.is_file()):
            digest.update(file.relative_to(path).as_posix().encode() + b"\0")
            digest.update(hashlib.sha256(file.read_bytes()).digest())
    return staged, copies, digest.hexdigest()[:32]


def _compile_to_asm(root: Path, source: Path, includes: list[str], extra: list[str],
                    work: Path, staged_toolchain: Path | None = None) -> Path:
    """Run ee-gcc and return the generated assembly.

    On Windows the compiler runs under WSL with everything staged inside the
    WSL filesystem; on Linux it runs directly.
    """
    source_text = source.read_text(encoding="utf-8", errors="replace")
    flags = [*GCC_FLAGS, *extra]
    if platform.system() != "Windows":
        work.mkdir(parents=True, exist_ok=True)
        (work / "in.c").write_text(source_text, encoding="utf-8", newline="\n")
        cc_includes = []
        for directory in includes:
            path = Path(directory)
            if not path.is_absolute():
                path = REPO / path
            if path.is_dir():
                cc_includes.append("-I%s" % path)
        asm = work / "out.s"
        proc = subprocess.run(
            [str(root / "bin" / "ee-gcc"), *flags, *cc_includes,
             "-S", str(work / "in.c"), "-o", str(asm)],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            env=dict(os.environ),
        )
        if proc.returncode != 0 or not asm.is_file():
            _die("ee-gcc failed for %s:\n%s" % (source, proc.stdout))
        return asm

    (work / "in.c").write_text(source_text, encoding="utf-8", newline="\n")
    staged, copies, digest = _stage_includes(includes)
    script = work / "run.sh"
    here = "%s/%s" % (STAGE_WSL, work.name)
    assert staged_toolchain is not None
    transfer = shlex.quote(_wsl_path(staged_toolchain))
    lines = [
        "#!/bin/bash",
        "set -e",
        "STAGE=/tmp/p3gcc_shim/" + staged_toolchain.name,
        "if [ ! -x \"$STAGE/bin/ee-gcc\" ]; then",
        # Both directories are on the same filesystem. A losing installer
        # may continue only after another process published a complete tree.
        "    (",
        "        mkdir -p \"$(dirname \"$STAGE\")\"",
        "        TMP=$(mktemp -d \"$STAGE.stage.XXXXXX\")",
        "        trap 'rm -rf -- \"$TMP\"' EXIT",
        "        cp -r %s/bin %s/lib \"$TMP/\"" % (transfer, transfer),
        "        chmod -R +x \"$TMP/bin\" \"$TMP/lib\"",
        "        mv -T \"$TMP\" \"$STAGE\" 2>/dev/null || test -x \"$STAGE/bin/ee-gcc\"",
        "    )",
        "fi",
        # Headers are staged once per content digest and published by rename,
        # so a concurrent compile sees either nothing or a complete tree.
        "INC=/tmp/p3gcc_inc/%s" % digest,
        "if [ ! -d \"$INC\" ]; then",
        "    mkdir -p /tmp/p3gcc_inc",
        "    TMP=$(mktemp -d /tmp/p3gcc_inc/.stage.XXXXXX)",
    ]
    for relative, path in copies:
        lines += [
            "    mkdir -p \"$TMP\"/%s" % shlex.quote(str(Path(relative).parent.as_posix())),
            "    cp -rT %s \"$TMP\"/%s" % (shlex.quote(_wsl_path(path)), shlex.quote(relative)),
        ]
    lines += [
        "    mv -T \"$TMP\" \"$INC\" 2>/dev/null || rm -rf \"$TMP\"",
        "fi",
        "WORK=$(mktemp -d /tmp/p3gcc_work.XXXXXX)",
        "trap 'rm -rf \"$WORK\"' EXIT",
    ]
    for directory in sorted({Path(name).parts[0] for name in staged}):
        lines.append('ln -s "$INC"/%s "$WORK"/%s' % (shlex.quote(directory), shlex.quote(directory)))
    lines += [
        "cp %s/in.c \"$WORK/in.c\"" % here,
        "cd \"$WORK\"",
        "\"$STAGE/bin/ee-gcc\" %s %s -S in.c -o out.s" % (
            " ".join(shlex.quote(flag) for flag in flags),
            " ".join('"-I$WORK/"' + shlex.quote(name) for name in staged)),
        "cp out.s %s/out.s" % here,
    ]
    script.write_text("\n".join(lines) + "\n", newline="\n")
    proc = subprocess.run(
        ["cmd.exe", "/c", "wsl.exe", "-d", WSL_DISTRO, "-e", "bash",
         "%s/%s/run.sh" % (STAGE_WSL, work.name)],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    asm = work / "out.s"
    if proc.returncode != 0 or not asm.is_file():
        _die("ee-gcc failed for %s:\n%s" % (source, proc.stdout))
    return asm


# GNU as and Sony's EE assembler disagree on `move`: GNU expands it to
# `or rd, rs, $0` (0x00808025); retail has `daddu rd, rs, $0` (0x0080802d).
MOVE_REGEX = re.compile(r"^(\s*)move\s+(\$\w+)\s*,\s*(\$\w+)\s*$")


def _rewrite_moves(asm: Path) -> None:
    text = asm.read_text(encoding="utf-8", errors="replace")
    out = [MOVE_REGEX.sub(r"\1daddu\t\2,\3,$0", line) for line in text.splitlines()]
    asm.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")


LARGE_WORD_ADD = re.compile(
    r"^(\s*)addu\s+(\$\w+)\s*,\s*(\$\w+)\s*,\s*(-?(?:0x[0-9a-fA-F]+|[0-9]+))\s*$")
WORD_ADDRESS_MACRO = re.compile(
    r"^\s*(la|lw|lwu|lh|lhu|lb|lbu|sw|sh|sb|lwc1|swc1)\s+\$\w+\s*,\s*([^#]+?)(?:\s*#.*)?$")


def _rewrite_eabi_pseudos(asm: Path) -> None:
    """Keep the compiler's explicit word arithmetic under GNU EABI macros.

    GNU as otherwise turns an immediate-form addu into a 64-bit daddu when the
    constant needs a temporary.  Its generic MIPS3 spelling also handles the
    old compiler's rounded conversion and soft-double literal macros.  These
    directives affect assembly acceptance, not the requested operations.
    """
    lines = []
    for line in asm.read_text(encoding="utf-8").splitlines():
        match = LARGE_WORD_ADD.fullmatch(line)
        if match:
            literal = match[4]
            value = int(literal, 16 if "x" in literal.lower() else 10)
            if not -32768 <= value <= 32767:
                if match[3] in ("$1", "$at"):
                    _die("cannot expand a large addu immediate with $at as its input")
                lines += [f"{match[1]}li\t$1,{literal}",
                          f"{match[1]}addu\t{match[2]},$1,{match[3]}"]
                continue
        address = WORD_ADDRESS_MACRO.fullmatch(line)
        if address:
            operand = address[2].strip()
            # These compiler-generated address expressions use 32-bit pointers,
            # even though sd/ld elsewhere require 64-bit GPR mode.  Direct %lo
            # relocations and small displacements are already instructions.
            displacement = re.sub(r"\(\$\w+\)$", "", operand)
            direct = bool(re.fullmatch(r"-?(?:0x[0-9a-fA-F]+|[0-9]+)", displacement))
            if address[1] == "la" or (not direct and not operand.startswith("%")):
                lines += ["\t.set push", "\t.set gp=32", line, "\t.set pop"]
                continue
        instruction = line.strip().split(None, 1)
        if instruction and instruction[0] in ("cvt.w.s", "li.d"):
            lines += ["\t.set push", "\t.set mips3", line, "\t.set pop"]
        else:
            lines.append(line)
    asm.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


# gcc emits `break 7` (division by zero check); Sony's assembler encodes the code in the
# second field (`break 0,7` = 0x000001cd) where GNU as puts it in the first (0x0007000d).
BREAK_REGEX = re.compile(r"^(\s*)break\s+(\d+)\s*$")


def _rewrite_breaks(asm: Path) -> None:
    text = asm.read_text(encoding="utf-8", errors="replace")
    out = [BREAK_REGEX.sub(lambda m: f"{m.group(1)}break	0,{m.group(2)}", line)
           for line in text.splitlines()]
    asm.write_text(chr(10).join(out) + chr(10), encoding="utf-8", newline=chr(10))


# MWCC objects carry none of these, and mwldps2 rejects an object whose
# sections the linker command file does not place.  GCC's own metadata is
# dropped so a GCC unit presents the same shape as a Metrowerks one.
GCC_METADATA_SECTIONS = (".reginfo", ".MIPS.abiflags", ".pdr", ".mdebug",
                         ".mdebug.eabi64", ".gnu.attributes")
# `.text`, `.data` and `.bss` are dropped only when genuinely empty: removing a
# section that defines a symbol something still relocates against makes
# objcopy fail with `symbol X required but not present`.
GCC_PLACEHOLDER_SECTIONS = (".text", ".data", ".bss")
GCC_ONLY_SYMBOLS = ("gcc2_compiled.", "__gnu_compiled_c")


def _empty_sections(obj: Path) -> set[str]:
    import verify as V

    _endian, sections = V.elf_sections(obj.read_bytes())
    return {section["name"] for section in sections
            if not section["size"] and section.get("name")}


def _strip_gcc_metadata(objcopy: assembler_tools.Tool, obj: Path) -> None:
    empty = _empty_sections(obj)
    removable = list(GCC_METADATA_SECTIONS) + [
        name for name in GCC_PLACEHOLDER_SECTIONS if name in empty]
    argv = ["--remove-section=%s" % name for name in removable]
    argv += ["--strip-symbol=%s" % name for name in GCC_ONLY_SYMBOLS]
    proc = assembler_tools._run_tool(objcopy, [*argv, obj])
    if proc.returncode != 0:
        _die("objcopy failed for %s:\n%s" % (obj, proc.stdout.decode("utf-8", errors="replace")))


def main() -> int:
    cfg = _config()
    root = TC.configured_binary(COMPILER_ID, cfg)
    if not root:
        _die("set compilers[%r] in tools/verify_config.local.json (or %s) to the ee-gcc "
             "root, the directory containing bin/ and lib/" % (COMPILER_ID, TC.env_name(COMPILER_ID)))
    as_tool = assembler_tools.find_gnu_tool("mipsel-linux-gnu-as", "P3_AS")
    objcopy = assembler_tools.find_gnu_tool("mipsel-linux-gnu-objcopy", "P3_OBJCOPY")

    source, out, includes, extra = _parse(sys.argv[1:])
    native = platform.system() != "Windows"
    staged_toolchain = None if native else _stage_toolchain(Path(root))

    with tempfile.TemporaryDirectory(dir=None if native else STAGE_WIN) as tmp:
        work = Path(tmp)
        asm = _compile_to_asm(Path(root), source, includes, extra, work, staged_toolchain)
        _rewrite_moves(asm)
        _rewrite_breaks(asm)
        _rewrite_eabi_pseudos(asm)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.unlink(missing_ok=True)
        # EABI uses the EE's 64-bit GPR operations.  In the assembler's o32
        # default, an sd/ld fallback is expanded into two sw/lw instructions.
        proc = assembler_tools._run_tool(as_tool, [*ASSEMBLER_FLAGS, asm, "-o", out])
        if proc.returncode != 0 or not out.is_file():
            _die("assembler failed for %s:\n%s" % (source, proc.stdout.decode("utf-8", errors="replace")))
        _strip_gcc_metadata(objcopy, out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
