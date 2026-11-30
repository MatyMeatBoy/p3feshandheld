#!/usr/bin/env python3
"""Drop what retail does not need from a unit's object, and name its data sections (docs/linking.md).

mwcc emits every function the translation unit defines, including a `static` helper that
retail inlined everywhere and a header's unused `static` function (`mwVecZero` in
mw_harvest_compat.h).  Retail has no such function, and the linker command file places an
object's whole `.text` at the unit's retail address, so one extra function shifts everything
after it.  `strip_unmarked(obj, keep)` removes the code sections that

* no marker names (`keep` is the set of marked function names), and
* no relocation in a section that stays refers to (a helper a marked function really calls
  is code retail has somewhere else; the unit cannot link and says so).

Removing a function takes its `.rel.text`, its `.mwcats` bookkeeping pair and its symbols
with it; the symbol table, every relocation's symbol index and the section links are
renumbered.  Removing a function that nothing references changes no byte of the others.

Data goes the same way.  A literal, table or static that only an `INCLUDE_ASM` function
reads (or that nothing reads) is already in the image, in the retail bytes the linker keeps
around the object, so it is dropped from the object too: no relocation of a kept section
refers to it, which means nothing in the object depends on where it sits.  Every data
section that stays gets a name of its own (`.data` becomes `.data__0`, `.data__1`, ...): the
linker command file then places each one at the retail address the plan found for it, and the
holes left by the dropped neighbours stay retail's.
"""
from __future__ import annotations

import struct

SHT_PROGBITS, SHT_SYMTAB, SHT_STRTAB, SHT_REL, SHT_NOBITS = 1, 2, 3, 9, 8
SHF_ALLOC, SHF_EXEC = 0x2, 0x4
SHN_LORESERVE = 0xFF00
SHN_ABS = 0xFFF1
R_MIPS_GPREL16, R_MIPS_LITERAL = 7, 8
ELF_MAGIC = bytes([0x7F, 0x45, 0x4C, 0x46])


class Elf:
    def __init__(self, data: bytes):
        self.header = bytearray(data[:0x34])
        (self.e_shoff,) = struct.unpack_from("<I", data, 0x20)
        self.e_shentsize, self.e_shnum, self.e_shstrndx = struct.unpack_from("<HHH", data, 0x2E)
        self.sections = []
        for i in range(self.e_shnum):
            off = self.e_shoff + i * self.e_shentsize
            (name, typ, flags, addr, offset, size, link, info, align, entsize) = struct.unpack_from(
                "<IIIIIIIIII", data, off)
            body = b"" if typ == SHT_NOBITS else data[offset:offset + size]
            self.sections.append(dict(name=name, type=typ, flags=flags, addr=addr, size=size,
                                      link=link, info=info, align=align, entsize=entsize,
                                      data=body))
        shstr = self.sections[self.e_shstrndx]["data"]
        for sec in self.sections:
            end = shstr.index(b"\0", sec["name"])
            sec["sname"] = shstr[sec["name"]:end].decode()
        self.symtab_idx = next(i for i, s in enumerate(self.sections) if s["type"] == SHT_SYMTAB)
        symtab = self.sections[self.symtab_idx]
        strtab = self.sections[symtab["link"]]["data"]
        self.symbols = []
        for off in range(0, len(symtab["data"]), 16):
            name, value, size, info, other, shndx = struct.unpack_from("<IIIBBH", symtab["data"], off)
            end = strtab.index(b"\0", name)
            self.symbols.append(dict(name=name, sname=strtab[name:end].decode(), value=value,
                                     size=size, info=info, other=other, shndx=shndx))

    def relocs(self, sec):
        out = []
        for off in range(0, len(sec["data"]), 8):
            r_offset, r_info = struct.unpack_from("<II", sec["data"], off)
            out.append([r_offset, r_info >> 8, r_info & 0xFF])
        return out

    def pack(self) -> bytes:
        out = bytearray(self.header)
        offsets = []
        for sec in self.sections:
            if sec["type"] == SHT_NOBITS or sec["type"] == 0:
                offsets.append(len(out))
                continue
            align = max(sec["align"], 1)
            while len(out) % align:
                out.append(0)
            offsets.append(len(out))
            out += sec["data"]
        while len(out) % 4:
            out.append(0)
        e_shoff = len(out)
        for sec, offset in zip(self.sections, offsets):
            out += struct.pack("<IIIIIIIIII", sec["name"], sec["type"], sec["flags"], sec["addr"],
                               offset, sec["size"], sec["link"], sec["info"], sec["align"], sec["entsize"])
        struct.pack_into("<I", out, 0x20, e_shoff)
        struct.pack_into("<HHH", out, 0x2E, self.e_shentsize, len(self.sections), self.e_shstrndx)
        return bytes(out)


DATA_PREFIXES = (".data", ".sdata", ".rodata", ".sbss", ".bss", ".sdata2", ".sbss2", ".lit4", ".lit8")


def _is_data(sec) -> bool:
    return (sec["type"] in (SHT_PROGBITS, SHT_NOBITS) and sec["flags"] & SHF_ALLOC
            and not sec["flags"] & SHF_EXEC and sec["size"] and sec["sname"].startswith(DATA_PREFIXES))


def removable_sections(elf: Elf, keep: set[str]) -> tuple[set[int], list[str]]:
    """(section indices to drop, names of unmarked code that is still referenced).

    Unmarked code and data sections go when no relocation of a section that stays refers to a
    symbol defined in them (a fixpoint: dropping one can free the next)."""
    code = [i for i, s in enumerate(elf.sections)
            if s["type"] == SHT_PROGBITS and s["flags"] & SHF_EXEC and s["size"]]
    owners = {i: [sym for sym in elf.symbols if sym["shndx"] == i and sym["sname"]
                  and not sym["sname"].startswith(".")] for i in code}
    candidates = {i for i in code if owners[i] and not any(o["sname"] in keep for o in owners[i])}
    candidates |= {i for i, s in enumerate(elf.sections) if _is_data(s)}
    # sections whose relocations count as references: allocatable, not a .mwcats table
    rel_sections = [i for i, s in enumerate(elf.sections)
                    if s["type"] == SHT_REL and elf.sections[s["info"]]["flags"] & SHF_ALLOC
                    and elf.sections[s["info"]]["sname"] != ".mwcats"]
    relocs = {ri: elf.relocs(elf.sections[ri]) for ri in rel_sections}
    changed = True
    dropped: set[int] = set()
    while changed:
        changed = False
        referenced = set()
        for ri in rel_sections:
            if elf.sections[ri]["info"] in dropped:
                continue
            target = elf.sections[ri]["info"]
            for _off, symidx, _typ in relocs[ri]:
                if symidx < len(elf.symbols) and elf.symbols[symidx]["shndx"] != target:   # not its own (recursion)
                    referenced.add(elf.symbols[symidx]["shndx"])
        for i in sorted(candidates - dropped):
            if i not in referenced:
                dropped.add(i)
                changed = True
    still = [owners[i][0]["sname"] for i in sorted(candidates - dropped) if i in owners]
    return dropped, sorted(still)


def _rename_data(elf: Elf) -> bool:
    """Give every data section its own name (`.data` -> `.data__0`, `.data__1`, ...)."""
    shstr = elf.sections[elf.e_shstrndx]
    blob = bytearray(shstr["data"])
    counters: dict[str, int] = {}
    renamed = False
    for sec in elf.sections:
        if _is_data(sec) and "__" not in sec["sname"]:
            base = sec["sname"]
            n = counters.get(base, 0)
            counters[base] = n + 1
            new = f"{base}__{n}"
            sec["name"] = len(blob)
            blob += new.encode() + b"\0"
            sec["sname"] = new
            renamed = True
    if renamed:
        shstr["data"] = bytes(blob)
        shstr["size"] = len(blob)
    return renamed


def _remove(elf: Elf, drop: set[int]) -> None:
    """Remove the sections in `drop` (and the symbols defined in them); renumber the rest."""
    keep_sections = [i for i in range(len(elf.sections)) if i not in drop]
    new_index = {old: new for new, old in enumerate(keep_sections)}
    # symbols: drop those defined in a dropped section, then undefined ones nothing references
    live_syms = [k for k, sym in enumerate(elf.symbols) if sym["shndx"] not in drop]
    used = set()
    for i in keep_sections:
        sec = elf.sections[i]
        if sec["type"] == SHT_REL:
            for _o, symidx, _t in elf.relocs(sec):
                used.add(symidx)
    live_syms = [k for k in live_syms if k == 0 or elf.symbols[k]["shndx"] != 0 or k in used]
    new_sym = {old: new for new, old in enumerate(live_syms)}
    symtab = elf.sections[elf.symtab_idx]
    blob = bytearray()
    first_global = len(live_syms)
    for new, old in enumerate(live_syms):
        sym = elf.symbols[old]
        shndx = sym["shndx"]
        if shndx < SHN_LORESERVE and shndx != 0:
            shndx = new_index[shndx]
        sym["shndx"] = shndx     # the new numbering, for whoever looks at elf.symbols next
        blob += struct.pack("<IIIBBH", sym["name"], sym["value"], sym["size"], sym["info"], sym["other"], shndx)
        if first_global == len(live_syms) and new and (sym["info"] >> 4) != 0:
            first_global = new
    for i in keep_sections:
        sec = elf.sections[i]
        if sec["type"] == SHT_REL:
            body = bytearray()
            for r_offset, symidx, typ in elf.relocs(sec):
                body += struct.pack("<II", r_offset, (new_sym[symidx] << 8) | typ)
            sec["data"] = bytes(body)
            sec["info"] = new_index[sec["info"]]
            sec["link"] = new_index[sec["link"]]
        # a .mwcats table names the code section it describes in sh_link
        elif sec["type"] != SHT_SYMTAB and sec["link"] and sec["link"] in new_index:
            sec["link"] = new_index[sec["link"]]
    symtab["data"] = bytes(blob)
    symtab["size"] = len(blob)
    symtab["info"] = first_global
    symtab["link"] = new_index[symtab["link"]]
    elf.e_shstrndx = new_index[elf.e_shstrndx]
    elf.sections = [elf.sections[i] for i in keep_sections]
    elf.symtab_idx = new_index[elf.symtab_idx]
    elf.symbols = [elf.symbols[k] for k in live_syms]


def _with_relocation_sections(elf: Elf, dropped: set[int]) -> set[int]:
    """`dropped` plus the relocation sections of those sections and the .mwcats pair that
    describes a dropped function."""
    drop = set(dropped)
    for i, sec in enumerate(elf.sections):
        if sec["type"] == SHT_REL and sec["info"] in dropped:
            drop.add(i)
    for i, sec in enumerate(elf.sections):
        if sec["type"] == SHT_REL and elf.sections[sec["info"]]["sname"] == ".mwcats":
            if any(elf.symbols[symidx]["shndx"] in dropped
                   for _o, symidx, _t in elf.relocs(sec) if symidx < len(elf.symbols)):
                drop.add(i)
                drop.add(sec["info"])
    return drop


def _align_code(elf: Elf, addresses: dict[str, int]) -> bool:
    """Give each marked function's section the alignment its retail address has (16 at most).

    mwcc aligns every function to 16, but retail has some at 8: with the compiler's alignment
    the linker would pad them.  The windows of consecutive functions tile (an INCLUDE_ASM
    function carries its retail padding), so a section aligned like its own address lands exactly
    where retail has it."""
    changed = False
    for i, sec in enumerate(elf.sections):
        if sec["type"] == SHT_PROGBITS and sec["flags"] & SHF_EXEC and sec["size"]:
            owners = [sym["sname"] for sym in elf.symbols if sym["shndx"] == i and sym["value"] == 0]
            for name in owners:
                if name in addresses:
                    addr = addresses[name]
                    want = min(16, addr & -addr) if addr else 16
                    if sec["align"] != want:
                        sec["align"] = want
                        changed = True
                    break
    return changed


def strip_unmarked(data: bytes, keep: set[str],
                   addresses: dict[str, int] | None = None) -> tuple[bytes, list[str], list[str]]:
    """(object bytes, names of the functions removed, names of unmarked code still referenced)."""
    if data[:4] != ELF_MAGIC:       # not an object (a test double): nothing to strip
        return data, [], []
    elf = Elf(data)
    dropped, still_referenced = removable_sections(elf, keep)
    if not dropped:
        renamed = _rename_data(elf)
        aligned = _align_code(elf, addresses or {})
        return (elf.pack() if (renamed or aligned) else data), [], still_referenced
    removed_names = sorted(sym["sname"] for sym in elf.symbols
                           if sym["shndx"] in dropped and sym["sname"] and not sym["sname"].startswith("."))
    _remove(elf, _with_relocation_sections(elf, dropped))
    _rename_data(elf)
    _align_code(elf, addresses or {})
    return elf.pack(), removed_names, still_referenced


def replace_functions(data: bytes, bodies: dict[str, bytes]) -> tuple[bytes, list[str]]:
    """The object with each named function's code replaced by `bodies[name]` (its retail bytes).

    The section keeps its place; its contents and its symbol's size become the new bytes and its
    relocations are dropped (retail's words are already relocated).  What only that function
    referred to loses its last reference and is dropped later by strip_unmarked.  Returns the
    object and the names that have no function section in it."""
    elf = Elf(data)
    missing: list[str] = []
    drop: set[int] = set()
    for name, body in bodies.items():
        found = [sym for sym in elf.symbols if sym["sname"] == name and 0 < sym["shndx"] < SHN_LORESERVE
                 and sym["size"] and sym["value"] == 0
                 and elf.sections[sym["shndx"]]["flags"] & SHF_EXEC]
        if not found:
            missing.append(name)
            continue
        idx = found[0]["shndx"]
        elf.sections[idx]["data"] = bytes(body)
        elf.sections[idx]["size"] = len(body)
        found[0]["size"] = len(body)
        for i, sec in enumerate(elf.sections):
            if sec["type"] == SHT_REL and sec["info"] == idx:
                drop.add(i)
    if drop:
        _remove(elf, drop)
    _write_symtab(elf)      # the symbols' new sizes
    return elf.pack(), missing


def _write_symtab(elf: Elf) -> None:
    """Re-encode the symbol table from elf.symbols (after symbols or section numbers changed)."""
    symtab = elf.sections[elf.symtab_idx]
    blob = bytearray()
    first_global = len(elf.symbols)
    for k, sym in enumerate(elf.symbols):
        blob += struct.pack("<IIIBBH", sym["name"], sym["value"], sym["size"], sym["info"],
                            sym["other"], sym["shndx"])
        if first_global == len(elf.symbols) and k and (sym["info"] >> 4) != 0:
            first_global = k
    symtab["data"] = bytes(blob)
    symtab["size"] = len(blob)
    symtab["info"] = first_global


def _add_name(section: dict, text: str) -> int:
    """Append `text` to a string-table section; its offset."""
    offset = len(section["data"])
    section["data"] = section["data"] + text.encode() + b"\0"
    section["size"] = len(section["data"])
    return offset


def _add_function(elf: Elf, name: str, body: bytes, align: int) -> int:
    """Append a code section holding `body` and a global function symbol `name` for it."""
    strtab = elf.sections[elf.sections[elf.symtab_idx]["link"]]
    section_name = ".text"
    elf.sections.append(dict(name=_add_name(elf.sections[elf.e_shstrndx], section_name), sname=section_name,
                             type=SHT_PROGBITS, flags=SHF_ALLOC | SHF_EXEC, addr=0, size=len(body),
                             link=0, info=0, align=align, entsize=0, data=bytes(body)))
    index = len(elf.sections) - 1
    # A caller of a plain INCLUDE_ASM uses an undefined symbol in the analysis
    # object. Define that same symbol here, preserving the relocation indices.
    for sym in elf.symbols:
        if sym["sname"] == name and sym["shndx"] == 0 and sym["info"] >> 4:
            sym.update(value=0, size=len(body), info=0x12, shndx=index)
            break
    else:
        elf.symbols.append(dict(name=_add_name(strtab, name), sname=name, value=0, size=len(body),
                                info=0x12, other=0, shndx=index))      # global function
    return index


def _remap(elf: Elf, mapping: dict[int, int]) -> None:
    """Renumber sections: old index -> new index (a permutation of the section table)."""
    new_sections = [None] * len(elf.sections)
    for old, new in mapping.items():
        new_sections[new] = elf.sections[old]
    for sec in new_sections:
        if sec["type"] == SHT_REL:
            sec["info"] = mapping[sec["info"]]
            sec["link"] = mapping[sec["link"]]
        elif sec["type"] != SHT_SYMTAB and sec["link"]:
            sec["link"] = mapping.get(sec["link"], sec["link"])
    new_sections[mapping[elf.symtab_idx]]["link"] = mapping[elf.sections[elf.symtab_idx]["link"]]
    for sym in elf.symbols:
        if 0 < sym["shndx"] < SHN_LORESERVE:
            sym["shndx"] = mapping[sym["shndx"]]
    elf.e_shstrndx = mapping[elf.e_shstrndx]
    elf.symtab_idx = mapping[elf.symtab_idx]
    elf.sections = new_sections


def arrange_code(data: bytes, addresses: dict[str, int], extra: dict[str, tuple[int, bytes]] | None = None) -> bytes:
    """The object with `extra` functions added and its code sections in retail address order.

    `addresses` is {function name: retail address} for the functions the object holds.  `extra` is
    {name: (retail address, retail bytes)} for code retail has between (or instead of) them: a
    function no marker names, or a marked one the compiler left no code for.  The linker lays an
    object's code out in section order, so address order is what makes every function land
    where retail has it, whatever order the source defined them in."""
    elf = Elf(data)
    addresses = dict(addresses)
    for name, (addr, body) in (extra or {}).items():
        _add_function(elf, name, body, min(16, addr & -addr) if addr else 16)
        addresses[name] = addr
    code = [i for i, sec in enumerate(elf.sections)
            if sec["type"] == SHT_PROGBITS and sec["flags"] & SHF_EXEC and sec["size"]]

    def address(i: int) -> int:
        for sym in elf.symbols:
            if sym["shndx"] == i and sym["value"] == 0 and sym["sname"] in addresses:
                return addresses[sym["sname"]]
        return 1 << 40

    by_address = sorted(code, key=lambda i: (address(i), i))
    mapping = {i: i for i in range(len(elf.sections))}
    for slot, section in zip(sorted(code), by_address):
        mapping[section] = slot
    _remap(elf, mapping)
    _write_symtab(elf)
    return elf.pack()


def rename_symbols(data: bytes, mapping: dict[str, str]) -> bytes:
    """The object with each symbol in `mapping` renamed (a function whose source name is another
    function's registered name would otherwise take that name's place in the link)."""
    elf = Elf(data)
    strtab = elf.sections[elf.sections[elf.symtab_idx]["link"]]
    for sym in elf.symbols:
        if sym["sname"] in mapping:
            sym["sname"] = mapping[sym["sname"]]
            sym["name"] = _add_name(strtab, sym["sname"])
    _write_symtab(elf)
    return elf.pack()


def name_runs(data: bytes, runs: list[tuple[int, int]], addresses: dict[str, int]) -> bytes:
    """Give the code sections of each run of consecutive functions a section name of its own
    (`.text__0`, `.text__1`, ...), so the linker command file can put every run at its own address.

    `runs` is [(start, end)] in address order; a code section belongs to the run holding the
    retail address of the function in it (`addresses`: name -> address)."""
    elf = Elf(data)
    shstr = elf.sections[elf.e_shstrndx]
    names = {}
    for i, sec in enumerate(elf.sections):
        if sec["type"] == SHT_PROGBITS and sec["flags"] & SHF_EXEC and sec["size"]:
            addr = next((addresses[sym["sname"]] for sym in elf.symbols
                         if sym["shndx"] == i and sym["value"] == 0 and sym["sname"] in addresses), None)
            if addr is None:
                continue
            for k, (start, end) in enumerate(runs):
                if start <= addr < end:
                    names.setdefault(k, _add_name(shstr, f".text__{k}"))
                    sec["name"] = names[k]
                    sec["sname"] = f".text__{k}"
                    break
    return elf.pack()


def global_data_symbols(data: bytes, bases: dict[str, int]) -> dict[str, int]:
    """{name: retail address} of the global symbols the data sections in `bases` define."""
    elf = Elf(data)
    out = {}
    for sym in elf.symbols:
        if 0 < sym["shndx"] < len(elf.sections) and (sym["info"] >> 4) != 0 and sym["sname"]:
            name = elf.sections[sym["shndx"]]["sname"]
            if name in bases:
                out[sym["sname"]] = bases[name] + sym["value"]
    return out


def absolutize(data: bytes, bases: dict[str, int], undefine: set[str] = frozenset()) -> bytes:
    """The object with every data section in `bases` (name -> retail address) removed and its
    symbols turned into absolute ones at their retail addresses.

    The retail bytes of those sections stay where the linker keeps retail's image, so nothing
    of the object needs placing: code that refers to a static, a string or a table links
    against the address retail has it at.  A global symbol named in `undefine` (the linker
    command file already defines it) becomes an undefined reference instead of a second
    definition."""
    elf = Elf(data)
    gone = {i for i, s in enumerate(elf.sections) if s["sname"] in bases}
    for sym in elf.symbols:
        if sym["shndx"] in gone:
            base = bases[elf.sections[sym["shndx"]]["sname"]]
            if (sym["info"] >> 4) != 0 and sym["sname"] in undefine:
                sym["shndx"], sym["value"], sym["size"] = 0, 0, 0
            else:
                sym["value"] += base
                sym["shndx"] = SHN_ABS
                if (sym["info"] & 0xF) == 3:      # a section symbol is just an address now
                    sym["info"] &= 0xF0
    _remove(elf, _with_relocation_sections(elf, gone))
    # A pooled float is read with R_MIPS_LITERAL against its .lit4 entry.  Against an absolute
    # symbol the linker crashes on it, and it computes what R_MIPS_GPREL16 does (S + A - GP),
    # so the relocation becomes that.
    absolute = {i for i, sym in enumerate(elf.symbols) if sym["shndx"] == SHN_ABS}
    for sec in elf.sections:
        if sec["type"] == SHT_REL:
            body = bytearray()
            for r_offset, symidx, typ in elf.relocs(sec):
                if typ == R_MIPS_LITERAL and symidx in absolute:
                    typ = R_MIPS_GPREL16
                body += struct.pack("<II", r_offset, (symidx << 8) | typ)
            sec["data"] = bytes(body)
    return elf.pack()
