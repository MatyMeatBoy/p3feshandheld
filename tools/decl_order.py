#!/usr/bin/env python3
"""Hill-climb the declaration order of a function's locals against retail (register colours, stack slot order).

    python tools/decl_order.py FILE.c FUN_XXXXXXXX [--func NAME] [--steps N] [--seed S] [--top K] [--base CAND.c] [--budget SECONDS]

The function is the text from its `// FUN_XXXXXXXX` marker line to the first `}` in column 0.  Its leading declarations
(one `type name;` per line, four spaces) are moved or swapped one pair at a time; a move is kept when
`tools/fnalign.py` reports no more edit instructions than before.  Compiles run one at a time on FILE itself (the
unit is compiled at its real path), FILE's bytes and line endings are restored when the search ends or fails.  Only
the K best candidates seen are kept, streamed to build/decl_order/<marker>_<rank>.c, so memory stays small and nothing
is materialised: at most STEPS (default 60, hard cap 2000) compiles in total, fewer when --budget SECONDS runs out or a
candidate reaches 0 edit instructions (the search stops there).  --base starts from a candidate function text instead of
the file's (it must begin with the `// FUN_...` marker line).  An initialised declaration (`T x = expr;` on one line) stays where it is (its initialiser
executes there) and does not end the declaration block.  Arrays and RenderWare aggregates keep their slots unless
--fixed is given a regex that matches nothing (e.g. `^$x`); measured on uttmx func_0010f6c0 (96 -> 0 in 830 steps of ~1.3 s,
seed 2, second run started from the first run's best) with every declaration, arrays included, movable.

Aggregates sit at descending addresses in declaration order (first declared = highest address): put them in reverse
stack order first (docs/matching-levers.md F.3), then let this move the scalars.  tools/declsearch.py is the random
(non hill-climbing) alternative for a scratch copy of the unit.
"""
import argparse
import heapq
import re
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DECL = re.compile(r"^ {4}[A-Za-z_][\w ]*\**\s*\*?[A-Za-z_]\w*(\[\w+\])*;$")
INIT = re.compile(r"^ {4}[A-Za-z_][^;=()]*=[^;]*;$")  # `T x = expr;` on one line: part of the block, never moved
HARD_CAP = 2000


def find_function(text, marker):
    """-> (start, end) of the function text: the marker line through the closing brace line."""
    m = re.search(r"^// %s\b[^\n]*\n" % re.escape(marker), text, re.M | re.I)
    if not m:
        raise SystemExit("no `// %s` marker in the file" % marker)
    end = text.index("\n}\n", m.start()) + 3
    return m.start(), end


def split_declarations(fn):
    """-> (head, body_lines, decl_indexes): the text up to the first body line, the body split by line, the leading declarations."""
    head_end = fn.index("{\n") + 2
    lines = fn[head_end:].split("\n")
    idx = []
    for i, line in enumerate(lines):
        if DECL.match(line):
            idx.append(i)
        elif INIT.match(line):
            continue
        elif line.strip() == "" and idx:
            break
        elif not (line.lstrip().startswith(("//", "/*", "*")) or line.strip() == ""):
            break
    return fn[:head_end], lines, idx


def score(path, func, addr, text, crlf):
    data = text.replace("\n", "\r\n") if crlf else text
    path.write_bytes(data.encode("latin-1"))
    run = subprocess.run([sys.executable, "tools/fnalign.py", str(path), func, "--addr", addr, "--quiet"],
                         capture_output=True, text=True, cwd=REPO)
    m = re.search(r"edit instructions: (\d+)", run.stdout)
    return int(m.group(1)) if m else 10 ** 9


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("file")
    ap.add_argument("marker", help="FUN_XXXXXXXX of the function (its // marker line)")
    ap.add_argument("--func", help="symbol name for fnalign (default: the name in the signature line)")
    ap.add_argument("--addr", help="hex address (default: the marker's)")
    ap.add_argument("--steps", type=int, default=60)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--top", type=int, default=3)
    ap.add_argument("--budget", type=float, default=0, help="stop after this many seconds (0 = no limit)")
    ap.add_argument("--base", help="candidate function text to start from")
    ap.add_argument("--fixed", default=r"\[|^ +R[wtp][A-Za-z0-9]+ \w+;$",
                    help="regex of declarations that keep their position (default: arrays and RenderWare aggregates)")
    args = ap.parse_args(argv)

    import random
    random.seed(args.seed)
    steps = min(max(args.steps, 0), HARD_CAP)
    addr = args.addr or args.marker.split("_")[-1].lower()
    func = args.func
    path = (REPO / args.file) if not Path(args.file).is_absolute() else Path(args.file)
    raw = path.read_bytes().decode("latin-1")
    crlf = "\r\n" in raw
    text = raw.replace("\r\n", "\n")
    a, e = find_function(text, args.marker)
    fn = Path(args.base).read_text() if args.base else text[a:e]
    if not func:
        sig = re.search(r"(\w+)\s*\(", fn.split(chr(10), 1)[1])
        func = sig.group(1) if sig else "func_" + addr
    head, lines, idx = split_declarations(fn)
    if len(idx) < 2:
        raise SystemExit("fewer than two leading declarations to move")
    fixed = re.compile(args.fixed)
    movable = [i for i in idx if not fixed.search(lines[i])]
    if len(movable) < 2:
        raise SystemExit("fewer than two movable declarations (see --fixed)")
    decls = [lines[i] for i in movable]

    def build(order):
        out = lines[:]
        for slot, k in zip(movable, order):
            out[slot] = decls[k]
        return head + "\n".join(out)

    out_dir = REPO / "build" / "decl_order"
    out_dir.mkdir(parents=True, exist_ok=True)
    best = []  # heap of (-edits, step, order) -- the K best distinct candidates
    cur = list(range(len(decls)))
    try:
        cs = score(path, func, addr, text[:a] + build(cur) + text[e:], crlf)
        print("start", cs, "(%d movable declarations)" % len(decls), flush=True)
        heapq.heappush(best, (-cs, 0, tuple(cur)))
        started = time.time()
        for n in range(1, steps + 1):
            if cs == 0 or (args.budget and time.time() - started > args.budget):
                break
            order = cur[:]
            i, j = random.sample(range(len(order)), 2)
            if random.random() < 0.5:
                order[i], order[j] = order[j], order[i]
            else:
                order.insert(j, order.pop(i))
            s = score(path, func, addr, text[:a] + build(order) + text[e:], crlf)
            if s <= cs:
                if s < cs:
                    print("step", n, s, flush=True)
                cur, cs = order, s
                if all(tuple(order) != b[2] for b in best):
                    heapq.heappush(best, (-s, n, tuple(order)))
                    if len(best) > args.top:
                        heapq.heappop(best)
    finally:
        path.write_bytes(raw.encode("latin-1"))
    for rank, (neg, _, order) in enumerate(sorted(best, key=lambda b: (-b[0], b[1]), reverse=False)):
        target = out_dir / ("%s_%d.c" % (args.marker, rank))
        target.write_text(build(list(order)) + "\n")
        print("rank %d: %d edit instruction(s) -> %s" % (rank, -neg, target.relative_to(REPO)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
