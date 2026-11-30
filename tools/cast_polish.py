"""Casts a lifted Persona 4 body carries that change nothing.

A twin lifted by tools/port_p4.py and tools/twin_cleanup.py keeps the spelling of its P4 file, whose
generator wrote a cast around nearly every operand: `(u32)0`, `(int)((int)x)`,
`(BtlAction *)((s32)formation)`, `(u32)flags` for a `u32 flags`.  None of them changes the code
the compiler emits, and a body read for what it does is easier without them, so this module removes
them.  It is pure text: the caller compiles and verifies, and keeps the original when the polished
body stops matching.

    polish_function(text, pointee_types)   all of the below, in order
    drop_literal_casts / drop_double_casts / drop_pointer_round_trips
    strip_identity_casts                   `(u32)flags` where flags is declared u32
    retype_cast_parameters                 `f(u8 *x)` whose every use is `(S *)x` -> `f(S *x)`
"""
from __future__ import annotations

import re

import c_items as C

INT_TYPE = (r"(?:u8|u16|u32|u64|s8|s16|s32|s64|int|long|short|char|"
            r"unsigned(?:\s+(?:int|char|short|long))?|signed(?:\s+(?:int|char|short|long))?)")
LITERAL_CAST = re.compile(r"\(\s*" + INT_TYPE + r"\s*\)\s*(0[xX][0-9A-Fa-f]+|\d+)(?![\w.])")
DOUBLE_CAST = re.compile(r"\(\s*(int|s32|u32)\s*\)\s*\(\s*\(\s*\1\s*\)\s*(\w+)\s*\)")
POINTER_ROUND_TRIP = re.compile(
    r"\(\s*([A-Za-z_]\w*(?:\s+\w+)*\s*\*+)\s*\)\s*\(\s*\(\s*(?:int|s32|u32)\s*\)\s*(\w+)\s*\)")
DECLARED = re.compile(
    r"(?:^|[(,;{])\s*((?:unsigned\s+|signed\s+)?(?:u8|u16|u32|s8|s16|s32|int|short|long|char))\s+(\w+)\s*(?=[,;)=\[])", re.M)
IDENTITY_CANDIDATE = re.compile(
    r"\(\s*((?:unsigned\s+|signed\s+)?(?:u8|u16|u32|s8|s16|s32|int|short|long|char))\s*\)\s*(\w+)\b(?!\s*[(\[.\-])")
NEUTRAL_INT_VIEW = re.compile(r"\(\s*(?:int|s32|u32)\s*\)\s*(?:\(\s*)?$")


def _split(function_text: str) -> tuple[str, str]:
    head, brace, body = function_text.partition("{")
    return (head + brace, body) if brace else (function_text, "")


def _sub_all(body: str, pattern: re.Pattern, repl) -> str:
    blank = C.blank_out(body)
    out, pos = [], 0
    for m in pattern.finditer(blank):
        if m.start() < pos:
            continue
        out.append(body[pos:m.start()])
        out.append(repl(m))
        pos = m.end()
    out.append(body[pos:])
    return "".join(out)


def drop_literal_casts(body: str) -> str:
    """`(u32)0` -> `0`: an integer literal converts on its own."""
    return _sub_all(body, LITERAL_CAST, lambda m: m.group(1))


def drop_double_casts(body: str) -> str:
    """`(int)((int)x)` -> `(int)x`."""
    return _sub_all(body, DOUBLE_CAST, lambda m: f"({m.group(1)}){m.group(2)}")


def drop_pointer_round_trips(body: str) -> str:
    """`(T *)((s32)x)` -> `(T *)x`: a pointer sent through an integer and back."""
    return _sub_all(body, POINTER_ROUND_TRIP, lambda m: f"({m.group(1)}){m.group(2)}")


def drop_member_casts(body: str) -> str:
    """`(u8)(x)->unit->genus` -> `x->unit->genus` and `(code *)((code)f)` -> `(code *)f`.

    The unit's genus is a u8 and its charId a u16 already, and the inner cast of a function pointer
    is the one the outer cast repeats; parentheses that wrapped a lone identifier go with them."""
    def member(m):
        return m.group(2)
    body = _sub_all(body, re.compile(r"\(\s*u8\s*\)\s*(\(*(?:\(\s*\w+\s*\*\s*\)\s*)?\(?\w+\)?->unit->genus\b)"), lambda m: m.group(1))
    body = _sub_all(body, re.compile(r"\(\s*u16\s*\)\s*(\(*(?:\(\s*\w+\s*\*\s*\)\s*)?\(?\w+\)?->unit->charId\b)"), lambda m: m.group(1))
    body = _sub_all(body, re.compile(r"\(\s*code\s*\*\s*\)\s*\(\s*\(\s*code\s*\*?\s*\)\s*&?(\w+)\s*\)"), lambda m: f"(code *){m.group(1)}")
    return _sub_all(body, re.compile(r"(?<![\w)\]])\(\s*(\w+)\s*\)->"), lambda m: f"{m.group(1)}->")


def strip_identity_casts(function_text: str) -> str:
    """`(u32)flags` where flags is declared u32 (parameter or local) -> `flags`."""
    head, body = _split(function_text)
    if not body:
        return function_text
    types: dict[str, str] = {}
    for m in DECLARED.finditer(head + body):
        types.setdefault(m.group(2), re.sub(r"\s+", " ", m.group(1)))
    blank = C.blank_out(body)
    out, pos = [], 0
    for m in IDENTITY_CANDIDATE.finditer(blank):
        if m.start() < pos or types.get(m.group(2)) != re.sub(r"\s+", " ", m.group(1)):
            continue
        before = blank[:m.start()].rstrip()
        if before.endswith(")") and re.search(r"\(\s*[A-Za-z_]\w*(?:\s+\w+)*\s*\**\s*\)$", before):
            continue                           # a cast of a cast stays as it is
        out.append(body[pos:m.start()])
        out.append(m.group(2))
        pos = m.end()
    out.append(body[pos:])
    return head + "".join(out)


def retype_cast_parameters(function_text: str, pointee_types: set[str]) -> str:
    """`T f(u8 *x)` whose every use of x is `(S *)x` / `(S *)(x)` for one struct S -> `S *x`.

    The cast was the only thing that said what x is; saying it in the parameter list is the same
    code.  Integer views `(int)x` stay valid.  Several struct types on one parameter leave it alone."""
    head, body = _split(function_text)
    if not body or not pointee_types:
        return function_text
    struct_cast = "|".join(map(re.escape, sorted(pointee_types)))
    for m in list(re.finditer(r"(?:u8|void|char)\s*\*\s*(\w+)\s*(?=[,)])", head)):
        name = m.group(1)
        uses = list(re.finditer(r"(?<![\w.>])" + re.escape(name) + r"\b", C.blank_out(body)))
        casts: set[str] = set()
        ok = bool(uses)
        for u in uses:
            before = body[:u.start()]
            if NEUTRAL_INT_VIEW.search(before):
                continue
            c = re.search(r"\(\s*(" + struct_cast + r")\s*\*\s*\)\s*(?:\(\s*)?$", before)
            if c is None:
                ok = False
                break
            casts.add(c.group(1))
        if not ok or len(casts) != 1:
            continue
        typ = next(iter(casts))
        body = re.sub(r"\(\s*" + re.escape(typ) + r"\s*\*\s*\)\s*(?:\(\s*" + re.escape(name)
                      + r"\s*\)|(?<![\w.>])" + re.escape(name) + r"\b)", name, body)
        head = head[:m.start()] + f"{typ} *{name}" + head[m.end():]
    return head + body


STEPS = ("literal", "double", "round_trip", "member", "identity", "retype")


def polish_function(function_text: str, pointee_types: set[str] | None = None, steps=STEPS) -> str:
    """The steps above on one function (marker line, definition and body)."""
    head, body = _split(function_text)
    if not body:
        return function_text
    if "literal" in steps:
        body = drop_literal_casts(body)
    if "double" in steps:
        body = drop_double_casts(body)
    if "round_trip" in steps:
        body = drop_pointer_round_trips(body)
    if "member" in steps:
        body = drop_member_casts(body)
    text = head + body
    if "identity" in steps:
        text = strip_identity_casts(text)
    if "retype" in steps:
        text = retype_cast_parameters(text, pointee_types or set())
        if "member" in steps:                  # `(action)->unit` left behind by the retyped parameter
            head, body = _split(text)
            text = head + drop_member_casts(body)
    return text


# ------------------------------------------------------------------ driver

def main() -> int:
    """python tools/cast_polish.py FILE [--addr XXXXXXXX ...] [--from-report REPORT.json ...]

    Polish the listed functions of one unit, keeping each only if the unit still compiles and the
    function (and every other function) keeps its verify status."""
    import argparse
    import json
    import tempfile

    import toolchain as TC
    import twin_cleanup as T
    import verify as V

    ap = argparse.ArgumentParser(description=main.__doc__)
    ap.add_argument("file")
    ap.add_argument("--addr", action="append", default=[], help="function address (hex); repeatable")
    ap.add_argument("--from-report", action="append", default=[],
                    help="a twin_cleanup report: polish the functions it kept in FILE")
    ap.add_argument("--pointee", action="append", default=["BtlAction"],
                    help="struct types a `u8 *` parameter may be retyped to")
    ap.add_argument("--steps", default=",".join(STEPS), help="comma-separated subset of " + ", ".join(STEPS))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    rel = T.Path(args.file).resolve().relative_to(T.REPO).as_posix()
    wanted = {int(a, 16) for a in args.addr}
    for rep in args.from_report:
        data = json.loads(T.Path(rep).read_text()).get(rel, {})
        wanted |= {int(k["addr"], 16) for k in data.get("kept", [])}
    path = T.REPO / rel
    cfg = V.load_config()
    sizes = json.loads((V.TOOLS / "slus21621_functions.json").read_text())
    retail = V.RetailElf(cfg["retail_elf"], expect_sha1=sizes.get("sha1"))
    original = path.read_bytes()
    crlf = b"\r\n" in original
    text0 = original.decode("utf-8", errors="surrogateescape").replace("\r\n", "\n")

    def write(text: str) -> None:
        path.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8", errors="surrogateescape"))

    def status() -> dict[int, str]:
        bounds = sorted({int(a, 16) for a in sizes["windows"]} | {int(a, 16) + w for a, w in sizes["windows"].items() if w}
                        | {mk["addr"] for mk in V.scan_markers(path)})
        with tempfile.TemporaryDirectory() as td:
            rows = V.verify_file(path, cfg, retail, bounds, T.Path(td))
        return {(int(r["addr"], 16) if isinstance(r["addr"], str) else r["addr"]): r["status"] for r in rows}

    write(text0)
    base = status()
    spans = T.find_spans(text0)
    new_bodies: dict[int, str] = {}
    for addr in sorted(wanted):
        span = spans.get(addr)
        if span is None or base.get(addr) != "MATCH":
            continue
        old = "\n".join(text0.split("\n")[span.marker:span.end + 1])
        new = polish_function(old, set(args.pointee), tuple(args.steps.split(",")))
        if new != old:
            new_bodies[addr] = new
    print(f"{len(new_bodies)} of {len(wanted)} function(s) change")
    active = dict(new_bodies)
    for _round in range(8):
        text = text0
        for addr in sorted(active, reverse=True):
            span = T.find_spans(text)[addr]
            lines = text.split("\n")
            lines[span.marker:span.end + 1] = active[addr].split("\n")
            text = "\n".join(lines)
        for addr in sorted(active):
            # a retyped parameter list must also reach the unit's prototype of the function
            span = T.find_spans(text)[addr]
            at = T.find_declaration(text, span.name)
            sig = T.signature_of("\n".join(text.split("\n")[span.marker:span.end + 1]))
            if at is not None:
                lines = text.split("\n")
                if " ".join(lines[at].split()).rstrip(";") != sig:
                    lines[at] = ("extern " if lines[at].lstrip().startswith("extern") else "") + sig + ";"
                    text = "\n".join(lines)
        write(text)
        with tempfile.TemporaryDirectory() as td:
            ok, log = TC.compile_unit(path, cfg, T.Path(td) / "x.o", cwd=T.REPO)
        bad: set[int] = set()
        if not ok:
            current = T.find_spans(text)
            for line, _msg in T.parse_mwcc_errors(log, path.name):
                owner = next((a for a, s in current.items() if s.marker <= line - 1 <= s.end), None)
                if owner in active:
                    bad.add(owner)
            if not bad:
                print("compile error that is not in a polished function; giving up")
                write(text0)
                return 1
        else:
            now = status()
            bad = {a for a in active if now.get(a) != "MATCH"}
        print(f"round {_round}: {len(active)} polished, {len(bad)} rejected")
        if not bad:
            break
        for a in bad:
            active.pop(a, None)
    if args.dry_run or not active:
        write(text0)
    print(f"kept {len(active)} of {len(new_bodies)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
