#!/usr/bin/env python3
"""Batch-probe named substitution groups against retail and keep the exact winners.

This is the shared form of the GPT trial workers' recovery scripts
(`build/gx_examples/`): instead of trying one spelling at a time by hand, declare
the plausible variants in a spec, let the tool compile them in batches with
`tools/lever_lib.py`, read the `nd` table, and land the exact one.

A spec is a mapping of **group -> variant -> edits**:

    {
      "spelling": {
        "slot":   [["work->values[i] = src[i];",
                    "s32* value = &work->values[i];\\n*value = src[i];"]],
        "direct": [["work->values[i] = src[i];", "*write = src[i];"]]
      },
      "prototype": {
        "real_callee": [{"file": ["void FUN_0021a590(u8* p);",
                                  "void FUN_0021a590(Panel* panel);"]}]
      }
    }

* A variant is a list of edits; each edit is `[old, new]` (a substitution in the
  function definition) or `{"file": [old, new]}` (a substitution in the whole
  translation unit, for a callee prototype or a global's declaration). A bare
  `[old, new]` variant is accepted as shorthand for one edit.
* Within a variant the edits run in order; an `old` that does not occur is an
  error, reported per candidate, never silently skipped.
* `--asm-operands` derives variants for every `__asm__` statement in the body:
  `asm<n>_clobber_normal` / `_clobber_early` (drop or add the `&` early-clobber marker on the
  outputs), `asm<n>_reuse<k>` (write a later output over the first same-class output),
  `asm<n>_stage<k>` (hoist a compound input expression such as `&x` or `DAT_x` into a typed
  local) and `asm<i>_<j>_shared` (two consecutive single-output statements share one
  scratch). It is a helper, not a rule: an asm operand shape that wins still has to satisfy
  section L (no register bindings, no dummy locals).
* `--product` tries every combination of one variant per selected group (capped by
  `--cap`); the default tries each group's variants independently on top of the
  file as it stands.
* Every candidate is compiled in a scratch copy of the real unit and scored like
  `tools/verify.py` (reloc mask, literal pool, jump table, zero-padding tail) plus
  an instruction-aligned edit count. Candidates made of function-body edits only
  go through `lever_lib.score_candidates`, so `--batch` works; a candidate with a
  file-wide edit is compiled on its own.

Usage:
  python tools/probe_subs.py FILE FUNC --spec spec.json
  python tools/probe_subs.py FILE FUNC --spec spec.json --group spelling --group prototype
  python tools/probe_subs.py FILE FUNC --spec spec.json --product --cap 200 --jobs 4 --batch 8
  python tools/probe_subs.py FILE FUNC --spec spec.py            # module with GROUPS = {...}
  python tools/probe_subs.py FILE FUNC --pragmas                 # diagnostic: scoped opt_* sweep
  python tools/probe_subs.py FILE FUNC --asm-operands            # asm operand shapes (see below)
  python tools/probe_subs.py FILE FUNC --pragmas --apply opt_lifetimes=on   # land that winner
  python tools/probe_subs.py FILE FUNC --spec spec.json --apply spelling:slot
  options: --out build/probe_wins  --json out.json  --sort nd|edits  --save-all

Exact winners are written to `--out` as `<addr>_<name>.c`: the whole translation
unit with that variant applied, so a `diff` against the tracked file shows every
edit including the file-wide ones. Re-run with one group at a time and confirm
with `python tools/verify.py FILE` before landing anything; a low `nd` is a
proposal, not a MATCH.

Read docs/matching-levers.md "Before you demote" first: a variant that adds a
dummy local, `volatile`, an identity cast or a self-assignment is BANNED however
it scores.
"""
from __future__ import annotations

import argparse
import importlib.util
import itertools
import json
import re
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lever_lib as L  # noqa: E402
import pragma_sweep as P  # noqa: E402


class SpecError(Exception):
    """A spec, or the text it targets, does not match the source."""


# ---------------------------------------------------------------- spec loading

def _variant_edits(value):
    """Normalise one variant value into [(scope, old, new)], validating each edit."""
    if isinstance(value, (str, dict)):
        raise SpecError(f"a variant is a list of edits: {value!r}")
    value = list(value)
    if len(value) == 2 and all(isinstance(x, str) for x in value):
        value = [value]                      # shorthand: one [old, new] edit
    edits = []
    for item in value:
        if isinstance(item, dict):
            if set(item) != {"file"}:
                raise SpecError(f"a file edit is {{\"file\": [old, new]}}: {item!r}")
            pair, scope = item["file"], "file"
        else:
            pair, scope = item, "function"
        if not isinstance(pair, (list, tuple)) or len(pair) != 2 or not all(isinstance(x, str) for x in pair):
            raise SpecError(f"an edit is [old, new] or {{\"file\": [old, new]}}: {item!r}")
        if not pair[0]:
            raise SpecError(f"empty `old` text is not a substitution: {item!r}")
        edits.append((scope, pair[0], pair[1]))
    if not edits:
        raise SpecError("a variant needs at least one edit")
    return edits


def normalise(spec):
    """-> {group: {variant: [edits]}} from a parsed spec mapping."""
    if not isinstance(spec, dict) or not spec:
        raise SpecError("the spec must be a non-empty mapping of group -> variant -> edits")
    groups = {}
    for group, variants in spec.items():
        if not isinstance(variants, dict):
            variants = {"variant": variants}     # one anonymous variant in the group
        groups[str(group)] = {str(name): _variant_edits(value) for name, value in variants.items()}
    return groups


def load_spec(path):
    """Load a JSON spec or a Python module exposing GROUPS."""
    path = Path(path)
    if not path.is_file():
        raise SpecError(f"no such spec: {path}")
    if path.suffix == ".json":
        return normalise(json.loads(path.read_text()))
    module_spec = importlib.util.spec_from_file_location(f"probe_spec_{path.stem}", path)
    module = importlib.util.module_from_spec(module_spec)
    module_spec.loader.exec_module(module)
    groups = getattr(module, "GROUPS", None)
    if groups is None:
        raise SpecError(f"{path}: a Python spec must define GROUPS")
    return normalise(groups)


# ---------------------------------------------------------------- landing

#: Comment lines that carry the demotion's measurement, dropped when a winner lands.
RESIDUAL = re.compile(r"^\s*(?://|/\*)\s*(residual|nd\b|w\d{3}\b|measured|opt_)", re.I)


def marker_line(site):
    """0-based index of the `// FUN_xxxxxxxx` marker line of SITE."""
    return site.marker["line"] - 1


PUSH = re.compile(r"^\s*#\s*pragma\s+push\b")
POP = re.compile(r"^\s*#\s*pragma\s+pop\b")
KNOB = re.compile(r"^\s*#\s*pragma\s+([A-Za-z_]\w*)\s+(on|off)\s*$")
RESET = re.compile(r"^\s*#\s*pragma\s+[A-Za-z_]\w*\s+reset\s*$")
MEASURED = re.compile(r"^(?P<lead>\s*)/\*\s*measured:(?P<body>.*?)\*/\s*$", re.I)


def _skip(lines, index, step):
    """Nearest non-blank line index from INDEX walking by STEP (-1/1), or None."""
    while 0 <= index < len(lines):
        if lines[index].strip():
            return index
        index += step
    return None


def existing_bracket(lines, mi):
    """Describe the `#pragma push … pop` bracket the marker at MI already sits in.

    -> (push_index, [knob indices], measured comment index or None), or None when the
    marker is not inside a bracket.  Only pragma lines, comments and blanks may sit
    between the push and the marker, which is what makes the bracket this one's.
    """
    knobs = []
    i = mi - 1
    while i >= 0:
        line = lines[i]
        if not line.strip() or KNOB.match(line):
            if KNOB.match(line):
                knobs.append(i)
            i -= 1
            continue
        if PUSH.match(line):
            push = i
            break
        if line.lstrip().startswith(("//", "/*", "*")):
            i -= 1
            continue
        return None
    else:
        return None
    measured = None
    j = _skip(lines, push - 1, -1)
    if j is not None and MEASURED.match(lines[j]):
        measured = j
    return push, list(reversed(knobs)), measured


def bracket_close(lines, end):
    """Index of the `#pragma pop` that closes a bracket opened before END, or None."""
    i = end + 1
    while i < len(lines):
        if POP.match(lines[i]):
            return i
        if lines[i].strip() and not lines[i].lstrip().startswith(("//", "/*", "*")):
            return None
        i += 1
    return None


def apply_pragma_unit(site, knobs, nd_before, keep_marker=False):
    """SITE's whole unit with KNOBS applied to that one function.

    When the function already sits inside a `#pragma push … pop` bracket the new knobs
    go inside that bracket, after the ones already there, the `measured:` comment is
    extended and their `#pragma … reset` joins the existing resets after the pop — a
    second push/pop pair would leave the unit unbalanced.

    Otherwise it inserts `/* measured: … */`, `#pragma push` and one `#pragma name value`
    above the marker and closes with `#pragma pop` plus one `#pragma name reset` per knob
    after the definition.  Unless KEEP_MARKER the `NONMATCHING` tag and the
    residual/measurement comments inside the body are dropped.  The unit's own line
    endings are preserved.
    """
    lines = list(site.lines)
    mi, start, end = marker_line(site), site.start, site.end
    if keep_marker:
        marker, body = lines[mi], lines[start:end + 1]
    else:
        marker = re.sub(r"\s+NONMATCHING\b", "", lines[mi])
        body = [line for line in lines[start:end + 1] if not RESIDUAL.match(line)]
    label = " + ".join(f"{name} {value}" for name, value in knobs)
    knob_lines = [f"#pragma {name} {value}" for name, value in knobs]
    reset_lines = [f"#pragma {name} reset" for name, value in knobs]
    comment = f"/* measured: default nd {nd_before} -> nd 0 with {label}. */"

    bracket = existing_bracket(lines, mi)
    close = bracket_close(lines, end) if bracket else None
    if bracket and close is not None:
        push, knob_at, measured_at = bracket
        if measured_at is not None:
            head = list(lines[:push + 1])
            head[measured_at] = extend_measured(lines[measured_at], label)
        else:
            head = list(lines[:push]) + [comment, lines[push]]
        insert_at = (knob_at[-1] + 1) if knob_at else push + 1
        head += lines[push + 1:insert_at]
        reset_at = close + 1
        while reset_at < len(lines) and RESET.match(lines[reset_at]):
            reset_at += 1
        new = (head + knob_lines + lines[insert_at:mi] + [marker] + body
               + lines[end + 1:reset_at] + reset_lines + lines[reset_at:])
        return site.newline.join(new)

    new = (lines[:mi]
           + [comment, "#pragma push"] + knob_lines
           + [marker] + body
           + ["#pragma pop"] + reset_lines
           + lines[end + 1:])
    return site.newline.join(new)


def extend_measured(line, label):
    """Append LABEL to a `/* measured: … */` comment line, keeping its text and lead."""
    m = MEASURED.match(line)
    if not m:
        return line
    text = m.group("body").rstrip()
    if not text.endswith("."):
        text += "."
    text = text[:-1].rstrip()
    if text.endswith("with"):
        text = f"{text} {label}"
    else:
        text = f"{text} + {label}"
    return f"{m.group('lead')}/* measured:{text}. */"


def parse_knob_label(label):
    """`opt_lifetimes=on` / `a=on+b=off` -> [(name, value), ...]; None if not a knob combo."""
    combo = []
    for part in label.split("+"):
        if "=" not in part:
            return None
        name, value = part.split("=", 1)
        if not P.legal_knobs([(name, value)], L.Env.get())[0]:
            return None
        combo.append((name, value))
    return combo or None


def apply_winner(site, label, scores, cands, keep_marker=False):
    """Write the winner LABEL back into SITE's file. -> (path, kind)."""
    score = scores.get(label)
    if score is None:
        raise SpecError(f"no such candidate: {label} (have: {', '.join(scores)})")
    if score.get("error") or not score["exact"]:
        raise SpecError(f"{label} is not exact (nd {score.get('nd', '-')}); refusing to apply")
    knobs = parse_knob_label(label)
    if knobs:
        nd_before = scores["current"]["nd"]
        write_unit(site.path, apply_pragma_unit(site, knobs, nd_before, keep_marker=keep_marker))
        return site.path, "pragma"
    if label not in cands:
        raise SpecError(f"{label} has no stored unit text")
    write_unit(site.path, cands[label][1])
    return site.path, "substitution"


# ---------------------------------------------------------------- candidates

def apply_edits(region, unit, edits):
    """Apply EDITS: function edits to REGION (spliced back into UNIT), file edits to UNIT.

    -> the new unit text.
    """
    original = region
    for scope, old, new in edits:
        if scope == "function":
            if old not in region:
                raise SpecError(f"function edit not found: {old[:70]!r}")
            region = region.replace(old, new)
    out = unit.replace(original, region, 1) if region != original else unit
    for scope, old, new in edits:
        if scope == "file":
            if old not in out:
                raise SpecError(f"file edit not found: {old[:70]!r}")
            out = out.replace(old, new)
    return out


def expand(groups, product=False, cap=200):
    """-> [(label, [edits])] for the selected groups' variants."""
    names = list(groups)
    if not names:
        return []
    if product:
        out = []
        for choice in itertools.product(*(list(groups[g]) for g in names)):
            label = "+".join(f"{g}:{v}" for g, v in zip(names, choice))
            edits = [e for g, v in zip(names, choice) for e in groups[g][v]]
            out.append((label, edits))
            if len(out) >= cap:
                break
        return out
    return [(f"{g}:{v}", edits) for g in names for v, edits in groups[g].items()]


def build_candidates(site, variants):
    """-> ({label: (region, unit)}, {label: error})."""
    cands, errors = {}, {}
    for label, edits in variants:
        try:
            unit = apply_edits(site.region, site.text, edits)
            region = site.region
            for scope, old, new in edits:
                if scope == "function":
                    region = region.replace(old, new)
            cands[label] = (region, unit)
        except SpecError as exc:
            errors[label] = str(exc)
    return cands, errors


# ---------------------------------------------------------------- scoring

def score_units(site, cands, errors, jobs=1, batch=0):
    """Score candidates; returns {label: Score} (body-only ones go through score_candidates)."""
    env = L.Env.get()
    results = {label: L.Score(error=message) for label, message in errors.items()}
    body_only = {label: region for label, (region, unit) in cands.items()
                 if unit == site.splice(region)}
    with_file = {label: unit for label, (region, unit) in cands.items()
                 if unit != site.splice(region)}
    if body_only:
        results.update(L.score_candidates(site, body_only, jobs=jobs, batch=batch))
    if with_file:
        window = env.window(site.addr)
        marker_map = L.file_marker_map(site)
        marker_map[site.name] = site.addr
        objdir = tempfile.mkdtemp(prefix="p3probe_")

        def one(item):
            label, unit = item
            obj, out = L.compile_text(site.path, unit, env.cfg, objdir)
            if obj is None:
                return label, L.Score(error=L._first_error(out))
            return label, L.score_symbol(env, obj, site.name, site.addr, window, marker_map)

        try:
            with ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
                for label, score in pool.map(one, sorted(with_file.items())):
                    results[label] = score
        finally:
            import shutil
            shutil.rmtree(objdir, ignore_errors=True)
    return results


def write_unit(path, text):
    """Write TEXT to PATH byte-faithfully: latin-1 (as lever_lib reads) and no newline
    translation, so a unit built by `Site.splice` keeps the source file's CRLF/LF."""
    with open(path, "w", encoding="latin-1", newline="") as fh:
        fh.write(text)


def save_winners(results, cands, site, outdir, only_exact=True):
    """Write each winning unit text into OUTDIR. -> [paths]."""
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    written = []
    for label, score in results.items():
        if label == "current" or score.get("error") or label not in cands:
            continue
        if only_exact and not score["exact"]:
            continue
        name = "".join(c if c.isalnum() else "_" for c in label)
        path = outdir / f"{site.addr:08x}_{name}.c"
        unit = cands[label][1]
        path.write_text(unit if unit.endswith("\n") else unit + "\n")
        written.append(path)
    return written


def pragma_candidates(site, env):
    """Scoped opt_* wrappers of the current body, as {label: unit text}."""
    knobs, dropped = P.legal_knobs(list(P.DEFAULT_KNOBS), env)
    for name, value in dropped:
        print(f"note: `#pragma {name} {value}` is not a legal b210 pragma; dropped", file=sys.stderr)
    force = P.pragmas_in_force(site)
    out = {}
    for knob in knobs:
        if force.get(knob[0]) == knob[1]:
            print(f"note: `{knob[0]} {knob[1]}` already in force; skipped", file=sys.stderr)
            continue
        out[P.label_of((knob,))] = site.splice(P.wrap(site.region, (knob,)))
    return out


def locate(path, where):
    """Find a function by marker name or by address (0xADDR or bare hex)."""
    try:
        addr = int(where, 16)
    except ValueError:
        return L.find_function(path, function=where)
    return L.find_function(path, function=where, addr=addr)


# ---------------------------------------------------------------- asm operands

ASM_CALL = re.compile(r'__asm__\s+(?:volatile\s*)?\(')


def _skip_string(text, i):
    """Index just past the string literal starting at TEXT[i] (a quote)."""
    i += 1
    while i < len(text):
        if text[i] == '\\':
            i += 2
            continue
        if text[i] == '"':
            return i + 1
        i += 1
    return i


def _asm_statements(region):
    """-> [{'first','last','text'}] for each __asm__ statement in REGION (line indices)."""
    lines = region.split('\n')
    out = []
    i = 0
    while i < len(lines):
        m = ASM_CALL.search(lines[i])
        if not m:
            i += 1
            continue
        depth, started = 0, False
        j = i
        while j < len(lines):
            k = m.start() if j == i else 0
            line = lines[j]
            while k < len(line):
                if line[k] == '"':
                    k = _skip_string(line, k)
                    continue
                if line[k] == '(':
                    depth += 1
                    started = True
                elif line[k] == ')':
                    depth -= 1
                k += 1
            if started and depth <= 0:
                break
            j += 1
        out.append({'first': i, 'last': j, 'text': '\n'.join(lines[i:j + 1])})
        i = j + 1
    return out


def _asm_operands(part):
    """Operand list (`"=r" (x), "f" (y)`) -> [(constraint, expression)]."""
    out, i = [], 0
    while i < len(part):
        if part[i] != '"':
            i += 1
            continue
        start = i
        i = _skip_string(part, i)
        constraint = part[start + 1:i - 1]
        while i < len(part) and part[i] in ' \t':
            i += 1
        if i >= len(part) or part[i] != '(':
            continue
        depth, j = 0, i
        while j < len(part):
            if part[j] == '(':
                depth += 1
            elif part[j] == ')':
                depth -= 1
                if depth == 0:
                    break
            j += 1
        out.append((constraint, part[i + 1:j].strip()))
        i = j + 1
    return out


def _asm_parts(text):
    """Split an asm statement into (template, outputs, inputs, clobbers), or None."""
    parts, cur = [], []
    depth, i = 0, 0
    while i < len(text):
        ch = text[i]
        if ch == '"':
            end = _skip_string(text, i)
            cur.append(text[i:end])
            i = end
            continue
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        elif ch == ':' and depth == 1:
            parts.append(''.join(cur))
            cur = []
            i += 1
            continue
        cur.append(ch)
        i += 1
    parts.append(''.join(cur))
    if len(parts) < 2:
        return None
    return (parts[0],
            _asm_operands(parts[1]),
            _asm_operands(parts[2]) if len(parts) > 2 else [],
            parts[3] if len(parts) > 3 else '')


def _is_float(constraint):
    return 'f' in constraint


def _leading_decl_line(lines):
    """Index of the last leading declaration line, or None when there is none."""
    last = None
    for i in range(1, len(lines)):
        s = lines[i].strip()
        if not s or s in ('{', '}') or s.startswith('/*') or s.startswith('//') or s.startswith('*'):
            continue
        if re.match(r'^[A-Za-z_][\w \*]*?\s+\w+(\[[^\]]*\])?\s*(=[^;]*)?;$', s):
            last = i
            continue
        break
    return last


def asm_operand_variants(region):
    """-> [(label, new_region)] for the asm-operand dimensions of REGION.

    Per statement: flip the early-clobber marker on the outputs (both ways), write a
    later output over the first same-class output, and stage a non-trivial input
    expression in a local. Across consecutive statements: let two single-output
    statements share one scratch variable.
    """
    lines = region.split('\n')
    statements = []
    for stmt in _asm_statements(region):
        parsed = _asm_parts(stmt['text'])
        if parsed is not None:
            statements.append((stmt, parsed))
    out = []

    def replace_stmt(stmt, new_text):
        before = '\n'.join(lines[:stmt['first']])
        after = '\n'.join(lines[stmt['last'] + 1:])
        return (before + '\n' if before else '') + new_text + ('\n' + after if after else '')

    for n, (stmt, (template, outputs, inputs, clobbers)) in enumerate(statements, 1):
        outs = [(c, e) for c, e in outputs if '=' in c]
        early = [(c, e) for c, e in outs if c.startswith('=&')]
        plain = [(c, e) for c, e in outs if c.startswith('=') and not c.startswith('=&')]

        if early:
            text = stmt['text']
            for c, e in early:
                text = text.replace(f'"{c}"', f'"={c[2:]}"', 1)
            if text != stmt['text']:
                out.append((f'asm{n}_clobber_normal', replace_stmt(stmt, text)))
        if plain:
            inputs_text = ' '.join(e for _c, e in inputs)
            movable = [(c, e) for c, e in plain if not re.search(r'\b%s\b' % re.escape(e), inputs_text)]
            text = stmt['text']
            for c, e in movable:
                text = text.replace(f'"{c}"', f'"=&{c[1:]}"', 1)
            if text != stmt['text']:
                out.append((f'asm{n}_clobber_early', replace_stmt(stmt, text)))

        if len(outs) > 1 and _is_float(outs[0][0]) == _is_float(outs[1][0]):
            for k, (_c, e) in enumerate(outs[1:], 1):
                if e == outs[0][1]:
                    continue
                text = stmt['text'].replace(f'({e})', f'({outs[0][1]})', 1)
                if text != stmt['text']:
                    out.append((f'asm{n}_reuse{k}', replace_stmt(stmt, text)))

        decl_line = _leading_decl_line(lines)
        indent = re.match(r'[ \t]*', lines[stmt['first']]).group(0)
        for k, (c, e) in enumerate(inputs, 1):
            if decl_line is None or re.fullmatch(r'[A-Za-z_]\w*', e):
                continue
            ty = 'void *' if e.startswith('&') else ('f32' if _is_float(c) else 'u32')
            temp = re.sub(r'\W', '_', e).strip('_') + '_staged'
            new_stmt = stmt['text'].replace(f'"{c}" ({e})', f'"{c}" ({temp})', 1)
            if new_stmt == stmt['text']:
                continue
            body = replace_stmt(stmt, f'{indent}{temp} = {e};\n' + new_stmt).split('\n')
            body.insert(decl_line + 1, f'    {ty} {temp};')
            out.append((f'asm{n}_stage{k}', '\n'.join(body)))

    singles = [(n, stmt, outputs[0]) for n, (stmt, (_t, outputs, _i, _c))
               in enumerate(statements, 1) if len(outputs) == 1 and '=' in outputs[0][0]]
    for (n1, _s1, o1), (n2, s2, o2) in zip(singles, singles[1:]):
        if _is_float(o1[0]) != _is_float(o2[0]) or o1[1] == o2[1]:
            continue
        if re.search(r'\b%s\b' % re.escape(o1[1]), s2['text']):
            continue
        if re.search(r'\b%s\b' % re.escape(o2[1]), '\n'.join(lines[s2['last'] + 1:])):
            continue
        text = s2['text'].replace(f'({o2[1]})', f'({o1[1]})', 1)
        if text != s2['text']:
            out.append((f'asm{n1}_{n2}_shared', replace_stmt(s2, text)))
    return out


def asm_candidates(site):
    """The asm-operand variants of SITE's body, as {label: (region, unit)}."""
    out = {}
    for label, region in asm_operand_variants(site.region):
        out[f'asm:{label}'] = (region, site.splice(region))
    return out


# ---------------------------------------------------------------- CLI

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("function", help="marker name (FUN_XXXXXXXX) or 0xADDR")
    ap.add_argument("--spec", help="JSON file or Python module with GROUPS")
    ap.add_argument("--group", action="append", default=[], help="only these groups (repeatable)")
    ap.add_argument("--product", action="store_true", help="one variant per group, all combinations")
    ap.add_argument("--cap", type=int, default=200, help="--product cap (default 200)")
    ap.add_argument("--pragmas", action="store_true", help="diagnostic scoped opt_* sweep")
    ap.add_argument("--asm-operands", action="store_true",
                    help="probe asm operand shapes: early-clobber vs normal, output reuse, staged inputs")
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--batch", type=int, default=0)
    ap.add_argument("--out", default="build/probe_wins", help="winner directory")
    ap.add_argument("--json", help="write the score table as JSON")
    ap.add_argument("--sort", choices=("nd", "edits"), default="nd")
    ap.add_argument("--save-all", action="store_true", help="save every compiled candidate, not only exact")
    ap.add_argument("--apply", metavar="WINNER",
                    help="write WINNER's unit back into FILE (line endings preserved); a pragma "
                         "winner also gets the push/pop wrapper and the measured comment")
    ap.add_argument("--keep-marker", action="store_true",
                    help="with --apply, keep the NONMATCHING tag and the residual comments")
    args = ap.parse_args(argv)

    env = L.Env.get()
    site = locate(args.file, args.function)

    cands, errors = {}, {}
    if args.pragmas:
        for label, unit in pragma_candidates(site, env).items():
            cands[label] = (site.region, unit)
    if args.asm_operands:
        cands.update(asm_candidates(site))
        if not cands:
            print("note: no asm statement with a transformable operand list in this function",
                  file=sys.stderr)
    if args.spec:
        try:
            groups = load_spec(args.spec)
        except SpecError as exc:
            L.die(str(exc))
        if args.group:
            missing = [g for g in args.group if g not in groups]
            if missing:
                L.die(f"no such group(s): {', '.join(missing)} (have: {', '.join(groups)})")
            groups = {g: groups[g] for g in args.group}
        built, bad = build_candidates(site, expand(groups, product=args.product, cap=args.cap))
        cands.update(built)
        errors.update(bad)
    if not cands and not errors:
        L.die("nothing to probe: pass --spec, --pragmas and/or --asm-operands")

    baseline = {"current": (site.region, site.text)}
    scores = score_units(site, baseline | cands, errors, jobs=args.jobs, batch=args.batch)
    mode = "batch" if args.batch and args.batch > 1 else "isolated"
    print(f"{site.name} @ {site.addr:#010x}: {len(scores) - 1} candidate(s), {mode}\n")
    print(L.format_table(scores, sort=args.sort))

    winners = [] if ((args.pragmas or args.asm_operands) and not args.spec) else save_winners(
        scores, cands, site, args.out, only_exact=not args.save_all)
    if winners:
        print("\nwinners:")
        for path in winners:
            print(f"  {path}")
    if args.apply:
        try:
            path, kind = apply_winner(site, args.apply, scores, cands, keep_marker=args.keep_marker)
        except SpecError as exc:
            L.die(str(exc))
        print(f"\napplied {kind} winner `{args.apply}` to {path.as_posix()}")
        print(f"confirm with `python tools/verify.py {Path(args.file).as_posix()}` and "
              f"`python tools/plausibility_audit.py --gate`")

    exact = [label for label, score in scores.items() if score and not score.get("error") and score["exact"]]
    if exact:
        print(f"\n{len(exact)} exact: {', '.join(exact)}\n"
              f"confirm each with `python tools/verify.py {Path(args.file).as_posix()}` before landing.")

    if args.json:
        payload = {label: dict(score) for label, score in scores.items() if score}
        Path(args.json).write_text(json.dumps(payload, indent=1) + "\n")
        print(f"wrote {args.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
