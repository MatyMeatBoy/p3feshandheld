"""One canonical prototype per function a unity-build part defines.

The parts of a unity build were written independently, so a helper defined in one part is declared
in another with the P4 twin signature (`u64 param_1, int param_2`) while its definition (often in a
third part) has the real one (`u64, FclShopBgObject*`); mwcc rejects the second declaration and the
whole body of the definition cascades. Fixing the errors the compiler reports one by one only
reveals the next, because there are hundreds.

This tool parses the parts with a real tokenizer - it knows comments, string/char literals and
preprocessor lines, and it tracks brace, paren and bracket depth - so a declaration is taken as a
whole statement and never half-removed, and a definition is recognised only at top level.

    python build/protos.py UNIT PART [PART ...]

It rewrites, in place:

  * every top-level prototype whose name some part *defines* is removed from that part;
  * one prototype per such name, copied from the definition, is written into the unit's shared
    block right after its includes (marked with a comment, replacing an earlier block from this
    tool so a rerun is idempotent);
  * a repeated `typedef` (same struct/union tag or same typedef name, byte-identical or not) is
    dropped from every part but the first that has it.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

MARK = '/* ---- canonical prototypes for functions the parts define (build/protos.py) ---- */'
END = '/* ---- end canonical prototypes ---- */'


def strip_trivia(t: str) -> str:
    """Blank out comments, string/char literals and preprocessor lines, keeping offsets."""
    out = list(t)
    i, n = 0, len(t)
    line_start = True
    while i < n:
        c = t[i]
        if c == '\n':
            line_start = True
            i += 1
            continue
        if line_start and c in ' \t':
            i += 1
            continue
        if line_start and c == '#':
            # a directive, including every backslash-continuation line of a macro
            while i < n:
                if t[i] == chr(92) and i + 1 < n and t[i + 1] in (chr(10), chr(13)):
                    out[i] = ' '
                    i += 2
                    if i < n and t[i] == chr(10):
                        i += 1
                    continue
                if t[i] == chr(10):
                    break
                out[i] = ' '
                i += 1
            continue
        line_start = False
        if c == '/' and i + 1 < n and t[i + 1] == '*':
            j = t.find('*/', i + 2)
            j = n if j < 0 else j + 2
            for k in range(i, j):
                if out[k] != '\n':
                    out[k] = ' '
            line_start = False
            i = j
            continue
        if c == '/' and i + 1 < n and t[i + 1] == '/':
            while i < n and t[i] != '\n':
                out[i] = ' '
                i += 1
            continue
        if c in '"\'':
            quote = c
            out[i] = ' '
            i += 1
            while i < n and t[i] != quote:
                if t[i] == '\\' and i + 1 < n:
                    out[i] = ' '
                    i += 1
                if out[i] != '\n':
                    out[i] = ' '
                i += 1
            if i < n:
                out[i] = ' '
                i += 1
            continue
        i += 1
    return ''.join(out)


def top_level_items(t: str, clean: str | None = None):
    """Yield (start, end, text, kind) for every top-level ; or {...} item.

    A caller that already holds `strip_trivia(t)` passes it as `clean` to skip the second scan.
    """
    if clean is None:
        clean = strip_trivia(t)
    depth = 0
    start = 0
    i, n = 0, len(t)
    while i < n:
        c = clean[i]
        if c in '({[':
            depth += 1
        elif c in ')}]':
            depth -= 1
            if depth == 0 and c == '}':
                # a block closed: the item ends here (definition) or at the following ';' (struct),
                # and a `typedef struct X {...} X;` keeps its declarator before that ';'
                j = i + 1
                while j < n and clean[j] in ' \t\r\n':
                    j += 1
                if j < n and clean[j] != ';' and clean[start:i + 1].lstrip().startswith('typedef'):
                    m = re.match(r'[A-Za-z0-9_\s*,\[\]]*;', clean[j:])
                    if m:
                        j += m.end()
                        yield start, j, t[start:j], 'block'
                        start = j
                        i = j
                        continue
                if j < n and clean[j] == ';':
                    yield start, j + 1, t[start:j + 1], 'block'
                    start = j + 1
                    i = j + 1
                    continue
                yield start, i + 1, t[start:i + 1], 'block'
                start = i + 1
        elif c == ';' and depth == 0:
            yield start, i + 1, t[start:i + 1], 'stmt'
            start = i + 1
        i += 1


DEF = re.compile(r'^\s*((?:[A-Za-z_]\w*[\s\*]+)+?)\b([A-Za-z_]\w*)\s*\(([^{]*)\)\s*\{', re.S)
PROTO = re.compile(r'^\s*(?:extern\s+)?((?:[A-Za-z_]\w*[\s\*]+)+?)\b([A-Za-z_]\w*)\s*\(([^;{}]*)\)\s*;$', re.S)
TYPEDEF = re.compile(r'^\s*typedef\b(.*?)\b([A-Za-z_]\w*)\s*;$', re.S)
NOT_NAMES = {'if', 'for', 'while', 'switch', 'return', 'sizeof'}


def definition_signature(text: str):
    m = DEF.match(strip_trivia(text))
    if not m:
        return None
    ret, name, params = m.group(1).strip(), m.group(2), m.group(3)
    if name in NOT_NAMES or '=' in params:
        return None
    params = ' '.join(params.split())
    return name, f'{ret} {name}({params});'


def prototype_name(text: str):
    m = PROTO.match(strip_trivia(text))
    if not m:
        return None
    name = m.group(2)
    return None if name in NOT_NAMES else name


FUNC_PTR_TYPEDEF = re.compile(r'^\s*typedef\b[^;{}]*?\(\s*\*\s*([A-Za-z_]\w*)\s*\)\s*\(')


def typedef_keys(text: str):
    """Names a typedef introduces: its tag and its typedef name."""
    m = TYPEDEF.match(strip_trivia(text))
    if not m:
        # `typedef int (*code)();` - the declarator ends in ')' before the ';', so the typedef-name
        # regex above cannot see it, and a unity build repeats it in every part.
        fp = FUNC_PTR_TYPEDEF.match(strip_trivia(text))
        return {fp.group(1)} if fp else set()
    body, name = m.group(1), m.group(2)
    keys = {name}
    tag = re.search(r'\b(struct|union|enum)\s+([A-Za-z_]\w*)', body)
    if tag:
        keys.add(tag.group(2))
    return keys


def item_keys(text: str):
    """Every type name a top-level *declaration* introduces: typedef names and struct tags.

    A `typedef struct X {...} X;` is a block item (the declarator follows the brace), so
    `typedef_keys` only sees it when the tokenizer kept the declarator - `item_keys` also picks
    up the tag of a plain `struct X {...};`. A function definition is not a declaration: the
    structs inside its body are local, and moving the function into the block would be a bug.
    """
    if definition_signature(text):
        return set()
    keys = typedef_keys(text)
    m = re.match(r'\s*(?:struct|union|enum)\s+([A-Za-z_]\w*)\s*\{', strip_trivia(text))
    if m:
        keys.add(m.group(1))
    return keys


def statement_prefix(text: str) -> str:
    """The text before a top-level statement's first token.

    A top-level item starts where the previous one ended, so it also carries the comments,
    #include/#define lines and blank lines that lead into its statement. Dropping the item must
    keep that text (dropping it deleted a part's includes).
    """
    clean = strip_trivia(text)
    i = 0
    while i < len(text) and clean[i] in (' ', chr(9), chr(13), chr(10)):
        i += 1
    return text[:i]


def split(text: str):
    nl = '\r\n' if '\r\n' in text else '\n'
    return text.split(nl), nl



def declared_types(text: str) -> set[str]:
    """Type names the text declares: typedef names and struct/union/enum tags."""
    clean = strip_trivia(text)
    names = set(re.findall(r'\btypedef\b[^;{}]*?\b(\w+)\s*;', clean))
    names |= set(re.findall(r'\b(?:struct|union|enum)\s+(\w+)', clean))
    return names

def drop_block(text: str) -> str:
    """Remove this tool's previous block (marker-delimited) from the unit text."""
    nl = chr(13) + chr(10) if (chr(13) + chr(10)) in text else chr(10)
    out, skipping = [], False
    for line in text.split(nl):
        if line.strip() == MARK:
            skipping = True
            continue
        if skipping:
            if line.strip() == END:
                skipping = False
            continue
        out.append(line)
    return nl.join(out)


def first_definition_line(text: str) -> int:
    """Index of the line holding the first top-level function definition, else the end."""
    nl = chr(13) + chr(10) if (chr(13) + chr(10)) in text else chr(10)
    for start, _end, item, kind in top_level_items(text):
        if kind == 'block' and definition_signature(item):
            return text.count(nl, 0, start)
    last = 0
    for _start, end, _item, _kind in top_level_items(text):
        last = end
    return text.count(nl, 0, last)


def main():
    unit = Path(sys.argv[1])
    parts = [Path(p) for p in sys.argv[2:]]
    texts = {p: p.read_bytes().decode('latin-1') for p in parts}
    unit_text = unit.read_bytes().decode('latin-1') if unit.is_file() else ''
    scan = dict(texts)
    if unit_text:
        scan[unit] = unit_text
    defs = {}
    for p, t in scan.items():
        for _start, _end, item, kind in top_level_items(t):
            if kind != 'block':
                continue
            sig = definition_signature(item)
            if sig:
                defs.setdefault(sig[0], (p, sig[1]))
    print(f'definitions: {len(defs)}')

    # The unit's real shape is: all #includes at the top, then its typedefs, then this block, then
    # code. So the block goes after the last top-level #include (which is where a header type it
    # names becomes visible) and before the first definition.
    ub = unit.read_bytes().decode('latin-1') if unit.is_file() else ''
    nl = chr(13) + chr(10) if (chr(13) + chr(10)) in ub else chr(10)
    trimmed = drop_block(ub)
    tl = trimmed.split(nl)
    last_include = 0
    for i, line in enumerate(tl):
        s = line.lstrip()
        # a *header* include; a part include (`#include "x.c"`) is the part itself and stays at the
        # bottom of the unit, after the block
        if s.startswith('#include') and not s.rstrip().endswith('.c"'):
            last_include = i + 1
    at = max(first_definition_line(trimmed), last_include)
    lines = trimmed.split(nl)
    above = nl.join(lines[:at])
    declared = declared_types(above)
    unit_keys = set()
    for _s, _e, item, kind in top_level_items(trimmed):
        unit_keys |= item_keys(item)

    # A typedef that appears twice must live once: a part cannot see another part's copy. A
    # declaration the *unit* carries is visible to every part (they are included at its end), so
    # the parts' copies merely go away. A type only the parts declare must move into the block.
    seen, dup_keys = {}, set()
    for p, t in scan.items():
        for _start, _end, item, kind in top_level_items(t):
            if kind in ('stmt', 'block'):
                for k in item_keys(item):
                    if k in seen:
                        dup_keys.add(k)
                    else:
                        seen[k] = (p, item)
    dup_in_parts = {k for k in dup_keys if k not in unit_keys}

    protos = [defs[k][1] for k in sorted(defs)]
    needed = set()
    for line in protos:
        needed |= {n for n in re.findall(r'\b[A-Z]\w*\b', line)}
    # A type the block names must be *declared* where the block sits. When the only definition of
    # it is inside a part (FclParticleSet, Fcm982Root, ...), the whole typedef - one line or a
    # struct body - moves into the block, in dependency order: a type that names another such type
    # (FclParticleSet holds FclParticle*) follows it.
    candidates = []
    for p, t in scan.items():
        if p == unit:
            continue
        for start, end, item, kind in top_level_items(t):
            keys = item_keys(item)
            if keys:
                candidates.append((p, start, end, item, keys))
    hoistable = set()
    for _c in candidates:
        hoistable |= _c[4]

    def is_def(cand):
        return '{' in strip_trivia(cand[3])

    def names_of(cand):
        return typedef_keys(cand[3])

    # One choice per name: a definition (with a body) that also carries a typedef declarator
    # (`typedef struct X {...} X;`) provides the tag and the typedef name in one item. When the
    # source instead keeps them apart (`typedef struct X X;` plus `struct X {...};`), the block
    # needs both, or the uses of the typedef name stop compiling.
    chosen = {}
    for k in sorted(hoistable):
        defs_k = [c for c in candidates if k in c[4] and is_def(c)]
        fwds_k = [c for c in candidates if k in c[4] and not is_def(c)]
        picks = []
        if defs_k:
            picks.append(defs_k[0])
            if k not in names_of(defs_k[0]):
                alias = next((c for c in fwds_k if k in names_of(c)), None)
                if alias is not None:
                    picks.append(alias)
        elif fwds_k:
            picks.append(fwds_k[0])
        chosen[k] = picks
    target = set(dup_in_parts) | needed
    taken = []
    changed = True
    while changed:
        changed = False
        for k in list(target):
            for cand in chosen.get(k, ()):
                if cand in taken:
                    continue
                taken.append(cand)
                target |= (set(re.findall(r'\b[A-Za-z_]\w*\b', strip_trivia(cand[3]))) - cand[4]) & hoistable
                changed = True
    taken = [c for c in candidates if c in taken]   # keep source order
    # dependency order: a typedef waits for the hoistable types its body names. Only a definition
    # satisfies a by-value use; a forward declaration of a struct cannot.
    placed = set(declared)
    order, pending = [], list(taken)
    while pending:
        progressed, rest = False, []
        for cand in pending:
            deps = (set(re.findall(r'\b[A-Za-z_]\w*\b', strip_trivia(cand[3]))) - cand[4]) & hoistable
            if deps - placed:
                rest.append(cand)
                continue
            order.append(cand)
            if is_def(cand):
                placed |= cand[4]
            progressed = True
        if not progressed:
            order.extend(rest)   # a cycle: keep the source order rather than drop a type
            break
        pending = rest
    hoisted = []
    for cand in order:
        text = cand[3].strip().replace(chr(13) + chr(10), chr(10)).replace(chr(10), nl)
        if text not in hoisted:
            hoisted.append(text)
    taken_spans = {(cand[0], cand[1]) for cand in order}

    # One pass per source: drop every prototype of a name a part defines, drop a duplicated
    # typedef, and drop the typedefs that moved into the block. Offsets are the ones the scan
    # produced, so the spacings are cut, never a token.
    kept = set()
    for p, t in scan.items():
        if p == unit:
            continue
        out, dropped_proto, consumed = [], 0, 0
        for start, end, item, kind in top_level_items(t):
            consumed = end
            if kind == 'stmt' or (kind == 'block' and item_keys(item)):
                keep = statement_prefix(item)
                keys = item_keys(item)
                if (p, start) in taken_spans or (keys & dup_keys):
                    out.append(keep)
                    continue
                name = prototype_name(item) if kind == 'stmt' else None
                # a part is included after the block, so a part prototype of a name the block
                # already declares is a second declaration of it
                if name and name in defs:
                    dropped_proto += 1
                    out.append(keep)
                    continue
                if keys and keys & kept:
                    out.append(keep)
                    continue
                kept |= keys
            out.append(t[start:end])
        out.append(t[consumed:])
        new = ''.join(out)
        if new != t:
            before = strip_trivia(t)
            after = strip_trivia(new)
            for ch_open, ch_close in (('{', '}'), ('(', ')'), ('[', ']')):
                if before.count(ch_open) - before.count(ch_close) != after.count(ch_open) - after.count(ch_close):
                    raise SystemExit(f'{p.name}: refusing to write, the removal would change the '
                                     f'{ch_open}{ch_close} balance')
            p.write_bytes(new.encode('latin-1'))
            scan[p] = new
        print(f'{p.name}: prototypes dropped {dropped_proto}')

    # The unit's own text carries stray prototypes too (the Fcl unit keeps a block of them between
    # functions), and the canonical block already declares every name a source defines. Drop those
    # below the block's position; above it the unit's own preamble stays as written.
    spans, dropped_unit = [], 0
    for start, end, item, kind in top_level_items(trimmed):
        if kind != 'stmt' or trimmed.count(nl, 0, start) < at:
            continue
        name = prototype_name(item)
        if name and name in defs:
            spans.append((start, end))
            dropped_unit += 1
    if spans:
        before = strip_trivia(trimmed)
        for start, end in sorted(spans, reverse=True):
            trimmed = trimmed[:start] + trimmed[end:]
        after = strip_trivia(trimmed)
        for ch_open, ch_close in (('{', '}'), ('(', ')'), ('[', ']')):
            if before.count(ch_open) - before.count(ch_close) != after.count(ch_open) - after.count(ch_close):
                raise SystemExit(f'{unit.name}: refusing to write, the removal would change the '
                                 f'{ch_open}{ch_close} balance')
        print(f'{unit.name}: prototypes dropped {dropped_unit}')

    block = [MARK] + hoisted + protos + [END]
    for line in block:
        if line.lstrip().startswith('typedef'):
            declared |= item_keys(line)
    # a name defined somewhere in the sources (a part or the unit) must be declared before the
    # block uses it; a name the sources never define comes from a header and is not our business
    in_sources = set()
    for _p, _t in scan.items():
        for _s, _e, _item, _kind in top_level_items(_t):
            if _kind == 'stmt' or _kind == 'block':
                in_sources |= item_keys(_item)
    missing = sorted(n for n in (needed - declared) & in_sources)
    if missing:
        print(f'{unit.name}: WARNING the block names {", ".join(missing[:6])} where they are not '
              f'declared above it; hoist the include that declares them')
    lines = trimmed.split(nl)
    lines[at:at] = block
    unit.write_bytes(nl.join(lines).encode('latin-1'))
    print(f'{unit.name}: wrote {len(block) - 2} declaration(s) before the first definition')


if __name__ == '__main__':
    main()
