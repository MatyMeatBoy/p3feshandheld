"""Function-scope declaration order sweep for FUN_0043ca30.

usage: [JOBS=2] python tools/arm_search/fnsweep.py CAND.c ROUNDS SEED OUT.c

Hill-climbs the order of the function-scope declarations (the vreg numbering of every helper shared by the arms) on the colour-robust total of
edits2.py; neighbours: swap any two lines, move a line to the front/back.  Streams the best source to OUT.c."""
import sys, re, random, os, json, time
sys.path.insert(0, 'tools/arm_search'); sys.path.insert(0, 'tools')
import armsearch as A


def header(text):
    m = re.search(r'^u32 FUN_0043ca30\(KwlnTask\* task\)\n\{\n', text, re.M)
    pos = m.end()
    lines = []
    while True:
        mm = re.match(r'    [A-Za-z_][\w ]*?[ \*]+\w+;[ \t]*\n', text[pos:])
        if not mm:
            break
        lines.append(mm.group(0))
        pos += mm.end()
    return m.end(), pos, lines


def main():
    import concurrent.futures as cf
    from pr import build, base, compile_in_build, env
    import lever_lib as LL
    import edits2 as E2
    candf, rounds, seed, outf = sys.argv[1:5]
    random.seed(int(seed))
    jobs = int(os.environ.get('JOBS', '2'))
    text0 = open(candf).read()
    s, e, lines = header(text0)
    a0 = 0x43ca30

    def render(order):
        return text0[:s] + ''.join(order) + text0[e:]

    def total(order):
        obj, err = compile_in_build(build(base, '0043ca30', render(order)))
        if obj is None:
            return None
        b, rels = obj.function('FUN_0043ca30')
        r = env.retail.bytes_at(a0, len(b) + 4)
        R = [LL.decode(r[i:i + 4], a0 + i)[0] for i in range(0, len(b), 4)]
        O = [LL.decode(b[i:i + 4])[0] for i in range(0, len(b), 4)]
        return E2.edits(R, O, {v['offset'] // 4 for v in rels})[0]

    cur = list(lines)
    best = total(cur)
    print('start', best, 'decls', [l.strip() for l in cur], flush=True)
    seen = {tuple(cur)}
    nbrs = []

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
            res = list(pool.map(total, batch))
            ok = [(t, o) for t, o in zip(res, batch) if t is not None and t < best]
            if ok:
                best, cur = min(ok, key=lambda x: x[0])
                nbrs = gen(cur)
                open(outf, 'w').write(render(cur))
            print('round', rd, 'best', best, 'left', len(nbrs), int(time.time() - t0), flush=True)
    open(outf, 'w').write(render(cur))
    print('final', best, [l.strip() for l in cur], flush=True)


if __name__ == '__main__':
    main()
