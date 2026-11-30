#!/usr/bin/env python3
"""Port Persona 4's matched C for twin functions into per-toolchain Persona 3 units.

P3 and P4 share vendor code (CRI ADX middleware, the RenderWare 3.7 block).  A
function is a *twin* when its retail bytes are equal after masking address-bearing
fields (J/JAL targets, LUI immediates, GP-relative immediates and the low halves
paired with a LUI).  P4 matched its twins with the vendor's own compilers (ee-gcc 2.96
for CRI, MWCCPS2 b119 for RenderWare - config/compilers.txt here), P3 compiles
everything with b210 by default, so those P3 functions could never match.  This tool
lifts the P4 C body, retargets every retail symbol it mentions to the P3 address
through the *relocations of that pair*, compiles it with the unit's own toolchain, and
keeps only what tools/verify.py reports MATCH (the dds-decomp `shared_funcs.py port
--greedy` method).

    python tools/port_p4.py --p4-root <Persona4 checkout> --p3-report build/report.json \\
        --src src/cri/cri_adx.c --range 00530000-00540000 [--register] [--vendor-headers]

Pipeline, per P3 function that is not MATCH and has a P4 twin with matched C:
  1. pair   P3 window <-> P4 window; `references` = (kind, offset, p3 target, p4 target)
            decoded word by word (P4 tools/map_shared_p3.py.relocated_references);
  2. lift   the P4 function item plus the declarations/types/helpers it needs
            (tools/c_items.py), in P4 file order;
  3. retarget every P4 retail symbol token to the P3 name at the paired P3 address
            (callees through jal/j references, data through hi_lo/gp_relative ones);
  4. unit   one P3 unit per P4 source file, mirrored path (src/cri/re4/adx_bsc.c ->
            src/cri/re4/adx_bsc.c), `// FUN_<p3 address>` markers, compiled by
            tools/toolchain.py with the unit's compiler;
  5. keep   only functions verify.py reports MATCH; recompile until the set is stable;
  6. move   each kept function's old body in the P3 source is replaced by a prototype.

A function whose P4 body is asm/.word, whose symbols cannot all be retargeted, or
whose bytes do not match is left alone.  Nothing is claimed here: run
`python tools/verify.py <unit>` for the MATCH claim.
"""
from __future__ import annotations

import argparse
import collections
import importlib.util
import json
import os
import re
import shutil
import struct
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import c_items as C  # noqa: E402
import reloc_audit as RA  # noqa: E402
import toolchain as TC  # noqa: E402
import verify as V  # noqa: E402

REPO = V.REPO
GCC_TOP_INCLUDE = "include/cri/p4"      # where P4's top-level include/ lands for ee-gcc units
VENDORED_PREFIXES = ("include/cri/", "include/rw/")
FAMILY_DIRS = {"ee-gcc2.96": "src/cri/p4/", "mwcc-b119": "src/rw/b119/promoted/", "mwcc-b210": "src/rw/p4/"}
PLACEHOLDER = re.compile(r"^(?:func|FUN|D|DAT|jtbl|sub|PTR_\w+?)_?([0-9A-Fa-f]{8})$")
SYMBOL_ROW = re.compile(r"^\s*([A-Za-z_][\w$]*)\s*=\s*(0[xX][0-9A-Fa-f]+)\s*;")
GHIDRA_NAME = re.compile(r"^(?:s_|PTR_|DAT_|u_)?.*_([0-9a-f]{8})$")
ASM_BODY = re.compile(r"__asm__|\basm\b|INCLUDE_ASM|\.word\b|\.byte\b")
# codegen-steering constructs this repository refuses (docs/toolchain.md, AGENTS.md)
# the repository's plausibility rule (tools/plausibility_audit.py, dds-decomp "Matching rules"):
# structs for recurring layouts, real types, meaningful names, natural control flow
SCALAR = (r"(?:Sint32|Uint32|Sint16|Uint16|Sint64|Uint64|s32|u32|s16|u16|s64|u64|int|long|short|"
          r"unsigned\s+(?:int|long|short)|signed\s+(?:int|long|short)|Float32|f32|float|double)")
SCALAR_PTR = re.compile(rf"\b(?:const\s+)?{SCALAR}\s*\*+\s*(?:const\s+)?([A-Za-z_]\w*)")
SCREEN = re.compile(r"\bregister\b[^;]*\basm\b|\basm\s*\(")


class PortError(Exception):
    pass


# ------------------------------------------------------------------ P4 side

class P4:
    def __init__(self, root: Path):
        self.root = root.resolve()
        spec = importlib.util.spec_from_file_location("map_shared_p3", self.root / "tools" / "map_shared_p3.py")
        self.mapper = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mapper)
        target = json.loads((self.root / "config" / "target.json").read_text())
        _, self.windows = self.mapper.load_windows(self.root / "tools" / "slus21782_functions.json", "SLUS_217.82")
        self.image = (self.root / "image.bin").read_bytes()
        self.base = int(target["elf"]["load_vram"], 0)
        self.gp = int(target["elf"]["gp"], 0)
        metrics = json.loads((self.root / "progress" / "metrics.json").read_text())
        self.matched = {int(a, 16) for a in metrics["matching"]["addresses"]}
        self._inferred: dict[str, dict[int, int]] = {}
        self._text: dict[str, str] = {}
        self._items: dict[str, list[C.Item]] = {}
        self.symbols = self._load_symbols()
        self.marker_addr: dict[str, int] = {}     # P4 function name -> address (from sources)
        self.marker_file: dict[int, list[tuple[str, int]]] = collections.defaultdict(list)
        self._index_sources()
        self.gcc_units = self._unit_list("gcc_units.txt")
        self.speed_units = self._unit_list("speed_units.txt")
        self.compiler_units = self._compiler_units()
        self.version_flags = self._version_flags()

    # ---- config
    def _unit_list(self, name: str) -> set[str]:
        path = self.root / "config" / name
        out = set()
        if path.is_file():
            for line in path.read_text().splitlines():
                line = line.split("#", 1)[0].strip()
                if line:
                    out.add(line.split()[0])
        return out

    def _compiler_units(self) -> dict[str, str]:
        path = self.root / "config" / "compiler_units.txt"
        out = {}
        if path.is_file():
            for line in path.read_text().splitlines():
                parts = line.split("#", 1)[0].split()
                if len(parts) == 2:
                    out[parts[0]] = parts[1]
        return out

    def _version_flags(self) -> dict[str, list[str]]:
        path = self.root / "config" / "version_flags.txt"
        flags: dict[str, list[str]] = {}
        if path.is_file():
            for line in path.read_text().splitlines():
                line = line.split("#", 1)[0].strip()
                if line:
                    key, *extra = line.split()
                    flags.setdefault(key, []).extend(extra)
        return flags

    def toolchain_of(self, unit: str) -> tuple[str, list[str], str]:
        """(P3 compiler id, cflags tokens, evidence) for a P4 unit path."""
        key = self.compiler_units.get(unit)
        if unit in self.gcc_units:
            includes = [f for f in self.version_flags.get(key or "eegcc296", []) if f.startswith("-I")]
            includes.insert(0, "-I" + GCC_TOP_INCLUDE)     # P4's own include/ (type.h, Utils.h ...)
            return ("ee-gcc2.96", includes,
                    f"twin P4 {unit} is in P4 gcc_units.txt (callee-saved $s saved with sd, never mwcc's sq); "
                    f"include roots as P4 version_flags `{key or 'eegcc296'}`")
        if key and key.startswith("cw3.0.1b119"):
            flags = list(self.version_flags.get(key, []))
            if unit in self.speed_units:
                flags = [f + ",p" if re.fullmatch(r"-O[0-4]", f) else f for f in flags]
            return ("mwcc-b119", flags,
                    f"twin P4 {unit} is built with {key} per P4 compiler_units.txt (RenderWare 3.7 block: movz "
                    f"conditional moves b210 never emits); flags as P4 version_flags/speed_units")
        if unit in self.speed_units:
            return (TC.DEFAULT_COMPILER, ["-O2,p"],
                    f"twin P4 {unit} is in P4 speed_units.txt (-O2,p: alignment nop after a filled "
                    f"back-edge delay slot; plain -O2 never emits it)")
        return (TC.DEFAULT_COMPILER, [], f"twin P4 {unit} is built with the default compiler")

    def roots_of(self, unit: str) -> list[str]:
        """The -I roots P4 itself compiles `unit` with, in search order."""
        key = self.compiler_units.get(unit)
        if unit in self.gcc_units:
            extra = self.version_flags.get(key or "eegcc296", [])
        else:
            extra = self.version_flags.get(key, []) if key else []
        return ["include"] + [f[2:] for f in extra if f.startswith("-I")]

    # ---- symbols and sources
    def _load_symbols(self) -> dict[str, int]:
        out: dict[str, int] = {}
        for name in ("symbol_addrs.txt", "symbol_data_addrs.txt", "symbols_recovered.txt"):
            path = self.root / "config" / name
            if not path.is_file():
                continue
            for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
                m = SYMBOL_ROW.match(line)
                if m:
                    out.setdefault(m.group(1), int(m.group(2), 16))
        return out

    def _index_sources(self) -> None:
        ambiguous: set[str] = set()
        for path in sorted((self.root / "src").rglob("*.c")):
            rel = path.relative_to(self.root).as_posix()
            for mk in V.scan_markers(path):
                if mk["name"]:
                    if self.marker_addr.setdefault(mk["name"], mk["addr"]) != mk["addr"]:
                        ambiguous.add(mk["name"])      # two P4 files, two addresses: never guess
                self.marker_file[mk["addr"]].append((rel, mk["line"]))
        for name in ambiguous:
            del self.marker_addr[name]

    def text(self, rel: str) -> str:
        if rel not in self._text:
            self._text[rel] = (self.root / rel).read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
        return self._text[rel]

    def items(self, rel: str) -> list[C.Item]:
        if rel not in self._items:
            self._items[rel] = C.split_items(self.text(rel))
        return self._items[rel]

    def address_of(self, token: str) -> int | None:
        m = PLACEHOLDER.match(token)
        if m:
            return int(m.group(1), 16)
        if token in self.symbols:
            return self.symbols[token]
        return self.marker_addr.get(token)

    def is_code(self, addr: int) -> bool:
        return addr in self.windows

    def func_address(self, rel: str, index: int) -> int | None:
        """Retail address of a function item: its marker, else inferred from its neighbours.

        An unmarked function sits between marked ones in retail order.  Where the
        retail windows between two markers number exactly the unmarked functions
        (or exactly the unmarked non-static ones, a static helper may be inlined),
        they are assigned in order; anything else stays unknown."""
        cache = self._inferred.setdefault(rel, {})
        if not cache:
            items = self.items(rel)
            funcs = [i for i, it in enumerate(items) if it.kind == "func"]
            addresses = sorted(self.windows)
            known = [(i, items[i].marker) for i in funcs if items[i].marker]
            bounds = [(-1, 0)] + known + [(len(items), 1 << 32)]
            for (_i0, lo), (_i1, hi) in zip(bounds, bounds[1:]):
                run = [i for i in funcs if _i0 < i < _i1 and not items[i].marker]
                between = [a for a in addresses if lo < a < hi]
                if not run:
                    continue
                statics = [i for i in run if not items[i].static]
                target = run if len(between) == len(run) else statics if len(between) == len(statics) else None
                if target:
                    cache.update(zip(target, between))
            for i, it in enumerate(items):
                if it.marker:
                    cache[i] = it.marker
            cache.setdefault(-1, 0)
        return cache.get(index)


# ------------------------------------------------------------------ P3 side

class P3:
    def __init__(self, report_path: Path | None):
        sizes = json.loads((V.TOOLS / "slus21621_functions.json").read_text())
        self.windows = {int(a, 16): int(w) for a, w in sizes["windows"].items() if w}
        self.image = (REPO / "image.bin").read_bytes()
        self.base = 0x00100000
        self.status: dict[int, dict] = {}
        if report_path:
            for row in json.loads(report_path.read_text())["results"]:
                self.status[int(row["addr"], 16)] = row
        self._bound: dict[str, int] | None = None
        self.markers: dict[int, tuple[str, dict]] = {}   # addr -> (file, marker)
        self.reload_markers()
        self.symbols = self._load_symbols()
        gp = None
        for line in (REPO / "config" / "symbols_recovered.txt").read_text().splitlines():
            m = re.match(r"\s*_gp\s*=\s*(0x[0-9A-Fa-f]+)", line)
            if m:
                gp = int(m.group(1), 16)
        self.gp = gp

    def reload_markers(self) -> None:
        self.markers.clear()
        self._bound = None
        for path in sorted((REPO / "src").rglob("*.c")):
            if path.name.endswith(".match.c") or path.name.startswith(".permute_"):
                continue
            rel = path.relative_to(REPO).as_posix()
            for mk in V.scan_markers(path):
                if mk["name"]:
                    self.markers.setdefault(mk["addr"], (rel, mk))

    def _load_symbols(self) -> dict[int, str]:
        out: dict[int, str] = {}
        for name in ("symbol_addrs.txt", "symbols_recovered.txt"):
            path = REPO / "config" / name
            if not path.is_file():
                continue
            for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
                m = SYMBOL_ROW.match(line)
                if m and not PLACEHOLDER.match(m.group(1)):
                    out.setdefault(int(m.group(2), 16), m.group(1))
        return out

    def bound_address(self, name: str) -> int | None:
        """The address P3 already gives `name` (a marker or a symbol), if any."""
        if self._bound is None:
            self._bound = {mk["name"]: a for a, (_f, mk) in self.markers.items()}
            for address, symbol in self.symbols.items():
                self._bound.setdefault(symbol, address)
        return self._bound.get(name)

    def name_at(self, addr: int, p4_name: str, code: bool) -> str:
        """The name the P3 source should use for a retail address."""
        if code:
            marker = self.markers.get(addr)
            if marker and not PLACEHOLDER.match(marker[1]["name"]):
                return marker[1]["name"]
            if addr in self.symbols:
                return self.symbols[addr]
            if not PLACEHOLDER.match(p4_name) and not p4_name.startswith(("iGp", "fGp", "sGp"))                     and self.bound_address(p4_name) in (None, addr):
                return p4_name            # P4's name, unless P3 already uses it for another function
            return f"func_{addr:08x}"
        if addr in self.symbols:
            return self.symbols[addr]
        if not PLACEHOLDER.match(p4_name):
            return p4_name
        return f"D_{addr:08x}"


def mirror_path(rel: str, compiler: str) -> str:
    """The P3 unit for a P4 source file: CRI keeps its layout, P4's RenderWare tree
    (src/renderware/) becomes src/rw/b119/ (RenderWare lives under src/rw), and P4's
    promoted/middleware units land in a per-toolchain directory."""
    if rel.startswith("src/cri/"):
        return rel
    if rel.startswith("src/renderware/"):
        return "src/rw/b119/" + rel[len("src/renderware/"):]
    return FAMILY_DIRS[compiler] + Path(rel).name


# Stricter than the audit's own patterns, which miss `*(s32 *)((u8 *)(p) + 0x7C)`: a cast
# to a byte pointer followed by `+ constant`, a dereferenced cast of a parenthesised sum,
# and m2c's machine-generated names (arg0, temp_2, sp10, phi_r4, var_r3 ...).
EXTRA_PATTERNS = {
    "raw_offset": re.compile(
        r"\(\s*(?:u8|s8|U8|S8|Uint8|Sint8|unsigned\s+char|signed\s+char)\s*\*\s*\)[^;{}]*?[+\-]\s*(?:0[xX][0-9A-Fa-f]+|\d+)"
        r"|\*\s*\(\s*[A-Za-z_][\w\s]*\*+\s*\)\s*\([^;{}]*?\+\s*(?:0[xX][0-9A-Fa-f]+|\d+)\s*\)"),
    "m2c_name": re.compile(r"(?:arg\d+|temp_\w+|sp[0-9][0-9A-Fa-f]{0,2}|phi_\w+|var_\w+|saved_reg_\w+|unksp\w*|D_[0-9A-Fa-f]{8}_\w+)"),
}


def plausibility_issues(text: str) -> list[str]:
    """Why a lifted body is not plausible source (empty when it is).

    The audit's own patterns (raw offsets, flat cursors, typed aliases, Ghidra names,
    goto) plus one more: a multi-byte scalar pointer indexed by a non-zero constant is
    a structure read through a flat array (`Uint32 *object; object[1]`), which the
    matching rules refuse whatever the evidence."""
    import plausibility_audit as audit
    issues = [name for name, pattern in audit.PATTERNS.items()
              if name != "volatile" and pattern.search(text)]
    code = C.blank_out(text)
    if re.search(r"#\s*pragma\s+alias\b", text) and "typed_alias" not in issues:
        issues.append("typed_alias")
    issues += [name for name, pattern in EXTRA_PATTERNS.items()
               if name not in issues and pattern.search(code)]
    for name in set(SCALAR_PTR.findall(code)):
        pattern = rf"\b{re.escape(name)}\s*\[\s*(0[xX][0-9A-Fa-f]+|\d+)\s*\]"
        if any(int(i, 0) >= 1 for i in re.findall(pattern, code)):
            issues.append("flat_array")
            break
    return issues


# ------------------------------------------------------------------ pairing

@dataclass
class Pair:
    p3: int
    p4: int
    size: int
    refs: list[dict]
    p4_file: str = ""
    p4_item: int = -1


class Pairing:
    def __init__(self, p3: P3, p4: P4):
        self.p3, self.p4 = p3, p4
        m = p4.mapper
        self.p3_index = m.index_functions(p3.image, p3.base, p3.windows, normalized=True)
        self.p4_index = m.index_functions(p4.image, p4.base, p4.windows, normalized=True)
        self.p3_set, self.p4_set = set(p3.windows), set(p4.windows)
        # P4 function address -> P3 address, only for 1:1 normalized twins
        self.fn_map: dict[int, int] = {}
        for key, p4_addrs in self.p4_index.items():
            p3_addrs = self.p3_index.get(key, [])
            if len(p4_addrs) == 1 and len(p3_addrs) == 1:
                self.fn_map[p4_addrs[0]] = p3_addrs[0]

    def twins(self, a3: int) -> list[Pair]:
        m = self.p4.mapper
        size = self.p3.windows[a3]
        body = m.function_bytes(self.p3.image, self.p3.base, a3, size)
        key = (size, m.normalize_mips(body))
        pairs = []
        for a4 in self.p4_index.get(key, []):
            p4_body = m.function_bytes(self.p4.image, self.p4.base, a4, size)
            refs = m.relocated_references(
                body, p4_body, a3, a4, self.p3.base, self.p4.base, self.p3.image, self.p4.image,
                self.p3_set, self.p4_set, self.p3.gp, self.p4.gp)
            pairs.append(Pair(a3, a4, size, refs))
        return pairs


# ------------------------------------------------------------------ lifting

@dataclass
class Port:
    pair: Pair
    unit: str                    # P3 unit path (mirror of the P4 file)
    p3_name: str
    items: list[tuple[int, int, str]] = field(default_factory=list)   # (p4 item index, sub, text)
    function_text: str = ""
    context: bool = False        # lifted with its callees' definitions (see Lifter.lift)
    forced: bool = False         # already in its unit; re-derived with the unit
    raw: bool = False            # raw-offset body awaiting a recovered struct (structify_unit)
    alias_decls: list = field(default_factory=list)   # (macro name, target) awaiting a prototype
    rename: dict = field(default_factory=dict)   # P4 token -> P3 name applied to the text


def collect_function_chunk(p4: P4, rel: str, index: int) -> tuple[int, int]:
    """Item index range [first, last] covering a function and its pragma bracket."""
    items = p4.items(rel)
    first = last = index
    while first - 1 >= 0 and items[first - 1].kind == "pp" and items[first - 1].text.lstrip().startswith("#pragma"):
        first -= 1
    while last + 1 < len(items) and items[last + 1].kind == "pp" and items[last + 1].text.lstrip().startswith("#pragma"):
        last += 1
    return first, last


def retarget_text(text: str, rename: dict[str, str]) -> str:
    """Rename identifier tokens outside comments and literals.

    `volatile` and `register` are dropped: on this vendor code they steer codegen
    rather than describe a device, and a body that only matches with them is
    not ordinary C, so verify decides whether the plain form is enough."""
    blank = C.blank_out(text)
    out, pos = [], 0
    for m in C.IDENT.finditer(blank):
        name = m.group(0)
        if name in ("volatile", "register"):
            out.append(text[pos:m.start()])
            pos = m.end()
            while pos < len(text) and text[pos] == " ":
                pos += 1
            continue
        new = rename.get(name)
        if new is not None:
            out.append(text[pos:m.start()])
            out.append(new)
            pos = m.end()
    out.append(text[pos:])
    return "".join(out)


class Lifter:
    """Build the retargeted text for one (P3 function, P4 twin) pair."""

    def __init__(self, p3: P3, p4: P4, pairing: Pairing):
        self.p3, self.p4, self.pairing = p3, p4, pairing

    def p3_target_for(self, pair: Pair, token: str, a4: int, used_data: dict[str, int]) -> int | None:
        if self.p4.is_code(a4):
            for ref in pair.refs:
                if ref["kind"] in ("jal", "j", "hi_lo") and int(ref["p4_address"], 16) == a4:
                    return int(ref["p3_address"], 16)
            return self.pairing.fn_map.get(a4)
        # data: a reference to exactly the token's address names its P3 twin outright
        exact = {int(r["p3_address"], 16) for r in pair.refs
                 if r["kind"] not in ("jal", "j") and int(r["p4_address"], 16) == a4}
        if len(exact) == 1:
            return next(iter(exact))
        # otherwise the greatest used-token address <= the reference's P4 address owns it
        owners = sorted(set(used_data.values()))
        candidates = set()
        for ref in pair.refs:
            if ref["kind"] == "jal" or ref["kind"] == "j":
                continue
            r4 = int(ref["p4_address"], 16)
            lower = [o for o in owners if o <= r4]
            if lower and lower[-1] == a4:
                candidates.add(int(ref["p3_address"], 16) - (r4 - a4))
        if len(candidates) == 1:
            return next(iter(candidates))
        return None

    def lift(self, pair: Pair, unit: str, p3_name: str, context: bool = False) -> Port:
        rel = pair.p4_file
        items = self.p4.items(rel)
        fitem = items[pair.p4_item]
        first, last = collect_function_chunk(self.p4, rel, pair.p4_item)
        compiler = self.p4.toolchain_of(rel)[0]
        defs: dict[str, int] = {}
        for i, it in enumerate(items):
            for d in it.defines:
                defs.setdefault(d, i)
                if d.startswith("tag:"):
                    defs.setdefault(d[4:] + "#tag", i)
        # closure of needed items
        needed: set[int] = set()
        called: set[int] = set()       # function items kept as extern prototypes
        helpers: set[int] = set()      # function items lifted whole as helpers
        queue = [pair.p4_item]
        if context:
            # a header may leave a struct incomplete that the P4 file itself completes
            queue += [i for i, it in enumerate(items) if it.kind == "type" and not it.cond]
        seen_tokens: set[str] = set()
        symbol_tokens: dict[str, int] = {}
        p4_fn_name = next(iter(fitem.defines))
        ref_targets = {int(r["p4_address"], 16) for r in pair.refs}
        while queue:
            idx = queue.pop()
            if idx in needed:
                continue
            needed.add(idx)
            item = items[idx]
            for tok in sorted(item.uses):
                if tok in seen_tokens:
                    continue
                dep = defs.get(tok)
                if dep is None and ("tag:" + tok) in defs:
                    dep = defs["tag:" + tok]
                if dep is None:
                    a4 = None if tok == p4_fn_name else self._header_symbol(tok)
                    if a4 is not None:
                        symbol_tokens[tok] = a4
                    continue
                seen_tokens.add(tok)
                ditem = items[dep]
                if dep == pair.p4_item:
                    continue
                if ditem.kind == "func":
                    a4 = self.p4.func_address(rel, dep)
                    head = C.blank_out(ditem.text).split("{", 1)[0]
                    declared_inline = bool(re.search(r"inline", head))
                    if compiler == "ee-gcc2.96":
                        # gcc 2.96 never inlines a function not declared inline
                        extern_call = not declared_inline
                    else:
                        # mwcc `-inline auto` inlines small statics: a real call leaves a jal
                        extern_call = (a4 in ref_targets) if a4 is not None else not ditem.static
                    if a4 is not None:
                        symbol_tokens[tok] = a4
                    if extern_call and not context:
                        called.add(dep)
                        # the prototype's own types and macros must be in the unit too
                        for name in C.IDENT.findall(head):
                            owner = defs.get(name, defs.get("tag:" + name))
                            if name not in C.KEYWORDS and owner is not None and                                     items[owner].kind in ("type", "pp"):
                                queue.append(owner)
                        continue
                    # inlined helper, or context mode (the callee's own definition shares
                    # the unit, as in P4): lift its body as written
                    helpers.add(dep)
                    queue.append(dep)
                    continue
                if ditem.kind in ("decl", "data"):
                    a4 = self.p4.address_of(tok)
                    if a4 is not None:
                        symbol_tokens[tok] = a4
                    queue.append(dep)         # its own types and macros come along
                    continue
                queue.append(dep)
        for idx in needed | called:
            if items[idx].cond:
                raise PortError("depends on an item inside an #if group")
        used_data = {t: a for t, a in symbol_tokens.items() if not self.p4.is_code(a)}
        rename: dict[str, str] = {}
        for tok, a4 in sorted(symbol_tokens.items()):
            code = self.p4.is_code(a4)
            a3 = self.p3_target_for(pair, tok, a4, used_data)
            if a3 is None:
                if not PLACEHOLDER.match(tok):
                    continue          # a named symbol (library API, file global): keep P4's name
                raise PortError(f"cannot retarget {tok} ({a4:08x})")
            new = self.p3.name_at(a3, tok, code)
            if new != tok:
                rename[tok] = new
        # self name
        rename[p4_fn_name] = p3_name
        out_items: list[tuple[int, int, str]] = []
        for idx in sorted(needed | called):
            if idx == pair.p4_item:
                continue
            item = items[idx]
            place = idx
            if idx in called:
                text = self._prototype(item)
                place = min(idx, pair.p4_item)       # a prototype must precede its first use
            elif item.kind == "data":
                text = self._extern_data(item)
            else:
                text = item.text
            out_items.append((place, idx if idx in helpers else -1, retarget_text(text, rename)))
        for idx in sorted(needed):
            code = C.blank_out(items[idx].text)
            if ASM_BODY.search(code) or SCREEN.search(code):
                raise PortError("body uses asm or a register binding")
        # the function with its pragma bracket; the marker sits directly above the definition
        # a pragma run between two functions holds the previous one's closing `... off`
        # and this one's opening `... on`: take only the opening ones before, closing after
        closing = re.compile(r"#\s*pragma\s+\w+\s+off")
        keep_lead = (lambda text: not closing.match(text.strip())) if compiler != "ee-gcc2.96" else (lambda text: False)
        keep_trail = (lambda text: bool(closing.match(text.strip()))) if compiler != "ee-gcc2.96" else (lambda text: False)
        lead = [items[i].text for i in range(first, pair.p4_item) if keep_lead(items[i].text)]
        if lead:
            lead.insert(0, "/* schedule bracket as measured in the P4 twin (same compiler build) */")
        trail = [items[i].text for i in range(pair.p4_item + 1, last + 1) if keep_trail(items[i].text)]
        body = re.sub(r"^(\s*)static\s+", r"\1", retarget_text(fitem.text, rename))
        func_text = C.structure_gotos("\n".join([*lead, f"// FUN_{pair.p3:08X}", body, *trail]))
        raw = False
        for text in [func_text, *(t for _p, helper, t in out_items if helper >= 0)]:
            issues = plausibility_issues(text)
            if issues and set(issues) <= {"raw_offset", "flat_array"} and text is func_text:
                raw = True        # structify_unit may still give it a recovered struct
            elif issues:
                raise PortError("not plausible source: " + ", ".join(issues))
        return Port(pair, unit, p3_name, out_items, func_text, context=context, raw=raw, rename=dict(rename))

    def _header_symbol(self, tok: str) -> int | None:
        """A retail symbol the P4 file uses by name without declaring it itself."""
        if PLACEHOLDER.match(tok):
            return int(PLACEHOLDER.match(tok).group(1), 16)
        return None

    @staticmethod
    def _prototype(item: C.Item) -> str:
        head = item.text.split("{", 1)[0]
        head = " ".join(head.split())
        head = re.sub(r"^static\s+", "", head)
        head = head.rstrip()
        return f"extern {head};" if not head.startswith("extern") else f"{head};"

    @staticmethod
    def _extern_data(item: C.Item) -> str:
        code = C.blank_out(item.text)
        eq = C._top_level_eq(code)
        decl = item.text[:eq] if eq is not None else item.text
        decl = " ".join(decl.split()).rstrip(";").strip()
        decl = re.sub(r"^static\s+", "", decl)
        if not decl.startswith("extern"):
            decl = "extern " + decl
        return decl + ";"


# ------------------------------------------------------------------ unit assembly

@dataclass
class Assembly:
    text: str
    owners: list[list[Port]]       # per line: the ports whose text that line belongs to


def assemble(unit: str, ports: list[Port], p4: P4) -> Assembly:
    """One unit: P4's include lines, then shared items and functions in P4 order."""
    rel_p4 = ports[0].pair.p4_file
    items = p4.items(rel_p4)
    lines: list[str] = []
    owners: list[list[Port]] = []

    def put(text: str, who: list[Port]) -> None:
        for line in text.split("\n"):
            lines.append(line)
            owners.append(who)

    put(f"/* P4 twin port: {rel_p4} -> {unit}. Bodies are P4's matched C retargeted to P3\n"
        f" * addresses by tools/port_p4.py; each marker is a P3 retail address.\n"
        f" * Check with: python tools/verify.py {unit} */", [])
    # include lines stay at their P4 position: a needed `#define` placed before an
    # `#include` renames what that header declares (RenderWare's API-name aliases)
    includes: dict[int, str] = {}
    seen_include = set()
    for idx, it in enumerate(items):
        if it.kind == "pp" and it.text.lstrip().startswith("#include") and not it.cond                 and it.text not in seen_include:
            seen_include.add(it.text)
            includes[idx] = it.text
    by_item: dict[int, list[Port]] = collections.defaultdict(list)
    for port in ports:
        by_item[port.pair.p4_item].append(port)
    shared: dict[int, list[tuple[str, Port]]] = collections.defaultdict(list)
    for port in ports:
        for idx, helper, text in port.items:
            if helper >= 0 and helper in by_item:
                continue          # that function is itself ported here, under its P3 name
            if all(text != t for t, _p in shared[idx]):
                shared[idx].append((text, port))
    previous_decl = False
    for idx in sorted(set(shared) | set(by_item) | set(includes)):
        if idx in includes:
            put(includes[idx], [])
            previous_decl = True
        for text, port in shared.get(idx, []):
            kind = items[idx].kind
            is_decl = kind in ("decl", "data", "pp")
            if not (previous_decl and is_decl):
                put("", [])
            put(text, [port])
            previous_decl = is_decl
        for port in sorted(by_item.get(idx, []), key=lambda p: p.pair.p3):
            put("", [])
            put(port.function_text, [port])
            previous_decl = False
    return Assembly("\n".join(lines).rstrip("\n") + "\n", owners)


def assemble_whole(unit: str, ports: list[Port], p4: P4) -> Assembly:
    """The whole P4 source file as the unit, markers only on the ported functions.

    ee-gcc's (and mwcc's) codegen for a function can depend on what the unit compiled
    before it, so a function that fails alone can match inside its own unit.  Functions
    without a P3 port stay as context under their P4 names and carry no marker; the
    ported ones are the retargeted bodies, and their P3-named declarations sit beside
    P4's own."""
    rel_p4 = ports[0].pair.p4_file
    items = p4.items(rel_p4)
    lines: list[str] = []
    owners: list[list[Port]] = []

    def put(text: str, who: list[Port]) -> None:
        for line in text.split("\n"):
            lines.append(line)
            owners.append(who)

    put(f"/* P4 twin port, whole unit: {rel_p4} -> {unit}. Functions with a marker are P4's\n"
        f" * matched C retargeted to P3 addresses by tools/port_p4.py; the others are the same\n"
        f" * source kept as codegen context (P4 names, no marker).\n"
        f" * Check with: python tools/verify.py {unit} */", [])
    by_item: dict[int, list[Port]] = collections.defaultdict(list)
    for port in ports:
        by_item[port.pair.p4_item].append(port)
    shared: dict[int, list[tuple[str, Port]]] = collections.defaultdict(list)
    for port in ports:
        for idx, helper, text in port.items:
            if helper >= 0:
                continue          # lifted helper bodies: the whole file already has them
            if all(text != t for t, _p in shared[idx]):
                shared[idx].append((text, port))
    for idx, item in enumerate(items):
        if item.kind == "pp" and item.text.lstrip().startswith("#include") and item.cond:
            continue
        variants = shared.get(idx, [])
        redefined = item.kind == "pp" and item.text.lstrip().startswith("#define") and any(
            t != item.text for t, _p in variants)
        for text, port in variants:
            if text != item.text:
                put(text, [port])
        if redefined:
            continue              # the retargeted alias replaces P4's
        if item.kind == "func" and idx in by_item:
            for port in sorted(by_item[idx], key=lambda p: p.pair.p3):
                put("", [])
                put(port.function_text, [port])
            continue
        # context stays as plain as the ports: no volatile or register hints
        put(retarget_text(item.text, {}), [])
    return Assembly("\n".join(lines).rstrip("\n") + "\n", owners)


# ------------------------------------------------------------------ P3 source surgery

def replace_with_prototype(path: Path, addr: int) -> bool:
    """Replace the definition marked FUN_<addr> in a P3 source with its prototype."""
    raw = path.read_bytes().decode("utf-8", errors="replace")
    crlf = "\r\n" in raw
    lines = raw.replace("\r\n", "\n").split("\n")
    blank = C.blank_out("\n".join(lines)).split("\n")
    marker = re.compile(rf"^\s*//\s*FUN_{addr:08x}\b", re.I)
    for i, line in enumerate(lines):
        if not marker.match(line):
            continue
        depth, started, j = 0, False, i + 1
        header: list[str] = []
        while j < len(lines):
            code = blank[j]
            if code.strip().startswith("#") and not started:
                j += 1
                continue
            for ch in code:
                if ch == "{":
                    depth += 1
                    started = True
                elif ch == "}":
                    depth -= 1
            if not started:
                header.append(code.strip())
            if started and depth == 0:
                break
            j += 1
        else:
            return False
        head = " ".join(" ".join(header).split()).split("{", 1)[0].strip()
        new = lines[:i] + ([head + ";"] if head else []) + lines[j + 1:]
        out = "\n".join(new)
        path.write_bytes((out.replace("\n", "\r\n") if crlf else out).encode("utf-8"))
        return True
    return False


# ------------------------------------------------------------------ headers

INCLUDE_RE = re.compile(r'^\s*#\s*include\s*([<"])([^>"]+)[>"]', re.M)


def normalize(path: str) -> str:
    parts: list[str] = []
    for part in path.replace("\\", "/").split("/"):
        if part == "..":
            if parts:
                parts.pop()
        elif part not in (".", ""):
            parts.append(part)
    return "/".join(parts)


def header_dest(p4_rel: str, compiler: str) -> str:
    """Where a P4 header lands in P3 (P4's top-level include/ is vendored apart for gcc)."""
    if compiler == "ee-gcc2.96" and p4_rel.startswith("include/") and not p4_rel.startswith(VENDORED_PREFIXES):
        return GCC_TOP_INCLUDE + "/" + p4_rel[len("include/"):]
    return p4_rel


def header_closure(text: str, p4_unit: str, roots: list[str], p4_root: Path,
                   compiler: str) -> list[tuple[Path, Path]]:
    """(P4 file, P3 destination) for every header a unit reaches that P3 lacks.

    Lookup order is the compiler's own, in P4's tree: the including file's directory
    (quoted form), then the -I roots.  A destination P3 already has is followed but
    never replaced."""
    out: dict[Path, Path] = {}
    seen: set[str] = set()
    stack = [(text, Path(p4_unit).parent.as_posix())]
    while stack:
        body, here = stack.pop()
        for m in INCLUDE_RE.finditer(body):
            name = m.group(2)
            candidates = ([f"{here}/{name}"] if m.group(1) == '"' else []) + [f"{r}/{name}" for r in roots]
            for cand in candidates:
                resolved = normalize(cand)
                p4_path = p4_root / resolved
                if not p4_path.is_file():
                    continue
                if resolved in seen:
                    break
                seen.add(resolved)
                dest = REPO / header_dest(resolved, compiler)
                if compiler not in ("ee-gcc2.96",) and resolved.startswith("include/")                         and not resolved.startswith(VENDORED_PREFIXES) and not dest.is_file():
                    # a P4 game header: P3 has its own include/, never import P4's into it
                    # (the unit then fails to compile and the function stays NONMATCHING)
                    break
                if not dest.is_file():
                    out[p4_path] = dest
                source = dest if dest.is_file() else p4_path
                stack.append((source.read_text(encoding="utf-8", errors="replace"),
                              Path(resolved).parent.as_posix()))
                break
    return sorted(out.items())


def p3_header_closure(unit: str) -> set[str]:
    """Repo-relative paths of every header a P3 unit reaches with its own flags."""
    path = REPO / unit
    compiler = TC.unit_compiler_id(path)
    flags = TC.gcc_flags(path) if TC.COMPILERS[compiler].kind == "eegcc" else TC.unit_flags(path)
    roots = [f[2:] for f in flags if f.startswith("-I")]
    reached: set[str] = set()
    stack = [(path.read_text(encoding="utf-8", errors="replace"), Path(unit).parent.as_posix())]
    while stack:
        body, here = stack.pop()
        for m in INCLUDE_RE.finditer(body):
            name = m.group(2)
            for cand in ([f"{here}/{name}"] if m.group(1) == '"' else []) + [f"{r}/{name}" for r in roots]:
                resolved = normalize(cand)
                if (REPO / resolved).is_file():
                    if resolved not in reached:
                        reached.add(resolved)
                        stack.append(((REPO / resolved).read_text(encoding="utf-8", errors="replace"),
                                      Path(resolved).parent.as_posix()))
                    break
    return reached


def prune_vendored_headers(dry_run: bool) -> int:
    """Delete untracked vendored header files that no non-default unit reaches."""
    import subprocess
    reached: set[str] = set()
    for path in sorted((REPO / "src").rglob("*.c")):
        if not TC.is_default_unit(path) or TC.unit_compiler_id(path) != TC.DEFAULT_COMPILER:
            reached |= p3_header_closure(path.relative_to(REPO).as_posix())
    listing = subprocess.run(["git", "ls-files", "--others", "--exclude-standard", "include", "src"],
                             cwd=REPO, stdout=subprocess.PIPE, text=True).stdout.splitlines()
    removed = 0
    for rel in listing:
        if rel.endswith(".h") and rel not in reached:
            removed += 1
            print(("would remove " if dry_run else "removed ") + rel)
            if not dry_run:
                (REPO / rel).unlink()
    print(f"{removed} unreferenced vendored header(s); {len(reached)} reached")
    return 0


# ------------------------------------------------------------------ immediates

NUMBER = re.compile(r"(?<![\w.])(0[xX][0-9A-Fa-f]+|\d+)[uUlL]*(?![\w.])")
IMMEDIATE_OPS = {8, 9, 10, 11, 12, 13, 14}              # addi addiu slti sltiu andi ori xori
MEMORY_OPS = set(range(32, 48)) | {49, 53, 55, 57, 61, 63}


def _words(data: bytes) -> list[int]:
    return list(struct.unpack("<%dI" % (len(data) // 4), data[:len(data) // 4 * 4]))


def _signed16(value: int) -> int:
    return value - 0x10000 if value & 0x8000 else value


def immediate_patch(body: bytes, rels: list, retail: bytes, text: str) -> tuple[str | None, str]:
    """Rewrite the one constant that differs between a candidate and retail.

    The twin shares the instruction stream but a constant belongs to the other game
    (an error code, a mode value).  Only immediates are repaired - the opcode and
    registers must agree - and only a literal that occurs exactly once in the body.
    Struct offsets (loads and stores) are reported, never patched.  -> (text, why)."""
    mask = V.mask_bytes(len(body), rels)
    cand, ret = _words(body), _words(retail)
    code = C.blank_out(text)
    replacements: list[tuple[int, int, str]] = []        # (start, end, new literal)
    reason = "no immediate differs"
    for i, (c, r) in enumerate(zip(cand, ret)):
        if all(mask[i * 4 + k] or ((c >> (8 * k)) & 255) == ((r >> (8 * k)) & 255) for k in range(4)):
            continue
        op = c >> 26
        if op != r >> 26 or ((c ^ r) >> 16) != 0 and op not in IMMEDIATE_OPS | {15} | MEMORY_OPS:
            return None, "instruction shape differs"
        if op in MEMORY_OPS:
            return None, "struct offset differs"
        if (c ^ r) >> 16:
            if op == 15 and ((c ^ r) & 0xFFFF) == 0 and (c >> 16 & 31) == (r >> 16 & 31):
                continue                      # lui: handled with its ori below
            return None, "registers differ"
        c_imm, r_imm = c & 0xFFFF, r & 0xFFFF
        if c_imm == r_imm:
            continue
        reg = (c >> 16) & 31
        c_val, r_val = (c_imm if op in (12, 13, 14) else _signed16(c_imm),
                        r_imm if op in (12, 13, 14) else _signed16(r_imm))
        if op == 15:                          # a lui that differs: a 32-bit constant built by lui (+ ori)
            follow = next((j for j in range(i + 1, min(i + 12, len(cand)))
                           if cand[j] >> 26 == 13 and (cand[j] >> 16 & 31) == reg and (cand[j] >> 21 & 31) == reg), None)
            if follow is not None and cand[follow] != ret[follow]:
                continue                      # the ori differs as well: handled there, with its lui
            low = cand[follow] & 0xFFFF if follow is not None else 0
            c_val, r_val = (c_imm << 16) | low, (r_imm << 16) | low
        if op == 13:                          # ori after lui: the whole 32-bit constant
            for j in range(i - 1, max(i - 12, -1), -1):
                if cand[j] >> 26 == 15 and (cand[j] >> 16 & 31) == reg:
                    c_val = ((cand[j] & 0xFFFF) << 16) | c_imm
                    r_val = ((ret[j] & 0xFFFF) << 16) | r_imm
                    break
        want = c_val & 0xFFFFFFFF if op in (13, 15) else abs(c_val)
        found = [m for m in NUMBER.finditer(code) if int(m.group(1), 0) == want]
        if len(found) != 1:
            return None, f"constant {c_val:#x} occurs {len(found)} times in the source"
        literal = found[0].group(1)
        value = abs(r_val) if op not in (13, 15) else r_val & 0xFFFFFFFF
        if literal.lower().startswith("0x"):
            digits = len(literal) - 2
            new = ("0x%0*X" if literal[2:].isupper() or not literal[2:].islower() else "0x%0*x") % (digits, value)
        else:
            new = str(value)
        if any(r0 == found[0].start(1) for r0, _e, _n in replacements):
            continue
        replacements.append((found[0].start(1), found[0].end(1), new))
        reason = "ok"
    if reason != "ok":
        return None, reason
    out = text
    for start, end, new in sorted(replacements, reverse=True):
        out = out[:start] + new + out[end:]
    return out, "ok"


def find_prototype(text: str, sym: str) -> str | None:
    """The declaration of `sym` in a header, as written (without `extern`/`static` and the
    semicolon).  A plain text search: headers wrap everything in `extern "C" {`, which a
    top-level item scan cannot split."""
    blank = C.blank_out(text)
    for m in re.finditer(r"(?<![\w.])" + re.escape(sym) + r"\s*\(", blank):
        floor = max(blank.rfind(";", 0, m.start()), blank.rfind("}", 0, m.start()), blank.rfind("{", 0, m.start()))
        for directive in re.finditer(r"^[ 	]*#.*$", blank[:m.start()], re.M):
            floor = max(floor, directive.end())
        end = blank.find(";", m.end())
        if end < 0:
            continue
        head = blank[floor + 1:m.start()].strip()
        body = " ".join(blank[floor + 1:end].split())
        if not head or re.search(r"[={}#]|return|static\s+inline|inline", blank[floor + 1:end]):
            continue
        if re.match(r"^(typedef)", head):
            continue
        return re.sub(r"^(?:extern|static)\s+", "", body)
    return None


ALIAS_DEFINE = re.compile(r"\s*#\s*define\s+([A-Za-z_]\w*)\s+([A-Za-z_]\w*)\s*")


def resolve_alias_conflicts(ports: list["Port"]) -> None:
    """Two ports lifted from one P4 function (identical twins) can retarget the same alias
    macro (`#define _rwFoo func_X`) to different P3 functions; in one unit the last define
    would win for every body.  Where the values disagree each port's body gets its own
    target spelled out and the alias is not emitted for it."""
    values: dict[str, set[str]] = collections.defaultdict(set)
    for port in ports:
        for _place, helper, text in port.items:
            m = ALIAS_DEFINE.fullmatch(text) if helper < 0 else None
            if m:
                values[m.group(1)].add(m.group(2))
    conflicted = {name for name, vals in values.items() if len(vals) > 1}
    if not conflicted:
        return
    for port in ports:
        rename: dict[str, str] = {}
        kept = []
        for item in port.items:
            m = ALIAS_DEFINE.fullmatch(item[2]) if item[1] < 0 else None
            if m and m.group(1) in conflicted:
                rename[m.group(1)] = m.group(2)
            else:
                kept.append(item)
        if rename:
            port.alias_decls = list(rename.items())
            port.function_text = retarget_text(port.function_text, rename)
            port.items = [(place, helper, retarget_text(text, rename)) for place, helper, text in kept]


# ------------------------------------------------------------------ recovered object layouts

FIELD_SIZES = {"Uint32": 4, "Sint32": 4, "u32": 4, "s32": 4, "int": 4, "Uint16": 2, "Sint16": 2,
               "u16": 2, "s16": 2, "Uint8": 1, "Sint8": 1, "u8": 1, "s8": 1, "Uint64": 8, "Sint64": 8,
               "u64": 8, "s64": 8, "float": 4, "Float32": 4}
CAST = r"\*\s*\(\s*([A-Za-z_]\w*(?:\s+[A-Za-z_]\w*)?(?:\s*\*)*)\s*\*\s*\)"      # *(T *)
NUM = r"(0[xX][0-9A-Fa-f]+|\d+)"
PARAM_TYPES = {"Uint32", "Sint32", "u32", "s32", "int", "void *", "Uint8 *", "u8 *"}
FLAT_TYPES = {"Uint32 *", "Sint32 *", "u32 *", "s32 *"}


def _norm_type(text: str) -> str:
    return " ".join(text.replace("*", " * ").split()).replace(" * *", " **").replace("* *", "**")


def _field_size(ftype: str) -> int | None:
    return 4 if ftype.endswith("*") else FIELD_SIZES.get(ftype)


def plan_object_access(text: str, layouts: dict[str, dict[int, str]]) -> str | None:
    """Rewrite raw-offset accesses of a parameter into member accesses of a struct.

    Only complete, simple forms are handled: `*(T *)((Uint8 *)p + OFF)`, `*(T *)(p + OFF)`,
    `*(T *)p` and `p[IDX]` / `p[OFF / 4]` on a `Uint32 *`.  `layouts` collects, per
    parameter name, offset -> type (all-or-nothing); the parameter's declaration becomes
    `@STRUCT:name@ *p`.
    -> new text, or None when the shape is not covered."""
    marker = re.search(r"// FUN_[0-9A-Fa-f]{8}\n", text)
    start = marker.end() if marker else 0
    brace = text.find("{", start)
    sig = text[start:brace] if brace >= 0 else ""
    pm = re.search(r"\(([^()]*)\)\s*$", sig)
    if pm is None:
        return None
    params = [p.strip() for p in pm.group(1).split(",") if p.strip()]
    body = text[brace:]
    trial = {k: dict(v) for k, v in layouts.items()}
    new_params = list(params)
    for index, decl in enumerate(params):
        dm = re.match(r"^(.*?)\b([A-Za-z_]\w*)$", decl)
        if not dm:
            continue
        const = "const " if re.match(r"\s*const\b", dm.group(1)) else ""
        ptype, name = _norm_type(re.sub(r"^\s*const\b", "", dm.group(1))), dm.group(2)
        if ptype not in PARAM_TYPES | FLAT_TYPES:
            continue
        n = re.escape(name)
        found: list[tuple[int, str]] = []

        def take(offset: int, ftype: str) -> str:
            found.append((offset, _norm_type(ftype)))
            return f"{name}->field_{offset:02x}"

        sub = re.sub(rf"{CAST}\s*\(\s*\(\s*(?:Uint8|u8)\s*\*\s*\)\s*{n}\s*\+\s*{NUM}\s*\)",
                     lambda m: take(int(m.group(2), 0), m.group(1)), body)
        sub = re.sub(rf"{CAST}\s*\(\s*{n}\s*\+\s*{NUM}\s*\)", lambda m: take(int(m.group(2), 0), m.group(1)), sub)
        sub = re.sub(rf"{CAST}\s*{n}\b(?!\s*[\[+(.\w-])", lambda m: take(0, m.group(1)), sub)
        if ptype in FLAT_TYPES:
            element = ptype.split()[0]
            sub = re.sub(rf"\b{n}\s*\[\s*{NUM}\s*/\s*4\s*\]", lambda m: take(int(m.group(1), 0), element), sub)
            sub = re.sub(rf"\b{n}\s*\[\s*{NUM}\s*\]", lambda m: take(int(m.group(1), 0) * 4, element), sub)
        if not found:
            continue
        for offset, ftype in found:
            size = _field_size(ftype)
            fields = trial.setdefault(name, {})
            if size is None or offset % size or fields.get(offset, ftype) != ftype:
                return None
            fields[offset] = ftype
        body = sub
        new_params[index] = f"{const}@STRUCT:{name}@ *{name}"
    if new_params == params:
        return None
    layouts.clear()
    layouts.update(trial)
    signature = sig[:pm.start(1)] + ", ".join(new_params) + sig[pm.end(1):]
    return text[:start] + signature + body


ARRAY_ELEMENTS = {"Sint16", "Uint16", "s16", "u16", "Float32", "float", "Sint8", "Uint8"}


def array_params(text: str) -> str | None:
    """`T *p` indexed only by small constants becomes a bounded array parameter `T p[N]`
    (a delay pair, a stereo sample): the same C type, spelled as the array it is."""
    marker = re.search(r"// FUN_[0-9A-Fa-f]{8}\n", text)
    start = marker.end() if marker else 0
    brace = text.find("{", start)
    sig = text[start:brace] if brace >= 0 else ""
    pm = re.search(r"\(([^()]*)\)\s*$", sig)
    if pm is None:
        return None
    params = [p.strip() for p in pm.group(1).split(",") if p.strip()]
    body, new_params = text[brace:], list(params)
    for index, decl in enumerate(params):
        dm = re.match(r"^(.*?)\*\s*([A-Za-z_]\w*)$", decl)
        if not dm or _norm_type(dm.group(1)) not in ARRAY_ELEMENTS:
            continue
        name = dm.group(2)
        uses = re.findall(rf"\b{re.escape(name)}\b", body)
        indexed = re.findall(rf"\b{re.escape(name)}\s*\[\s*(\d+)\s*\]", body)
        if not indexed or len(uses) != len(indexed) or max(map(int, indexed)) > 7:
            continue
        new_params[index] = f"{dm.group(1).strip()} {name}[{max(map(int, indexed)) + 1}]"
    if new_params == params:
        return None
    return text[:start] + sig[:pm.start(1)] + ", ".join(new_params) + sig[pm.end(1):] + body


def struct_text(name: str, layout: dict[int, str]) -> str:
    lines = ["/* Layout read off this unit's retail accesses (offsets from the object base). */",
             f"typedef struct {name} {{"]
    cursor = 0
    for offset in sorted(layout):
        ftype = layout[offset]
        if offset > cursor:
            lines.append(f"\tUint8 pad_{cursor:02x}[0x{offset - cursor:x}];")
        lines.append(f"\t{ftype} field_{offset:02x};  /* 0x{offset:02x} */")
        cursor = offset + _field_size(ftype)
    lines.append(f"}} {name};")
    return "\n".join(lines)


def structify_unit(ports: list["Port"], p4_file: str) -> list["Port"]:
    """Give the unit's raw-offset ports recovered structs (one per parameter name);
    drop those that stay raw."""
    raw = [p for p in ports if p.raw]
    if not raw:
        return ports
    stem = "".join(w.capitalize() for w in re.split(r"[_\W]+", Path(p4_file).stem) if w)
    layouts: dict[str, dict[int, str]] = {}
    done: list[Port] = []

    def struct_name(param: str) -> str:
        return stem + param[:1].upper() + param[1:] + "Obj"

    for port in raw:
        arrays = array_params(port.function_text)
        if arrays is not None and not plausibility_issues(arrays):
            port.function_text, port.raw = arrays, False       # plain arrays, no struct needed
            done.append(port)
            continue
        text = plan_object_access(port.function_text, layouts)
        if text is None:
            continue
        text = re.sub(r"@STRUCT:(\w+)@", lambda m: struct_name(m.group(1)), text)
        if plausibility_issues(text):
            continue
        port.function_text = text
        done.append(port)
    structured = [p for p in done if p.raw]
    if structured:
        first = min(p.pair.p4_item for p in structured)
        for param, layout in layouts.items():
            definition = struct_text(struct_name(param), layout)
            for port in structured:
                if f"{struct_name(param)} *" in port.function_text:
                    port.items.append((first, -1, definition))
    return [p for p in ports if not p.raw or p in done]


# ------------------------------------------------------------------ settling a unit

def unresolvable_call(rel: dict, target: str | None, resolve) -> bool:
    """A call relocation to a *named* symbol the audit cannot place (`Lib_Lock`), with a
    retail target: the cases whose consistency is checked.  Section-relative references
    (empty or `.text` names: a call to a function of the same unit) carry no name."""
    symbol = rel.get("symbol")
    return (rel.get("type") == "R_MIPS_26" and bool(target) and int(target, 16) >= 0x100000
            and bool(symbol) and not str(symbol).startswith((".", "@")) and resolve(symbol) is None)


class Settler:
    def __init__(self, p4: P4, p3: P3, cfg: dict, args, lifter: "Lifter"):
        self.p4, self.p3, self.cfg, self.args, self.lifter = p4, p3, cfg, args, lifter
        sizes = json.loads((V.TOOLS / "slus21621_functions.json").read_text())
        self.retail = V.RetailElf(cfg["retail_elf"], expect_sha1=sizes.get("sha1"))
        self.bounds = sorted({*p3.windows, *(a + w for a, w in p3.windows.items())})
        self.fix_notes: dict[int, str] = {}
        self._sym_targets: dict[str, dict[int, set[int]]] | None = None
        self.assembler = assemble              # assemble_whole for units that need their context

    def check(self, unit_path: Path, text: str) -> list[dict]:
        unit_path.parent.mkdir(parents=True, exist_ok=True)
        unit_path.write_bytes(text.encode("utf-8"))
        extra = sorted({a for a in (mk["addr"] for mk in V.scan_markers(unit_path))})
        bounds = sorted({*self.bounds, *extra})
        with tempfile.TemporaryDirectory(prefix="p3port_") as td:
            rows = V.verify_file(unit_path, self.cfg, self.retail, bounds, Path(td))
            if rows and rows[0]["status"] == "COMPILE_ERROR":
                # verify truncates the diagnostic; attribution needs the whole log
                _ok, log = TC.compile_unit(unit_path, self.cfg, Path(td) / "full.o", cwd=REPO)
                for row in rows:
                    row["detail"] = log
            return rows

    @staticmethod
    def addr_of(row: dict) -> int:
        return row["addr"] if isinstance(row["addr"], int) else int(row["addr"], 16)

    def settle(self, unit: str, ports: list[Port]) -> list[Port]:
        """Drop what does not match until the unit is stable; -> the kept ports."""
        unit_path = REPO / unit
        backup = unit_path.read_bytes() if unit_path.exists() else None
        existing = {mk["addr"] for mk in V.scan_markers(unit_path)} if backup is not None else set()
        keep = list(ports)
        self.assembler = assemble_whole if backup is not None and b"whole unit" in backup[:400] else assemble
        kept = self._fixpoint(unit, unit_path, keep)
        failed = [p for p in ports if p.pair.p3 not in {k.pair.p3 for k in kept} and not p.context]
        if failed:
            # retry with the callees' own definitions in the unit, as P4's source has them:
            # gcc's delay-slot filling can depend on a callee defined in the same unit
            retried = []
            for port in failed:
                try:
                    again = self.lifter.lift(port.pair, port.unit, port.p3_name, context=True)
                except PortError:
                    continue
                if not again.raw:                  # a raw body needs structify_unit's struct
                    retried.append(again)
            if retried:
                trial = self._fixpoint(unit, unit_path, kept + retried)
                if {k.pair.p3 for k in kept} <= {k.pair.p3 for k in trial}:
                    kept = trial
        failed = [p for p in ports if p.pair.p3 not in {k.pair.p3 for k in kept}]
        for port in failed:
            fixed = self.fix_immediates(unit, unit_path, kept, port)
            if fixed is not None:
                kept = self._fixpoint(unit, unit_path, kept + [fixed])
        failed = [p for p in ports if p.pair.p3 not in {k.pair.p3 for k in kept} and not p.context]
        if failed and self.assembler is assemble:
            whole = self._whole_retry(unit, unit_path, kept, failed)
            if whole is not None:
                kept = whole
        elif self.assembler is assemble_whole:
            pass
        lost = existing - {p.pair.p3 for p in kept}
        if lost:
            print(f"  {unit}: re-deriving broke existing marker(s) "
                  f"{', '.join(f'{a:08x}' for a in sorted(lost))}; adding new ports greedily instead")
            kept = self._greedy(unit, unit_path, ports, existing, backup)
        if existing - {p.pair.p3 for p in kept}:
            # never drop a function that already lives here: its old body is gone
            print(f"  {unit}: left untouched ({len(existing - {p.pair.p3 for p in kept})} existing "
                  f"function(s) cannot be re-derived)")
            self._restore(unit_path, backup)
            return []
        if not kept:
            self._restore(unit_path, backup)
            return []
        if self.args.dry_run:
            self._restore(unit_path, backup)
        return kept

    def _whole_retry(self, unit: str, unit_path: Path, kept: list[Port],
                     failed: list[Port]) -> list[Port] | None:
        """Try the whole P4 file as the unit; accept only if nothing kept flips."""
        self.assembler = assemble_whole
        try:
            trial = self._fixpoint(unit, unit_path, [*kept, *failed])
            for port in [p for p in failed if p.pair.p3 not in {t.pair.p3 for t in trial}]:
                fixed = self.fix_immediates(unit, unit_path, trial, port)
                if fixed is not None:
                    trial = self._fixpoint(unit, unit_path, trial + [fixed])
        finally:
            pass
        if {k.pair.p3 for k in kept} <= {t.pair.p3 for t in trial} and len(trial) > len(kept):
            return trial
        self.assembler = assemble
        # leave the file as the normal mode wrote it
        self._fixpoint(unit, unit_path, kept) if kept else None
        return None

    def fix_immediates(self, unit: str, unit_path: Path, kept: list[Port], port: Port) -> Port | None:
        """Repair a port whose only difference is a constant the other game spells
        differently; every attempt is re-verified, never trusted."""
        for _round in range(3):
            asm = self.assembler(unit, [*kept, port], self.p4)
            rows = self.check(unit_path, asm.text)
            row = next((r for r in rows if self.addr_of(r) == port.pair.p3), None)
            if row is None or row["status"] == "COMPILE_ERROR":
                return None
            if row["status"] == "MATCH":
                return port
            if row["status"] != "MISMATCH" or row.get("normalized_diff", 99) > 12:
                return None
            with tempfile.TemporaryDirectory(prefix="p3imm_") as td:
                obj_path = Path(td) / "u.o"
                ok, _log = TC.compile_unit(unit_path, self.cfg, obj_path, cwd=REPO)
                if not ok:
                    return None
                body, rels = V.ObjectFile(obj_path).function(port.p3_name)
            window = row["window"]
            text, why = immediate_patch(body, rels, self.retail.bytes_at(port.pair.p3, window),
                                        port.function_text)
            self.fix_notes[port.pair.p3] = why
            if text is None or text == port.function_text:
                return None
            port.function_text = text
        return None

    @staticmethod
    def _restore(unit_path: Path, backup: bytes | None) -> None:
        if backup is None:
            unit_path.unlink(missing_ok=True)
        else:
            unit_path.write_bytes(backup)

    # ---- call-target acceptance (tools/reloc_audit.py, all parties)

    def known_names(self) -> dict[str, int]:
        names = {mk[1]["name"]: a for a, mk in self.p3.markers.items()}
        for row in self.p3.status.values():
            names.setdefault(row["name"], int(row["addr"], 16) if isinstance(row["addr"], str) else row["addr"])
        return names

    def symbol_targets(self) -> dict[str, dict[int, set[int]]]:
        """For every call symbol the audit cannot resolve (a library API name P3 has no
        function of): the retail targets it reaches in the report's MATCH functions.  One
        name for several targets is wrong somewhere, though no address can show which."""
        if self._sym_targets is None:
            resolve = RA.resolver(self.known_names())
            targets: dict[str, dict[int, set[int]]] = collections.defaultdict(lambda: collections.defaultdict(set))
            for address, row in self.p3.status.items():
                if row["status"] != "MATCH":
                    continue
                for rel in row.get("relocations") or []:
                    t = rel.get("retail_target")
                    if not unresolvable_call(rel, t, resolve):
                        continue
                    targets[rel["symbol"]][int(t, 16)].add(address)
            self._sym_targets = targets
        return self._sym_targets

    def inconsistent_calls(self, rows: list[dict], unit_addrs: set[int]) -> dict:
        """Calls of an unresolvable symbol that reaches a retail target different from the
        one(s) it reaches elsewhere (other functions of the tree, other ports of this unit)."""
        resolve = RA.resolver(self.known_names())
        known = self.symbol_targets()
        here: dict[str, dict[int, set[int]]] = collections.defaultdict(lambda: collections.defaultdict(set))
        calls = []
        for row in rows:
            if row.get("status") != "MATCH":
                continue
            a = self.addr_of(row)
            for rel in row.get("relocations") or []:
                t = rel.get("retail_target")
                if not unresolvable_call(rel, t, resolve):
                    continue
                here[rel["symbol"]][int(t, 16)].add(a)
                calls.append((row, rel, int(t, 16)))
        findings: dict = {}
        for row, rel, want in calls:
            sym = rel["symbol"]
            seen = {t for t, who in known.get(sym, {}).items() if who - unit_addrs}
            seen |= set(here[sym])
            if len(seen) > 1:
                key = (row["file"], row["addr"], row["name"], row["status"])
                findings.setdefault(key, []).append((rel["offset"], sym, 0, want))
        return findings

    def p3_name_for(self, want: int, names: dict[str, int] | None = None) -> str:
        """The P3 name of the function at a retail call target - never a name the audit would
        resolve to a different address (P3's C sources reuse some names on the wrong function)."""
        names = names or {}
        marker = self.p3.markers.get(want)
        candidates = []
        if marker and not PLACEHOLDER.match(marker[1]["name"]):
            candidates.append(marker[1]["name"])
        if want in self.p3.symbols:
            candidates.append(self.p3.symbols[want])
        for name in candidates:
            if names.get(name, want) == want:
                return name
        return f"func_{want:08x}"

    def declare_aliases(self, unit: str, ports: list[Port]) -> bool:
        """Give an expanded alias target the prototype its macro name had in the headers."""
        added = False
        for port in ports:
            pending, port.alias_decls = port.alias_decls, []
            for name, target in pending:
                decl = self.declaration_for(name, target, port, unit)
                if decl:
                    port.items.append((port.pair.p4_item, -1, decl))
                    added = True
        return added

    def declaration_for(self, sym: str, new: str, port: Port, unit: str) -> str | None:
        """`extern` prototype of `new`, copied from wherever `sym` is declared: this
        port's own items first, then the headers the unit reaches."""
        pattern = re.compile(r"(?<![\w.])" + re.escape(sym) + r"(?=\s*\()")
        for _place, helper, text in port.items:
            code = C.blank_out(text)
            if helper < 0 and pattern.search(code) and "{" not in code and code.rstrip().endswith(";"):
                return pattern.sub(new, text)
        try:
            headers = sorted(p3_header_closure(unit))
        except (OSError, KeyError, ValueError):
            headers = []
        for rel in headers:
            found = find_prototype((REPO / rel).read_text(encoding="utf-8", errors="replace"), sym)
            if found:
                return pattern.sub(new, "extern " + found + ";")
        return None

    def repair_calls(self, unit: str, keep: list[Port], rows: list[dict]) -> tuple[list[Port], list[Port]]:
        """Re-point every `jal` that names a function other than retail's target.

        verify masks relocation fields, so a MATCH can still call the wrong function (a P4
        name bound to a different P3 address).  The symbol is renamed - in call position, in
        this body only - to the P3 function at retail's target and that function is declared
        with the prototype of the one it replaces; nothing is aliased.  -> (repaired, dropped)."""
        names = self.known_names()
        findings, *_rest = RA.audit(rows, "MATCH", False, extra_names=names)
        for key, hits in self.inconsistent_calls(rows, {p.pair.p3 for p in keep}).items():
            findings.setdefault(key, []).extend(hits)
        if not findings:
            return [], []
        by_addr = {p.pair.p3: p for p in keep}
        repaired: list[Port] = []
        dropped: list[Port] = []
        for (_file, addr, _name, _status), hits in findings.items():
            port = by_addr.get(self.addr_of({"addr": addr}))
            if port is None:
                continue
            wanted: dict[str, set[int]] = collections.defaultdict(set)
            for _off, sym, _got, want in hits:
                wanted[sym].add(want)
            text, extra, ok = port.function_text, [], True
            for sym, targets in wanted.items():
                if len(targets) != 1:
                    ok = False              # two different retail callees for one name: not one rename
                    print(f"    {sym}: reaches {', '.join(f'{t:08x}' for t in sorted(targets))} in one body")
                    break
                new = self.p3_name_for(next(iter(targets)), names)
                decl = self.declaration_for(sym, new, port, unit) if new != sym else None
                changed = re.sub(r"(?<![\w.])" + re.escape(sym) + r"(?=\s*\()", new, text)
                if decl is None or changed == text:
                    ok = False
                    print(f"    {sym} -> {new}: " + ("no declaration found" if decl is None
                                                      else "not called in this body"))
                    break
                text, extra = changed, [*extra, (port.pair.p4_item, -1, decl)]
            if ok:
                port.function_text = text
                port.items.extend(extra)
                repaired.append(port)
                print(f"  {unit}: {port.pair.p3:08x} {port.p3_name}: calls re-pointed "
                      + ", ".join(f"{s} -> {self.p3_name_for(next(iter(t)), names)}" for s, t in wanted.items()), flush=True)
            else:
                dropped.append(port)
        return repaired, dropped

    def _fixpoint(self, unit: str, unit_path: Path, keep: list[Port]) -> list[Port]:
        for _round in range(8):
            if not keep:
                return []
            asm = self.assembler(unit, keep, self.p4)
            rows = self.check(unit_path, asm.text)
            errors = [r for r in rows if r["status"] == "COMPILE_ERROR"]
            if errors:
                detail = errors[0].get("detail", "")
                bad = culprit(detail, asm, keep)
                if bad is None:
                    print(f"  {unit}: compile error, cannot attribute:\n{detail}")
                    return []
                print(f"  {unit}: dropping {bad.pair.p3:08x} {bad.p3_name}: compile error"
                      + (f"\n    {detail[:1500]}" if self.args.verbose else ""))
                keep = [p for p in keep if p is not bad]
                continue
            status = {self.addr_of(r): r for r in rows}
            good = [p for p in keep if status.get(p.pair.p3, {}).get("status") == "MATCH"]
            if self.args.verbose:
                for p in keep:
                    if p not in good:
                        r = status.get(p.pair.p3, {})
                        print(f"  drop {p.pair.p3:08x} {p.p3_name}: {r.get('status')} nd={r.get('normalized_diff')}")
            if len(good) == len(keep):
                if self.declare_aliases(unit, good):
                    keep = good
                    continue
                # acceptance: every call must name the function retail calls
                repaired, dropped = self.repair_calls(unit, good, rows)
                if not repaired and not dropped:
                    return good
                for port in dropped:
                    print(f"  {unit}: dropping {port.pair.p3:08x} {port.p3_name}: a call names a "
                          f"function other than retail's target and could not be re-pointed")
                keep = [p for p in good if p not in dropped]
                continue
            keep = good
        return []

    def _greedy(self, unit: str, unit_path: Path, ports: list[Port], existing: set[int],
                backup: bytes | None) -> list[Port]:
        """Keep every port already in the unit, then add the new ones one at a time; each
        step goes through the whole acceptance (verify MATCH and correct call targets)."""
        base = [p for p in ports if p.pair.p3 in existing]
        if len(base) != len(existing):
            return []
        kept = self._fixpoint(unit, unit_path, base)
        if len(kept) != len(base):
            return []
        for port in ports:
            if port in kept:
                continue
            trial = self._fixpoint(unit, unit_path, kept + [port])
            if len(trial) == len(kept) + 1:
                kept = trial
        self._fixpoint(unit, unit_path, kept)
        return kept


def culprit(detail: str, asm: Assembly, keep: list[Port]) -> Port | None:
    """Attribute a compiler diagnostic to the port whose text holds that line."""
    # gcc: `in.c:12: ...`; mwcc: `#      12: <source line>` right before `#   Error:`
    # (warnings print the same context line, so only count the ones followed by an error)
    for m in re.finditer(r"(?:in\.c|\.c)[:(](\d+)[:)]|^#\s+(\d+):[^\n]*\n#\s*Error:", detail, re.M):
        lineno = int(m.group(1) or m.group(2))
        if 1 <= lineno <= len(asm.owners):
            who = asm.owners[lineno - 1]
            if who:
                return who[0]
    return keep[0] if len(keep) == 1 else None


def append_line(path: Path, line: str) -> None:
    with path.open("ab") as handle:
        handle.write(line.encode("utf-8") + bytes([10]))


def homogeneous_dir(p4: P4, p4_rel: str, unit: str) -> str | None:
    """`dir/` when the unit mirrors its P4 path and every P4 unit in that directory has
    the same toolchain (src/cri/libadxe/, src/renderware/core/ ...), else None."""
    directory = Path(p4_rel).parent.as_posix()
    if directory in ("src", "src/cri", "src/promoted", "src/middleware", "."):
        return None
    shapes = set()
    for path in (p4.root / directory).glob("*.c"):
        compiler, flags, _ev = p4.toolchain_of(path.relative_to(p4.root).as_posix())
        expected = Path(unit).parent.as_posix() + "/" + path.name
        if mirror_path(path.relative_to(p4.root).as_posix(), compiler) != expected:
            return None                      # the P3 directory is not a pure mirror
        shapes.add((compiler, tuple(flags)))
    return Path(unit).parent.as_posix() + "/" if len(shapes) == 1 else None


def register_unit(unit: str, p4_rel: str, compiler: str, flags: list[str], evidence: str, p4: P4) -> None:
    """Append this unit's entries to config/compilers.txt / config/cflags.txt.

    A directory entry is written when every P4 unit in the mirrored directory has
    the same toolchain (src/cri/libadxe/, src/renderware/core/ ...)."""
    key = unit
    directory = homogeneous_dir(p4, p4_rel, unit)
    if directory:
        key = directory
        evidence = evidence.replace(f"twin P4 {p4_rel} is", f"twin P4 units of {Path(p4_rel).parent.as_posix()}/ are")
    covered = TC.unit_compiler_id(REPO / unit) == compiler
    if compiler != TC.DEFAULT_COMPILER and not covered:
        append_line(TC.COMPILERS_PATH, f"{key}  {compiler}  # {evidence}")
    if flags and not all(f in TC.unit_extra_flags(REPO / unit) for f in flags):
        append_line(TC.CFLAGS_PATH, f"{key}  {' '.join(flags)}  # {evidence}")
    TC.reset_tables()


def scratch_register(unit: str, compiler: str, flags: list[str]) -> None:
    """Make an unregistered unit compile with its P4 toolchain for this process only."""
    if compiler != TC.DEFAULT_COMPILER:
        TC._COMPILER_TABLE = [*TC.compiler_table(), (unit, compiler, "scratch")]
    if flags:
        TC._FLAG_TABLE = [*TC.flag_table(), (unit, " ".join(flags), "scratch")]


# ------------------------------------------------------------------ driver

def parse_range(text: str | None) -> tuple[int, int]:
    if not text:
        return 0, 1 << 32
    lo, hi = text.split("-")
    return int(lo, 16), int(hi, 16)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--p4-root", type=Path, default=Path(os.environ["P4_ROOT"]) if os.environ.get("P4_ROOT") else None,
                    help="Persona 4 checkout (read only); default $P4_ROOT")
    ap.add_argument("--p3-report", type=Path, help="verify.py --json report (statuses)")
    ap.add_argument("--prune-headers", action="store_true",
                    help="only delete untracked vendored headers no non-default unit reaches (P3 only)")
    ap.add_argument("--src", action="append", default=[],
                    help="P3 source file(s) whose non-MATCH functions are candidates")
    ap.add_argument("--range", help="P3 address range LO-HI (hex)")
    ap.add_argument("--limit", type=int, default=0, help="stop after this many candidates")
    ap.add_argument("--family", choices=("gcc", "b119", "default", "any"), default="any",
                    help="only twins whose P4 unit uses this toolchain (default: any non-default)")
    ap.add_argument("--include-default", action="store_true", help="also port twins from P4's b210 units")
    ap.add_argument("--register", action="store_true",
                    help="append each unit's config/compilers.txt and config/cflags.txt entries")
    ap.add_argument("--vendor-headers", action="store_true",
                    help="copy the include closure of each unit from the P4 checkout")
    ap.add_argument("--dry-run", action="store_true", help="plan and verify; leave the tree untouched")
    ap.add_argument("--only-units", nargs="*", default=[],
                    help="re-derive only units whose path contains one of these substrings")
    ap.add_argument("--unit", help="put every port in this one P3 unit instead of mirroring P4's layout")
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args()
    if args.prune_headers:
        return prune_vendored_headers(args.dry_run)
    if args.p4_root is None or args.p3_report is None:
        ap.error("--p4-root (or $P4_ROOT) and --p3-report are required")

    cfg = V.load_config()
    p4 = P4(args.p4_root)
    p3 = P3(args.p3_report)
    pairing = Pairing(p3, p4)
    lifter = Lifter(p3, p4, pairing)
    lo, hi = parse_range(args.range)
    srcs = {Path(s).resolve().relative_to(REPO).as_posix() for s in args.src}

    # candidates: non-MATCH functions of the requested sources, plus every function
    # already living in a non-default unit (a unit is always re-derived whole)
    candidates: dict[int, str | None] = {}
    for addr, row in sorted(p3.status.items()):
        file = row["file"].replace("\\", "/")
        if row["status"] != "MATCH" and lo <= addr < hi and (not srcs or file in srcs):
            candidates[addr] = None
    family_ids = {"gcc": "ee-gcc2.96", "b119": "mwcc-b119"}
    for addr, (file, _mk) in p3.markers.items():
        compiler = TC.unit_compiler_id(REPO / file)
        if compiler != TC.DEFAULT_COMPILER and args.family in ("any", *(k for k, v in family_ids.items() if v == compiler)):
            candidates[addr] = file
    print(f"candidates: {len(candidates)}")

    by_unit: dict[str, list[Port]] = collections.defaultdict(list)
    skipped: collections.Counter = collections.Counter()
    attempted = 0
    for a3, forced in sorted(candidates.items()):
        if args.limit and forced is None and attempted >= args.limit:
            continue
        port, reason = None, "no matched-C twin"
        for pair in pairing.twins(a3):
            if pair.p4 not in p4.matched or pair.p4 not in p4.marker_file:
                continue
            for rel, _line in p4.marker_file[pair.p4]:
                compiler, flags, _ev = p4.toolchain_of(rel)
                family = {"ee-gcc2.96": "gcc", "mwcc-b119": "b119"}.get(compiler, "default")
                unit_for = args.unit or mirror_path(rel, compiler)
                if forced is not None and forced != unit_for:
                    continue
                if forced is None:
                    if family == "default" and not (args.include_default or args.family == "default"):
                        reason = "P4 twin is in a default-compiler unit"
                        continue
                    if args.family != "any" and family != args.family:
                        reason = f"P4 twin family {family}"
                        continue
                items = p4.items(rel)
                idx = next((i for i, it in enumerate(items) if it.kind == "func" and it.marker == pair.p4), None)
                if idx is None:
                    reason = "P4 function item not found"
                    continue
                pair.p4_file, pair.p4_item = rel, idx
                marker = p3.markers.get(a3)
                old = marker[1]["name"] if marker else f"func_{a3:08x}"
                p3_name = old if not PLACEHOLDER.match(old) else f"func_{a3:08x}"
                try:
                    port = lifter.lift(pair, unit_for, p3_name)
                except PortError as error:
                    reason, port = str(error), None
                    continue
                break
            if port:
                break
        if forced is None:
            attempted += 1
        if port is None:
            key = "cannot retarget a symbol" if reason.startswith("cannot retarget") else reason
            skipped[key] += 1
            if forced is not None:
                raise SystemExit(f"cannot re-derive {a3:08x} already in {forced}: {reason}")
            if args.verbose:
                print(f"  skip {a3:08x}: {reason}")
            continue
        port.forced = forced is not None
        by_unit[port.unit].append(port)
    # a unit nothing new maps into is left alone (its ports were verified when they landed)
    for unit_key, unit_ports in list(by_unit.items()):
        resolve_alias_conflicts(unit_ports)
        kept_ports = structify_unit(unit_ports, unit_ports[0].pair.p4_file)
        skipped["not plausible source: raw offsets with no struct shape"] += len(unit_ports) - len(kept_ports)
        by_unit[unit_key] = kept_ports
    if args.only_units:
        by_unit = {u: ps for u, ps in by_unit.items() if any(pat in u for pat in args.only_units)}
    else:
        by_unit = {u: ps for u, ps in by_unit.items() if any(not p.forced for p in ps)}
    print(f"lifted: {sum(len(v) for v in by_unit.values())} in {len(by_unit)} unit(s); skipped:")
    for why, n in skipped.most_common():
        print(f"  {n:5d}  {why}")
    if not by_unit:
        return 0

    settler = Settler(p4, p3, cfg, args, lifter)
    kept_by_unit: dict[str, list[Port]] = {}
    for unit, ports in sorted(by_unit.items()):
        p4_rel = ports[0].pair.p4_file
        compiler, flags, evidence = p4.toolchain_of(p4_rel)
        unit_path = REPO / unit
        registered = TC.unit_compiler_id(unit_path) == compiler and all(
            f in TC.unit_extra_flags(unit_path) for f in flags)
        if not registered:
            scratch_register(unit, compiler, flags)     # compile with P4's toolchain meanwhile
        if args.vendor_headers and not args.dry_run:
            for src, dst in header_closure(assemble(unit, ports, p4).text, p4_rel,
                                           p4.roots_of(p4_rel), p4.root, compiler):
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(src.read_bytes())
                print(f"  vendored {dst.relative_to(REPO).as_posix()}", flush=True)
        kept = settler.settle(unit, ports)
        kept_by_unit[unit] = kept
        if kept and not registered and args.register and not args.dry_run:
            TC.reset_tables()                            # drop the scratch entry, then persist
            register_unit(unit, p4_rel, compiler, flags, evidence, p4)
        if kept and not args.dry_run:
            for port in kept:
                marker = p3.markers.get(port.pair.p3)
                if marker and (REPO / marker[0]).resolve() != unit_path.resolve():
                    if not replace_with_prototype(REPO / marker[0], port.pair.p3):
                        print(f"  warning: could not remove the old body of {port.pair.p3:08x} from {marker[0]}")
        print(f"  {unit}: {len(kept)}/{len(ports)}")
    total = sum(len(v) for v in kept_by_unit.values())
    print(f"\nported (verify MATCH): {total} / {sum(len(v) for v in by_unit.values())} lifted "
          f"(of {attempted} attempted)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
