#!/usr/bin/env python3
"""Re-point WRONG_SYMBOL functions at the data symbol retail really uses.

tools/verify.py reports WRONG_SYMBOL when a MATCH function's gp-relative or %hi/%lo
relocation names a symbol whose address plus addend cannot encode retail's immediate.  The
bytes agree because the field is masked; the symbol is simply the wrong one (a P4 address
that leaked in, a sibling table, two neighbours swapped).  Retail's immediate says exactly
which address it reads, so for an address-named symbol (`D_`/`DAT_`/`PTR_LAB_`/`xGp`, with
or without the `_abs` suffix) the fix is mechanical:

    symbol N (address a) is used with retail address A where our address was a + add
      -> every use of N in this function becomes the symbol M at (a + A - ours)

M is the recovered name at that address (config/symbols_recovered.txt) or, failing that,
the project's address-encoded spelling (`D_%08x`, `DAT_%08x`, `iGpffff....`) and is declared
with N's own type.  Nothing is aliased: no `#pragma alias`, no per-use cast.

    python tools/fix_data_symbols.py --report build/report.json [--write] [--file src/x.c]

Not touched (reported for hand work): a function whose symbol has uses that are right as well
as wrong, one symbol reaching two different retail addresses, and named globals
(`gGlobalWork`, `gPcs`) whose problem is a member offset or an array index rather than the
object.  `--write` edits the sources, re-verifies each file and reverts any function that does
not come back as MATCH.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import c_items as C  # noqa: E402
import verify as V  # noqa: E402

REPO = V.REPO
ADDRESS_NAMED = re.compile(
    r"(?:D|DAT|PTR_LAB|PTR_DAT|PTR_FUN|PTR|FUN|func|jtbl|LAB)_([0-9a-fA-F]{8})(?:_abs)?|[a-z]?[a-z]Gp([0-9a-f]{8})(?:_abs)?")


def s16(value: int) -> int:
    return value - 0x10000 if value & 0x8000 else value


def findings(row: dict, gp: int, table: dict) -> dict:
    """symbol -> {"address", "deltas", "good"} for the relocations of a WRONG_SYMBOL row."""
    per: dict[str, dict] = collections.defaultdict(lambda: {"address": None, "deltas": set(), "good": 0})
    pending = None
    for rel in row["relocations"]:
        rtype, name = rel["r_type"], rel.get("symbol") or ""
        if rtype not in (5, 6, 7) or "retail_imm" not in rel or "addend" not in rel:
            pending = None
            continue
        address = V.resolve_symbol(name, gp, table)
        if address is None:
            pending = None
            continue
        imm, addend = int(rel["retail_imm"], 16), int(rel["addend"], 16)
        if rtype == 7:
            retail, ours = gp + s16(imm), address + s16(addend)
        elif rtype == 5:
            pending = (name, imm)
            continue
        elif pending and pending[0] == name:
            retail, ours = (pending[1] << 16) + s16(imm), address + s16(addend)
        else:
            pending = None
            continue
        pending = None
        entry = per[name]
        entry["address"] = address
        if retail == ours:
            entry["good"] += 1
        else:
            entry["deltas"].add(retail - ours)
    return per


def spelling(old: str, target: int, gp: int, recovered: dict[int, str]) -> str:
    """Name of the symbol at `target`, in the style of the one it replaces.

    An `_abs` suffix is kept: it is the project's marker for the array spelling that makes the
    compiler address the object absolutely instead of through gp, and the body depends on it."""
    suffix = "_abs" if old.endswith("_abs") else ""
    if target in recovered:
        return recovered[target] + suffix
    gp_style = re.fullmatch(r"([a-z]?[a-z])Gp[0-9a-f]{8}(?:_abs)?", old)
    if gp_style:
        return f"{gp_style.group(1)}Gp{(target - gp) & 0xFFFFFFFF:08x}{suffix}"
    encoded = ADDRESS_NAMED.fullmatch(old)
    digits = encoded.group(1) if encoded and encoded.group(1) else ""
    upper = any(c in "ABCDEF" for c in digits)
    kind = next((k for k in ("FUN", "func", "jtbl", "LAB") if old.startswith(k + "_")), None)         or ("DAT" if old.startswith("DAT_") else "D")
    return (f"{kind}_{target:08X}" if upper else f"{kind}_{target:08x}") + suffix


def function_span(lines: list[str], blank: list[str], marker_line: int) -> tuple[int, int] | None:
    """(first body line, last line) of the function whose marker is at `marker_line` (1-based)."""
    start = marker_line  # 0-based index of the line after the marker
    depth, started = 0, False
    for j in range(start, len(lines)):
        for ch in blank[j]:
            if ch == "{":
                depth += 1
                started = True
            elif ch == "}":
                depth -= 1
        if started and depth == 0:
            return start, j
    return None


def find_declaration(text: str, name: str) -> str | None:
    """The declaration statement of a variable, as written, without `extern`/`static`."""
    blank = C.blank_out(text)
    plain = None
    for m in re.finditer(r"(?<![\w.])" + re.escape(name) + r"(?!\w)", blank):
        line_start = blank.rfind(chr(10), 0, m.start()) + 1
        if blank[line_start:m.start()].lstrip().startswith("#"):
            continue                                    # a #pragma or #define, not a declaration
        floor = max(blank.rfind(";", 0, m.start()), blank.rfind("}", 0, m.start()), blank.rfind("{", 0, m.start()))
        for directive in re.finditer(r"^[ \t]*#.*$", blank[:m.start()], re.M):
            floor = max(floor, directive.end())
        end = blank.find(";", m.end())
        if end < 0:
            continue
        stmt = " ".join(blank[floor + 1:end].split())
        if re.match(r"extern\b", stmt) and not re.search(r"=|\breturn\b", stmt):
            return re.sub(r"^(?:extern|static)\s+", "", stmt)
        head = stmt[:stmt.find(name)].strip() if name in stmt else ""
        if plain is None and head and not re.search(r"[=(]|\breturn\b", head)                 and re.fullmatch(r"(?:\[[^\]]*\]\s*)*", stmt[stmt.find(name) + len(name):].strip()):
            plain = re.sub(r"^(?:extern|static)\s+", "", stmt)
    return plain


def headers_of(path: Path) -> set[str]:
    """Repo-relative headers a source reaches with its own include roots."""
    from port_p4 import p3_header_closure
    try:
        return p3_header_closure(path.relative_to(REPO).as_posix())
    except (OSError, KeyError, ValueError):
        return set()


def find_prototype(text: str, name: str) -> str | None:
    from port_p4 import find_prototype as find
    found = find(text, name)
    return found


def declares_only(line: str, name: str) -> bool:
    """True for a one-line `extern ... name ...;` that declares nothing but `name`."""
    m = re.match(r"\s*extern\b([^;{}]*);\s*$", line)
    if not m or not re.search(r"(?<![\w.])" + re.escape(name) + r"\b", m.group(1)):
        return False
    depth = 0
    for ch in m.group(1):
        depth += (ch in "([") - (ch in ")]")
        if ch == "," and depth == 0:
            return False
    return True


def retire_declarations(lines: list[str], names: set[str]) -> str:
    """Drop the file-scope `extern` line and `#pragma alias` line of every name no code uses now."""
    text = "\n".join(lines)
    blank = C.blank_out(text).split("\n")
    used = collections.Counter()
    for line in blank:
        if line.lstrip().startswith("#") or re.match(r"\s*extern\b[^;]*;\s*$", line):
            continue
        for ident in C.IDENT.findall(line):
            used[ident] += 1
    drop = set()
    for index, line in enumerate(blank):
        for name in names:
            if used[name]:
                continue
            if re.match(r"\s*#\s*pragma\s+alias\s+" + re.escape(name) + r"\s", line) \
                    or declares_only(line, name):
                drop.add(index)
    return "\n".join(line for index, line in enumerate(text.split("\n")) if index not in drop)


def rename_tokens(text: str, mapping: dict[str, str]) -> str:
    blank = C.blank_out(text)
    out, pos = [], 0
    for m in C.IDENT.finditer(blank):
        new = mapping.get(m.group(0))
        if new is not None:
            out.append(text[pos:m.start()])
            out.append(new)
            pos = m.end()
    out.append(text[pos:])
    return "".join(out)


class Fixer:
    def __init__(self, report: Path):
        self.rows = [r for r in json.loads(report.read_text())["results"] if r["status"] == "WRONG_SYMBOL"]
        self.gp, self.table = V.symbol_tables()
        self.recovered = {a: n for n, a in self.table.items() if not ADDRESS_NAMED.fullmatch(n)}
        self.manual: list[tuple[str, str, str]] = []

    def plan(self, row: dict) -> dict[str, str] | str:
        """symbol -> replacement for one function, or the reason it needs hand work."""
        mapping: dict[str, str] = {}
        for name, entry in findings(row, self.gp, self.table).items():
            if not entry["deltas"]:
                continue
            if not ADDRESS_NAMED.fullmatch(name):
                return f"{name} is a named global: the member offset or index is wrong, not the object"
            if len(entry["deltas"]) > 1:
                return f"{name} reaches several retail addresses ({sorted(entry['deltas'])})"
            if entry["good"]:
                return f"{name} also has {entry['good']} correct use(s) in this function"
            delta = next(iter(entry["deltas"]))
            target = entry["address"] + delta
            if target == self.gp:
                return f"{name}: the body offsets from gp itself; retail names the object at {entry['address'] + delta + 0:#x}"
            mapping[name] = spelling(name, target, self.gp, self.recovered)
        return mapping or "no relocation to repair"

    def declaration(self, path: Path, file_text: str, name: str) -> str | None:
        """How `name` is declared in the file or the headers it reaches, as written."""
        found = find_declaration(file_text, name) or find_prototype(file_text, name)
        for header in () if found else sorted(headers_of(path)):
            text = (REPO / header).read_text(encoding="utf-8", errors="replace")
            found = find_declaration(text, name) or find_prototype(text, name)
            if found:
                break
        return found

    def reconcile(self, path: Path, file_text: str, body: str, old: str, new: str, token: str):
        """-> (new body, declaration to add or None) or None when old and new cannot share a type.

        `new` may already be declared in the file; the body then adapts to that type when the
        two differ only in being a scalar or an array of the same thing (`N[0]` <-> `M`).  The body
        gets `token` in place of `old`; the caller swaps tokens for names once every symbol is
        done, so a permutation of names (A->B and B->A) cannot chain."""
        if re.search(r"\bextern\b[^;{}]*(?<![\w.])" + re.escape(old) + r"\b", C.blank_out(body)):
            return rename_tokens(body, {old: token}), None      # declared inside this function
        old_decl = self.declaration(path, file_text, old)
        if old_decl is None:
            return None
        new_decl = self.declaration(path, file_text, new)
        mapping = {old: token}
        if new_decl is None:
            add = "extern " + re.sub(r"(?<![\w.])" + re.escape(old) + r"\b", new, old_decl) + ";"
            return rename_tokens(body, mapping), add
        shape = lambda decl, name: (re.sub(r"\s+", " ", re.sub(r"(?<![\w.])" + re.escape(name) + r"\b.*$", "", decl)).strip(),  # noqa: E731
                                    "[" in decl)
        (old_type, old_array), (new_type, new_array) = shape(old_decl, old), shape(new_decl, new)
        if old_type != new_type and re.sub(r"\bconst\b", "", old_type).split() != re.sub(r"\bconst\b", "", new_type).split():
            return None
        if old_array == new_array:
            return rename_tokens(body, mapping), None
        blank = C.blank_out(body)
        uses = [m for m in C.IDENT.finditer(blank) if m.group(0) == old]
        if old_array and not new_array:
            if all(re.match(r"\s*\[\s*0\s*\]", blank[u.end():]) for u in uses):
                return re.sub(r"(?<![\w.])" + re.escape(old) + r"\s*\[\s*0\s*\]", token, body), None
            return None
        return re.sub(r"(?<![\w.])" + re.escape(old) + r"(?![\w\[])", token + "[0]", body), None

    def apply(self, path: Path, edits: list[tuple[dict, dict[str, str]]]) -> list[int]:
        """Rewrite the functions of one file; -> the marker addresses actually edited."""
        raw = path.read_bytes().decode("utf-8", errors="replace")
        # split on \n only: a trailing \r stays on its line, so mixed line endings survive
        lines = raw.split("\n")
        blank = C.blank_out("\n".join(lines)).split("\n")
        markers = {m["addr"]: m for m in V.scan_markers(path, follow_parts=False)}
        edited: list[int] = []
        declarations: set[tuple[int, str]] = set()
        file_text = "\n".join(lines)
        for row, mapping in sorted(edits, key=lambda e: int(e[0]["addr"], 16), reverse=True):
            marker = markers.get(int(row["addr"], 16))
            span = function_span(lines, blank, marker["line"]) if marker else None
            if span is None:
                continue
            first, last = span
            body = "\n".join(lines[first:last + 1])
            new_body, adds, ok = body, [], True
            tokens = {}
            for index, (old, new) in enumerate(mapping.items()):
                tokens[f"__ws_symbol_{index}__"] = new
                result = self.reconcile(path, file_text, new_body, old, new, f"__ws_symbol_{index}__")
                if result is None:
                    ok = False
                    break
                new_body, add = result
                if add:
                    adds.append(add)
            if not ok:
                continue
            new_body = rename_tokens(new_body, tokens)
            if new_body == body:
                continue
            edited.append(int(row["addr"], 16))
            lines[first:last + 1] = new_body.split("\n")
            blank[first:last + 1] = C.blank_out(new_body).split("\n")
            declarations.update((marker["line"], add) for add in adds)
        earliest: dict[str, int] = {}                  # one declaration per symbol, before its first user
        for line_no, text in declarations:
            earliest[text] = min(line_no, earliest.get(text, line_no))
        for text, line_no in sorted(earliest.items(), key=lambda item: -item[1]):
            at = line_no - 1                            # the marker line, 0-based
            while at > 0 and lines[at - 1].lstrip().startswith("#pragma"):
                at -= 1
            eol = "\r" if lines[line_no - 1].endswith("\r") else ""
            lines[at:at] = [text + eol, eol]
        retired = {old for _row, mapping in edits for old in mapping}
        path.write_bytes(retire_declarations(lines, retired).encode("utf-8"))
        return edited


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--report", type=Path, required=True, help="full verify.py --json report")
    ap.add_argument("--file", action="append", default=[], help="only these source files")
    ap.add_argument("--write", action="store_true", help="edit the sources (default: plan only)")
    ap.add_argument("--manual-json", type=Path, help="write the functions needing hand work here")
    args = ap.parse_args()

    fixer = Fixer(args.report)
    by_file: dict[str, list[tuple[dict, dict[str, str]]]] = collections.defaultdict(list)
    for row in fixer.rows:
        rel = row["file"].replace("\\", "/")
        if args.file and rel not in args.file:
            continue
        plan = fixer.plan(row)
        if isinstance(plan, str):
            fixer.manual.append((rel, row["name"], plan))
        else:
            by_file[rel].append((row, plan))
    planned = sum(len(v) for v in by_file.values())
    print(f"{len(fixer.rows)} WRONG_SYMBOL functions: {planned} mechanical, {len(fixer.manual)} for hand work")
    if args.manual_json:
        args.manual_json.write_text(json.dumps(fixer.manual, indent=1))
    for rel, name, why in fixer.manual:
        print(f"  manual {rel} {name}: {why}")
    if not args.write:
        for rel, items in sorted(by_file.items()):
            for row, mapping in items:
                print(f"  {rel} {row['name']}: " + ", ".join(f"{o} -> {n}" for o, n in mapping.items()))
        return 0

    cfg = V.load_config()
    sizes = json.loads((V.TOOLS / "slus21621_functions.json").read_text())
    retail = V.RetailElf(cfg["retail_elf"], expect_sha1=sizes.get("sha1"))
    bounds = {int(a, 16) for a in sizes["windows"]}
    for address, window in sizes["windows"].items():
        if window:
            bounds.add(int(address, 16) + window)
    for src in sorted((REPO / "src").rglob("*.c")):
        bounds.update(m["addr"] for m in V.scan_markers(src))
    boundaries = sorted(bounds)

    def verify(path: Path) -> dict[int, str]:
        with tempfile.TemporaryDirectory(prefix="p3ws_") as td:
            rows = V.verify_file(path, cfg, retail, boundaries, Path(td))
        return {(r["addr"] if isinstance(r["addr"], int) else int(r["addr"], 16)): r["status"] for r in rows}

    fixed = 0
    for rel, items in sorted(by_file.items()):
        path = REPO / rel
        original = path.read_bytes()
        before = verify(path)
        undo = fixer.apply(path, items)
        after = verify(path)
        regress = [a for a, s in before.items() if s == "MATCH" and after.get(a) != "MATCH"]
        bad = [int(r["addr"], 16) for r, _m in items if after.get(int(r["addr"], 16)) != "MATCH"]
        if regress or bad:
            # redo the file with only the functions that came back (and broke nothing)
            path.write_bytes(original)
            keep = [(r, m) for r, m in items if int(r["addr"], 16) not in set(bad) | set(regress)]
            if keep:
                fixer.apply(path, keep)
                again = verify(path)
                lost = [a for a, s in before.items() if s == "MATCH" and again.get(a) != "MATCH"]
                if lost:
                    path.write_bytes(original)
                    keep = []
            for r, _m in items:
                if (r, _m) not in keep:
                    fixer.manual.append((rel, r["name"], "the renamed body no longer verifies MATCH"))
        fixed += len(keep) if (regress or bad) else len(items)
        print(f"  {rel}: {len(items)} planned, "
              f"{len(items) if not (regress or bad) else len(keep)} fixed")
    print(f"fixed {fixed} of {planned}; {len(fixer.manual)} left for hand work")
    if args.manual_json:
        args.manual_json.write_text(json.dumps(fixer.manual, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
