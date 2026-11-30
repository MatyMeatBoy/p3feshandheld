#!/usr/bin/env python3
"""Per-translation-unit compiler and flag selection.

The retail executable is a MIXED-toolchain build.  Atlus game code is MWCCPS2
3.0.1 b210 at -O2 (the default here); some units were built with other flags;
the RenderWare Graphics block and the CRI ADX middleware were built by other
compilers entirely.  Following the Megami-Decomps convention, two plain-text
tables in config/ name the exceptions, one line per unit, each with an
evidence comment:

    config/compilers.txt   <unit path>  <compiler id>  # evidence
    config/cflags.txt      <unit path>  <flags>        # evidence

A unit path is repo-relative with forward slashes (`src/cri/foo.c`).  An entry
whose path ends in `/` covers every unit below that directory (the longest
match wins; an exact entry beats a directory entry).  A unit in neither file
is compiled exactly as before: mwcc b210, `-O2 -Iinclude`.

Compiler ids and the one place they map to a binary
---------------------------------------------------
    mwcc-b210    default; configured by `mwcc` (P3_MWCC)
    mwcc-b119    MWCCPS2 3.0.1 b119 (2004-09)
    ee-gcc2.96   ee-gcc 2.96-ee-001003-1 -O2 -G0, run through tools/eegcc_shim.py

The binary for an id comes from `compilers` in tools/verify_config.local.json
(`{"compilers": {"mwcc-b119": "<path>/mwccps2.exe", "ee-gcc2.96": "<root>"}}`)
or the environment variable P3_CC_<ID> with every non-alphanumeric character
folded to `_` (P3_CC_MWCC_B119, P3_CC_EE_GCC2_96).  A unit that names a
compiler with no configured binary is an error; it never falls back to b210,
which would score its functions against the wrong compiler.

Flag semantics (cflags.txt)
---------------------------
Tokens are appended to the unit's flags, except `-O<n>[,p]`, which REPLACES the
default `-O2` (so `-O2,p` makes a speed unit and `-O4,p` the RenderWare level).
For ee-gcc units only `-I`, `-D`, `-U`, `-f` and `-O` tokens reach cc1, and there is
no implicit `-Iinclude` (vendor code must not see the game's headers); the shim pins
`-O2 -G0 -ffunction-sections` itself and drops MWCC-only options.

Every entry needs an evidence comment; a line without one is rejected.
`python tools/toolchain.py --check` validates both tables.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TOOLS = REPO / "tools"
COMPILERS_PATH = REPO / "config" / "compilers.txt"
CFLAGS_PATH = REPO / "config" / "cflags.txt"

DEFAULT_COMPILER = "mwcc-b210"
DEFAULT_FLAGS = ("-O2", "-Iinclude")
OPT_LEVEL = re.compile(r"-O[0-4](?:,p)?")


class ToolchainError(RuntimeError):
    """Bad toolchain configuration (table syntax, unknown id, missing binary)."""


class CompilerNotConfigured(ToolchainError):
    """A unit names a compiler whose binary is not configured on this machine.

    Not a build failure: tools/verify.py reports the unit's functions as SKIPPED (a clone without ee-gcc
    can still verify everything it can compile); a compile that is asked for anyway still raises it."""


@dataclass(frozen=True)
class Compiler:
    id: str
    kind: str          # "mwcc" | "eegcc"
    cfg_key: str       # legacy flat key in verify_config*.json, "" when none
    what: str


COMPILERS = {
    "mwcc-b210": Compiler("mwcc-b210", "mwcc", "mwcc",
                          "MWCCPS2 3.0.1 b210 (060308), the project default"),
    "mwcc-b119": Compiler("mwcc-b119", "mwcc", "",
                          "MWCCPS2 3.0.1 b119 (040914), prebuilt RenderWare objects"),
    "ee-gcc2.96": Compiler("ee-gcc2.96", "eegcc", "",
                           "ee-gcc 2.96-ee-001003-1 -O2 -G0 (CRI ADX middleware)"),
}


def env_name(compiler_id: str) -> str:
    return "P3_CC_" + re.sub(r"[^A-Za-z0-9]", "_", compiler_id).upper()


# ------------------------------------------------------------ table parsing

def _parse_table(path: Path, columns: int) -> list[tuple[str, str, str]]:
    """-> [(unit, value, evidence)] ; `columns` is 2 (unit + one id) or 0 (rest)."""
    rows = []
    if not path.is_file():
        return rows
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        body, hash_mark, evidence = raw.partition("#")
        body, evidence = body.strip(), evidence.strip()
        if not body:
            continue
        if not hash_mark or not evidence:
            raise ToolchainError(
                f"{path.name}:{number}: entry has no evidence comment "
                f"(`<unit>  <value>  # evidence`): {raw.strip()!r}")
        parts = body.split(None, 1)
        if len(parts) != 2:
            raise ToolchainError(f"{path.name}:{number}: expected `<unit>  <value>`: {raw.strip()!r}")
        if columns == 2 and len(parts[1].split()) != 1:
            raise ToolchainError(f"{path.name}:{number}: expected exactly one value: {raw.strip()!r}")
        rows.append((parts[0], parts[1].strip(), evidence))
    return rows


_COMPILER_TABLE: list[tuple[str, str, str]] | None = None
_FLAG_TABLE: list[tuple[str, str, str]] | None = None


def compiler_table() -> list[tuple[str, str, str]]:
    global _COMPILER_TABLE
    if _COMPILER_TABLE is None:
        table = _parse_table(COMPILERS_PATH, 2)
        for unit, value, _evidence in table:
            if value not in COMPILERS:
                raise ToolchainError(
                    f"{COMPILERS_PATH.name}: {unit}: unknown compiler id {value!r} "
                    f"(known: {', '.join(COMPILERS)})")
        _COMPILER_TABLE = table
    return _COMPILER_TABLE


def flag_table() -> list[tuple[str, str, str]]:
    global _FLAG_TABLE
    if _FLAG_TABLE is None:
        _FLAG_TABLE = _parse_table(CFLAGS_PATH, 0)
    return _FLAG_TABLE


def reset_tables() -> None:
    """Forget cached tables (tests, or after editing the config files)."""
    global _COMPILER_TABLE, _FLAG_TABLE
    _COMPILER_TABLE = _FLAG_TABLE = None


def _covers(entry: str, unit: str) -> bool:
    return unit == entry or (entry.endswith("/") and unit.startswith(entry))


def unit_key(path: Path | str) -> str | None:
    """Repo-relative forward-slash key for a unit, or None outside the repo."""
    try:
        return Path(path).resolve().relative_to(REPO).as_posix()
    except ValueError:
        return None


def unit_compiler_id(path: Path | str) -> str:
    """The compiler id a unit is built with (`mwcc-b210` unless listed)."""
    unit = unit_key(path)
    if unit is None:
        return DEFAULT_COMPILER
    best, best_len = DEFAULT_COMPILER, -1
    for entry, value, _evidence in compiler_table():
        if _covers(entry, unit):
            length = len(entry) + (0 if entry.endswith("/") else 1_000_000)
            if length > best_len:
                best, best_len = value, length
    return best


def is_default_unit(path: Path | str) -> bool:
    """True for a unit compiled exactly like the project default."""
    return unit_compiler_id(path) == DEFAULT_COMPILER and not unit_extra_flags(path)


def unit_extra_flags(path: Path | str) -> list[str]:
    """The raw cflags.txt tokens covering a unit (directory entries first)."""
    unit = unit_key(path)
    if unit is None:
        return []
    matched = [(len(e), e, v) for e, v, _ in flag_table() if _covers(e, unit)]
    matched.sort(key=lambda m: (m[1].endswith("/") is False, m[0]))
    tokens: list[str] = []
    for _length, _entry, value in matched:
        tokens.extend(shlex.split(value))
    return tokens


def unit_flags(path: Path | str, base: tuple[str, ...] | list[str] = DEFAULT_FLAGS) -> list[str]:
    """Full mwcc flag list: defaults, `-O` replaced, the rest appended."""
    flags = list(base)
    for token in unit_extra_flags(path):
        if OPT_LEVEL.fullmatch(token):
            flags = [token if OPT_LEVEL.fullmatch(f) else f for f in flags]
            if not any(OPT_LEVEL.fullmatch(f) for f in flags):
                flags.insert(0, token)
        else:
            flags.append(token)
    return flags


def gcc_flags(path: Path | str, base: tuple[str, ...] | list[str] = ()) -> list[str]:
    """Flags the ee-gcc shim receives: exactly the unit's cflags (-I -D -U -f -O).

    Unlike mwcc units there is no implicit `-Iinclude`: vendor code must not see
    the game's own headers (include/Utils.h, include/type.h ...), whose names
    collide with the vendor's.  Every header root is listed in cflags.txt."""
    flags = [f for f in base if f.startswith("-I")]
    for token in unit_extra_flags(path):
        if token.startswith(("-I", "-D", "-U", "-f", "-O")):
            flags.append(token)
    return flags


# ----------------------------------------------------------- binary lookup

def configured_binary(compiler_id: str, cfg: dict) -> str | None:
    """Binary (or ee-gcc root) for a compiler id from env, then local config."""
    value = os.environ.get(env_name(compiler_id))
    if value:
        return value
    value = (cfg.get("compilers") or {}).get(compiler_id)
    if value:
        return value
    legacy = COMPILERS[compiler_id].cfg_key
    return cfg.get(legacy) if legacy else None


def compiler_binary(path: Path | str, cfg: dict) -> str:
    """Resolve the binary for a unit; raise ToolchainError when unconfigured."""
    cid = unit_compiler_id(path)
    binary = configured_binary(cid, cfg)
    target = binary and Path(binary)
    ok = bool(target) and (target.is_dir() if COMPILERS[cid].kind == "eegcc" else target.is_file())
    if not ok:
        raise CompilerNotConfigured(
            f"{unit_key(path)} is built with {cid} ({COMPILERS[cid].what}), which is not "
            f"configured{'' if not binary else ': ' + binary + ' does not exist'}. "
            f"Add it to `compilers` in tools/verify_config.local.json, e.g. "
            f'{{"compilers": {{"{cid}": "<path>"}}}}, or set {env_name(cid)}.')
    return str(binary)


def compiler_unavailable(path: Path | str, cfg: dict) -> str | None:
    """Why a unit's compiler is not configured on this machine (the message of compiler_binary), else None.

    The default compiler is not asked: tools/verify.py refuses to run without it, so a missing b210 is an
    error there, never a reason to skip."""
    if unit_compiler_id(path) == DEFAULT_COMPILER:
        return None
    try:
        compiler_binary(path, cfg)
    except CompilerNotConfigured as error:
        return str(error)
    return None


def tool_identity(path: Path | str, cfg: dict) -> dict:
    """Cache-key material: which compiler, which binary, which flags."""
    cid = unit_compiler_id(path)
    if COMPILERS[cid].kind == "eegcc":
        return {"compiler": cid, "root": str(configured_binary(cid, cfg) or ""),
                "flags": gcc_flags(path), "shim": _file_digest(TOOLS / "eegcc_shim.py")}
    return {"compiler": cid, "binary": str(configured_binary(cid, cfg) or ""),
            "flags": unit_flags(path), "defines": list(ANALYSIS_DEFINES)}


def _file_digest(path: Path) -> str:
    return hashlib.sha1(path.read_bytes()).hexdigest() if path.is_file() else ""


# ----------------------------------------------------------------- compile

# Defines of the *analysis* compile: verify, fndiff, the permuter and every census see
# the C body of a function that the linked build replaces with INCLUDE_ASM
#
#     // FUN_xxxxxxxx NONMATCHING
#     #ifdef NON_MATCHING
#     <C body>
#     #else
#     INCLUDE_ASM("unit/path", name);
#     #endif
#
# The link compile (`link=True`, used by tools/build.py for the object mwccgap hands to
# the linker) leaves NON_MATCHING undefined, so the retail assembly links instead.
ANALYSIS_DEFINES = ("-DNON_MATCHING",)


def mwcc_invocation(path: Path | str, cfg: dict, base: tuple[str, ...] | list[str] | None = None,
                    unit: Path | str | None = None, link: bool = False) -> tuple[str, list[str]]:
    """(binary, flags) for an mwcc unit; the one place a unit's mwcc flags are decided.

    tools/build.py hands these to mwccgap; compile_command prepends them to `-c`.
    `link=False` (the default) is the analysis compile and defines NON_MATCHING;
    `link=True` is the compile of the object that is linked into the image."""
    unit = unit if unit is not None else path
    flags = unit_flags(unit, base if base is not None else DEFAULT_FLAGS)
    if not link:
        flags = [*flags, *ANALYSIS_DEFINES]
    return compiler_binary(unit, cfg), flags


def compile_command(path: Path | str, cfg: dict, output: Path | str,
                    unit: Path | str | None = None,
                    base: tuple[str, ...] | list[str] | None = None) -> list[str]:
    """THE command line that compiles `path` to `output` with a unit's compiler and flags.

    Every tool that compiles C (verify, fndiff, permute, build, port_p4, and any
    build-graph generator) gets its command from here.  `unit` names the translation
    unit whose table entries apply when `path` is a scratch copy of it (the permuter
    compiles edited copies elsewhere); `base` overrides the default mwcc flags."""
    unit = unit if unit is not None else path
    cid = unit_compiler_id(unit)
    if COMPILERS[cid].kind == "eegcc":
        compiler_binary(unit, cfg)            # fail early when ee-gcc is not configured
        return [sys.executable, str(TOOLS / "eegcc_shim.py"), "-c", *gcc_flags(unit),
                *ANALYSIS_DEFINES, "-o", str(output), str(path)]
    binary, flags = mwcc_invocation(path, cfg, base, unit)
    return [binary, *flags, "-c", str(path), "-o", str(output)]


def compile_unit(path: Path | str, cfg: dict, output: Path | str,
                 *, cwd: Path = REPO, unit: Path | str | None = None,
                 base: tuple[str, ...] | list[str] | None = None) -> tuple[bool, str]:
    """Compile one translation unit; -> (ok, compiler output)."""
    unit = unit if unit is not None else path
    try:
        command = compile_command(path, cfg, output, unit, base)
    except ToolchainError as error:
        return False, str(error)
    env = dict(os.environ)
    cid = unit_compiler_id(unit)
    if COMPILERS[cid].kind == "eegcc":
        env[env_name(cid)] = configured_binary(cid, cfg) or ""
    process = subprocess.run(command, cwd=str(cwd), stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True, env=env)
    return process.returncode == 0 and Path(output).is_file(), process.stdout


# -------------------------------------------------------------------- check

def check(verbose: bool = True) -> int:
    """Validate both tables: syntax, evidence, known ids, existing units."""
    problems = []
    try:
        compilers, flags = compiler_table(), flag_table()
    except ToolchainError as error:
        print(f"toolchain: {error}", file=sys.stderr)
        return 1
    for name, table in (("compilers.txt", compilers), ("cflags.txt", flags)):
        seen = set()
        for unit, value, _evidence in table:
            if name == "compilers.txt":
                if unit in seen:
                    problems.append(f"{name}: duplicate entry for {unit}")
                seen.add(unit)
            target = REPO / unit
            exists = target.is_dir() if unit.endswith("/") else target.is_file()
            if not exists:
                problems.append(f"{name}: {unit} does not exist")
    if verbose:
        print(f"compilers.txt: {len(compilers)} entries; cflags.txt: {len(flags)} entries")
        for problem in problems:
            print(f"toolchain: {problem}", file=sys.stderr)
    return 1 if problems else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="validate config/compilers.txt and cflags.txt")
    ap.add_argument("units", nargs="*", help="print the compiler id and flags for these units")
    args = ap.parse_args()
    if args.check or not args.units:
        return check()
    for unit in args.units:
        path = (REPO / unit) if not Path(unit).is_absolute() else Path(unit)
        cid = unit_compiler_id(path)
        flags = gcc_flags(path) if COMPILERS[cid].kind == "eegcc" else unit_flags(path)
        print(f"{unit_key(path)}: {cid}  {' '.join(flags)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
