#!/usr/bin/env python3
"""Turn a placeholder table into the `static const` object it is: defined in C, initialised from retail's bytes.

    python tools/data_define.py PLAN.json FILE.c            # one unit's entries: write, check, restore on a failed check
    python tools/data_define.py PLAN.json FILE.c --dry-run   # print the definitions only
    python tools/data_define.py PLAN.json FILE.c --commit "{stem}: {n} tables defined where they are read"

PLAN.json is a list of

    {"file": "src/Kosaka/Field/k_fldrc.c", "addr": "00678f68", "name": "sFldrcUpAxis",
     "type": "RwV3d", "count": 1, "const": true}

`file` is the file that gets the definition (a unit or one of its parts), `type` one of char u8 s8 u16 s16 u32 s32 f32 float RwV3d
or the name of a struct / typedef of include/ or the unit (a row of a table: nested braces, arrays inside the rows, a string for
a `char` array; tools/c_init.py), `count` the element count (1 defines a scalar, one RwV3d or one struct; more an array; the
caller decides it from the readers; `"array": true` keeps a one-element array), `cols` (optional) makes a scalar table
`[count / cols][cols]`, `const` (default true) the qualifier. A pointer member of a struct is written from the entry's
`pointers` (`{"006af930": "sFclShopLines"}`: the C expression of that address), as a string literal when the pointee is `char`
and the address holds a string, or as a registered function's name; any other pointer value is refused. The retail bytes at
`addr` initialise it (`f32` values as the shortest literal that rounds back). `"bss": true` defines a zero-initialised object
instead (`static TYPE name; // addr`, `type` is the C type text; `count` makes an array) for a variable only one unit uses; an
alias `#define sName D_xxxxxxxx` of the same name is dropped. A table the code reaches through another base
(`D_005DABF0[id]` for a table at 005dfa10: the compiler folded `id - 1000` into the address) has no spelling of its own:
`"anchor": "00171110"` puts the definition before that function and the caller rewrites the function to index it. A table
that only another table points to (the step lists of a schedule) has `"before": "sSchedules"`: it is defined right before that
table's definition, in plan order, and the pointing table names it through its `pointers`.

A table that is only read inside one translation unit is a `static const` of that unit in the original: the placeholder
`extern T D_xxxxxxxx[];` was only the decomp's way to reach retail's copy by address. The definition takes its place (the extern
lines of the unit go, every spelling of the address in the unit becomes the name), so the unit owns the object and a
reader sees its contents. After the rewrite the unit must keep every `tools/verify.py` row of build/verify.json,
`tools/link_report.py --explain` must say "nothing to explain", and the literal and reloc audits must stay clean (the
tools/lit_accept.py acceptance); a file that fails is restored. A table another unit reads is not a static: name it as a global
(docs/naming.md) instead. A table whose words are addresses (pointers to strings or code) needs symbol initialisers and is
refused here.
"""
from __future__ import annotations

import argparse
import json
import re
import struct
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
BASE = 0x100000
PLACEHOLDER = r"(?:DAT_|D_)%s"
SCALARS = {"char": ("B", 1), "u8": ("B", 1), "s8": ("b", 1), "u16": ("<H", 2), "s16": ("<h", 2), "u32": ("<I", 4), "s32": ("<i", 4),
           "f32": ("<f", 4), "float": ("<f", 4)}


def float_literal(value: float) -> str:
    for digits in range(1, 10):
        text = "%.*g" % (digits, value)
        if struct.unpack("<f", struct.pack("<f", float(text)))[0] == value:
            break
    if "." not in text and "e" not in text and "inf" not in text and "nan" not in text:
        text += ".0"
    return text + "f"


def element_text(kind: str, raw: bytes) -> str:
    fmt, size = SCALARS[kind]
    value = struct.unpack(fmt, raw[:size])[0]
    if kind in ("f32", "float"):
        if value != value or value in (float("inf"), float("-inf")):
            raise ValueError("non-finite float")
        return float_literal(value)
    if kind in ("u8", "u16", "u32") and value > 9:
        return "0x%x" % value
    return str(value)


_DEFS = {}
_FUNCS = {}


def struct_definition(image: bytes, entry: dict, defs: dict, functions: dict) -> str:
    """The definition text of a table of structs (or typedef'd arrays): the retail bytes written through the type."""
    import c_init as CI

    addr, name, kind, count = int(entry["addr"], 16), entry["name"], entry["type"], entry.get("count", 1)
    const = "const " if entry.get("const", True) else ""
    node = CI.type_node(kind, defs)
    resolver = CI.default_resolver(image, entry.get("pointers", {}), functions)
    if count == 1 and not entry.get("array"):
        value = CI.value_text(node, image, addr - BASE, resolver)
        sep = "" if kind.endswith("*") else " "     # `const char *name`, not `const char * name`
        if "\n" not in value:
            return f"static {const}{kind}{sep}{name} = {value}; // {addr:08x}\n"
        return f"static {const}{kind}{sep}{name} = // {addr:08x}\n{value};\n"
    body = CI.render_elements(image, addr, node, count, resolver)
    base, bracket, dims = kind.partition("[")           # `char[0x40]`: a table of arrays, `char name[N][0x40]`
    dims = bracket + dims if bracket else ""
    return f"static {const}{base.strip()} {name}[{count}]{dims} = // {addr:08x}\n{body};\n"


def render(image: bytes, entry: dict) -> str:
    """The `static const` definition text of one plan entry."""
    addr, name, kind, count = int(entry["addr"], 16), entry["name"], entry["type"], entry.get("count", 1)
    const = "const " if entry.get("const", True) else ""
    o = addr - BASE
    if entry.get("bss"):
        # a zero-initialised object (.bss / .sbss): no bytes in the image to read, the type text is the plan's own
        dims = f"[{count}]" if count != 1 or entry.get("array") else ""
        return f"static {kind} {name}{dims}; // {addr:08x}\n"
    if kind != "RwV3d" and kind not in SCALARS:
        return struct_definition(image, entry, _DEFS, _FUNCS)
    if kind == "RwV3d":
        items = []
        for i in range(count):
            x, y, z = struct.unpack_from("<3f", image, o + i * 12)
            items.append("{ %s, %s, %s }" % (float_literal(x), float_literal(y), float_literal(z)))
        body = items[0] if count == 1 else "{\n    " + ",\n    ".join(items) + ",\n}"
        head = f"static {const}RwV3d {name}" + ("" if count == 1 else f"[{count}]")
        return f"{head} = {body}; // {addr:08x}\n"
    fmt, size = SCALARS[kind]
    if kind in ("u32", "s32"):
        for i in range(count):
            word = struct.unpack_from("<I", image, o + i * 4)[0]
            if 0x5A0000 <= word < 0x9ACC80:
                raise ValueError(f"word {word:#x} at +{i * 4:#x} looks like an address: refused")
    items = [element_text(kind, image[o + i * size:o + (i + 1) * size]) for i in range(count)]
    cols = entry.get("cols")
    if cols:
        rows = [", ".join(items[r * cols:(r + 1) * cols]) for r in range(count // cols)]
        body = ",\n".join("    { %s }" % row for row in rows)
        return f"static {const}{kind} {name}[{count // cols}][{cols}] = // {addr:08x}\n{{\n{body},\n}};\n"
    if count == 1:
        return f"static {const}{kind} {name} = {items[0]}; // {addr:08x}\n"
    lines, row = [], []
    width = {1: 16, 2: 12, 4: 8}[size]
    for item in items:
        row.append(item)
        if len(row) == width:
            lines.append("    " + ", ".join(row) + ",")
            row = []
    if row:
        lines.append("    " + ", ".join(row) + ",")
    return f"static {const}{kind} {name}[{count}] = // {addr:08x}\n{{\n" + "\n".join(lines) + "\n};\n"


def apply_entries(entries: list, image: bytes, texts: dict, owner: str):
    """-> new texts {path: text}; the owner file gets the definitions, every file of the unit loses the externs and
    every spelling of each address becomes the name."""
    out = dict(texts)
    deferred = []
    for entry in entries:
        if entry.get("before"):
            # a table only another table points to: it has no spelling in the code, it is defined right before that table
            deferred.append((entry["before"], render(image, entry)))
            continue
        addr = int(entry["addr"], 16)
        spelling = re.compile(r"\b(?:DAT|D)_%08x\b" % addr, re.I)
        decl = re.compile(r"(?m)^[ \t]*extern[^\n;]*\b(?:DAT|D)_%08x\b[^\n;]*;[ \t]*(?://[^\n]*)?\n" % addr, re.I)
        definition = render(image, entry)
        for path, text in list(out.items()):
            # `#define sName D_xxxxxxxx` (the decompiler's role alias) goes when the entry takes that name
            out[path] = re.sub(r"(?m)^[ \t]*#[ \t]*define[ \t]+%s[ \t]+(?:DAT|D)_%08x[ \t]*(?://[^\n]*)?\n" % (re.escape(entry["name"]), addr), "", text, flags=re.I)
        placed = False
        for path, text in list(out.items()):
            if not spelling.search(text):
                continue
            m = decl.search(text)
            if path == owner and m and not placed:
                text = text[:m.start()] + definition + text[m.end():]
                placed = True
            text = decl.sub("", text)
            text = spelling.sub(entry["name"], text) if path != owner or placed else text
            out[path] = text
        if not placed:
            # no extern in the owner: the definition goes before the function (its `// FUN_` marker) of the owner's first use
            text = out[owner]
            use = spelling.search(text)
            if not use and entry.get("anchor"):
                # a table the code reaches through another base (an index folded into the address): no spelling to replace,
                # the plan names the function whose `// FUN_` marker the definition goes before
                am = re.search(r"(?mi)^// (?:FUN|func)_%s\b" % entry["anchor"], text)
                if not am:
                    raise ValueError(f"{entry['name']}: anchor {entry['anchor']} not found in {owner}")
                out[owner] = text[:am.start()] + definition + "\n" + text[am.start():]
                continue
            if not use:
                raise ValueError(f"{entry['name']}: no use of {addr:08x} in {owner}")
            marker = None
            for mm in re.finditer(r"(?m)^// (?:FUN|func)_[0-9A-Fa-f]{8}", text[:use.start()]):
                marker = mm
            at = marker.start() if marker else 0
            token = "@@NAME@@"
            text = text[:at] + definition.replace(entry["name"], token) + "\n" + text[at:]
            out[owner] = spelling.sub(entry["name"], text).replace(token, entry["name"])
    for target, definition in deferred:
        text = out[owner]
        m = re.search(r"(?m)^static [^\n=;]*\b%s\b" % re.escape(target), text)
        if not m:
            raise ValueError(f"before: the definition of {target} is not in {owner}")
        out[owner] = text[:m.start()] + definition + text[m.start():]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("plan")
    ap.add_argument("file")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--commit", metavar="MESSAGE")
    args = ap.parse_args(argv)
    import lit_accept as A
    import srcunits as SU

    plan = [e for e in json.loads(Path(args.plan).read_text(encoding="utf-8")) if e["file"] == args.file]
    if not plan:
        print("no entry for", args.file)
        return 0
    image = (REPO / "image.bin").read_bytes()
    owner = (REPO / args.file)
    unit_files = [Path(f) for f in SU.unit_files(SU.unit_of(owner))]
    texts, crlf = {}, {}
    for f in unit_files:
        raw = f.read_bytes().decode("latin-1")
        crlf[f] = "\r\n" in raw
        texts[f] = raw.replace("\r\n", "\n")
    if any(e["type"] not in SCALARS and e["type"] != "RwV3d" for e in plan):
        import c_init as CI
        import symnames
        _DEFS.update(CI.load_defs(texts.values()))
        names = dict(symnames.source_names()[0])
        names.update(symnames.registered())
        _FUNCS.update({a: n for n, a in names.items() if BASE <= a < 0x5A0000})
    try:
        new = apply_entries(plan, image, texts, owner)
    except ValueError as exc:
        print("refused:", exc)
        return 1
    if args.dry_run:
        for e in plan:
            print(render(image, e))
        return 0
    base = A.baseline()
    for f, t in new.items():
        if t != texts[f]:
            f.write_bytes((t.replace("\n", "\r\n") if crlf[f] else t).encode("latin-1"))
    ok, why = A.check(args.file, base)
    if not ok:
        for f in unit_files:
            f.write_bytes((texts[f].replace("\n", "\r\n") if crlf[f] else texts[f]).encode("latin-1"))
        print("restored:", why[:300])
        return 1
    print(args.file, "defined", len(plan))
    if args.commit:
        changed = [str(f.relative_to(REPO)) for f in unit_files if new[f] != texts[f]]
        message = args.commit.replace("{n}", str(len(plan))).replace("{stem}", owner.stem)
        subprocess.run(["git", "add", *changed], cwd=REPO)
        subprocess.run(["git", "commit", "-q", "-m", message, "-m", "\n".join(f"{e['addr']} {e['name']}" for e in plan)], cwd=REPO)
        print(subprocess.run(["git", "log", "--oneline", "-1"], cwd=REPO, capture_output=True, text=True).stdout.strip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
