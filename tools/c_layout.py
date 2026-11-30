#!/usr/bin/env python3
"""Struct layouts from C source text, and member mapping by layout equality.

Persona 3's headers and Persona 4's headers describe the same engine structures under
the same type names but not always with the same member names (`flags` vs `state`,
`alpha` vs `a`).  A matched P4 body names its own members.  This module computes, without a
compiler, the byte layout of a struct definition (natural alignment, the MIPS EE ABI:
1/2/4/8/16-byte scalars, 4-byte pointers) so a member of the P4 struct can be found in the
P3 struct *at the same offset and size* and the body respelled.

Only what a decomp header uses is understood: scalar typedef names, pointers and function
pointers, arrays, nested and anonymous struct/union members, and typedef chains through
`defs`.  Anything else (bitfields, unknown type names, a non-constant array bound) makes
`layout_of` return None; callers then refuse rather than guess.

    defs maps a type name (typedef name or struct/union tag) to the item text defining it,
    as tools/c_items.py reads it.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

SCALARS = {
    "char": 1, "signed char": 1, "unsigned char": 1, "s8": 1, "u8": 1, "S8": 1, "U8": 1, "Sint8": 1, "Uint8": 1, "bool": 1,
    "short": 2, "unsigned short": 2, "s16": 2, "u16": 2, "S16": 2, "U16": 2, "Sint16": 2, "Uint16": 2,
    "int": 4, "unsigned int": 4, "unsigned": 4, "signed": 4, "long": 4, "unsigned long": 4, "s32": 4, "u32": 4,
    "S32": 4, "U32": 4, "Sint32": 4, "Uint32": 4, "float": 4, "f32": 4, "Float32": 4, "size_t": 4,
    "double": 8, "f64": 8, "s64": 8, "u64": 8, "S64": 8, "U64": 8, "long long": 8, "unsigned long long": 8,
    "Sint64": 8, "Uint64": 8, "u_long128": 16, "u128": 16, "__int128": 16, "unsigned __int128": 16,
}
QUALIFIERS = re.compile(r"\b(?:const|volatile|register|static|extern)\b")


@dataclass
class Field:
    name: str
    offset: int
    size: int


@dataclass
class Layout:
    size: int
    align: int
    fields: list[Field] = field(default_factory=list)

    def named(self) -> dict[str, Field]:
        return {f.name: f for f in self.fields}


def strip_comments(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    return re.sub(r"//[^\n]*", " ", text)


def split_top(text: str, sep: str) -> list[str]:
    parts, depth, last = [], 0, 0
    for i, ch in enumerate(text):
        if ch in "({[":
            depth += 1
        elif ch in ")}]":
            depth -= 1
        elif ch == sep and depth == 0:
            parts.append(text[last:i])
            last = i + 1
    parts.append(text[last:])
    return [p.strip() for p in parts]


def _int(expr: str, defs: dict[str, str] | None = None, _depth: int = 0) -> int | None:
    """A constant expression: integers, + - * ( ), and object-like macros defs["@NAME"]."""
    expr = expr.strip()
    if defs and _depth < 6:
        def sub(m: re.Match) -> str:
            text = defs.get("@" + m.group(0))
            if text is None:
                return m.group(0)
            body = re.sub(r"^\s*#\s*define\s+\w+\s*", "", strip_comments(text)).strip()
            value = _int(body, defs, _depth + 1)
            return str(value) if value is not None else m.group(0)
        expr = re.sub(r"(?<![\w.])[A-Za-z_]\w*", sub, expr)
    if re.fullmatch(r"0[xX][0-9A-Fa-f]+|\d+", expr):
        return int(expr, 0)
    if re.fullmatch(r"[\d\sxXa-fA-F+*()-]+", expr):
        try:
            value = eval(expr, {"__builtins__": {}}, {})          # digits and + - * ( ) only
            return value if isinstance(value, int) and value >= 0 else None
        except Exception:
            return None
    return None


def _align(offset: int, align: int) -> int:
    return (offset + align - 1) // align * align


def body_of(text: str) -> str | None:
    """The text between the outermost braces of a struct/union definition."""
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end < start:
        return None
    return text[start + 1:end]


def _kind_of(text: str) -> str:
    m = re.search(r"\b(struct|union)\b", strip_comments(text).split("{", 1)[0])
    return m.group(1) if m else "struct"


WHY: list[str] = []          # last reasons a layout could not be computed (diagnostics)


def layout_of(type_name: str, defs: dict[str, str], _depth: int = 0) -> Layout | None:
    """Layout of the named type, or None when something in it is not understood."""
    if _depth > 12:
        return None
    text = defs.get(type_name)
    if text is None:
        WHY.append("unknown type " + type_name)
        return None
    clean = strip_comments(text)
    if "{" in clean:
        return _aggregate(_kind_of(clean), body_of(clean) or "", defs, _depth)
    if re.match(r"\s*typedef\b[^;{}]*\(\s*\*", clean):                              # typedef R (*Name)(...);
        return Layout(4, 4)
    alias = re.match(r"\s*typedef\s+(.*?)\s*\b\w+\s*;?\s*$", clean, re.S)       # typedef T Name;
    if alias:
        return _type_layout(alias.group(1), defs, _depth + 1)
    return None


def _type_layout(type_str: str, defs: dict[str, str], depth: int) -> Layout | None:
    type_str = " ".join(QUALIFIERS.sub(" ", type_str).split())
    if "*" in type_str:
        return Layout(4, 4)
    bare = re.sub(r"^(?:struct|union|enum)\s+", "", type_str)
    if type_str.startswith("enum") or bare in SCALARS or type_str in SCALARS:
        size = SCALARS.get(bare, SCALARS.get(type_str, 4))
        return Layout(size, min(size, 16))
    return layout_of(bare, defs, depth + 1)


def _aggregate(kind: str, body: str, defs: dict[str, str], depth: int) -> Layout | None:
    members = [m for m in split_top(strip_comments(body), ";") if m.strip()]
    fields: list[Field] = []
    offset = size = 0
    align = 1
    for member in members:
        member = member.strip()
        if ":" in re.sub(r"::", "", member.split("{")[0]) and "(" not in member:
            return None                                                    # bitfield
        nested = re.match(r"^((?:struct|union)\s*\w*)\s*\{", member)
        decls: list[tuple[str, str, int]] = []                             # (name, base type, count)
        if nested:
            end = member.rfind("}")
            inner = _aggregate(nested.group(1).split()[0], body_of(member) or "", defs, depth + 1)
            if inner is None:
                return None
            tail = split_top(member[end + 1:], ",")
            names = [t for t in tail if t.strip()]
            if not names:                                                 # anonymous member: flatten
                at = _align(offset if kind == "struct" else 0, inner.align)
                fields += [Field(f.name, at + f.offset, f.size) for f in inner.fields]
                if kind == "struct":
                    offset, size = at + inner.size, max(size, at + inner.size)
                else:
                    size = max(size, inner.size)
                align = max(align, inner.align)
                continue
            for decl in names:
                dm = re.match(r"^\*?\s*(\w+)\s*((?:\[[^\]]*\])*)$", decl.strip())
                if dm is None:
                    return None
                count = _count(dm.group(2), defs)
                if count is None:
                    return None
                decls.append((dm.group(1), Layout(4, 4) if decl.strip().startswith("*") else inner, count))
        else:
            parts = split_top(member, ",")
            first = parts[0]
            fp = re.search(r"\(\s*\*\s*(\w+)\s*((?:\[[^\]]*\])*)\s*\)\s*\(", first)
            if fp:
                count = _count(fp.group(2), defs)
                if count is None:
                    return None
                decls.append((fp.group(1), "void *", count))
            else:
                m = re.match(r"^(?P<type>.*?[\s*])(?P<name>\w+)\s*(?P<arr>(?:\[[^\]]*\])*)$", first, re.S)
                if m is None or not m.group("type").strip():
                    return None
                base = m.group("type")
                stars = "*" if "*" in base else ""
                count = _count(m.group("arr"), defs)
                if count is None:
                    return None
                decls.append((m.group("name"), (base.replace("*", " ") if not stars else "void *"), count))
                for extra in parts[1:]:
                    em = re.match(r"^(\*?)\s*(\w+)\s*((?:\[[^\]]*\])*)$", extra.strip())
                    if em is None:
                        return None
                    ec = _count(em.group(3), defs)
                    if ec is None:
                        return None
                    decls.append((em.group(2), "void *" if em.group(1) else base.replace("*", " "), ec))
        for name, base, count in decls:
            inner = base if isinstance(base, Layout) else _type_layout(base, defs, depth)
            if inner is None:
                WHY.append("member " + name + " of type " + str(base))
                return None
            esize = inner.size * count
            if kind == "struct":
                offset = _align(offset, inner.align)
                fields.append(Field(name, offset, esize))
                offset += esize
                size = offset
            else:
                fields.append(Field(name, 0, esize))
                size = max(size, esize)
            align = max(align, inner.align)
    return Layout(_align(size, align), align, fields)


def _count(arr: str, defs: dict[str, str] | None = None) -> int | None:
    total = 1
    for dim in re.findall(r"\[([^\]]*)\]", arr or ""):
        n = _int(dim, defs)
        if n is None or n == 0:
            WHY.append("array bound " + dim)
            return None
        total *= n
    return total


def member_map(l4: Layout, l3: Layout, name: str) -> str | None:
    """The member of `l3` at the offset and size of member `name` of `l4`.

    None when `name` is not in `l4`, no member of `l3` sits there, or the sizes differ."""
    src = l4.named().get(name)
    if src is None:
        return None
    hits = [f for f in l3.fields if f.offset == src.offset and f.size == src.size]
    if len(hits) != 1:
        hits = [f for f in hits if not re.match(r"(?:pad|unk)", f.name)]
    return hits[0].name if len(hits) == 1 else None


def layouts_equal(l4: Layout, l3: Layout) -> bool:
    """Same total size, and every member of `l4` has a counterpart in `l3` by offset and size."""
    return l4.size == l3.size and all(member_map(l4, l3, f.name) is not None for f in l4.fields
                                      if not re.match(r"(?:pad|unk)", f.name))


def _is_typedef_name(text: str, name: str) -> bool:
    return re.search(r"\}\s*(?:[*\w]+\s*,\s*)*" + re.escape(name) + r"\s*[,;]", strip_comments(text)) is not None \
        or re.search(r"\btypedef\b[^;{}]*\b" + re.escape(name) + r"\s*;", strip_comments(text)) is not None


def find_equal_type(src_name: str, l4: Layout | None, defs3: dict[str, str]) -> str | None:
    """The one type of `defs3` (typedef name) that has the layout of `l4` under another name.

    Used when a P4 type is unknown to the P3 unit but P3 has the same structure named
    differently: same total size, every named member found at its offset and size, at least
    three members, and at least half of the member names shared (a coincidence of sizes
    alone is not evidence).  None unless exactly one definition qualifies."""
    if l4 is None or len(l4.fields) < 3 or l4.size < 8:
        return None
    found: dict[str, str] = {}
    for name, text in defs3.items():
        if name == src_name or "{" not in text or not _is_typedef_name(text, name):
            continue
        l3 = layout_of(name, defs3)
        if l3 is None or l3.size != l4.size or not layouts_equal(l4, l3):
            continue
        have = l3.named()
        if sum(1 for f in l4.fields if f.name in have) * 2 < len(l4.fields):
            continue
        found[text] = name
    return next(iter(found.values())) if len(found) == 1 else None


def enum_constants(text: str, defs: dict[str, str] | None = None) -> dict[str, int]:
    """Enumerator values of an `enum { A, B = 5, C }` (typedef'd or not); {} when it is not one."""
    clean = strip_comments(text)
    if not re.search(r"\benum\b[^;{}]*\{", clean):
        return {}
    body = body_of(clean) or ""
    out: dict[str, int] = {}
    value = 0
    for item in split_top(body, ","):
        m = re.match(r"^(\w+)\s*(?:=\s*(.+))?$", item.strip(), re.S)
        if not m:
            continue
        if m.group(2) is not None:
            known = {**(defs or {}), **{"@" + k: f"#define {k} {v}" for k, v in out.items()}}
            parsed = _int(m.group(2), known)
            if parsed is None:
                return out
            value = parsed
        out[m.group(1)] = value
        value += 1
    return out
