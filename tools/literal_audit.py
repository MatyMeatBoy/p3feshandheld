#!/usr/bin/env python3
"""Literal-content audit: the data a MATCH function reads is retail's data.

`tools/verify.py` masks every relocated instruction field when it compares a function with
retail: the `lui`/`addiu` pair, the gp-relative offset, the pooled-float load. That is right
for the code, but it means a function whose own object defines the literal it loads (a string,
a float, a `static` table, an initialised global) reports MATCH whatever those bytes are. The
`ninja` checksum cannot see it either: the link takes the data from retail.

This tool closes the gap. For every MATCH row of a verify report it

  1. recompiles the row's unit exactly as verify.py does (tools/toolchain.py),
  2. finds each relocation of the function whose target symbol is *defined in that object*,
     in an allocated, non-executable section with file bytes (`@N` strings, `.lit4` floats,
     `static` data, initialised globals, a section symbol plus an addend),
  3. computes the retail address the retail instruction reaches: `_gp` plus the immediate for
     GPREL16 and LITERAL, `(hi << 16) + lo` for a HI16/LO16 pair; the symbol's own start is
     that address minus the relocation addend (the in-place immediate of our object),
  4. reads the symbol's bytes from the compiled object and the same number of bytes from the
     retail ELF at that address, and compares them.

A word of the literal that carries a relocation of its own (a pointer in a table) is an
address and is skipped in the byte comparison. It is followed instead: a pointer to another
literal of the same object is resolved through retail's word, and that literal is compared
too, so a wrong string in a message table is found through the table that names it. A pointer
to code is left to verify.py (`compare_owned_data_relocations`).

    python tools/literal_audit.py --report build/verify.json [--gate]
        [--first-party] [--file SUBSTR] [--jobs N] [--list] [--json OUT]

Findings read

    <file> <function> @<addr>: literal <symbol> differs at +<off> (ours ... retail ...)

`--gate` exits 1 when any MATCH function has a finding, a unit failed to compile, or the
report no longer describes the source tree (a function's relocations differ from a fresh
compile: re-run `python tools/verify.py --json ...`).  Without `--gate` the findings are
printed and the exit code is 0.

Unmarked literals (`--unmarked`)
--------------------------------
The audit above reaches only data a MATCH row relocates to. A string in a `static` helper or a
context function with no verify row, or a table no MATCH function reads, never meets it, and the
link takes all of that data from retail. `--unmarked` closes the other half: it compiles every
unit of the report and requires that every NUL-terminated printable string the object defines
(an `@N` string, a `static const char[]`, a message table's text; relocated words are skipped)
exists in retail's loadable image (a suffix-merged tail counts: the bytes `string\0` are searched
anywhere in the segments). A string that does not is a literal the source invented or kept from
another build (a Persona 4 error message in a CRI unit), and is reported as

    <unit> <section>+<offset> <symbol>: string "..." is not in the retail image

`--gate` fails on any such string that config/literal_unmarked_allowlist.txt does not list
(`unit | python-escaped string | reason`; the list may only shrink, and a line that no longer
matches fails the gate). `ninja literals` runs both modes.

How a literal's extent is found: a symbol with a size is that many bytes from its value; a
section symbol (ee-gcc objects name `.rodata` + addend) selects the sized symbol covering the
addend, or, for anonymous data, the NUL-terminated string at that offset, or else the bytes up
to the next symbol or the end of the section. Only PROGBITS data is compared: `.bss`/`.sbss`
have no initialiser to be wrong.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import struct
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TOOLS = REPO / "tools"
sys.path.insert(0, str(TOOLS))

import verify as V  # noqa: E402  object parsing, retail ELF, _gp, per-unit compile
import reloc_audit as RA  # noqa: E402  third-party classification
from mips_reloc import hi_lo_groups  # noqa: E402

R_MIPS_32, R_MIPS_HI16, R_MIPS_LO16, R_MIPS_GPREL16, R_MIPS_LITERAL = 2, 5, 6, 7, 8
R_MIPS_26 = 4
# relocation types that load or build the address of a literal from code
CODE_DATA_RELOCS = (R_MIPS_HI16, R_MIPS_LO16, R_MIPS_GPREL16, R_MIPS_LITERAL)
# bytes a relocation overwrites in a data section (16-bit forms and 32-bit forms)
RELOC_BYTES_16 = (1, R_MIPS_HI16, R_MIPS_LO16, R_MIPS_GPREL16, R_MIPS_LITERAL)
STT_SECTION, STT_FILE, STT_FUNC = 3, 4, 2
SHN_RESERVED = 0xFF00
SHF_ALLOC, SHF_EXECINSTR = 0x2, 0x4
SHT_PROGBITS, SHT_NOBITS = 1, 8
MAX_FOLLOW_DEPTH = 8


def s16(value):
    value &= 0xFFFF
    return value - 0x10000 if value & 0x8000 else value


def s32(value):
    value &= 0xFFFFFFFF
    return value - 0x100000000 if value & 0x80000000 else value


# ------------------------------------------------------------------ literals


class Literal:
    """A run of bytes the compiled object defines: one symbol, or an anonymous string/table.

    `start`/`end` are offsets into the section's own bytes; `name` is what a report prints."""

    __slots__ = ("shndx", "start", "end", "name", "section_name")

    def __init__(self, shndx, start, end, name, section_name):
        self.shndx, self.start, self.end = shndx, start, end
        self.name, self.section_name = name, section_name

    @property
    def size(self):
        return self.end - self.start

    @property
    def key(self):
        return (self.shndx, self.start, self.end)

    def __repr__(self):
        return f"Literal({self.name!r}, sec={self.shndx}, {self.start:#x}..{self.end:#x})"


def sections_by_index(obj):
    """{section index: header}. The index is the position in the section header table; a
    fixture object may number its list differently, so the table is keyed by `idx`."""
    return {s["idx"]: s for s in obj.sh}


def is_literal_section(section):
    """Allocated, non-executable section with file bytes: where the compiler put data."""
    flags = section.get("flags", 0)
    return (section.get("type") == SHT_PROGBITS and section.get("size", 0) > 0
            and bool(flags & SHF_ALLOC) and not flags & SHF_EXECINSTR)


def section_bytes(obj, section):
    start = section["offset"]
    return obj.data[start:start + section["size"]]


def record_of(obj, rel):
    """The symbol record a relocation names (the ObjectFile's own, or found by name)."""
    record = rel.get("symbol_record")
    if record:
        return record
    name = rel.get("symbol")
    if not name:
        return {}
    return next((s for s in obj.symbols if s.get("name") == name), {})


def symbol_kind(record):
    """ELF symbol type (the low nibble of st_info) of a record."""
    if "sym_type" in record:
        return record["sym_type"]
    return record.get("info", 0) & 0xF


def _printable_string_end(raw, start):
    """End (past the NUL) of the printable, NUL-terminated string at `start`, else None."""
    end = raw.find(b"\0", start)
    if end <= start:
        return None
    body = raw[start:end]
    if all(0x20 <= b < 0x7F or b in (9, 10, 13) or b >= 0x80 for b in body):
        return end + 1
    return None


def data_symbols(obj, shndx):
    """Named, defined, non-section symbols placed in section `shndx`, by value."""
    out = []
    for symbol in obj.symbols:
        if symbol.get("shndx") != shndx or not symbol.get("name"):
            continue
        if symbol_kind(symbol) in (STT_SECTION, STT_FILE):
            continue
        out.append(symbol)
    return sorted(out, key=lambda s: (s.get("value", 0), s.get("size", 0)))


def code_reloc_addends(body, rels):
    """(relocation, addend) for the data references of one code section: the addend is the in-place
    immediate of ours (GPREL16/LITERAL), or `(%hi << 16) + %lo` of a pair, as in function_references."""
    hi_offsets = _hi_offsets_by_lo(body, rels)
    for rel in rels:
        rtype = rel["r_type"]
        if rtype == R_MIPS_HI16 or rtype not in CODE_DATA_RELOCS:
            continue
        word = _word(body, rel["offset"])
        if word is None:
            continue
        imm = word & 0xFFFF
        if rtype == R_MIPS_LO16:
            hi_offset = hi_offsets.get(rel["offset"])
            if hi_offset is not None:
                hi = _word(body, hi_offset) & 0xFFFF
                yield rel, s32((hi << 16) + s16(imm))
        else:
            yield rel, s16(imm)


def referenced_offsets(obj):
    """{section index: set of offsets} that some relocation of the object points at through a section
    symbol (`.rodata` + addend, as ee-gcc writes it), from code and from pointer words in data. The
    offsets bound anonymous literals: a string or a double ends where the next referenced one starts."""
    cached = getattr(obj, "_literal_refs", None)
    if cached is not None:
        return cached
    sections = sections_by_index(obj)
    found = {}
    for relsec in obj.sh:
        if relsec.get("type") != 9:
            continue
        target = sections.get(relsec.get("info"))
        if target is None or target.get("type") == SHT_NOBITS:
            continue
        records = obj.section_reloc_records(relsec["info"])
        raw = section_bytes(obj, target)
        if target.get("flags", 0) & SHF_EXECINSTR:
            pairs = list(code_reloc_addends(raw, records))
        else:
            pairs = [(rel, s32(struct.unpack_from("<I", raw, rel["offset"])[0])) for rel in records
                     if rel["r_type"] == R_MIPS_32 and rel["offset"] + 4 <= len(raw)]
        for rel, addend in pairs:
            record = record_of(obj, rel)
            if symbol_kind(record) == STT_SECTION and record.get("shndx", 0):
                found.setdefault(record["shndx"], set()).add(addend)
    obj._literal_refs = found
    return found


def next_boundary(obj, section, shndx, after):
    """Offset of the first symbol start or referenced offset above `after`, else the section end."""
    above = [s["value"] for s in data_symbols(obj, shndx) if s.get("value", 0) > after]
    above += [o for o in referenced_offsets(obj).get(shndx, ()) if o > after]
    return min(above + [section["size"]])


def literal_extent(obj, section, shndx, offset):
    """(start, end) of the literal that starts at `offset` and has no sized symbol: its NUL-terminated
    string, or the bytes up to the next symbol or referenced offset, whichever comes first (a double
    followed by a string is two literals), else the section end."""
    raw = section_bytes(obj, section)
    end = next_boundary(obj, section, shndx, offset)
    string_end = _printable_string_end(raw, offset)
    if string_end is not None:
        end = min(end, string_end)
    return offset, max(end, offset + 1)


def literal_for(obj, record, addend):
    """-> (Literal, target_offset) for a relocation against `record` with in-place `addend`,
    or (None, reason). `target_offset` is the section offset the relocation points at.

    None reasons: "undefined" (external symbol), "bss" (no file bytes), "code", "absolute"."""
    shndx = record.get("shndx", 0)
    if shndx == 0:
        return None, "undefined"
    if shndx >= SHN_RESERVED:
        return None, "absolute"
    sections = sections_by_index(obj)
    section = sections.get(shndx)
    if section is None:
        return None, "absolute"
    if section.get("type") == SHT_NOBITS:
        return None, "bss"
    if not is_literal_section(section):
        return None, "code"
    kind = symbol_kind(record)
    if kind == STT_SECTION:
        target = addend
        if not 0 <= target < section["size"]:
            return None, "outside"
        for symbol in data_symbols(obj, shndx):
            value, size = symbol.get("value", 0), symbol.get("size", 0)
            if size and value <= target < value + size:
                return Literal(shndx, value, value + size, symbol["name"], section["name"]), target
        start, end = literal_extent(obj, section, shndx, target)
        return Literal(shndx, start, end, f"{section['name']}+{start:#x}", section["name"]), target
    value, size = record.get("value", 0), record.get("size", 0)
    if value >= section["size"]:
        return None, "outside"
    if size:
        end = value + size
    else:
        _start, end = literal_extent(obj, section, shndx, value)
    end = min(end, section["size"])
    name = record.get("name") or f"{section['name']}+{value:#x}"
    return Literal(shndx, value, end, name, section["name"]), value + addend


# ------------------------------------------------------------ the references


class Reference:
    """One relocation of a function that points at a literal, with retail's address."""

    __slots__ = ("offset", "r_type", "symbol", "literal", "target", "retail_addr", "retail_start")

    def __init__(self, offset, r_type, symbol, literal, target, retail_addr):
        self.offset, self.r_type, self.symbol = offset, r_type, symbol
        self.literal, self.target, self.retail_addr = literal, target, retail_addr
        # our section offset `target` is at `retail_addr`, so the literal starts here in retail
        self.retail_start = (retail_addr - (target - literal.start)) & 0xFFFFFFFF


def _word(buf, offset):
    base = offset & ~3
    if base + 4 > len(buf):
        return None
    return struct.unpack_from("<I", buf, base)[0]


def _hi_offsets_by_lo(body, rels):
    offsets = {}
    for highs, lo in hi_lo_groups(rels):
        low = _word(body, lo["offset"])
        if low is None:
            continue
        # Two HI16s may share a low addend. A literal load has only one base
        # register, so prefer the LUI that supplies it when both are present.
        base = (low >> 21) & 31
        fallback = None
        for hi in reversed(highs):
            offset = hi["offset"]
            word = _word(body, offset)
            if word is None:
                continue
            if fallback is None:
                fallback = offset
            if ((word >> 16) & 31) == base:
                offsets[lo["offset"]] = offset
                break
        else:
            if fallback is not None:
                offsets[lo["offset"]] = fallback
    return offsets


def function_references(obj, body, rels, retail_window, gp):
    """-> (references, skipped): the data references of one function and what could not be placed.

    `body` is our function's bytes and `retail_window` retail's at the same address (equal up to
    relocation fields for a MATCH function). A relocation's retail address needs both: the
    in-place immediate of ours is the addend, the immediate of retail's is the target address
    (relative to `_gp`, or the high/low halves of an absolute address)."""
    refs, skipped = [], []
    hi_offsets = _hi_offsets_by_lo(body, rels)
    for rel in rels:
        rtype, offset = rel["r_type"], rel["offset"]
        if rtype == R_MIPS_HI16 or rtype not in CODE_DATA_RELOCS:
            continue
        ours, theirs = _word(body, offset), _word(retail_window, offset)
        if ours is None or theirs is None:
            skipped.append((offset, rel.get("symbol"), "outside the function window"))
            continue
        ours, theirs = ours & 0xFFFF, theirs & 0xFFFF
        if rtype == R_MIPS_LO16:
            hi_offset = hi_offsets.get(offset)
            if hi_offset is None:
                skipped.append((offset, rel.get("symbol"), "%lo without a %hi of the same symbol"))
                continue
            our_hi, retail_hi = _word(body, hi_offset), _word(retail_window, hi_offset)
            if retail_hi is None:
                skipped.append((offset, rel.get("symbol"), "%hi outside the function window"))
                continue
            addend = s32(((our_hi & 0xFFFF) << 16) + s16(ours))
            retail_addr = (((retail_hi & 0xFFFF) << 16) + s16(theirs)) & 0xFFFFFFFF
        else:  # GPREL16 / LITERAL: _gp plus a signed 16-bit offset
            if gp is None:
                skipped.append((offset, rel.get("symbol"), "no _gp"))
                continue
            addend = s16(ours)
            retail_addr = (gp + s16(theirs)) & 0xFFFFFFFF
        record = record_of(obj, rel)
        literal, target = literal_for(obj, record, addend)
        if literal is None:
            continue  # an external symbol, bss or code: not a literal this object defines
        refs.append(Reference(offset, rtype, rel.get("symbol") or record.get("name"),
                              literal, target, retail_addr))
    return refs, skipped


# ---------------------------------------------------------------- comparison


def relocated_bytes(obj, shndx, cache):
    """Offsets in section `shndx` that a relocation of its own overwrites (an address, not data)."""
    if shndx not in cache:
        mask = set()
        for rel in obj.section_reloc_records(shndx):
            width = 2 if rel["r_type"] in RELOC_BYTES_16 else 4
            mask.update(range(rel["offset"], rel["offset"] + width))
        cache[shndx] = mask
    return cache[shndx]


def is_text(data):
    """True when `data` up to its first NUL is a non-empty printable string (bytes >= 0x80 allowed:
    the game's own text is Shift-JIS or EUC-JP)."""
    nul = data.find(b"\0")
    text = data if nul < 0 else data[:nul]
    return bool(text) and all(0x20 <= b < 0x7F or b in (9, 10, 13) or b >= 0x80 for b in text)


ESCAPES = {0x5C: "\\\\", 0x22: '\\"', 10: "\\n", 9: "\\t", 13: "\\r"}


def _escape(text):
    return "".join(ESCAPES.get(b) or (chr(b) if 0x20 <= b < 0x7F else f"\\x{b:02x}") for b in text)


def render(data, focus=0, width=48):
    """A short, unambiguous rendering of literal bytes around byte `focus`: a quoted, escaped string
    when the data reads as text, else hex."""
    if is_text(data):
        nul = data.find(b"\0")
        text = data if nul < 0 else data[:nul]
        lo = 0
        if len(text) > width:
            lo = max(0, min(focus - width // 3, len(text) - width))
        shown = _escape(text[lo:lo + width])
        return '"' + ("..." if lo else "") + shown + ("..." if lo + width < len(text) else "") + '"'
    lo = max(0, focus - 4)
    chunk = data[lo:lo + 16]
    return f"0x{chunk.hex()}" + (f"@+{lo:#x}" if lo else "") + ("..." if lo + 16 < len(data) else "")


def compare_literal(obj, literal, retail_start, retail, mask_cache):
    """Compare `literal` with retail's bytes at `retail_start`, ignoring relocated words.

    -> None when they agree, else a dict: offset (first difference, literal-relative), count,
    ours/retail (bytes of the literal, for display) or `unmapped` when retail has no bytes there."""
    section = sections_by_index(obj)[literal.shndx]
    ours = section_bytes(obj, section)[literal.start:literal.end]
    try:
        theirs = retail.bytes_at(retail_start, literal.size)
    except (ValueError, KeyError, IndexError):
        # an all-zero literal over memory the file does not hold is not a difference
        if not any(ours):
            return None
        return dict(offset=0, count=literal.size, unmapped=True, ours=ours, retail=b"")
    mask = relocated_bytes(obj, literal.shndx, mask_cache)
    diffs = [i for i in range(literal.size)
             if ours[i] != theirs[i] and (literal.start + i) not in mask]
    if not diffs:
        return None
    if is_text(ours):
        # retail's string may be longer than ours (a trailing space): show all of it
        for extra in (80, 16, 0):
            try:
                theirs = retail.bytes_at(retail_start, literal.size + extra)
                break
            except (ValueError, KeyError, IndexError):
                continue
    return dict(offset=diffs[0], count=len(diffs), ours=ours, retail=theirs)


def pointer_children(obj, literal, retail_start, retail):
    """The literals this one points at: for each word with an R_MIPS_32 to a literal of this object,
    (offset in literal, Literal, retail start). Targets in code or outside the object are skipped.

    Retail's word at that offset is the pointee's address; ours supplies the addend. A word whose
    retail value is not a mapped address yields a retail start of None (the pointer itself differs)."""
    section = sections_by_index(obj)[literal.shndx]
    raw = section_bytes(obj, section)
    out = []
    for rel in obj.section_reloc_records(literal.shndx):
        if rel["r_type"] != R_MIPS_32 or not literal.start <= rel["offset"] < literal.end:
            continue
        if rel["offset"] + 4 > len(raw):
            continue
        record = record_of(obj, rel)
        addend = s32(struct.unpack_from("<I", raw, rel["offset"])[0])
        child, target = literal_for(obj, record, addend)
        if child is None:
            continue
        try:
            word = struct.unpack("<I", retail.bytes_at(retail_start + rel["offset"] - literal.start, 4))[0]
        except (ValueError, KeyError, IndexError):
            word = None
        start = None if word is None else (word - (target - child.start)) & 0xFFFFFFFF
        out.append((rel["offset"] - literal.start, child, start, word))
    return out


def check_literal(obj, literal, retail_start, retail, mask_cache, seen, follow, via=None, depth=0):
    """Compare a literal and, with `follow`, every literal its pointer words name.

    -> list of finding dicts (`literal`, `offset`, `ours`, `retail`, `count`, optional `via`).
    `seen` memoises (literal, retail start) so shared strings and cyclic tables are compared once."""
    key = (literal.key, retail_start)
    if key in seen:
        return []
    seen.add(key)
    findings = []
    diff = compare_literal(obj, literal, retail_start, retail, mask_cache)
    if diff:
        diff.update(literal=literal.name, retail_start=retail_start)
        if via:
            diff["via"] = via
        findings.append(diff)
    if follow and depth < MAX_FOLLOW_DEPTH:
        for offset, child, start, word in pointer_children(obj, literal, retail_start, retail):
            name = f"{literal.name}+{offset:#x}"
            if start is None or word == 0:
                findings.append(dict(
                    literal=literal.name, offset=offset, count=1, retail_start=retail_start,
                    ours=f"pointer to {child.name}",
                    retail="no word" if word is None else "NULL", pointer=True,
                    **({"via": via} if via else {})))
                continue
            findings.extend(check_literal(obj, child, start, retail, mask_cache, seen, follow,
                                          via=(via + " > " if via else "") + name, depth=depth + 1))
    return findings


# --------------------------------------------------------------- per function


def audit_function(obj, name, addr, retail, gp, follow=True, window=None):
    """Audit one MATCH function. -> dict(findings, references, literals, skipped).

    `window` is the retail window the verifier compared (the report's), default the object size."""
    record = obj.function_record(name) if hasattr(obj, "function_record") else None
    if record is None:
        body, rels = obj.function(name)
    else:
        body, rels = record["body"], record["rels"]
    retail_window = retail.bytes_at(addr, max(window or 0, len(body)))
    # the premise of every comparison below: this compile still equals retail up to relocation fields
    V.check_literal_relocs(obj, body, rels, retail_window, retail)
    ndiff, _first = V.compare(body, rels, retail_window)
    refs, skipped = function_references(obj, body, rels, retail_window, gp)
    seen, findings, mask_cache = set(), [], {}
    for ref in refs:
        for found in check_literal(obj, ref.literal, ref.retail_start, retail, mask_cache, seen, follow):
            found.setdefault("reference", f"+{ref.offset:#x} {ref.symbol}")
            findings.append(found)
    return dict(findings=findings, references=refs, skipped=skipped, rels=rels, ndiff=ndiff)


def describe(finding):
    """`literal <sym> differs at +off (ours ... retail ...)`, the line a worker acts on."""
    via = f" via {finding['via']}" if finding.get("via") else ""
    if finding.get("pointer"):
        return (f"literal {finding['literal']} differs at +{finding['offset']:#x} "
                f"(ours {finding['ours']} retail {finding['retail']}){via}")
    ours, theirs = finding["ours"], finding["retail"]
    start = finding["offset"]
    if finding.get("unmapped"):
        return (f"literal {finding['literal']} differs at +{start:#x} "
                f"(ours {render(ours, start)} retail has no bytes at {finding['retail_start']:#x}){via}")
    return (f"literal {finding['literal']} differs at +{start:#x} "
            f"(ours {render(ours, start)} retail {render(theirs, start)}; "
            f"{finding['count']} byte(s) differ){via}")


# ------------------------------------------------- unmarked literals (--unmarked)

UNMARKED_ALLOWLIST = REPO / "config" / "literal_unmarked_allowlist.txt"
MIN_STRING = 3          # shorter printable runs are indistinguishable from table bytes
IMAGE_JOIN = b"\xff\xfe\xff\xfe"


NUMERIC_SECTION = re.compile(r"\.(lit[48]|rodata\.cst\d+|sdata2)$")


def _text_byte(b):
    return 0x20 <= b < 0x7F or b in (9, 10, 13) or b >= 0x80


def object_strings(obj, mask_cache=None):
    """[(section name, offset, symbol, bytes)]: every NUL-terminated printable run of MIN_STRING or more bytes in the
    object's data sections (allocated, non-executable, with file bytes). A byte a relocation of the section overwrites
    is an address, not text, and ends a run. `symbol` is the name of the symbol covering the offset, else the section."""
    mask_cache = {} if mask_cache is None else mask_cache
    out = []
    for section in obj.sh:
        if not is_literal_section(section) or NUMERIC_SECTION.match(section["name"]):
            continue
        shndx = section["idx"]
        raw = section_bytes(obj, section)
        mask = relocated_bytes(obj, shndx, mask_cache)
        symbols = data_symbols(obj, shndx)
        # a symbol start or a referenced offset begins a literal: a double in front of a string is not part of it
        starts = {s.get("value", 0) for s in symbols} | set(referenced_offsets(obj).get(shndx, ()))
        i, n = 0, len(raw)
        while i < n:
            if _text_byte(raw[i]) and i not in mask:
                j = i
                while j < n and _text_byte(raw[j]) and j not in mask and (j == i or j not in starts):
                    j += 1
                if j < n and raw[j] == 0 and j not in mask and j - i >= MIN_STRING:
                    name = next((s["name"] for s in symbols
                                 if s.get("value", 0) <= i < s.get("value", 0) + max(s.get("size", 0), 1)), None)
                    out.append((section["name"], i, name or section["name"], bytes(raw[i:j])))
                i = j + 1 if j < n and raw[j] == 0 else max(j, i + 1)
            else:
                i += 1
    return out


def retail_image(retail):
    """Every loadable byte of the retail executable, one buffer, for substring search."""
    return IMAGE_JOIN.join(retail.data[offset:offset + size] for _vaddr, offset, size in retail.segs)


def _unmarked_allowlist():
    rows = {}
    if UNMARKED_ALLOWLIST.is_file():
        for line in UNMARKED_ALLOWLIST.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.startswith("#"):
                parts = [x.strip() for x in line.split("|", 2)]
                if len(parts) >= 3:
                    rows[(parts[0].replace("\\", "/"), parts[1])] = parts[2]
    return rows


def unmarked_findings(obj, image, unit="", allowed=None, used=None):
    """The strings of OBJ that retail's IMAGE does not hold, minus the allowlisted ones (recorded in USED).
    -> [dict(section, offset, symbol, text, data)]."""
    allowed = _unmarked_allowlist() if allowed is None else allowed
    found, seen = [], set()
    for section, offset, symbol, data in object_strings(obj):
        if data + b"\0" in image:
            continue
        text = _escape(data)
        key = (unit.replace("\\", "/"), text)
        if key in allowed:
            if used is not None:
                used.add(key)
            continue
        if (section, offset, symbol) in seen:       # mwcc gives every string its own `.data` section, all at offset 0
            continue
        seen.add((section, offset, symbol))
        found.append(dict(section=section, offset=offset, symbol=symbol, text=text, data=data))
    return found


def unmarked_line(unit, finding):
    return (f"{unit} {finding['section']}+{finding['offset']:#x} {finding['symbol']}: "
            f'string "{finding["text"]}" is not in the retail image')


# ----------------------------------------------------------------- the report


def shape(rels):
    """What a relocation list says without its resolved values: (offset, type, symbol).

    The compiler's anonymous `@N` names are numbered per compile, so an edit elsewhere in the unit
    renames them; they compare equal to each other."""
    return [(r["offset"], r["r_type"],
             "@" if (r.get("symbol") or "").startswith("@") else r.get("symbol")) for r in rels]


def report_shape(row):
    return shape(row.get("relocations") or [])


def wants_audit(row):
    """A MATCH row with a relocation whose target may be data this object defines."""
    if row.get("status") != "MATCH":
        return False
    for rel in row.get("relocations") or []:
        record = rel.get("symbol_record") or {}
        if rel.get("r_type") in CODE_DATA_RELOCS and record.get("shndx", 0) \
                and symbol_kind(record) != STT_FUNC:
            return True
    return False


def audit_unit(obj, rows, retail, gp, follow=True):
    """Audit the MATCH rows of one unit against its compiled object.

    -> (results, stale): results is [(row, audit dict)]; stale lists rows the report no longer
    describes: a fresh compile has other relocations, or no longer matches retail."""
    results, stale = [], []
    for row in rows:
        addr = RA.addr_value(row["addr"])
        try:
            audit = audit_function(obj, row["name"], addr, retail, gp, follow, row.get("window"))
        except KeyError:
            stale.append((row, "no symbol in a fresh compile"))
            continue
        except ValueError as error:
            stale.append((row, str(error)))
            continue
        if row.get("relocations") is not None and report_shape(row) != shape(audit["rels"]):
            stale.append((row, "relocations differ from a fresh compile"))
            continue
        if audit["ndiff"]:
            stale.append((row, f"a fresh compile no longer matches retail (normalized_diff {audit['ndiff']})"))
            continue
        results.append((row, audit))
    return results, stale


def _unit_task(args):
    """Compile one unit and audit its rows (runs on a worker thread)."""
    unit, rows, cfg, retail, gp, follow, image = args
    path = REPO / unit.replace("\\", "/")
    with tempfile.TemporaryDirectory(prefix="p3lit_") as td:
        out = Path(td) / (path.relative_to(REPO).as_posix().replace("/", "_") + ".o")
        ok, log = V.TC.compile_unit(path, cfg, out, cwd=REPO)
        if not ok:
            return unit, None, [], log.strip()[:400], []
        obj = V.ObjectFile(out)
        results, stale = audit_unit(obj, rows, retail, gp, follow)
        unmarked = unmarked_findings(obj, image, unit, used=UNMARKED_USED) if image is not None else []
    return unit, results, stale, None, unmarked


def finding_line(row, finding):
    return f"{row['file']} {row['name']} @{row['addr']}: {describe(finding)}"


UNMARKED_USED = set()


def audit_report(rows, cfg, retail, gp, jobs=8, follow=True, first_party=False, file_filter="",
                 progress=None, unmarked=False):
    """Audit every candidate row. -> dict(findings, stale, errors, units, functions, references, ...).

    With UNMARKED every unit of the report is compiled (not only those with a MATCH row that reads data) and its
    strings are looked up in retail's image: out["unmarked"] lists (unit, finding). Units whose compiler is not
    configured here are not compiled (out["uncompiled"]: unit -> reason)."""
    keep = lambda r: (not (first_party and RA.is_third_party(r["file"]))
                      and file_filter in r["file"].replace("\\", "/"))
    wanted = [r for r in rows if wants_audit(r) and keep(r)]
    by_unit = {}
    for row in wanted:
        by_unit.setdefault(row["file"], []).append(row)
    image = None
    if unmarked:
        image = retail_image(retail)
        for row in rows:
            if keep(row):
                by_unit.setdefault(row["file"], [])
    # a unit whose compiler is not configured here (ee-gcc on a clone without it) cannot be compiled: it is
    # left out and reported, not counted as a failure (tools/verify.py reports its rows SKIPPED)
    uncompiled = {}
    for unit in list(by_unit):
        why = V.TC.compiler_unavailable(REPO / unit.replace("\\", "/"), cfg)
        if why:
            uncompiled[unit] = why
            del by_unit[unit]
    tasks = [(unit, unit_rows, cfg, retail, gp, follow, image) for unit, unit_rows in sorted(by_unit.items())]
    out = dict(findings=[], stale=[], errors=[], skipped=[], units=len(tasks), functions=0,
               references=0, literals=0, listing=[], unmarked=[], scanned=bool(unmarked), uncompiled=uncompiled)
    lock = threading.Lock()
    done = [0]

    def run(task):
        result = _unit_task(task)
        with lock:
            done[0] += 1
            if progress:
                progress(done[0], len(tasks), task[0])
        return result

    with ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
        for unit, results, stale, error, *rest in pool.map(run, tasks):
            if error is not None:
                out["errors"].append((unit, error))
                continue
            out["unmarked"].extend((unit, f) for f in (rest[0] if rest else []))
            out["stale"].extend((row, why) for row, why in stale)
            for row, audit in results:
                out["functions"] += 1
                out["references"] += len(audit["references"])
                out["literals"] += len({(r.literal.key, r.retail_start) for r in audit["references"]})
                out["skipped"].extend((row, s) for s in audit["skipped"])
                out["findings"].extend((row, f) for f in audit["findings"])
                out["listing"].extend((row, r) for r in audit["references"])
    return out


def load_retail(cfg):
    sizes = json.loads((TOOLS / "slus21621_functions.json").read_text())
    return V.RetailElf(cfg["retail_elf"], expect_sha1=sizes.get("sha1"))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--report", required=True, help="verify.py --json output")
    ap.add_argument("--gate", action="store_true",
                    help="exit 1 on any literal that differs from retail, a unit that did not "
                         "compile, or a report that no longer matches the source")
    ap.add_argument("--first-party", action="store_true", help="skip rw/, cri/, sce/ and libc units")
    ap.add_argument("--file", default="", help="only units whose path contains this text")
    ap.add_argument("--jobs", type=int, default=min(8, os.cpu_count() or 2),
                    help="units compiled at once (default %(default)s)")
    ap.add_argument("--no-follow", action="store_true",
                    help="do not compare the literals a pointer table points at")
    ap.add_argument("--list", action="store_true", help="print every literal reference checked")
    ap.add_argument("--json", metavar="OUT", help="write the findings as JSON")
    ap.add_argument("--unmarked", action="store_true",
                    help="also compile every unit and require each string literal the object defines (a helper "
                         "no MATCH row reaches, a table nobody reads) to exist in retail's image; "
                         "config/literal_unmarked_allowlist.txt lists the reviewed exceptions")
    args = ap.parse_args(argv)

    rows = json.loads(Path(args.report).read_text())["results"]
    cfg = V.load_config()
    V.TC.reset_tables()
    V.TC.compiler_table()
    V.TC.flag_table()
    retail = load_retail(cfg)
    gp = V.gp_value()
    if gp is None:
        sys.exit("literal_audit: _gp is not in config/symbols_recovered.txt")

    def progress(done, total, unit):
        if sys.stderr.isatty():
            print(f"\r{done}/{total} units", end="", file=sys.stderr, flush=True)

    result = audit_report(rows, cfg, retail, gp, args.jobs, not args.no_follow,
                          args.first_party, args.file.replace("\\", "/"), progress, args.unmarked)
    if sys.stderr.isatty():
        print(file=sys.stderr)

    for row, finding in result["findings"]:
        print(finding_line(row, finding))
    for row, why in result["stale"]:
        print(f"STALE {row['file']} {row['name']} @{row['addr']}: {why}; re-run tools/verify.py")
    for unit, error in result["errors"]:
        print(f"COMPILE_ERROR {unit}: {error}")
    unmarked = result.get("unmarked", [])
    for unit, finding in unmarked:
        print(unmarked_line(unit, finding))
    stale_allow = []
    if args.unmarked and not args.file:
        stale_allow = sorted(set(_unmarked_allowlist()) - UNMARKED_USED)
        for unit, text in stale_allow:
            print(f"STALE literal_unmarked_allowlist line: {unit} | {text}")
    if args.list:
        for row, ref in result["listing"]:
            print(f"  {row['file']} {row['name']} +{ref.offset:#x} {V.R_MIPS_NAMES.get(ref.r_type)} "
                  f"{ref.literal.name} ({ref.literal.section_name}, {ref.literal.size}B) "
                  f"retail {ref.retail_start:#x}")
    distinct = {(row["file"], f["literal"], f.get("via")) for row, f in result["findings"]}
    if result.get("uncompiled"):
        print(f"{len(result['uncompiled'])} units not audited: their compiler is not configured here "
              f"(not a failure; see docs/toolchain.md)")
    print(f"literal audit: {result['functions']} functions in {result['units']} units, "
          f"{result['references']} data references, {result['literals']} distinct literals checked, "
          f"{len(result['skipped'])} unresolved, {len(result['stale'])} stale, "
          f"{len(result['findings'])} mismatches ({len(distinct)} distinct literals)")
    if args.unmarked:
        print(f"unmarked literals: {len(unmarked)} string(s) in {result['units']} units not in the "
              f"retail image, {len(UNMARKED_USED)} allowlisted")
    if args.json:
        V.write_report(args.json, dict(
            mismatches=[dict(file=r["file"], function=r["name"], addr=r["addr"],
                             **{k: (v.hex() if isinstance(v, bytes) else v) for k, v in f.items()})
                        for r, f in result["findings"]],
            stale=[dict(file=r["file"], function=r["name"], why=w) for r, w in result["stale"]],
            unmarked=[dict(unit=u, section=f["section"], offset=f["offset"], symbol=f["symbol"], text=f["text"])
                      for u, f in unmarked],
            errors=[dict(unit=u, error=e) for u, e in result["errors"]]))
    bad = result["findings"] or result["stale"] or result["errors"] or unmarked or stale_allow
    if args.gate and bad:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
