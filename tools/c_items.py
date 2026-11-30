#!/usr/bin/env python3
"""Split a C source file into top-level items (a light, comment/string aware scan).

Used by tools/port_p4.py to lift a function and the declarations it needs out
of a Persona 4 unit.  This is not a C parser: it understands exactly as much as
a decomp unit needs - preprocessor lines, function definitions, declarations,
typedef/struct/union/enum definitions and initialised data - and records for
each item the identifiers it defines and the identifiers it mentions.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
KEYWORDS = frozenset("""
auto break case char const continue default do double else enum extern float for goto if
inline int long register return short signed sizeof static struct switch typedef union
unsigned void volatile while asm __asm__ __inline__ __attribute__
""".split())


@dataclass
class Item:
    kind: str                 # pp | func | decl | type | data | other
    start: int                # first line (0-based, inclusive)
    end: int                  # last line (0-based, inclusive)
    text: str
    defines: set[str] = field(default_factory=set)
    uses: set[str] = field(default_factory=set)
    static: bool = False
    marker: int | None = None  # retail address from a preceding `// FUN_` line
    cond: bool = False         # lies inside an #if/#ifdef group


def blank_out(text: str) -> str:
    """Same-length copy of `text` with comments and string/char literals blanked
    (newlines kept), so brace/paren/semicolon scanning cannot be fooled."""
    out = []
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if ch == "/" and nxt == "/":
            j = text.find("\n", i)
            j = n if j < 0 else j
            out.append(" " * (j - i))
            i = j
        elif ch == "/" and nxt == "*":
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append("".join(c if c == "\n" else " " for c in text[i:j]))
            i = j
        elif ch in "\"'":
            j = i + 1
            while j < n and text[j] != ch and text[j] != "\n":
                j += 2 if text[j] == "\\" else 1      # an escaped newline continues the literal
            j = min(j, n)
            closed = j < n and text[j] == ch
            out.append(ch + "".join(c if c == "\n" else " " for c in text[i + 1:j]) + (ch if closed else ""))
            i = j + 1 if closed else j
        else:
            out.append(ch)
            i += 1
    return "".join(out)


MARKER = re.compile(r"^\s*//\s*FUN_([0-9A-Fa-f]{8})\b")


def split_items(text: str) -> list[Item]:
    """Top-level items of `text`, in order.  Marker comments attach to the next item."""
    lines = text.split("\n")
    blank = blank_out(text).split("\n")
    items: list[Item] = []
    i = 0
    cond_depth = 0
    pending_marker: int | None = None
    n = len(lines)
    while i < n:
        raw, code = lines[i], blank[i]
        marker = MARKER.match(raw)
        if marker:
            pending_marker = int(marker.group(1), 16)
            i += 1
            continue
        stripped = code.strip()
        if not stripped:
            i += 1
            continue
        if stripped.startswith("#"):
            j = i
            while lines[j].rstrip().endswith("\\") and j + 1 < n:
                j += 1
            text_pp = "\n".join(lines[i:j + 1])
            item = Item("pp", i, j, text_pp)
            define = re.match(r"\s*#\s*define\s+([A-Za-z_]\w*)(.*)", blank_out(text_pp), re.S)
            if define:
                item.defines.add(define.group(1))
                item.uses = {t for t in IDENT.findall(define.group(2)) if t not in KEYWORDS}
            directive = re.match(r"\s*#\s*(\w+)", stripped)
            word = directive.group(1) if directive else ""
            if word in ("if", "ifdef", "ifndef"):
                cond_depth += 1
            item.cond = cond_depth > 0
            if word == "endif":
                cond_depth = max(0, cond_depth - 1)
            items.append(item)
            i = j + 1
            continue
        kr_end = _kr_function_end(blank, i)
        if kr_end is not None:
            body = "\n".join(lines[i:kr_end + 1])
            code_body = "\n".join(blank[i:kr_end + 1])
            head = code_body.split("{", 1)[0]
            name = re.search(r"([A-Za-z_]\w*)\s*\(", head).group(1)
            item = Item("func", i, kr_end, body, {name},
                        {t for t in IDENT.findall(code_body) if t not in KEYWORDS} - {name},
                        bool(re.search(r"\bstatic\b", head)))
            item.cond = cond_depth > 0
            item.marker = pending_marker
            pending_marker = None
            items.append(item)
            i = kr_end + 1
            continue
        # accumulate a declaration/definition until depth-0 `;` or a function body's `}`
        depth = paren = 0
        seen_brace = False
        header_done = False
        eq_at_top = False
        j = i
        end = None
        while j < n:
            c = blank[j]
            if c.strip().startswith("#") and depth == 0 and j != i:
                break
            for k, ch in enumerate(c):
                if ch == "(":
                    paren += 1
                elif ch == ")":
                    paren -= 1
                elif ch == "=" and depth == 0 and paren == 0:
                    eq_at_top = True
                elif ch == "{":
                    if depth == 0:
                        seen_brace = True
                        head = "\n".join(blank[i:j] + [c[:k]])
                        header_done = True
                        is_func = (not eq_at_top and "typedef" not in head
                                   and not re.search(r"\b(struct|union|enum)\b[^()]*$", head)
                                   and ")" in head)
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0 and seen_brace and is_func and not eq_at_top:
                        end = (j, k)
                        break
                elif ch == ";" and depth == 0 and paren == 0:
                    end = (j, k)
                    break
            if end is not None:
                break
            j += 1
        if end is None:
            end = (n - 1, len(lines[n - 1]))
        last = end[0]
        body = "\n".join(lines[i:last + 1])
        code_body = "\n".join(blank[i:last + 1])
        item = classify(body, code_body, i, last)
        item.cond = cond_depth > 0
        item.marker = pending_marker
        pending_marker = None
        items.append(item)
        i = last + 1
    return items


KR_HEAD = re.compile(r"^[A-Za-z_][\w\s*]*?\b([A-Za-z_]\w*)\s*\(\s*[A-Za-z_]\w*(?:\s*,\s*[A-Za-z_]\w*)*\s*\)\s*$")


def _kr_function_end(blank: list[str], i: int) -> int | None:
    """Last line of a K&R-style definition starting at line i, else None.

        u8 *Create(object, size)      <- identifier-only parameter list, no `;`
        u8 *object;                   <- parameter declarations
        u32 size;
        {                             <- body

    The generic scan would end the item at the first parameter declaration."""
    if not KR_HEAD.match(blank[i].strip()):
        return None
    n = len(blank)
    j = i + 1
    while j < n and blank[j].strip().endswith(";") and not blank[j].lstrip().startswith("{"):
        j += 1
    if j == i + 1 or j >= n or not blank[j].lstrip().startswith("{"):
        return None
    depth, k = 0, j
    while k < n:
        depth += blank[k].count("{") - blank[k].count("}")
        if depth == 0:
            return k
        k += 1
    return None


def classify(text: str, code: str, start: int, end: int) -> Item:
    idents = [m.group(0) for m in IDENT.finditer(code)]
    uses = {t for t in idents if t not in KEYWORDS}
    head = code.split("{", 1)[0]
    flat = " ".join(code.split())
    static = bool(re.search(r"\bstatic\b", head))
    defines: set[str] = set()
    if re.match(r"\s*typedef\b", code):
        kind = "type"
        tail = re.search(r"\}\s*([^;{}]*);\s*$", flat)
        if tail:                                     # typedef struct {..} A, *B;
            defines |= {t for t in IDENT.findall(tail.group(1)) if t not in KEYWORDS}
        else:                                        # typedef T (*Name)(..); / typedef T Name;
            m = re.search(r"\(\s*\*\s*([A-Za-z_]\w*)\s*\)", flat)
            if m:
                defines.add(m.group(1))
            else:
                defines |= set(IDENT.findall(re.sub(r"\[[^\]]*\]", "", flat))[-1:])
        tag = re.search(r"\b(?:struct|union|enum)\s+([A-Za-z_]\w*)", head)
        if tag:
            defines.add("tag:" + tag.group(1))
    elif re.match(r"\s*(?:struct|union|enum)\b[^=();]*\{", code) and re.search(r"\}\s*;\s*$", flat):
        kind = "type"
        tag = re.match(r"\s*(?:struct|union|enum)\s+([A-Za-z_]\w*)", code)
        if tag:
            defines.add("tag:" + tag.group(1))
        if code.lstrip().startswith("enum"):
            inner = code[code.index("{") + 1:code.rindex("}")]
            for part in inner.split(","):
                m = IDENT.match(part.strip())
                if m:
                    defines.add(m.group(0))
    elif "{" in code and re.search(r"\)\s*\{", code.split("=")[0]) and "=" not in head:
        kind = "func"
        m = re.search(r"([A-Za-z_]\w*)\s*\(", head)
        if m:
            defines.add(m.group(1))
    else:
        eq = _top_level_eq(code)
        decl = code if eq is None else code[:eq]
        decl_flat = " ".join(decl.split())
        decl_flat = re.sub(r"__attribute__\s*\(\((?:[^()]|\([^()]*\))*\)\)", " ", decl_flat)
        m = re.search(r"([A-Za-z_]\w*)\s*\(\s*(?:\*|[^)]*\))", decl_flat)
        is_proto = bool(re.search(r"[A-Za-z_]\w*\s*\([^()]*(?:\([^()]*\)[^()]*)*\)\s*;?\s*$", decl_flat)) \
            and not re.search(r"\(\s*\*", decl_flat.split("(")[0] + "(")
        if eq is not None or "{" in code:
            kind = "data"
        elif is_proto:
            kind = "decl"
        else:
            kind = "decl"
        if is_proto and eq is None:
            # the name sits right before the final parameter list: `RWASMAPI(void) RwFoo(int);`
            m2 = re.search(r"([A-Za-z_]\w*)\s*\([^()]*(?:\([^()]*\)[^()]*)*\)\s*;?\s*$", decl_flat)
            m2 = m2 or re.search(r"([A-Za-z_]\w*)\s*\(", decl_flat)
            if m2:
                defines.add(m2.group(1))
        else:
            pm = re.search(r"\(\s*\*\s*([A-Za-z_]\w*)", decl_flat)       # function pointer variable
            if pm:
                defines.add(pm.group(1))
            else:
                names = [t for t in IDENT.findall(re.sub(r"\[[^\]]*\]", " ", decl_flat)) if t not in KEYWORDS]
                if names:
                    defines.add(names[-1])
                # `int a, b;`
                for chunk in decl_flat.split(",")[1:]:
                    cm = IDENT.search(re.sub(r"\[[^\]]*\]", " ", chunk))
                    if cm and cm.group(0) not in KEYWORDS:
                        defines.add(cm.group(0))
    uses -= {d for d in defines if not d.startswith("tag:")} if kind == "func" else set()
    return Item(kind, start, end, text, defines, uses, static)


def _top_level_eq(code: str) -> int | None:
    depth = paren = 0
    for i, ch in enumerate(code):
        if ch in "{[":
            depth += 1
        elif ch in "}]":
            depth -= 1
        elif ch == "(":
            paren += 1
        elif ch == ")":
            paren -= 1
        elif ch == "=" and depth == 0 and paren == 0:
            nxt = code[i + 1] if i + 1 < len(code) else ""
            prev = code[i - 1] if i else ""
            if nxt != "=" and prev not in "=!<>":
                return i
    return None


def function_items(items: list[Item]) -> dict[str, Item]:
    return {name: it for it in items if it.kind == "func" for name in it.defines}


GOTO_DIAMOND = re.compile(
    r"if\s*\((?P<cond>[^;{}]*)\)\s*goto\s+(?P<l1>\w+)\s*;"
    r"(?P<a>(?:(?!goto\b)[^{}:])*?)"
    r"goto\s+(?P<l2>\w+)\s*;\s*"
    r"(?P=l1)\s*:(?P<b>(?:(?!goto\b)[^{}:])*?)"
    r"(?P=l2)[ \t]*:(?:\s*;)?")
GOTO_SKIP = re.compile(
    r"if\s*\((?P<cond>[^;{}]*)\)\s*goto\s+(?P<l1>\w+)\s*;"
    r"(?P<a>(?:(?!goto\b)[^{}:])*?)"
    r"(?P=l1)[ \t]*:(?:\s*;)?")
FLIPPED = {"==": "!=", "!=": "==", "<": ">=", ">=": "<", ">": "<=", "<=": ">"}


def negate_condition(cond: str) -> str:
    """`a != 0` -> `a == 0`; anything that is not one plain comparison becomes `!(cond)`."""
    cond = cond.strip()
    depth, found, i = 0, [], 0
    while i < len(cond):
        ch, two = cond[i], cond[i:i + 2]
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        elif depth == 0:
            if two in ("&&", "||"):
                return f"!({cond})"
            if two == "->":
                i += 2; continue
            if two in ("==", "!=", "<=", ">="):
                found.append((i, two)); i += 2; continue
            if ch in "<>":
                if two in ("<<", ">>"):
                    return f"!({cond})"
                found.append((i, ch))
            elif ch in "?&|=":
                return f"!({cond})"
        i += 1
    if len(found) == 1:
        at, op = found[0]
        return f"{cond[:at].rstrip()} {FLIPPED[op]} {cond[at + len(op):].lstrip()}"
    return f"!({cond})"


def structure_gotos(function_text: str) -> str:
    """Rewrite the compiler-friendly goto diamonds a body spells with labels as if/else.

        if (c) goto L1;  A  goto L2;  L1:  B  L2:        ->   if (!c) { A } else { B }
        if (c) goto L1;  A  L1:                          ->   if (!c) { A }

    Only a pair of labels used by nothing else, around plain statements, is rewritten; the
    result is the same control flow (verify decides whether the compiler agrees), so a goto
    that stands in for an `if`/`else` stops being a reason to refuse the twin."""
    def block(stmts: str, indent: str) -> list[str]:
        return [f"{indent}    {part.strip()};" for part in stmts.split(";") if part.strip()]

    for pattern in (GOTO_DIAMOND, GOTO_SKIP):
        while True:
            blank = blank_out(function_text)
            found = None
            for m in pattern.finditer(blank):
                labels = [m.group("l1")] + ([m.group("l2")] if "l2" in m.groupdict() else [])
                if all(len(re.findall(r"\bgoto\s+" + l + r"\b", blank)) == 1
                       and len(re.findall(r"\b" + l + r"\s*:", blank)) == 1 for l in labels):
                    found = m
                    break
            if found is None:
                break
            m = found
            line_start = function_text.rfind("\n", 0, m.start()) + 1
            indent = re.match(r"[ \t]*", function_text[line_start:]).group(0)
            at = lambda g: function_text[m.start(g):m.end(g)]
            lines = [f"{indent}if ({negate_condition(at('cond'))}) {{"] + block(at("a"), indent)
            if "l2" in m.groupdict():
                lines += [f"{indent}}} else {{"] + block(at("b"), indent)
            lines.append(f"{indent}}}")
            start = line_start if not function_text[line_start:m.start()].strip() else m.start()
            end = m.end()
            if start == line_start:
                new = "\n".join(lines)
            else:
                new = "\n".join(lines).lstrip()
            # a bare `{ ... }` that only held the diamond is dropped
            before, after = function_text[:start].rstrip(), function_text[end:].lstrip()
            if before.endswith("{") and after.startswith("}") and before[:-1].rstrip()[-1:] in (";", "{", "}"):
                brace_line = before.rfind("\n") + 1
                outer = re.match(r"[ \t]*", before[brace_line:]).group(0)
                inner = [l[len(indent) - len(outer):] if l.startswith(indent) else l for l in new.split("\n")]
                function_text = before[:brace_line] + "\n".join(inner) + "\n" + after[1:].lstrip(" \t").lstrip("\n")
            else:
                function_text = function_text[:start] + new + function_text[end:]
    return function_text
