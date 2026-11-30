"""Coordinate-descent search over declaration order for FUN_0022fa80 (function scope and per-case blocks).
usage: python tools/fa80_search.py ITERS SEED [START.json]   (reads the function between the FA80 markers of bpp_panel.c)
Objective: real edits from tools/probe_variants.py (--jobs 2, 8 variants per batch). State is a dict
{scope: [decl lines in order]}, written to build/_fa80_state.json whenever the best improves; the best source function
is written to build/_fa80_best.c.  Nothing is accumulated in memory beyond the current best and one batch."""
import json
import random
import re
import subprocess
import sys

N = chr(10)
iters = int(sys.argv[1])
random.seed(int(sys.argv[2]))
BASE = 'build/_fa_draft.c'
src = open(BASE, 'rb').read().decode('latin-1').replace('\r\n', N)
a = src.index('void FUN_0022fa80(BppPanelWork* work)')
b = src.rindex('#pragma pop')
head, fn = src[:a], src[a:b].rstrip(N) + N

# scopes: function level decl block and the decl block of every case
scopes = {}
lines = fn.split(N)
# function level: lines after the first '{' up to the first blank line
i0 = lines.index('{') + 1
j = i0
while lines[j].strip():
    j += 1
scopes['fn'] = (i0, j)
for k, l in enumerate(lines):
    m = re.match(r'^    case (\d+):$', l)
    if m and lines[k + 1] == '    {':
        s = k + 2
        e = s
        while lines[e].strip():
            e += 1
        scopes['c%s' % m.group(1)] = (s, e)
state = {k: lines[s:e] for k, (s, e) in scopes.items()}
if len(sys.argv) > 3:
    saved = json.load(open(sys.argv[3]))
    for k in state:
        if k in saved and sorted(saved[k]) == sorted(state[k]):
            state[k] = saved[k]


def render(st):
    out = list(lines)
    # replace from the back so indices stay valid
    for k, (s, e) in sorted(scopes.items(), key=lambda kv: -kv[1][0]):
        out[s:e] = st[k]
    return N.join(out)


def evaluate(cands):
    secs = []
    for idx, st in enumerate(cands):
        secs.append('=== v%d%s%s' % (idx, N, render(st)))
    open('build/_fa80_variants.txt', 'w').write(N.join(secs))
    subprocess.run([sys.executable, 'tools/probe_variants.py', 'src/Main/Battle/Panel/bpp_panel.c', 'FUN_0022fa80', '--variants',
                    'build/_fa80_variants.txt', '--jobs', '2', '--batch', '8', '--json', 'build/_fa80_out.json', '--no-baseline'],
                   capture_output=True, text=True)
    d = json.load(open('build/_fa80_out.json'))
    out = []
    for idx in range(len(cands)):
        r = d.get('v%d' % idx)
        out.append(r.get('edits') if r and r.get('edits') is not None else 99999)
    return out


def mutate(st):
    new = {k: list(v) for k, v in st.items()}
    k = random.choice([x for x in new if len(new[x]) > 1])
    v = new[k]
    r = random.random()
    if r < 0.5:
        p = random.randrange(len(v) - 1)
        v[p], v[p + 1] = v[p + 1], v[p]
    else:
        p = random.randrange(len(v))
        q = random.randrange(len(v))
        x = v.pop(p)
        v.insert(q, x)
    return new


best = state
best_score = evaluate([best])[0]
print('start', best_score, flush=True)
for it in range(iters):
    cands = [mutate(best) for _ in range(8)]
    scores = evaluate(cands)
    m = min(scores)
    if m < best_score:
        best_score = m
        best = cands[scores.index(m)]
        json.dump(best, open('build/_fa80_state.json', 'w'))
        open('build/_fa80_best.c', 'w').write(render(best))
        print('iter', it, 'best', best_score, flush=True)
    elif m == best_score and random.random() < 0.3:
        best = cands[scores.index(m)]
print('done', best_score)
