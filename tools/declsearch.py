#!/usr/bin/env python3
"""Random search over the declaration order of a function's locals (register colouring / stack slot order).

    UNIT=file.c BEST=out.c python tools/declsearch.py BASE MARK FUNC ADDR CAND.c N WORKERS [seed] [name1,name2,...]

BASE   scratch copy of the unit whose basename is the real unit's (__FILE__ selects sdata/rodata), CAND.c the candidate
       function with one declaration per line at four spaces; N permutations are scored with tools/fnalign.py, WORKERS
       (keep it at 3 or less) compiles run at a time, each in its own build/n13g/pwK directory; names restricts which
       declarations are permuted.  The best permutation is written to $BEST (default build/n13g/perm_best.c).
Memory is bounded by the worker count; one compile is one small process.
"""
import sys, os, re, random, shutil, subprocess, itertools
from concurrent.futures import ThreadPoolExecutor


# usage: permsearch.py BASE MARK FNAME ADDR CAND N WORKERS [seed] [name1,name2,...]
base, mark, fname, addr, cand, n, workers = sys.argv[1:8]
n = int(n)
workers = int(workers)
seed = int(sys.argv[8]) if len(sys.argv) > 8 else 1
names = sys.argv[9].split(',') if len(sys.argv) > 9 else None
text = open(cand).read()
# find declaration lines "    f32 name;" (single declarators) in the candidate
decl_re = re.compile(r'^    ([A-Za-z0-9_]+\*?) ([A-Za-z0-9_]+(?:\[\d+\])?);\n', re.M)
decls = [(m.start(), m.end(), m.group(0), m.group(2).split('[')[0]) for m in decl_re.finditer(text)]
blk = list(decls)
if names:
    sel = [d for d in blk if d[3] in names]
else:
    sel = blk
print('block of', len(blk), 'declarations, permuting', len(sel), flush=True)
idx = [blk.index(d) for d in sel]
random.seed(seed)
perms = []
seen = set()
perms.append(tuple(range(len(sel))))
while len(perms) < n:
    p = tuple(random.sample(range(len(sel)), len(sel)))
    if p not in seen:
        seen.add(p)
        perms.append(p)


def build(p):
    out = []
    pos = 0
    sel_lines = [sel[i][2] for i in p]
    k = 0
    selset = set(id(d) for d in sel)
    for d in blk:
        out.append(text[pos:d[0]])
        if id(d) in selset:
            out.append(sel_lines[k]); k += 1
        else:
            out.append(d[2])
        pos = d[1]
    out.append(text[pos:])
    return ''.join(out)


def run(args):
    k, p = args
    w = 'build/n13g/pw%d' % (k % workers)
    os.makedirs(w, exist_ok=True)
    tgt = os.path.join(w, os.environ.get('UNIT','btlCamera.c'))
    shutil.copy(base, tgt)
    cfile = os.path.join(w, 'cand.c')
    open(cfile, 'w').write(build(p))
    subprocess.run([sys.executable, 'tools/fn_splice.py', 'put', tgt, mark, cfile], capture_output=True, text=True)
    r = subprocess.run([sys.executable, 'tools/fnalign.py', tgt, fname, '--addr', addr, '--quiet'], capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip().splitlines()
    m = re.search(r'edit instructions: (\d+)', out[-1] if out else '')
    return (int(m.group(1)) if m else 99999, p)


# workers each need their own scratch dir: serialise per-worker via k % workers using thread pool of exactly `workers`
results = []
jobs = list(enumerate(perms))
# run in chunks so that jobs sharing a dir never overlap
for i in range(0, len(jobs), workers):
    chunk = jobs[i:i + workers]
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for res in ex.map(run, chunk):
            results.append(res)
    best = min(results)
    print('done', len(results), 'best', best[0], flush=True)
results.sort()
for score, p in results[:5]:
    print(score, [sel[i][3] for i in p])
    if score == results[0][0]:
        open(os.environ.get('BEST','build/n13g/perm_best.c'), 'w').write(build(p))
        break
