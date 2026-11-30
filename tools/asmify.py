#!/usr/bin/env python3
"""Replace raw first-party NONMATCHING C with INCLUDE_ASM, optionally in place.

Run with no files for a dry-run census (build/asmify_report.json). To apply,
name the files explicitly and verify each owning unit before committing. Use
--retain ADDR when removing a body changes a MATCH caller; report that exception.
See docs/linking.md for the fallback model and how to resume a function in C.
"""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
import json
from pathlib import Path
import re

import guard_nonmatching as guard
import plausibility_audit as pa
import protos
import srcunits as su
import verify

REPO = su.REPO
INCLUDE = guard.INCLUDE_LINE
IDENT = re.compile(r"\b[A-Za-z_]\w*\b", re.ASCII)
TRIVIA = re.compile(r'''/\*[\s\S]*?\*/|//[^\r\n]*|"(?:[^"\\]|\\[\s\S])*"|'(?:[^'\\]|\\[\s\S])*' ''', re.X)
DIRECTIVE = re.compile(r"^[ \t]*#[ \t]*(?:[^\r\n]*\\\r?\n)*[^\r\n]*", re.M)
MACRO = re.compile(r"[ \t]*#[ \t]*define[ \t]+([A-Za-z_]\w*)\b")
ALIAS = re.compile(r"[ \t]*#[ \t]*pragma[ \t]+alias[ \t]+([A-Za-z_]\w*)[ \t]+[A-Za-z_]\w*")
UNDEF = re.compile(r"[ \t]*#[ \t]*undef[ \t]+([A-Za-z_]\w*)\s*$")
IFNDEF = re.compile(r"[ \t]*#[ \t]*ifndef[ \t]+([A-Za-z_]\w*)\s*$")
ENDIF = re.compile(r"[ \t]*#[ \t]*endif\s*$")
ASM_LINE = re.compile(r"^[ \t]*INCLUDE_ASM[ \t]*\([^\n]*\);[^\n]*", re.M)
HEADER = re.compile(r'^[ \t]*#[ \t]*include[ \t]*[<"]([^>"\r\n]+)[>"]', re.M)
MEASURED = re.compile(r"\bnd\s*=?\s*\d+\b|\b[0-9]+/[0-9]+\s*(?:bytes?|B)\b", re.I)
CODEGEN = re.compile(r"\b(?:register.colou?ring|register allocation|schedul\w*|delay.slot|"
                     r"frame (?:gap|deficit|layout)|stack layout|saved.register|operand order|"
                     r"instruction order|tail.call|code shape|draw.sequence divergence)\b", re.I)
RESIDUAL_WORDS = re.compile(r"\b(?:residual|remaining|differ\w*|floor|gap|divergen\w*)\b", re.I)
DEREF_CAST = re.compile(r"\*\s*\([A-Za-z_]\w*[\w\s]*\*+\s*\)\s*\(")
SCALAR_PTR = re.compile(r"\b(?:[us](?:8|16|32|64)|int|char|float|f32)\s*\*\s*(\w+)\b")
ABS_VIEW = re.compile(r"\*\s*\(\s*(?:[A-Za-z_][\w\s]*\*+|"
                      r"[A-Za-z_]\w*\s*\*?\s*\(\s*\*\s*\*\s*\)\s*\([^()]*\))"
                      r"\s*\)\s*&\s*(?:DAT|D)_[0-9A-Fa-f]{8}\b")


def blank(text: str) -> str:
    return re.sub(r"[^\r\n]", " ", text)


def code(text: str) -> str:
    """Blank comments/literals but keep directives and original offsets."""
    return TRIVIA.sub(lambda m: blank(m[0]), text)


def identifiers(text: str) -> set[str]:
    return set(IDENT.findall(text))


def splice(text: str, edits: list[tuple[int, int, str]]) -> str:
    end = 0
    out = []
    for a, b, new in sorted(edits):
        if a < end:
            raise ValueError("overlapping source edits")
        out.extend((text[end:a], new))
        end = b
    out.append(text[end:])
    return "".join(out)


def hide_asm(text: str) -> str:
    # The no-op macro's symbol is not a C reference requiring a declaration.
    return ASM_LINE.sub(lambda m: blank(m[0]), text)


@dataclass
class Declaration:
    start: int
    end: int
    keys: set[str]
    uses: set[str]
    kind: str


def split_declarators(text: str):
    """Split a declaration on top-level commas, not array/argument commas."""
    depth = start = 0
    for at, ch in enumerate(text):
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        elif ch == "," and not depth:
            yield text[start:at]
            start = at + 1
    yield text[start:]


def names_declared(stmt: str) -> set[str]:
    # Strip array bounds (which are dependencies, not declarator names).
    stmt = re.sub(r"\[[^\[\]]*\]", " ", stmt).strip().rstrip(";")
    names = set()
    for i, decl in enumerate(split_declarators(stmt)):
        funptr = re.search(r"\(\s*\*+\s*(\w+)\s*\)\s*\(", decl)
        fun = re.search(r"\b([A-Za-z_]\w*)\s*\(", decl)
        obj = re.fullmatch(r"[\w\s*]*?\b([A-Za-z_]\w*)\s*", decl)
        match = funptr or fun or obj
        if not match or (i == 0 and not decl[:match.start(1)].strip()):
            return set()   # unfamiliar declarator; do not guess
        names.add(match[1])
    return names


def declarations(text: str) -> list[Declaration]:
    text = hide_asm(text)
    clean = protos.strip_trivia(text)
    out = []
    for start, end, item, kind in protos.top_level_items(text):
        content = clean[start:end]
        start += len(content) - len(content.lstrip())
        stmt = clean[start:end]
        if stmt.startswith("typedef ") or re.match(r"typedef\s", stmt):
            keys = protos.typedef_keys(item)
            # Multiple typedef declarators are conservatively left alone.
            if not keys or len(list(split_declarators(stmt))) != 1:
                continue
            for enum in re.finditer(r"\benum\b[^;{}]*\{([^{}]*)\}", stmt):
                for entry in split_declarators(enum[1]):
                    name = IDENT.match(entry.lstrip())
                    if name:
                        keys.add(name[0])
            what = "typedef"
        elif kind == "stmt" and re.match(r"(?:extern|static)\s", stmt) and not re.search(r"[={}#]", stmt):
            keys = names_declared(stmt)
            what = "declaration"
        elif kind == "stmt" and protos.prototype_name(stmt):
            keys = {protos.prototype_name(stmt)}
            what = "prototype"
        else:
            continue
        # Never erase a directive embedded in a statement.
        if keys and not DIRECTIVE.search(code(text[start:end])):
            out.append(Declaration(start, end, keys, identifiers(stmt) - keys, what))
    directive_code = code(text)
    directives = list(DIRECTIVE.finditer(directive_code))
    local_macros = {m[1] for at in directives if (m := MACRO.match(at[0]))}
    for i, at in enumerate(directives):
        m = MACRO.match(at[0]) or ALIAS.match(at[0])
        if m:
            start, end = at.span()
            key = {m[1]}
            kind = "macro" if m.re is MACRO else "alias"
            if kind == "macro" and 0 < i < len(directives) - 1:
                opening, closing = directives[i - 1], directives[i + 1]
                test = IFNDEF.match(opening[0])
                if (test and test[1] == m[1] and ENDIF.match(closing[0])
                        and not directive_code[opening.end():start].strip()
                        and not directive_code[end:closing.start()].strip()):
                    start, end = opening.start(), closing.end()
            out.append(Declaration(start, end, key, identifiers(at[0][m.end():]) - key, kind))
        elif (m := UNDEF.match(at[0])) and m[1] in local_macros:
            out.append(Declaration(at.start(), at.end(), {m[1]}, set(), "undef"))
    return out


def physical_line(text: str, a: int, b: int) -> tuple[int, int]:
    """Remove a complete declaration line only if it has no other statements."""
    start = text.rfind("\n", 0, a) + 1
    end = text.find("\n", b)
    end = len(text) if end == -1 else end + 1
    if not text[start:a].strip() and not code(text[b:end]).strip():
        # Do not consume the opening of a block comment that continues past EOL.
        tail = text[b:end]
        if "/*" not in tail or "*/" in tail:
            return start, end
    return a, b


def pasted_names(text: str, keys: set[str]) -> set[str]:
    """Protect names that a surviving macro could construct with `##`."""
    roots = set()
    for directive in DIRECTIVE.finditer(text):
        m = MACRO.match(directive[0])
        if not m or "##" not in directive[0]:
            continue
        body = directive[0][m.end():]
        header = re.match(r"\(([^()]*)\)", body)
        params = identifiers(header[1]) if header else set()
        if header and "..." in header[1]:
            params.add("__VA_ARGS__")
        if header:
            body = body[header.end():]
        pairs = re.findall(r"\b(\w+)\s*##\s*(\w+)\b", body)
        if len(pairs) != body.count("##"):
            return keys  # multiple pastes in a row or unfamiliar token kind
        for left, right in pairs:
            if left in params and right in params:
                return keys
            if left in params:
                roots.update(name for name in keys if name.endswith(right))
            elif right in params:
                roots.update(name for name in keys if name.startswith(left))
            else:
                roots.add(left + right)
    return roots


def prune_dead(text: str, removed: set[str], external: set[str], keep: set[str]):
    """Only consider declarations reachable from identifiers in removed bodies.

    Keep any candidate referenced by surviving source, even if the reference is in
    another preprocessor branch or is an unrelated identifier with the same spelling.
    Propagate liveness through declarations; typedef/extern/alias cycles with no root
    disappear together. Unrecognized declarations and initialized data are roots.
    """
    decls = declarations(text)
    by_key = {}
    for i, decl in enumerate(decls):
        for key in decl.keys:
            by_key.setdefault(key, []).append(i)
    candidates = set()
    pending = list(removed)
    while pending:
        for i in by_key.get(pending.pop(), ()):
            if i not in candidates:
                candidates.add(i)
                pending.extend(decls[i].uses)

    remaining = splice(hide_asm(text), [(decls[i].start, decls[i].end,
                                         blank(text[decls[i].start:decls[i].end]))
                                        for i in candidates])
    clean = code(remaining)
    # Inspect the paste definitions too: a candidate macro may turn out live
    # through an ordinary use, and in turn synthesize a declaration's name.
    roots = identifiers(clean) | external | keep | pasted_names(code(text), set(by_key))
    live = set()
    pending = list(roots.intersection(by_key))
    while pending:
        for i in by_key.get(pending.pop(), ()):
            if i in candidates and i not in live:
                live.add(i)
                pending.extend(decls[i].uses | decls[i].keys)
    dead = [decls[i] for i in sorted(candidates - live)]
    edits = [(*physical_line(text, d.start, d.end), "") for d in dead]
    return splice(text, edits), Counter(d.kind for d in dead)


def raw_layout(text: str) -> set[str]:
    """Catch stepped record accesses and scalar views beyond simple +constant regexes."""
    flags = set()
    for m in DEREF_CAST.finditer(text):
        depth = 1
        for i in range(m.end(), len(text)):
            ch = text[i]
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if not depth:
                    break
            elif ch in "+-" and depth == 1:
                # Don't mistake member selection or ++/-- for address math.
                before, after = text[i - 1], text[i + 1:i + 2]
                if before != ch and after not in (ch, ">"):
                    flags.add("raw_offset")
                    break
        if "raw_offset" in flags:
            break
    for name in SCALAR_PTR.findall(text):
        indexes = set(re.findall(rf"\b{re.escape(name)}\s*\[\s*(0x[0-9A-Fa-f]+)\s*\]", text))
        if indexes and (len(indexes) >= 3 or re.search(rf"\b{name}\s*=[^;]*->workData\b", text)):
            flags.add("flat_cursor")
        if re.search(rf"=\s*{name}\s*\+\s*\w+\s*\*\s*0x[0-9A-Fa-f]{{2,}}\b", text):
            flags.add("flat_cursor")
    if ABS_VIEW.search(text):
        flags.add("typed_alias")
    return flags


def classifier(context: str):
    clean = code(context)
    aliases = {a for a, b in pa.PRAGMA_ALIAS.findall(clean) if a != b}
    macros: dict[str, set[str]] = {}
    dependencies: dict[str, set[str]] = {}
    for directive in DIRECTIVE.finditer(clean):
        m = MACRO.match(directive[0])
        if m:
            macro = directive[0][m.end():]
            macros.setdefault(m[1], set()).update(
                name for name, rx in pa.PATTERNS.items() if rx.search(macro))
            macros[m[1]].update(raw_layout(macro))
            tokens = identifiers(macro)
            dependencies.setdefault(m[1], set()).update(tokens)
            if aliases & tokens:
                macros[m[1]].add("typed_alias")
    for _ in range(len(macros)):
        changed = False
        for name in macros:
            prior = len(macros[name])
            for other in dependencies[name] & macros.keys():
                macros[name].update(macros[other])
            changed |= len(macros[name]) != prior
        if not changed:
            break

    def classify(body: str, leading: str = "") -> list[str]:
        clean_body = code(body)
        found = {key for key, rx in pa.PATTERNS.items() if rx.search(clean_body)} | raw_layout(clean_body)
        tokens = identifiers(clean_body)
        if aliases & tokens:
            found.add("typed_alias")
        for token in tokens & macros.keys():
            found.update(macros[token])
        if not residual(body, leading)[0]:
            found.add("no_residual")
        return sorted(found)

    return classify


def residual(body: str, leading: str) -> tuple[str, bool]:
    """Return (one-line evidence, already written as a line comment inside body)."""
    for text, inside in ((body, True), (leading, False)):
        notes = []
        for m in TRIVIA.finditer(text):
            comment = m[0]
            if comment.startswith("/*"):
                notes.append((" ".join(re.sub(r"^\s*\* ?", "", row).strip()
                                       for row in comment[2:-2].splitlines()).strip(), False))
            elif comment.startswith("//"):
                # Group adjacent single-line comments, e.g. a register pair
                # explained across two lines. Do not join unrelated comments.
                tail = re.match(r"(?:\r?\n[ \t]*//[^\r\n]*)*", text[m.end():])[0]
                notes.append((" ".join(re.sub(r"^[ \t]*//[ \t]*", "", row)
                                       for row in (comment + tail).splitlines()).strip(), inside))
        for note, standard in notes:
            if note.startswith("Residual:") and note[9:].strip():
                return note[9:].strip(), standard
        for note, _ in notes:
            if CODEGEN.search(note) and RESIDUAL_WORDS.search(note):
                return note, False
        for note, _ in notes:
            if MEASURED.search(note):
                return "Compiler output still differs from retail; measured probe: " + note, False
    return "", False


def text_of(path: Path) -> str:
    return path.read_bytes().decode("latin-1")


def included_texts(path: Path, text: str, seen: set[Path]):
    for header in HEADER.findall(text):
        for base in (path.parent, REPO / "include", REPO / "src"):
            other = (base / header).resolve()
            if other.is_file():
                if other not in seen:
                    seen.add(other)
                    child = text_of(other)
                    yield child
                    yield from included_texts(other, child, seen)
                break


def transform(path: Path, folder: str, siblings: list[str], headers: list[str],
              retain: set[int], keep_decl: set[str], *, prune: bool = True):
    original = text_of(path)
    parts = original.splitlines(keepends=True)
    lines = [p.rstrip("\r\n") for p in parts]
    clean = verify.sanitize_c_lines(lines)
    ends = [0]
    for part in parts:
        ends.append(ends[-1] + len(part))
    external = identifiers(code("\n".join(siblings + headers)))
    classify = classifier("\n".join([original] + siblings + headers))
    edits = []
    funcs = []
    removed = set()
    prototypes = {}
    source_code = protos.strip_trivia(original)
    markers = verify.scan_markers(path, follow_parts=False)
    for k, marker in enumerate(markers):
        if not marker["nonmatching"] or marker["stub"] or not marker["name"]:
            continue
        name = marker["name"]
        record = dict(addr=f"{marker['addr']:08x}", name=name)
        funcs.append(record)
        if marker.get("asm_only"):
            record.update(kind="ASM")
            continue
        mark = marker["line"] - 1
        limit = markers[k + 1]["line"] - 1 if k + 1 < len(markers) else len(lines)
        span = guard.function_span(lines[:limit], clean[:limit], marker["line"])
        if span is None:
            record.update(kind="BLOCKED", reason="cannot locate a complete definition")
            continue
        a, b = span
        first = original[ends[mark]:ends[mark + 1]]
        eol = first[len(lines[mark]):] or "\n"
        body = original[ends[a]:ends[b + 1]]
        asm = f'INCLUDE_ASM("{folder}", {name});'
        previous = len(source_code[:ends[mark]].rstrip())
        leading = original[previous:ends[mark]] + original[ends[mark + 1]:ends[a]]
        evidence, inline_note = residual(body, leading)
        record.update(kind="RAW", flags=classify(body, leading))
        if evidence:
            record["residual"] = evidence
        if not record["flags"]:
            record["kind"] = "CLEAN"
        retain_c = record["kind"] == "CLEAN" or marker["addr"] in retain
        record["retained"] = marker["addr"] in retain
        prefix = lines[mark + 1:a]
        before = [i for i in range(mark + 1, a) if lines[i].strip() == "#ifdef NON_MATCHING"]
        guarded = marker.get("asm") is not None
        end = b + 1
        if guarded:
            # Recognize the old guard structurally rather than swallowing interstitial
            # declarations or unrelated conditional code before the next marker.
            end = next((i for i in range(b + 1, limit) if lines[i].strip() == "#endif"), -1)
            tail = [l.strip() for l in lines[b + 1:end] if l.strip()]
            if (len(before) != 1 or end == -1 or not tail or tail[0] != "#else"
                    or sum(bool(verify.INCLUDE_ASM_RE.match(l)) for l in tail[1:]) != 1
                    or any(l.startswith("#") for l in tail[1:])):
                record.update(kind="BLOCKED", reason="unrecognized INCLUDE_ASM guard")
                continue
            end += 1
        else:
            if before:
                record.update(kind="BLOCKED", reason="conditional definition without a recognized fallback")
                continue
        if retain_c:
            if not guarded:
                proto = guard.prototype(lines, clean, a)
                tail = f"#else{eol}{proto}{eol}{asm}{eol}#endif{eol}"
                edits.extend(((ends[a], ends[a], f"#ifdef NON_MATCHING{eol}"),
                              (ends[end], ends[end], ("" if body.endswith("\n") else eol) + tail)))
            if record["kind"] == "CLEAN" and not inline_note:
                block = next((m for m in TRIVIA.finditer(body)
                              if re.match(r"/\*[ \t]*Residual:", m[0])
                              and body[m.end():].startswith(("\r\n", "\n"))), None)
                if block:
                    edits.append((ends[a] + block.start(), ends[a] + block.end(),
                                  f"// Residual: {evidence}"))
                else:
                    relative = protos.strip_trivia(body).index("{") + 1
                    after_brace = ends[a] + relative
                    note = f"    // Residual: {evidence}"
                    if body[relative:].startswith(("\r\n", "\n")):
                        after_brace += 2 if body[relative:].startswith("\r\n") else 1
                        note += eol
                    else:
                        note = eol + note + eol
                    edits.append((after_brace, after_brace, note))
            continue
        dirs = [l for l in prefix if l.lstrip().startswith("#")]
        if any(not l.strip().startswith("#pragma ") and not MACRO.match(l)
               and l.strip() != "#ifdef NON_MATCHING" for l in dirs) or any(l.endswith("\\") for l in dirs):
            record.update(kind="BLOCKED", reason="unexpected directive preceding definition")
            continue
        # Keep non-wrapper directives at the same point, now before the marker
        # (which must be immediately above the plain INCLUDE_ASM line). The
        # normal dead-declaration pass can then drop body-only macros.
        prefix = "".join(l + eol for l in dirs if l.strip() != "#ifdef NON_MATCHING")
        edits.append((ends[mark], ends[end], prefix + lines[mark] + eol + asm + eol))
        removed.update(identifiers(code(body)))
        prototypes[name] = (guard.prototype(lines, clean, a), lines[mark], eol)

    text = splice(original, edits)
    # Restore a prototype only for a surviving reference in this translation unit.
    # Do not use foreign C units as a signal: they need their own declaration.
    # These prototypes must be present before pruning so their type dependencies
    # survive even if callers don't spell those types (e.g. a NULL argument).
    if prototypes:
        uses = identifiers(code(hide_asm(text) + "\n" + "\n".join(siblings + headers)))
        prior = declarations("\n".join(headers))
        header_symbols = {n for d in prior if d.kind in ("declaration", "prototype") for n in d.keys}
        before = declarations(text)
        edits = []
        for name, (proto, marker, eol) in prototypes.items():
            if name not in uses:
                continue
            offset = re.search(r"^" + re.escape(marker) + r"\r?$", text, re.M).start()
            existing = [d for d in before if name in d.keys and d.kind in ("declaration", "prototype")]
            for d in existing:
                static = re.match(r"static[ \t]+", text[d.start:d.end])
                if static:
                    edits.append((d.start, d.start + static.end(), ""))
            if name not in header_symbols and not any(d.start < offset for d in existing):
                edits.append((offset, offset, proto + eol))
        text = splice(text, edits)
    pruned = Counter()
    if removed and prune:
        text, pruned = prune_dead(text, removed, external, keep_decl)
    first_asm = ASM_LINE.search(text)
    if text != original and first_asm and INCLUDE not in text[:first_asm.start()].splitlines():
        # Unity parts sometimes have their first include midway through the file.
        # Put the macro definition before any fallback, not after a later import.
        eol = "\r\n" if "\r\n" in text else "\n"
        include = re.search(r"^[ \t]*#\s*include[^\r\n]*\r?\n", text[:first_asm.start()], re.M)
        at = include.end() if include else 0
        text = text[:at] + INCLUDE + eol + text[at:]
    return text, funcs, pruned


def expand_units(active: set[str]) -> set[str]:
    """A lane owns the whole translation unit, including textually included parts."""
    expanded = set(active)
    for rel in active:
        path = REPO / rel
        if path.is_file():
            expanded.update(su.rel(p) for p in su.unit_files(su.unit_of(path)))
    return expanded


def skipped(rel: str, active: set[str]) -> str | None:
    if rel.startswith(pa.THIRD_PARTY):
        return "third-party"
    if rel.startswith("src/Event/Fcl/"):
        return "Fcl lane"
    if rel in active:
        return "active lane"
    return None


def plan(path: Path, retain: set[int], keep_decl: set[str], *, prune=True):
    unit_files = su.unit_files(su.unit_of(path))
    raw = text_of(path)
    siblings = [text_of(p) for p in unit_files if p != path]
    seen = set(unit_files)
    headers = list(included_texts(path, raw, seen))
    for p, text in zip((p for p in unit_files if p != path), siblings):
        headers.extend(included_texts(p, text, seen))
    return transform(path, guard.unit_folder(path), siblings, headers, retain, keep_decl, prune=prune)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("files", nargs="*", type=Path)
    ap.add_argument("--apply", action="store_true", help="rewrite explicitly named files")
    ap.add_argument("--retain", action="append", default=[], type=lambda s: int(s, 16),
                    metavar="ADDR", help="keep a RAW C body behind the NON_MATCHING guard")
    ap.add_argument("--keep-decl", action="append", default=[], metavar="NAME")
    ap.add_argument("--no-prune", action="store_true", help="keep all file-local declarations")
    ap.add_argument("--report", type=Path, default=REPO / "build" / "asmify_report.json")
    args = ap.parse_args()
    if args.apply and not args.files:
        ap.error("--apply requires explicit source files")
    active_path = REPO / "build" / "active_lane_files.txt"
    active = expand_units({line.strip().replace("\\", "/")
                           for line in active_path.read_text().splitlines() if line.strip()}) if active_path.is_file() else set()
    report = {}
    totals = Counter()
    files = [(REPO / p).resolve() for p in args.files] if args.files else su.all_sources()
    for path in files:
        if path.suffix != ".c" or su.SRC not in path.parents or not path.is_file() or su.is_scratch(path):
            ap.error(f"not a source file: {path}")
        if args.apply and (reason := skipped(su.rel(path), active)):
            ap.error(f"refusing to edit {su.rel(path)}: {reason}")
    for path in files:
        rel = su.rel(path)
        reason = skipped(rel, active)
        if reason == "third-party":
            continue
        orig = text_of(path)
        if "NONMATCHING" not in orig:
            continue
        text, funcs, pruned = plan(path, set(args.retain), set(args.keep_decl), prune=not args.no_prune)
        counts = Counter(f["kind"] for f in funcs)
        if counts:
            if not reason:
                totals.update(counts)
            report[rel] = dict(counts=counts, functions=funcs, pruned=pruned,
                               lines_removed=orig.count("\n") - text.count("\n"))
            if reason:
                report[rel]["skipped"] = reason
        if args.apply and text != orig:
            path.write_bytes(text.encode("latin-1"))
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(dict(totals=totals, files=report), indent=2) + "\n", encoding="utf-8")
    print(f"{len(report)} files: {dict(totals)}; report {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
