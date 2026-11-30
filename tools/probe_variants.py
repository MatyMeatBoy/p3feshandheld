#!/usr/bin/env python3
"""Score many source spellings of one function against retail in one command.

Each variant replaces the function's definition in a scratch copy of the real
translation unit (written beside the source as .permute_lever_*.c, removed
afterwards; the tracked file is never written), is compiled with the project
flags (`mwccps2 -O2 -Iinclude`) and is scored exactly like tools/verify.py
(reloc mask, literal-pool check, jump-table check, zero-padding tail), plus an
instruction-aligned edit count (see tools/fnalign.py). The repo-wide marker scan
is cached, so a run costs one compile (about 0.6 s) per variant.

Usage:
  python tools/probe_variants.py FILE FUNC --dir candidates/        # *.c / *.txt, each a full definition
  python tools/probe_variants.py FILE FUNC --variants spellings.txt # '=== name' sections, each a full definition
  python tools/probe_variants.py FILE FUNC --subs edits.json        # {"name": [["old", "new"], ...]}
  python tools/probe_variants.py FILE FUNC --sub 'old=>new' --sub 'a=>b'   # one-edit variants on the current text
  python tools/probe_variants.py FILE FUNC --decl-orders 24         # permute the leading local declarations
  options: --jobs 4  --batch 16  --sort nd|edits  --json out.json  --save-best best.c  --no-baseline

A "full definition" is the text from the function header line through its closing
brace (what sits after the `// FUN_XXXXXXXX` marker). `--subs` and `--sub` edit
the current definition; an `old` text that does not occur is reported, not skipped.
`--decl-orders` only permutes leading declarations that have no initialiser.
Sources can be combined. The `current` row is the file as it stands.

--batch N compiles up to N renamed copies per translation unit (`NAME__vK`) and
bisects chunks that fail to compile; it is much faster on large units but the
copies share one unit, so confirm the winner with the default isolated mode and
then with tools/verify.py on the whole file. Only tools/verify.py reporting MATCH
counts; a low score here is a proposal. Read docs/matching-levers.md
section 0.1 before landing a winner: a variant that adds a dummy local,
`volatile`, an identity cast or a self-assignment is BANNED however it scores.
"""
from __future__ import annotations

import argparse
import itertools
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lever_lib as L  # noqa: E402


def norm(text):
    return text.replace("\r\n", "\n").strip("\n")


def read_dir(path):
    out = {}
    for p in sorted(Path(path).iterdir()):
        if p.is_file() and p.suffix in (".c", ".txt", ".h", ".inc"):
            out[p.stem] = norm(p.read_bytes().decode("latin-1"))
    return out


def read_variants_file(path):
    out, name, buf = {}, None, []
    for line in Path(path).read_bytes().decode("latin-1").replace("\r\n", "\n").split("\n"):
        m = re.match(r"^===\s*(\S+)\s*$", line)
        if m:
            if name is not None:
                out[name] = norm("\n".join(buf))
            name, buf = m.group(1), []
        elif name is not None:
            buf.append(line)
    if name is not None:
        out[name] = norm("\n".join(buf))
    return out


def apply_subs(base, subs, label):
    text = base
    for old, new in subs:
        if text.count(old) == 0:
            raise ValueError(f"{label}: text not found: {old[:60]!r}")
        text = text.replace(old, new, 1)
    return text


DECL = re.compile(r"^\s*(?:(?:const|volatile|unsigned|signed|struct|union|register)\s+)*"
                  r"[A-Za-z_]\w*(?:\s+|\s*\*+\s*)\**\s*\w+(?:\[[^\]]*\])?\s*;\s*$")


def decl_orders(base, limit):
    """Permutations of the leading uninitialised local declarations of BASE."""
    lines = base.split("\n")
    brace = next((i for i, ln in enumerate(lines) if "{" in ln), None)
    if brace is None:
        return {}
    first = brace + 1
    k = first
    while k < len(lines) and (not lines[k].strip() or DECL.match(lines[k])):
        k += 1
    decl_idx = [i for i in range(first, k) if lines[i].strip()]
    n = len(decl_idx)
    if n < 2:
        return {}
    decls = [lines[i] for i in decl_idx]
    perms = [tuple(range(n))]
    base_perm = perms[0]
    if n <= 6 and len(list(itertools.islice(itertools.permutations(range(n)), 721))) <= max(limit, 1) + 1:
        pool = list(itertools.permutations(range(n)))
    else:
        pool = [tuple(reversed(base_perm))]
        pool += [tuple(base_perm[:i] + (base_perm[i + 1], base_perm[i]) + base_perm[i + 2:]) for i in range(n - 1)]
        rng = random.Random(1)
        while len(pool) < limit * 3:
            p = list(base_perm)
            rng.shuffle(p)
            pool.append(tuple(p))
    out, seen = {}, {base_perm}
    for p in pool:
        if p in seen:
            continue
        seen.add(p)
        new = list(lines)
        for slot, src in zip(decl_idx, p):
            new[slot] = decls[src]
        out["decl_" + "".join(str(x) for x in p) if n <= 9 else f"decl_{len(out)}"] = "\n".join(new)
        if len(out) >= limit:
            break
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file")
    ap.add_argument("function")
    ap.add_argument("--dir")
    ap.add_argument("--variants")
    ap.add_argument("--subs")
    ap.add_argument("--sub", action="append", default=[], metavar="OLD=>NEW")
    ap.add_argument("--decl-orders", type=int, nargs="?", const=24, metavar="N")
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--batch", type=int, default=0, metavar="N")
    ap.add_argument("--sort", choices=("nd", "edits"), default="nd")
    ap.add_argument("--json")
    ap.add_argument("--save-best")
    ap.add_argument("--no-baseline", action="store_true")
    args = ap.parse_args()

    site = L.find_function(args.file, args.function)
    base = site.region
    cands = {}
    if not args.no_baseline:
        cands["current"] = base
    if args.dir:
        cands.update(read_dir(args.dir))
    if args.variants:
        cands.update(read_variants_file(args.variants))
    try:
        if args.subs:
            data = json.loads(Path(args.subs).read_text())
            for name, subs in data.items():
                cands[name] = apply_subs(base, subs, name)
        for i, spec in enumerate(args.sub, 1):
            old, sep, new = spec.partition("=>")
            if not sep:
                L.die(f"--sub needs OLD=>NEW: {spec}")
            cands[f"sub{i}"] = apply_subs(base, [(old.replace("\\n", "\n"), new.replace("\\n", "\n"))], f"sub{i}")
    except ValueError as err:
        L.die(str(err))
    if args.decl_orders:
        extra = decl_orders(base, args.decl_orders)
        if not extra:
            print("note: fewer than two leading uninitialised declarations; no orders to try", file=sys.stderr)
        cands.update(extra)
    if len(cands) <= (0 if args.no_baseline else 1):
        L.die("no variants given (--dir, --variants, --subs, --sub or --decl-orders)")

    results = L.score_candidates(site, cands, jobs=args.jobs, batch=args.batch)
    print(f"{args.function} @ {site.addr:#010x} in {args.file}: {len(cands)} candidate(s), "
          f"{'batch ' + str(args.batch) if args.batch > 1 else 'isolated'}\n")
    print(L.format_table(results, sort=args.sort))
    ok = {k: v for k, v in results.items() if not v.get("error")}
    if ok:
        best = min(ok, key=lambda k: (not ok[k]["exact"], ok[k]["nd"], ok[k]["edits"]) if args.sort == "nd"
                   else (ok[k]["edits"], ok[k]["nd"]))
        print(f"\nbest: {best}")
        if args.save_best:
            Path(args.save_best).write_text(cands[best] + "\n", newline="\n")
            print(f"saved: {args.save_best}")
    if args.json:
        Path(args.json).write_text(json.dumps(results, indent=1))


if __name__ == "__main__":
    main()
