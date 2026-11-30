#!/usr/bin/env python3
"""Declaration census: where one function is declared in more than one way.

The Megami standard asks for **one real prototype per function**. In this tree many functions are
declared differently in different translation units (wrong width or signedness, `void` against a
real return, Ghidra `param_N` names, a K&R `f()` where a prototype is due, a second spelling of the
name -- `FUN_0031...` and `func_0031...`, or a `_typed` alias -- for one address, `u32*` where the
definition writes an `RwMatrix`). Every local `extern` is a chance for a MATCH to depend on a lie.

This tool finds them. It parses every `.c`/`.h` under `src/` and `include/` with the tokenizer of
`tools/protos.py` (comments, strings, preprocessor lines and brace depth), collects every function
definition, declaration (file scope and block-scope `extern`) and `INCLUDE_ASM` stub, resolves each name
to a retail address through `config/symbol_addrs.txt` and `config/symbols_recovered.txt` (`FUN_xxxxxxxx`
and `func_xxxxxxxx` resolve by their hex), and compares every declaration of one address against the
reference prototype: the definition when there is one, else the most common declaration.

    python tools/decl_census.py                       # summary, build/decl_census.json
    python tools/decl_census.py --function datGetMaxHp   # every declaration of one function
    python tools/decl_census.py --report build/full.json --top 60 --vendor
    python tools/decl_census.py --kind return         # only addresses with this kind of conflict

Conflict kinds (what differs from the reference):

    return        return type (`void` against a value, width, signedness, pointee)
    param_count   number of parameters
    param_types   a parameter type (width, signedness, pointer pointee, pointer against integer)
    knr           `f()` against a prototype (or the reverse)
    names         two spellings of one address are used in the sources (declared, defined or called)
    ghidra_names  cosmetic only: the declaration names its parameters `param_N`/`iVar1`; not a
                  conflicting TU, listed apart

`const`/`volatile` and typedef spelling (`u32` against `unsigned int`) are not conflicts: the
compiler sees the same type. A header declaration counts for every TU that includes it. `src/Event/Fcl`
is skipped (deferred); the RenderWare, CRI, sce and libc trees are reported in their own section.
"""
from __future__ import annotations

import argparse
import bisect
import json
import posixpath
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

TOOLS = Path(__file__).resolve().parent
REPO = TOOLS.parent
sys.path.insert(0, str(TOOLS))
import protos  # noqa: E402  the tokenizer: comments, strings, directives, brace depth

SKIP_PREFIXES = ("src/Event/Fcl/", "include/Event/Fcl/")
VENDOR_PREFIXES = ("src/rw/", "src/sce/", "src/cri/", "src/lib/",
                   "include/rw/", "include/sce/", "include/cri/")
VENDOR_FILES = {"src/libc_core.c", "src/_divdi3.c", "src/_moddi3.c", "src/libcdvd.c",
                "include/cri_adxf.h", "include/libm.h"}

# SDK / libc spellings (copied from tools/name_audit.py): a first-party file that declares one of
# these is declaring a vendor function.
SDK_NAME = re.compile(
    r"^(?:Rw|Rp|Rt|sce|Sif|ADXT|ADX|MWSF|SFD|sfadxt|sjd_|Cri|CRI|ACSSND_|adxb_|adxf_|adxpd|"
    r"AIXP_|cvFs|SJMEM_|SJRBF_|SJRMT_|SJ_|SVM_|MPV_|SFHDS_|SFMPS_|SFNM_|SFTIM_|SFTST_|sfply_|"
    r"ps2rna|DTR_|UVAnim|SF[A-Z]+_|ACSS|adxs|SJUNI_|SJX_|MPVLIB_|LSC_|lsc_|MWSST_|mwsst_|"
    r"sf[a-z]+_|dvCi|dtx_|DTX_|adxt_|htCi|MPS_|MPSLIB_|mpvhdec_|UTY_|MWSTM_|mwsfd_|mwPly|"
    r"pl2enc_|svm_|SUD_|sif_|RFU|iop_|IOP|__|_[a-z])")
SDK_EXACT = re.compile(
    r"^(?:strcat|strchr|strcmp|strcpy|strlen|strncat|strncmp|strncpy|strrchr|strstr|memchr|"
    r"memcmp|memcpy|memmove|memset|printf|fprintf|sprintf|snprintf|vsnprintf|sscanf|qsort|"
    r"bsearch|malloc|calloc|realloc|free|abort|exit|atoi|atof|strtol|strtoul|sqrt|sinf|sin|cos|"
    r"tan|atan|atan2|asin|acos|pow|exp|log|fabs|floor|ceil|fmod|acosf|asinf|atanf|atan2f|expf|"
    r"logf|powf|sqrtf|fmodf|SignalSema|iSignalSema|WaitSema|PollSema|CreateSema|DeleteSema|"
    r"FlushCache|EnableIntc|DisableIntc|EnableDmac|DisableDmac)$")

BUILTIN_WORDS = {"void", "char", "short", "int", "long", "float", "double", "signed", "unsigned"}
QUALS = {"const", "volatile", "restrict", "register"}
STORAGE = {"extern", "static", "inline", "__inline", "__inline__", "auto", "register"}
TAGS = {"struct", "union", "enum"}
NOT_FUNCTIONS = BUILTIN_WORDS | QUALS | TAGS | {
    "if", "for", "while", "switch", "return", "sizeof", "typedef", "else", "do", "case",
    "defined", "__attribute__", "asm", "__asm__"}

TOKEN = re.compile(r"\.\.\.|[A-Za-z_]\w*|\d+|[*\[\](),]")
IDENT = re.compile(r"[A-Za-z_]\w*")
PLACEHOLDER = re.compile(r"^(?:FUN|func)_([0-9A-Fa-f]{8})(?:_\w+)?$")
GHIDRA_PARAM = re.compile(r"^(?:param_\d+|[a-z]?[iufspcb]Var\d+|in_\w+|unaff_\w+|local_\w+)$")
SYMBOL_LINE = re.compile(r"^\s*([A-Za-z_]\w*)\s*=\s*0x([0-9A-Fa-f]+)\s*;\s*(?://\s*(.*))?$")
INCLUDE_RE = re.compile(r'^[ \t]*#[ \t]*include[ \t]+[<"]([^>"]+)[>"]', re.M)
PRAGMA_ALIAS = re.compile(r"^[ \t]*#[ \t]*pragma[ \t]+alias[ \t]+(\w+)[ \t]+(\w+)", re.M)
MARKER = re.compile(r"//[ \t]*FUN_([0-9A-Fa-f]{8})([^\r\n]*)")
INCLUDE_ASM = re.compile(r'INCLUDE_ASM\s*\(\s*"[^"]*"\s*,\s*([A-Za-z_]\w*)\s*\)')
EXTERN_STMT = re.compile(r"\bextern\b([^;{}]*);")
# `_y2`, `_typed`, `_p`, `_abs`: the spellings workers used for a per-call alias of one function
ALIAS_SUFFIX = re.compile(r"^(.+?)_([A-Za-z][A-Za-z0-9]{0,9})$")

TYPE_KINDS = ("return", "param_count", "param_types", "knr")
KIND_ORDER = TYPE_KINDS + ("names", "ghidra_names")


# ------------------------------------------------------------------------------------ types

class Typedefs:
    """Typedef table: name -> underlying type tokens, or None for an opaque (self-named) type."""

    def __init__(self):
        self.table: dict[str, Optional[list[str]]] = {}
        self.fnptr: set[str] = set()

    def add(self, name: str, tokens):
        self.table.setdefault(name, tokens)

    def known(self, word: str) -> bool:
        return word in BUILTIN_WORDS or word in self.table or word in QUALS

    def collect(self, clean: str) -> list[str]:
        """Register the typedefs of one top-level item (already trivia-stripped); -> the names."""
        before = set(self.table)
        self._collect(clean)
        # names this item declared, whether or not an earlier file already had them
        s = clean.strip()
        if not s.startswith("typedef"):
            return []
        names = [n for n in self.table if n not in before]
        if not names:
            m = re.search(r"\b([A-Za-z_]\w*)\s*(?:\[[^\]]*\]\s*)*;\s*$", s)
            m2 = re.search(r"\}\s*([A-Za-z_]\w*)\s*;\s*$", s)
            fp = protos.FUNC_PTR_TYPEDEF.match(s)
            pick = fp.group(1) if fp else (m2.group(1) if m2 else (m.group(1) if m else None))
            names = [pick] if pick else []
        return names

    def _collect(self, clean: str):
        s = clean.strip()
        if not s.startswith("typedef"):
            return
        body = s[len("typedef"):]
        m = re.match(r"\s*(struct|union|enum)\s*([A-Za-z_]\w*)?\s*\{", body)
        if m:
            close = _match_close(body, body.index("{"), "{", "}")
            tail = body[close + 1:] if close >= 0 else ""
            names = IDENT.findall(tail.split(";")[0])
            ptr = "*" in tail.split(";")[0]
            if names and not ptr:
                kind, tag = m.group(1), m.group(2)
                if kind == "enum":
                    value = ["int"]
                elif tag:
                    value = [kind, tag]
                else:
                    value = None
                self.add(names[0], value)
            return
        fp = protos.FUNC_PTR_TYPEDEF.match(s)
        if fp:
            self.add(fp.group(1), None)
            self.fnptr.add(fp.group(1))
            return
        if "," in body or "{" in body:
            return
        arr = re.match(r"^(.*?)\b([A-Za-z_]\w*)\s*(?:\[[^\]]*\]\s*)+;\s*$", body, re.S)
        if arr:
            self.add(arr.group(2), None)
            return
        m = re.match(r"^(.*?)\b([A-Za-z_]\w*)\s*;\s*$", body, re.S)
        if m and "(" not in body:
            toks = TOKEN.findall(m.group(1))
            if toks:
                if toks[:1] == ["enum"]:
                    toks = ["int"]
                self.add(m.group(2), toks)


def _match_close(s: str, i: int, open_c: str, close_c: str) -> int:
    depth = 0
    for j in range(i, len(s)):
        c = s[j]
        if c == open_c:
            depth += 1
        elif c == close_c:
            depth -= 1
            if depth == 0:
                return j
    return -1


def canon_builtin(words: list[str]) -> str:
    uns = "unsigned" in words
    sig = "signed" in words
    longs = words.count("long")
    if "void" in words:
        return "void"
    if "float" in words:
        return "float"
    if "double" in words:
        return "double"
    if "char" in words:
        return "unsigned char" if uns else ("signed char" if sig else "char")
    if "short" in words:
        return "unsigned short" if uns else "short"
    if longs >= 2:
        return "unsigned long long" if uns else "long long"
    if longs == 1:
        return "unsigned long" if uns else "long"
    return "unsigned int" if uns else "int"


def resolve_base(words: list[str], td: Typedefs, depth: int = 0) -> str:
    words = [w for w in words if w not in QUALS]
    if not words:
        return "int"
    if depth > 12:
        return " ".join(words)
    if words[0] in TAGS and len(words) >= 2:
        if words[0] == "enum":
            return "int"
        tag = words[1]
        return f"{words[0]} {tag}"
    if all(w in BUILTIN_WORDS for w in words):
        return canon_builtin(words)
    if len(words) == 1 and words[0] in td.table:
        value = td.table[words[0]]
        if value is None:
            return f"fnptr(@{words[0]})" if words[0] in td.fnptr else words[0]
        if value == ["struct", words[0]] or value == ["union", words[0]]:
            return f"{value[0]} {value[1]}"
        return type_key(value, td, depth + 1)
    return " ".join(words)


def type_key(tokens: list[str], td: Typedefs, depth: int = 0) -> str:
    stars = sum(1 for t in tokens if t == "*")
    base = [t for t in tokens if t != "*" and t not in QUALS]
    return resolve_base(base, td, depth) + "*" * stars


INT_WIDTH = {"char": 1, "signed char": 1, "unsigned char": 1, "short": 2, "unsigned short": 2,
             "int": 4, "unsigned int": 4, "long": 4, "unsigned long": 4,
             "long long": 8, "unsigned long long": 8}


def type_class(key: str) -> str:
    if key.endswith("*") or key.startswith("fnptr("):
        return "ptr"
    if key in ("float", "double"):
        return "float"
    if key == "void":
        return "void"
    if key in INT_WIDTH:
        return "int"
    return "struct"


def type_diff(a: str, b: str) -> str:
    """Name the way two different canonical types differ."""
    ca, cb = type_class(a), type_class(b)
    if ca == "void" or cb == "void":
        return "void_vs_value" if ca != cb else "same"
    if ca == "ptr" and cb == "ptr":
        fa, fb = a.startswith("fnptr("), b.startswith("fnptr(")
        if fa or fb:
            if fa and fb:
                return "fnptr"
            return "void_ptr" if (b if fa else a).rstrip("*") == "void" else "ptr_kind"
        da, db = len(a) - len(a.rstrip("*")), len(b) - len(b.rstrip("*"))
        if da != db:
            return "ptr_depth"
        if a.rstrip("*") == "void" or b.rstrip("*") == "void":
            return "void_ptr"
        return "pointee"
    if {ca, cb} == {"ptr", "int"}:
        return "ptr_vs_int"
    if ca == "int" and cb == "int":
        wa, wb = INT_WIDTH[a], INT_WIDTH[b]
        if wa != wb:
            return "width"
        return "sign"
    if {ca, cb} == {"float", "int"}:
        return "float_vs_int"
    if ca == "float" and cb == "float":
        return "float_width"
    return "other"


# ------------------------------------------------------------------------------ signatures

@dataclass
class Param:
    text: str               # as written, name included
    key: str                # canonical type (what is compared)
    name: Optional[str]
    type_text: str = ""     # as written, name removed

    @property
    def ghidra(self) -> bool:
        return bool(self.name and GHIDRA_PARAM.match(self.name))


@dataclass
class Sig:
    ret_text: str
    ret_key: str
    params: list[Param]
    knr: bool           # `f()`: unprototyped
    variadic: bool = False

    def key(self) -> tuple:
        return (self.ret_key, self.knr, self.variadic, tuple(p.key for p in self.params))

    def typed(self, name: str) -> str:
        """`ret name(types)`: the declaration without parameter names (what is compared)."""
        if self.knr:
            plist = ""
        elif not self.params and not self.variadic:
            plist = "void"
        else:
            plist = ", ".join(p.type_text or p.text for p in self.params)
            if self.variadic:
                plist += ", ..."
        return f"{self.ret_text} {name}({plist})"

    def spelled(self, name: str) -> str:
        if self.knr:
            plist = ""
        elif not self.params and not self.variadic:
            plist = "void"
        else:
            plist = ", ".join(p.text for p in self.params)
            if self.variadic:
                plist += ", ..."
        return f"{self.ret_text} {name}({plist})"


def split_commas(text: str) -> list[str]:
    parts, depth, cur = [], 0, []
    for c in text:
        if c in "([":
            depth += 1
        elif c in ")]":
            depth -= 1
        if c == "," and depth == 0:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(c)
    last = "".join(cur)
    if last.strip() or parts:
        parts.append(last)
    return [p.strip() for p in parts]


FNPTR_PARAM = re.compile(r"^(.*?)\(\s*\*+\s*([A-Za-z_]\w*)?\s*(?:\[[^\]]*\])?\s*\)\s*\((.*)\)\s*$", re.S)


def parse_param(text: str, td: Typedefs) -> Param:
    text = " ".join(text.split())
    fn = FNPTR_PARAM.match(text)
    if fn:
        ret = type_key(TOKEN.findall(fn.group(1)), td)
        inner, inner_knr, _var = parse_params(fn.group(3), td)
        key = f"fnptr({ret};{','.join(p.key for p in inner)}{'?' if inner_knr else ''})"
        return Param(text, key, fn.group(2), text)
    if "(" in text:
        return Param(text, "fnptr?" + text.replace(" ", ""), None, text)
    toks = TOKEN.findall(text)
    array = False
    if "[" in toks:
        toks = toks[:toks.index("[")]
        array = True
    name = None
    if (len(toks) >= 2 and IDENT.fullmatch(toks[-1]) and not td.known(toks[-1])
            and toks[-2] not in TAGS):
        # the last identifier is a parameter name when a type identifier precedes it
        if any(IDENT.fullmatch(t) and t not in QUALS for t in toks[:-1]):
            name = toks[-1]
            toks = toks[:-1]
    key = type_key(toks, td) + ("*" if array else "")
    shown = " ".join(toks).replace(" *", "*") + ("*" if array else "")
    return Param(text, key, name, shown)


def parse_params(ptext: str, td: Typedefs) -> tuple[list[Param], bool, bool]:
    """(params, knr, variadic) for the text between a function's parentheses."""
    ptext = ptext.strip()
    if not ptext:
        return [], True, False
    if ptext == "void":
        return [], False, False
    out, variadic = [], False
    for piece in split_commas(ptext):
        if piece == "...":
            variadic = True
            continue
        out.append(parse_param(piece, td))
    return out, False, variadic


@dataclass
class Parsed:
    name: str
    sig: Sig
    static: bool


def parse_function(header: str, is_def: bool, td: Typedefs) -> Optional[Parsed]:
    """Parse `[extern|static] ret name(params)` + `;` (declaration) or the head of a definition."""
    s = header.strip()
    if not s or s.startswith("typedef"):
        return None
    p = s.find("(")
    if p < 0:
        return None
    head = s[:p]
    if "=" in head or "{" in head:
        return None
    toks = TOKEN.findall(head)
    if len(toks) < 2 or not IDENT.fullmatch(toks[-1]):
        return None
    name = toks[-1]
    if name in NOT_FUNCTIONS or name in td.table:
        return None
    ret_toks = [t for t in toks[:-1] if t not in STORAGE]
    static = "static" in toks[:-1]
    q = _match_close(s, p, "(", ")")
    if q < 0:
        return None
    rest = s[q + 1:].strip()
    if is_def:
        if rest:
            return None
    elif rest != ";":
        return None
    params, knr, variadic = parse_params(s[p + 1:q], td)
    ret_key = type_key(ret_toks, td) if ret_toks else "int"
    ret_text = " ".join(ret_toks).replace(" *", "*") if ret_toks else "int"
    ret_text = re.sub(r"\*(?=\w)", "* ", ret_text).replace("* *", "**")
    return Parsed(name, Sig(ret_text, ret_key, params, knr, variadic), static)


def compare(ref: Sig, other: Sig) -> tuple[list[str], list[str]]:
    """Kinds and human-readable details by which `other` differs from `ref`."""
    kinds, details = [], []
    if ref.ret_key != other.ret_key:
        kinds.append("return")
        details.append(f"return {other.ret_text} vs {ref.ret_text} ({type_diff(other.ret_key, ref.ret_key)})")
    if ref.knr != other.knr:
        kinds.append("knr")
        details.append("K&R `()` vs prototyped" if other.knr else "prototyped vs K&R `()`")
    elif not ref.knr:
        if len(ref.params) != len(other.params) or ref.variadic != other.variadic:
            kinds.append("param_count")
            details.append(f"{len(other.params)} parameters vs {len(ref.params)}")
        else:
            bad = []
            for i, (a, b) in enumerate(zip(ref.params, other.params), 1):
                if a.key != b.key:
                    bad.append(f"p{i} {b.text.strip()} vs {a.text.strip()} ({type_diff(b.key, a.key)})")
            if bad:
                kinds.append("param_types")
                details.extend(bad)
    if other.params and any(p.ghidra for p in other.params) and not any(p.ghidra for p in ref.params):
        kinds.append("ghidra_names")
        details.append("Ghidra parameter names")
    return kinds, details


# ------------------------------------------------------------------------------- symbols

class Symbols:
    """name <-> address from the config symbol maps; placeholders resolve by their hex."""

    def __init__(self, root: Path):
        self.addr_of: dict[str, str] = {}
        self.names_at: dict[str, list[str]] = defaultdict(list)
        self.func_names: set[str] = set()
        for fname in ("symbol_addrs.txt", "symbols_recovered.txt"):
            path = root / "config" / fname
            if not path.is_file():
                continue
            for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
                m = SYMBOL_LINE.match(line)
                if not m or "type:func" not in (m.group(3) or ""):
                    continue
                name, addr = m.group(1), f"{int(m.group(2), 16):08x}"
                self.func_names.add(name)
                self.addr_of.setdefault(name, addr)
                if name not in self.names_at[addr]:
                    self.names_at[addr].append(name)
        self.pragma: dict[str, str] = {}

    def resolve(self, name: str) -> Optional[str]:
        hit = self.addr_of.get(name)
        if hit:
            return hit
        m = PLACEHOLDER.match(name)
        if m:
            return m.group(1).lower()
        old = self.pragma.get(name)
        if old and old != name:
            return self.resolve(old)
        return None


# ---------------------------------------------------------------------------- the census

@dataclass
class Decl:
    name: str
    sig: Sig
    file: str
    line: int
    kind: str                 # def | decl | asm
    static: bool = False
    block_scope: bool = False
    marker: Optional[str] = None
    nonmatching: bool = False
    addr: Optional[str] = None


def is_scratch(path: Path) -> bool:
    return path.name.endswith(".match.c") or path.name.startswith(".permute_")


class Census:
    def __init__(self, root: Path = REPO, report: Optional[Path] = None):
        self.root = Path(root).resolve()
        self.symbols = Symbols(self.root)
        self.td = Typedefs()
        self.files: dict[str, str] = {}      # rel path -> latin-1 text
        self.clean: dict[str, str] = {}
        self.decls: list[Decl] = []
        self.name_files: dict[str, set[str]] = defaultdict(set)   # function name -> files naming it
        self.edges: dict[str, list[str]] = {}
        self.unit_of: dict[str, str] = {}
        self.tus: dict[str, set[str]] = {}
        self.status: dict[tuple[str, str], str] = {}
        self.warnings: list[str] = []
        self.used_at = None
        self._assigned = False
        self.typedef_files: dict[str, list[str]] = {}   # type name -> files that typedef it
        if report:
            self.load_report(report)

    # -- inputs

    def load_report(self, path: Path):
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        for r in data.get("results", []):
            addr = str(r.get("addr", "")).lower()
            # `file` is the unit that was compiled, `source` the part file holding the marker
            for key in (r.get("file", ""), r.get("source", "")):
                if key:
                    self.status[(str(key).replace("\\", "/"), addr)] = r.get("status", "?")

    def discover(self) -> list[str]:
        out = []
        for sub, pats in (("src", ("*.c",)), ("include", ("*.h",))):
            base = self.root / sub
            if not base.is_dir():
                continue
            for pat in pats:
                for p in base.rglob(pat):
                    if is_scratch(p):
                        continue
                    rel = p.relative_to(self.root).as_posix()
                    if rel.startswith(SKIP_PREFIXES):
                        continue
                    out.append(rel)
        return sorted(out)

    def read(self, rel: str) -> str:
        return (self.root / rel).read_bytes().decode("latin-1")

    # -- scanning

    def scan(self, rels: Optional[list[str]] = None, cache: Optional[Path] = None):
        """Read and tokenize every file. CACHE (a pickle) keeps the tokenizer's result per file,
        keyed by size and mtime, so a rescan after a small edit only re-tokenizes what changed."""
        import pickle
        rels = self.discover() if rels is None else rels
        parsed: dict[str, list] = {}
        old: dict = {}
        if cache and Path(cache).is_file():
            try:
                old = pickle.loads(Path(cache).read_bytes())
            except Exception:
                old = {}
        new: dict = {}
        for rel in rels:
            st = (self.root / rel).stat()
            key = (st.st_size, st.st_mtime_ns)
            text = self.read(rel)
            self.files[rel] = text
            hit = old.get(rel)
            if hit and hit[0] == key:
                clean, items, typedefs = hit[1], hit[2], hit[3]
            else:
                clean = protos.strip_trivia(text)
                items, typedefs = [], []
                for start, end, item, kind in protos.top_level_items(text, clean):
                    cl = clean[start:end]
                    if cl.lstrip().startswith("typedef"):
                        typedefs.append(cl)
                    if "(" in cl or "INCLUDE_ASM" in item:
                        items.append((start, end, kind))
            new[rel] = (key, clean, items, typedefs)
            self.clean[rel] = clean
            for cl in typedefs:
                for name in self.td.collect(cl):
                    self.typedef_files.setdefault(name, []).append(rel)
            parsed[rel] = items
            for m in PRAGMA_ALIAS.finditer(text):
                self.symbols.pragma.setdefault(m.group(1), m.group(2))
        if cache:
            Path(cache).parent.mkdir(parents=True, exist_ok=True)
            Path(cache).write_bytes(pickle.dumps(new, protocol=4))
        for rel, items in parsed.items():
            self.scan_items(rel, items)
        self.assign_addresses()   # marker-named functions must be known before the identifier scan
        self.scan_names()
        self.build_units()
        self._keys = {rel: k[0] for rel, k in new.items()}

    def stat_keys(self) -> dict:
        """{rel: (size, mtime_ns)} of every source/header the scan covers (the change detector of `refresh`)."""
        out = {}
        for rel in self.discover():
            st = (self.root / rel).stat()
            out[rel] = (st.st_size, st.st_mtime_ns)
        return out

    def refresh(self, keys: Optional[dict] = None) -> list[str]:
        """Re-read only the files that changed since the last scan/refresh (size or mtime), in place.

        For a driver that edits declarations and includes between queries: the typedef table is kept, so a
        change that adds or removes a `typedef` needs a full `scan`. Returns the files re-read."""
        now = self.stat_keys() if keys is None else keys
        before = getattr(self, "_keys", None)
        if before is None:
            self._keys = now
            return []
        changed = [r for r, k in now.items() if before.get(r) != k]
        gone = [r for r in before if r not in now]
        self._keys = now
        if not changed and not gone:
            return []
        drop = set(changed) | set(gone)
        self.decls = [d for d in self.decls if d.file not in drop]
        for files in self.name_files.values():
            files.difference_update(drop)
        for rel in gone:
            self.files.pop(rel, None)
            self.clean.pop(rel, None)
        wanted = self.symbols.func_names
        ident = re.compile(r"[A-Za-z_]\w*")
        for rel in changed:
            text = self.read(rel)
            self.files[rel] = text
            clean = protos.strip_trivia(text)
            self.clean[rel] = clean
            items = []
            for start, end, item, kind in protos.top_level_items(text, clean):
                cl = clean[start:end]
                if cl.lstrip().startswith("typedef"):
                    for name in self.td.collect(cl):
                        if rel not in self.typedef_files.setdefault(name, []):
                            self.typedef_files[name].append(rel)
                if "(" in cl or "INCLUDE_ASM" in item:
                    items.append((start, end, kind))
            self.scan_items(rel, items)
        self._assigned = False
        self.assign_addresses()
        for rel in changed:
            self._scan_names_of(rel, wanted, ident)
        self.used_at = None
        self.edges = {}
        self.unit_of = {}
        self.build_units()
        return changed

    def _scan_names_of(self, rel, wanted, ident):
        clean, text = self.clean[rel], self.files[rel]
        extra = ""
        if "define" in text:
            body_text = chr(10).join(text[a:b] for a, b in self.macro_bodies(rel))
            extra = protos.strip_trivia(body_text) if body_text else ""
        seen = set()
        for m in ident.finditer(clean + chr(10) + extra):
            w = m.group(0)
            if w not in seen and (w in wanted or PLACEHOLDER.match(w) or w in self.symbols.pragma):
                seen.add(w)
        for w in seen:
            self.name_files[w].add(rel)

    def scan_items(self, rel: str, items):
        text, clean = self.files[rel], self.clean[rel]
        newlines = [i for i, ch in enumerate(text) if ch == "\n"] if items else []

        def line_of(offset: int) -> int:
            return bisect.bisect_left(newlines, offset) + 1
        for start, end, kind in items:
            raw = text[start:end]
            cl = clean[start:end]
            lead = len(cl) - len(cl.lstrip())
            line = line_of(start + lead)
            prefix = text[start:start + lead]
            marker, nonmatching = None, False
            mk = list(MARKER.finditer(prefix))
            if mk:
                marker = mk[-1].group(1).lower()
                nonmatching = "NONMATCHING" in mk[-1].group(2)
            asm = INCLUDE_ASM.search(raw)
            if asm and kind == "stmt" and cl.lstrip().startswith("INCLUDE_ASM"):
                self.decls.append(Decl(asm.group(1), Sig("", "", [], True), rel, line, "asm",
                                       marker=marker, nonmatching=nonmatching))
                continue
            is_def = kind == "block"
            header = cl
            if is_def:
                brace = cl.find("{")
                if brace < 0:
                    continue
                header = cl[:brace]
            parsed = parse_function(header, is_def, self.td)
            if parsed:
                self.decls.append(Decl(parsed.name, parsed.sig, rel, line,
                                       "def" if is_def else "decl", static=parsed.static,
                                       marker=marker if is_def else None,
                                       nonmatching=nonmatching and is_def))
            if is_def and "extern" in cl:
                body = cl[cl.find("{"):]
                for m in EXTERN_STMT.finditer(body):
                    inner = parse_function("extern" + m.group(1) + ";", False, self.td)
                    if inner:
                        bline = line_of(start + cl.find("{") + m.start())
                        self.decls.append(Decl(inner.name, inner.sig, rel, bline, "decl",
                                               static=False, block_scope=True))

    def macro_bodies(self, rel: str) -> list[tuple[int, int]]:
        """[(start, end)] of every #define body (backslash continuations included) in a file.

        The tokenizer blanks preprocessor lines, so a function called only inside a macro is
        invisible to the identifier scan and to the tools that rename call sites."""
        text = self.files[rel]
        spans = []
        for m in re.finditer(r"^[ \t]*#[ \t]*define[ \t]+\w+", text, re.M):
            end = m.end()
            while True:
                nl = text.find("\n", end)
                if nl < 0:
                    end = len(text)
                    break
                if text[end:nl].rstrip("\r").endswith(chr(92)):
                    end = nl + 1
                    continue
                end = nl
                break
            spans.append((m.end(), end))
        return spans

    def scan_names(self):
        """Every identifier that is a function symbol, per file (calls, address-taking, decls)."""
        wanted = self.symbols.func_names
        ident = re.compile(r"[A-Za-z_]\w*")
        for rel, clean in self.clean.items():
            seen = set()
            text = self.files[rel]
            extra = ""
            if "define" in text:
                # macro bodies, comments blanked the way the tokenizer does
                body_text = "\n".join(text[a:b] for a, b in self.macro_bodies(rel))
                extra = protos.strip_trivia(body_text) if body_text else ""
            for m in ident.finditer(clean + "\n" + extra):
                w = m.group(0)
                if w in seen:
                    continue
                if w in wanted or PLACEHOLDER.match(w) or w in self.symbols.pragma:
                    seen.add(w)
            for w in seen:
                self.name_files[w].add(rel)

    # -- units

    def build_units(self):
        known = set(self.files)
        for rel, text in self.files.items():
            out = []
            for m in INCLUDE_RE.finditer(text):
                name = m.group(1).replace(chr(92), "/")
                # mwcc searches only -Iinclude for quoted includes (not the includer's directory:
                # measured with a same-directory include, "the file cannot be opened")
                r = posixpath.normpath(posixpath.join("include", name))
                if r in known:
                    out.append(r)
            self.edges[rel] = out
        parts = {t for rel, outs in self.edges.items() for t in outs if t.endswith(".c")}
        units = [r for r in self.files if r.endswith(".c") and r not in parts]
        memo: dict[str, frozenset] = {}

        def reach(f: str, stack=()) -> frozenset:
            if f in memo:
                return memo[f]
            if f in stack:
                return frozenset()
            acc = {f}
            for t in self.edges.get(f, ()):
                acc |= reach(t, stack + (f,))
            memo[f] = frozenset(acc)
            return memo[f]

        tus: dict[str, set[str]] = defaultdict(set)
        for u in units:
            for f in reach(u):
                tus[f].add(u)
        self.tus = dict(tus)
        for f in self.files:
            if f.endswith(".c"):
                owners = self.tus.get(f)
                self.unit_of[f] = sorted(owners)[0] if owners else f

    # -- grouping

    def is_vendor_file(self, rel: str) -> bool:
        return rel.startswith(VENDOR_PREFIXES) or rel in VENDOR_FILES

    def assign_addresses(self):
        if self._assigned:
            return
        self._assigned = True
        defined_names = {d.name for d in self.decls if d.kind in ("def", "asm")}
        static_names = {d.name for d in self.decls if d.static and d.kind == "def"}
        # a function whose marker names its address is that address under its own name, even
        # when the config symbol maps only know a placeholder for it
        for d in self.decls:
            if d.marker and d.kind in ("def", "asm") and not d.static and not self.symbols.resolve(d.name):
                self.symbols.addr_of[d.name] = d.marker
                self.symbols.names_at[d.marker].append(d.name)
                self.symbols.func_names.add(d.name)
        for d in self.decls:
            addr = self.symbols.resolve(d.name)
            if d.marker:
                if addr and addr != d.marker:
                    self.warnings.append(
                        f"{d.file}:{d.line}: `{d.name}` resolves to {addr} but its marker says {d.marker}")
                addr = d.marker
            d.addr = addr
        # a typed alias (`datGetMaxHp_y2`) is declared, never defined, and not in the symbol maps
        for d in self.decls:
            if d.addr or d.name in defined_names or d.name in static_names:
                continue
            m = ALIAS_SUFFIX.match(d.name)
            if m:
                base = self.symbols.resolve(m.group(1))
                if base:
                    d.addr = base
                    self.symbols.pragma.setdefault(d.name, m.group(1))
                    self.name_files[d.name] |= {d.file}

    def canonical_name(self, decls: list[Decl], names: list[str]) -> str:
        for d in decls:
            if d.kind in ("def", "asm"):
                return d.name
        real = [n for n in names if not PLACEHOLDER.match(n)]
        counts = Counter(d.name for d in decls)
        pool = real or names
        return sorted(pool, key=lambda n: (-counts.get(n, 0), n))[0]

    def entry_for(self, addr: str, decls: list[Decl]) -> dict:
        if self.used_at is None:
            self.used_at = defaultdict(set)
            for n, files in self.name_files.items():
                a = self.symbols.resolve(n)
                if a and files:
                    self.used_at[a].add(n)
        defs = [d for d in decls if d.kind == "def" and not d.block_scope]
        defs.sort(key=lambda d: (d.static, d.file.endswith(".h"), d.file, d.line))
        asm = [d for d in decls if d.kind == "asm"]
        plain = [d for d in decls if d.kind == "decl"]
        ref_decl, ref_source = None, None
        if defs:
            ref_decl, ref_source = defs[0], "definition"
        elif plain:
            # no definition: a prototype over a K&R `f()` (which says nothing about the parameters),
            # a header's over a .c file's extern (the header is where the one prototype belongs), then
            # the one the most TUs see
            weight: Counter = Counter()
            in_header: dict = {}
            for d in plain:
                weight[d.sig.key()] += len(self.tus.get(d.file, ())) or 1
                in_header[d.sig.key()] = in_header.get(d.sig.key(), False) or d.file.endswith(".h")
            best = max(weight, key=lambda k: (not k[1], in_header[k], weight[k]))
            ref_decl = next(d for d in plain if d.sig.key() == best)
            ref_source = "most TUs"
        if defs:
            vendor = self.is_vendor_file(defs[0].file)
        elif asm:
            vendor = self.is_vendor_file(asm[0].file)
        else:
            vendor = bool(SDK_NAME.match(self.canonical_name(decls, sorted({d.name for d in decls})))
                          or SDK_EXACT.match(self.canonical_name(decls, sorted({d.name for d in decls})))) or (
                bool(plain) and all(self.is_vendor_file(d.file) for d in plain))

        def use_files(n):
            # a first-party function named only by a vendor file (`extern code FUN_x;`) is not a
            # second spelling in first-party code
            fs = self.name_files.get(n, ())
            return fs if vendor else [f for f in fs if not self.is_vendor_file(f)]

        names_in_decls = sorted({d.name for d in decls})
        config_names = list(self.symbols.names_at.get(addr, []))
        used_names = set(names_in_decls)
        for n in config_names:
            if use_files(n):
                used_names.add(n)
        used_names |= {n for n in self.used_at.get(addr, set()) if use_files(n)}
        canon = self.canonical_name(decls, sorted(used_names))
        name_units: dict[str, set[str]] = {}
        for n in sorted(used_names):
            us: set[str] = set()
            for f in use_files(n):
                us |= self.tus.get(f, {f} if f.endswith(".c") else set())
            for d in decls:
                if d.name == n:
                    us |= self.tus.get(d.file, {d.file} if d.file.endswith(".c") else set())
            name_units[n] = us
        groups: dict[tuple, dict] = {}
        conflict_units: set[str] = set()
        cosmetic_units: set[str] = set()
        kinds_all: set[str] = set()
        for d in sorted(decls, key=lambda x: (x.file, x.line)):
            if d.kind == "asm":
                continue
            if d is ref_decl:
                kind_list, detail = [], []
            else:
                kind_list, detail = compare(ref_decl.sig, d.sig) if ref_decl else ([], [])
            gkey = (d.sig.key(), d.name if d.name != canon else "", d.kind == "def")
            g = groups.setdefault(gkey, dict(
                proto=d.sig.spelled(d.name), typed=d.sig.typed(d.name), kinds=kind_list, details=detail,
                definition=d.kind == "def", files=[], units=set(), block_scope=False,
                name=d.name))
            g["files"].append(f"{d.file}:{d.line}")
            if d.block_scope:
                g["block_scope"] = True
            us = self.tus.get(d.file, {d.file} if d.file.endswith(".c") else set())
            g["units"] |= us
            for k in kind_list:
                if k in TYPE_KINDS:
                    conflict_units |= us
                elif k == "ghidra_names":
                    cosmetic_units |= us
            kinds_all |= set(kind_list)
        if len(used_names) >= 2:
            kinds_all.add("names")
            for n, us in name_units.items():
                if n != canon:
                    conflict_units |= us
        asm_only = bool(asm) and not defs
        definition = None
        if defs:
            d = defs[0]
            definition = dict(file=d.file, line=d.line, name=d.name, proto=d.sig.spelled(d.name),
                              status=self.status.get((d.file, addr), "?"), static=d.static,
                              nonmatching=d.nonmatching)
        elif asm:
            d = asm[0]
            definition = dict(file=d.file, line=d.line, name=d.name, proto=None,
                              status=self.status.get((d.file, addr), "NONMATCHING"), static=False,
                              nonmatching=True)
        decl_list = []
        for g in groups.values():
            g = dict(g)
            g["units"] = sorted(g["units"])
            decl_list.append(g)
        decl_list.sort(key=lambda g: (not g["definition"], g["kinds"] != [], g["proto"]))
        return dict(
            addr=addr, name=canon, vendor=vendor, asm_only=asm_only,
            definition=definition,
            reference=dict(proto=ref_decl.sig.spelled(ref_decl.name) if ref_decl else None,
                           source=ref_source),
            names=sorted(used_names), config_names=config_names,
            name_units={n: sorted(us) for n, us in name_units.items()} if len(used_names) >= 2 else {},
            kinds=[k for k in KIND_ORDER if k in kinds_all],
            n_declarations=len(plain), n_distinct=len(decl_list),
            conflicting_units=sorted(conflict_units), n_conflicting_units=len(conflict_units),
            cosmetic_units=sorted(cosmetic_units - conflict_units),
            declarations=decl_list)

    def build(self) -> dict:
        self.assign_addresses()
        by_addr: dict[str, list[Decl]] = defaultdict(list)
        by_name: dict[str, list[Decl]] = defaultdict(list)
        static_names = {d.name for d in self.decls if d.static}
        for d in self.decls:
            if d.addr:
                by_addr[d.addr].append(d)
            elif d.name not in static_names and d.kind != "asm":
                by_name[d.name].append(d)
        entries = [self.entry_for(a, ds) for a, ds in sorted(by_addr.items())]
        unresolved = []
        for name, ds in sorted(by_name.items()):
            if len({d.sig.key() for d in ds}) > 1:
                e = self.entry_for("name:" + name, ds)
                if e["kinds"]:
                    unresolved.append(e)
        first = [e for e in entries if not e["vendor"]]
        vend = [e for e in entries if e["vendor"]]

        def conflicted(e):
            return e["n_conflicting_units"] > 0

        def order(e):
            return (-e["n_conflicting_units"], -e["n_distinct"], e["addr"])

        first_c = sorted([e for e in first if conflicted(e)], key=order)
        vend_c = sorted([e for e in vend if conflicted(e)], key=order)
        cosmetic = sorted([e for e in first if not conflicted(e) and "ghidra_names" in e["kinds"]],
                          key=lambda e: e["addr"])
        kind_counts = Counter(k for e in first_c for k in e["kinds"] if k != "ghidra_names")

        def totals(es, all_es):
            return dict(
                addresses=len(all_es),
                with_declarations=sum(1 for e in all_es if e["n_declarations"]),
                conflicting_addresses=len(es),
                conflicting_unit_sum=sum(e["n_conflicting_units"] for e in es),
                declaration_sites=sum(e["n_declarations"] for e in all_es))

        return dict(
            meta=dict(root=str(self.root), files=len(self.files),
                      report="loaded" if self.status else "none",
                      declarations=len(self.decls), warnings=self.warnings),
            totals=dict(first_party=totals(first_c, first), vendor=totals(vend_c, vend),
                        kinds=dict(kind_counts), cosmetic_only=len(cosmetic),
                        unresolved_name_conflicts=len(unresolved)),
            conflicts=first_c, cosmetic=[dict(addr=e["addr"], name=e["name"],
                                              cosmetic_units=e["cosmetic_units"]) for e in cosmetic],
            vendor=vend_c, unresolved=unresolved,
            clean=[e["addr"] for e in first if not conflicted(e) and "ghidra_names" not in e["kinds"]
                   and e["n_declarations"]])


# ----------------------------------------------------------------------------------- output

def newest_report(root: Path) -> Optional[Path]:
    build = root / "build"
    cands = []
    for p in build.glob("merged*.json"):
        m = re.search(r"(\d+)", p.stem)
        cands.append((int(m.group(1)) if m else -1, p))
    if cands:
        return max(cands)[1]
    for name in ("full.json", "baseline_full.json", "verify_report.json"):
        if (build / name).is_file():
            return build / name
    return None


def short(path: str) -> str:
    return path.replace("src/", "", 1) if path.startswith("src/") else path


def format_entry(e: dict) -> str:
    d = e["definition"]
    lines = [f"{e['addr']} {e['name']}  [{', '.join(e['kinds']) or '-'}]  "
             f"{e['n_conflicting_units']} conflicting unit(s), {e['n_declarations']} declaration(s)"]
    if d:
        lines.append(f"  definition {d['status']:<12} {short(d['file'])}:{d['line']}  "
                     f"{d['proto'] or 'INCLUDE_ASM (asm only)'}")
    else:
        lines.append(f"  no definition; reference = {e['reference']['source']}: {e['reference']['proto']}")
    if e["names"] and len(e["names"]) > 1:
        lines.append(f"  names in use: {', '.join(e['names'])}")
    for g in e["declarations"]:
        mark = "def " if g["definition"] else "    "
        kinds = ",".join(g["kinds"]) or "ok"
        loc = ", ".join(short(f) for f in g["files"][:3]) + (" ..." if len(g["files"]) > 3 else "")
        lines.append(f"  {mark}[{kinds}] {g['proto']}   x{len(g['files'])}  {loc}")
        for det in g["details"]:
            lines.append(f"        - {det}")
    return "\n".join(lines)


def print_summary(data: dict, top: int, vendor: bool, kind: Optional[str], out=sys.stdout):
    t = data["totals"]
    fp, vd = t["first_party"], t["vendor"]
    print(f"decl census: {data['meta']['files']} files, {data['meta']['declarations']} declarations "
          f"(status report: {data['meta']['report']})", file=out)
    print(f"first party: {fp['addresses']} addresses, {fp['conflicting_addresses']} with a conflict "
          f"({fp['conflicting_unit_sum']} conflicting unit-sites); {t['cosmetic_only']} only cosmetic "
          f"(Ghidra parameter names)", file=out)
    print("  by kind: " + ", ".join(f"{k} {v}" for k, v in sorted(t["kinds"].items(), key=lambda kv: -kv[1])),
          file=out)
    print(f"vendor     : {vd['addresses']} addresses, {vd['conflicting_addresses']} with a conflict "
          f"({vd['conflicting_unit_sum']} unit-sites); unresolved-name conflicts: "
          f"{t['unresolved_name_conflicts']}", file=out)
    rows = [e for e in data["conflicts"] if kind is None or kind in e["kinds"]]
    print(f"\nfirst-party conflicts by conflicting TUs (top {min(top, len(rows))} of {len(rows)}):", file=out)
    print(f"{'addr':<9}{'TUs':>4}{'decl':>5}  {'status':<12}{'name':<34}kinds", file=out)
    for e in rows[:top]:
        st = (e["definition"] or {}).get("status", "asm" if e["asm_only"] else "-")
        print(f"{e['addr']:<9}{e['n_conflicting_units']:>4}{e['n_distinct']:>5}  {st:<12}"
              f"{e['name'][:33]:<34}{','.join(k for k in e['kinds'] if k != 'ghidra_names')}", file=out)
    if vendor:
        print(f"\nvendor conflicts (top {min(top, len(data['vendor']))} of {len(data['vendor'])}):", file=out)
        for e in data["vendor"][:top]:
            print(f"{e['addr']:<9}{e['n_conflicting_units']:>4}{e['n_distinct']:>5}  "
                  f"{e['name'][:33]:<34}{','.join(e['kinds'])}", file=out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", type=Path, default=REPO)
    ap.add_argument("--report", type=Path, help="verify.py/merged JSON for MATCH status "
                                                "(default: newest build/merged*.json, else build/full.json)")
    ap.add_argument("--json", type=Path, default=None, help="output (default build/decl_census.json)")
    ap.add_argument("--top", type=int, default=40)
    ap.add_argument("--vendor", action="store_true", help="also list the vendor section")
    ap.add_argument("--function", help="print every declaration of this name or address")
    ap.add_argument("--kind", choices=("return", "param_count", "param_types", "knr", "names"))
    ap.add_argument("--file", help="only functions with a declaration or definition in this file "
                                   "(repo-relative path, or a suffix of one)")
    ap.add_argument("--no-json", action="store_true")
    args = ap.parse_args(argv)
    root = args.root.resolve()
    report = args.report or newest_report(root)
    census = Census(root, report)
    census.scan(cache=root / "build" / ".decl_census_cache.pkl")
    data = census.build()
    if not args.no_json:
        out = args.json or (root / "build" / "decl_census.json")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(data, indent=1), encoding="utf-8")
    if args.function:
        key = args.function.lower().replace("0x", "")
        hits = [e for e in data["conflicts"] + data["vendor"]
                if e["name"] == args.function or key == e["addr"] or args.function in e["names"]]
        if not hits:   # not conflicting: still show it
            census.assign_addresses()
            addr = census.symbols.resolve(args.function) or key
            ds = [d for d in census.decls if d.addr == addr]
            if ds:
                hits = [census.entry_for(addr, ds)]
        for e in hits:
            print(format_entry(e))
        if not hits:
            print(f"no declaration of {args.function} found")
        return 0
    if args.file:
        want = args.file.replace("\\", "/")
        data = dict(data, conflicts=[
            e for e in data["conflicts"]
            if any(f.split(":")[0].endswith(want) for g in e["declarations"] for f in g["files"])])
    print_summary(data, args.top, args.vendor, args.kind)
    return 0


if __name__ == "__main__":
    sys.exit(main())
