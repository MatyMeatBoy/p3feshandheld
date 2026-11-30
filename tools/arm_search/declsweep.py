"""declsweep.py ADDR FN CAND.c ROUNDS SEED OUT.c: hill-climb the order of the leading local declarations of one function.

CAND.c holds the marker line and the definition; the declarations are the lines between the opening `{` of the body and the first
statement (lines of the form `    type name;`).  Neighbours: swap two lines, move one to the front or back.  The objective is the verify edit count
(score_symbol: edits); ties are kept at random with PLATEAU probability.  JOBS parallel compiles (default 2). Streams the best text to OUT.c."""
import sys, re, random, os, time
sys.path.insert(0, 'tools/arm_search'); sys.path.insert(0, 'tools')


def split(text):
    m = re.search(r'^\{\n(?:[ \t]*(?://|/\*)[^\n]*\n)*', text, re.M)
    pos = m.end()
    lines = []
    while True:
        mm = re.match(r'    [A-Za-z_][\w ]*?[ \*]+\w+(?:\[\w+\])?;[ \t]*\n', text[pos:])
        if not mm:
            break
        lines.append(mm.group(0))
        pos += mm.end()
    return m.end(), pos, lines


def main():
    import concurrent.futures as cf
    from pr import build, base, compile_in_build, env, marker_map
    import lever_lib as LL
    addr, fn, candf, rounds, seed, outf = sys.argv[1:7]
    random.seed(int(seed))
    jobs = int(os.environ.get('JOBS', '2'))
    plateau = float(os.environ.get('PLATEAU', '0.2'))
    text = open(candf, encoding='latin-1').read().replace('\r\n', '\n')
    s, e, lines = split(text)
    a = int(addr, 16)
    w = env.window(a)

    def render(order):
        return text[:s] + ''.join(order) + text[e:]

    def score(order):
        obj, err = compile_in_build(build(base, addr, render(order)))
        if obj is None:
            return None
        sc = LL.score_symbol(env, obj, fn, a, w, marker_map)
        if sc.get('error'):
            return None
        return sc['edits'] + (0 if sc['obj_insns'] == sc['retail_insns'] else 1000)

    cur = list(lines)
    best = score(cur)
    print('start', best, [l.strip() for l in cur], flush=True)
    seen = {tuple(cur)}

    def gen(order):
        res = []
        n = len(order)
        for i in range(n):
            for j in range(i + 1, n):
                o = list(order)
                o[i], o[j] = o[j], o[i]
                res.append(o)
            for pos in (0, n - 1):
                if pos != i:
                    o = list(order)
                    x = o.pop(i)
                    o.insert(pos, x)
                    res.append(o)
        random.shuffle(res)
        return [o for o in res if tuple(o) not in seen]

    nbrs = gen(cur)
    t0 = time.time()
    with cf.ThreadPoolExecutor(max_workers=jobs) as pool:
        for rd in range(int(rounds)):
            if not nbrs:
                nbrs = gen(cur)
                if not nbrs:
                    break
            batch = [nbrs.pop() for _ in range(min(jobs, len(nbrs)))]
            for o in batch:
                seen.add(tuple(o))
            res = list(pool.map(score, batch))
            ok = [(t, o) for t, o in zip(res, batch) if t is not None and (t < best or (t == best and random.random() < plateau))]
            if ok:
                t, o = min(ok, key=lambda x: x[0])
                improved = t < best
                best, cur = t, o
                if improved:
                    seen = {tuple(cur)}
                nbrs = gen(cur)
                open(outf, 'w').write(render(cur))
            print('round', rd, 'best', best, 'left', len(nbrs), int(time.time() - t0), flush=True)
            if best == 0:
                break
    open(outf, 'w').write(render(cur))
    print('final', best, [l.strip() for l in cur], flush=True)


if __name__ == '__main__':
    main()
