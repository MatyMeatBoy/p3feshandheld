"""Symbols whose MATCH definition and whose call sites disagree.

Whole-text scan (comments and literals blanked, positions preserved), so a call
that spans lines counts its arguments correctly.  Reports:

  arity       the call passes a different number of arguments
  void_used   the definition returns void and the call uses the value

A file-local K&R declaration (`extern T f();`) suppresses that symbol for the
file: the call is deliberately unprototyped there, which is a wider declaration,
not a mismatch.

Symbols are compared by the retail address they stand for (tools/symnames.py
`name_address`: a registered name, a name a marker defines, or an address-spelled
placeholder through its own digits), not by spelling: a call written
`FUN_001a7020(...)` meets the definition `func_001a7020`, and one written with the
registered name meets either (a K&R declaration under either spelling counts for the
other).  A name that resolves to no address compares by its spelling.

config/defuse_allowlist.txt lists the reviewed sites the gate tolerates, one per
`call file | address | reason`: before the comparison went by address, a call spelled
differently from its definition was never compared at all, and the 30 sites it then
found were calls whose argument count retail differs on.  The list may only shrink:
fix the definition (a parameter the callee ignores but retail passes), the call, or give
the file a K&R declaration, then delete the line.  A line that no longer matches a
conflict is stale and fails the gate.

    python tools/defuse_check.py [--gate] [--report VERIFY.json]
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / 'tools'))
import symnames  # noqa: E402
from textmask import blank  # noqa: E402

SKIP = ('src/Event/Fcl/', 'src/rw/', 'src/cri/', 'src/sce/', 'src/lib/')
MARK = re.compile(r'^// FUN_([0-9A-Fa-f]{8})', re.M)
DEF = re.compile(r'^(?P<ret>(?:[A-Za-z_]\w*[\s\*]+)+?)(?P<name>[A-Za-z_]\w*)\s*\((?P<ps>[^;{]*)\)\s*$')
KR = re.compile(r'^[ 	]*(?:extern[ 	]+)?[A-Za-z_][\w 	\*]*[ 	\*](\w+)[ 	]*\(\)[ 	]*;', re.M)
VARARGS_DECL = re.compile(r'^[ \t]*(?:extern[ \t]+)?[A-Za-z_][\w \t\*]*[ \t\*](\w+)[ \t]*\([^;\n]*\.\.\.[^;\n]*\)[ \t]*;', re.M)
ALLOWLIST = 'config/defuse_allowlist.txt'


def key(name):
    """The symbol a name stands for: its retail address when it has one, else the spelling."""
    addr = symnames.name_address(name)
    return addr if addr is not None else name


def status(path):
    """{addr: status} from a verify report (optional; the default reads the markers)."""
    rep = json.load(open(path))
    rows = rep['results'] if isinstance(rep, dict) else rep
    return {r['addr'].lower(): r['status'] for r in rows}


def source_files(root=REPO):
    for f in sorted((Path(root) / 'src').rglob('*.c')):
        rel = f.relative_to(root).as_posix()
        if not rel.startswith(SKIP) and not f.name.startswith('.'):
            yield f, rel


def definitions(st, root=REPO):
    """{key: (file, return type, parameter count, variadic, status)} of the function a marker introduces."""
    out = {}
    for f, rel in source_files(root):
        lines = f.read_text(encoding='latin-1', errors='replace').split('\n')
        for i, line in enumerate(lines):
            m = MARK.match(line.strip())
            if not m:
                continue
            for j in range(i + 1, min(i + 12, len(lines))):
                cand = lines[j].strip()
                if not cand or cand.startswith(('//', '/*', '#', '*')):
                    continue
                d = DEF.match(cand)
                if d and d.group('name') not in ('if', 'for', 'while', 'switch'):
                    ps = [p.strip() for p in d.group('ps').split(',') if p.strip() and p.strip() != 'void']
                    raw_ps = d.group('ps').strip()
                    # a K&R definition `f()` constrains no caller: treat it as variadic
                    out[key(d.group('name'))] = (rel, d.group('ret').strip(), len(ps),
                                                 '...' in raw_ps or raw_ps == '',
                                                 marker_status(line) if st is None else st.get(m.group(1).lower()))
                break
    return out


def scan_calls(text):
    """[(name, argcount, position, end)] for every `name(` in blanked TEXT.

    Only commas at the call's top level split arguments. Include braces and
    brackets in the nesting depth for compound literals and subscript expressions.
    """
    out = []
    for m in re.finditer(r'\b([A-Za-z_]\w*)\s*\(', text):
        name = m.group(1)
        if name in ('if', 'for', 'while', 'switch', 'return', 'sizeof'):
            continue
        depth, j, commas = 0, m.end() - 1, 0
        while j < len(text):
            ch = text[j]
            if ch in '([{':
                depth += 1
            elif ch in ')]}':
                depth -= 1
                if depth == 0:
                    break
            elif ch == ',' and depth == 1:
                commas += 1
            j += 1
        args = text[m.end():j].strip()
        n = 0 if args in ('', 'void') else commas + 1
        out.append((name, n, m.start(), j))
    return out


def marker_status(line):
    """The claim a marker line makes: a source-only gate, like plausibility_audit --gate."""
    return 'NONMATCHING' if re.search(r'\b(?:NONMATCHING|STUB)\b', line) else 'MATCH'


def conflicts(root=REPO, st=None):
    """-> {(problem, call name, definition file, return type, parameter count): [(call file, line, address-or-name)]}"""
    root = Path(root)
    defs = definitions(st, root)
    hits = defaultdict(list)
    for f, rel in source_files(root):
        raw = f.read_text(encoding='latin-1', errors='replace')
        text = blank(raw).replace(chr(13), ' ')
        kr = {key(n) for n in KR.findall(text)}
        kr |= {key(n) for n in VARARGS_DECL.findall(text)}
        for name, n, pos, end in scan_calls(text):
            k = key(name)
            if k not in defs or k in kr:
                continue
            # a declaration is not a call: `type name(...);` on its own line
            line_start = raw.rfind(chr(10), 0, pos) + 1
            prefix = raw[line_start:pos].strip()
            if prefix.startswith("#"):
                continue
            after = text[end + 1:end + 1 + 8].lstrip()
            if after.startswith((';', '{')) and prefix and re.fullmatch(r'[A-Za-z_][\w 	\*]*', prefix):
                continue
            src, ret, npar, variadic, dstatus = defs[k]
            if dstatus != 'MATCH':
                continue
            before = text[max(0, pos - 40):pos].rstrip()
            used = bool(re.search(r'(=|\breturn)\s*$', before))
            if npar == 0 and ret.replace(' ', '') == 'void' and used:
                problem = 'void_used'
            elif not variadic and n != npar:
                problem = f'arity {n}!={npar}'
            else:
                continue
            lineno = raw.count('\n', 0, pos) + 1
            hits[(problem, name, src, ret, npar)].append((rel, lineno, k))
    return hits


def read_allowlist(root=REPO):
    """-> {(call file, address): reason} from `file | address | reason` lines (comments and blanks skipped)."""
    path = Path(root) / ALLOWLIST
    out = {}
    if not path.is_file():
        return out
    for line in path.read_text(encoding='latin-1').splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        parts = [p.strip() for p in line.split('|', 2)]
        if len(parts) == 3 and parts[2]:
            out[(parts[0], int(parts[1], 16))] = parts[2]
    return out


def check(root=REPO, st=None):
    """-> (failing conflicts, allowed site count, stale allowlist keys); a conflict is
    ((problem, name, definition file, return type, parameter count), [(call file, line)])."""
    allow = read_allowlist(root)
    used = set()
    failing = []
    allowed = 0
    for sig, sites in conflicts(root, st).items():
        keep = []
        for rel, line, k in sites:
            if (rel, k) in allow:
                used.add((rel, k))
                allowed += 1
            else:
                keep.append((rel, line))
        if keep:
            failing.append((sig, keep))
    stale = sorted(set(allow) - used, key=lambda t: (t[0], str(t[1])))
    return failing, allowed, stale


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    # Source-only by default (the marker's own claim); --report REPORT uses verify's statuses.
    st = status(argv[argv.index('--report') + 1]) if '--report' in argv else None
    failing, allowed, stale = check(REPO, st)
    failing.sort(key=lambda row: -len(row[1]))
    for (problem, name, src, ret, npar), locs in failing:
        shown = ", ".join(f"{rel}:{line}" for rel, line in locs[:3])
        print(f'{problem:14s} {name:32s} def {ret}({npar}) in {src}  {len(locs)} site(s): {shown}')
    for rel, k in stale:
        addr = f'{k:08x}' if isinstance(k, int) else k
        print(f'stale allowlist line: {rel} | {addr}  (no conflict there any more: delete it from {ALLOWLIST})')
    print('conflicts:', len(failing), '| sites:', sum(len(v) for _, v in failing),
          '| allowed:', allowed, '| stale:', len(stale))
    return len(failing) + len(stale)


if __name__ == '__main__':
    n = main()
    if '--gate' in sys.argv and n:
        sys.exit(1)
