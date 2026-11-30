"""Systematic per-arm neighbourhood sweep for FUN_0043ca30; companion of armsearch.py (same Arm model).

usage: [JOBS=2] python tools/arm_search/armsweep.py CAND.c SWEEPS SEED OUT.c [STATE.json]

Arm colouring is separable, so one compile evaluates ONE neighbour of EVERY arm at once. Neighbours of an arm state (counter names per loop,
ordered declaration list):
  swap two same-class declarations (GPR with GPR, f32 with f32), move one declaration to the front/back, add a block-scope copy of a function-scope
  helper at the front/back, drop such a copy, rename the counter of one loop (validity as in armsearch).
Each compile takes the next unexplored neighbour of every arm; an arm whose own edit count drops takes the neighbour (its neighbour list is rebuilt),
a failed compile is bisected.  Every VERIFY rounds the whole state is recompiled to refresh the per-arm baselines.
Streams state to OUT.c.json and the source to OUT.c."""
import sys, re, json, random, time, struct, collections, os
sys.path.insert(0, 'tools/arm_search'); sys.path.insert(0, 'tools')
import armsearch as A

FLOAT_TYPES = ('f32',)
MEM_TYPES = ('YajimaVec2', 'RwV2d')


def klass(arm, name):
    t = (arm.texts.get(name) or '').strip()
    if t.startswith(FLOAT_TYPES):
        return 'f'
    if t.startswith(MEM_TYPES):
        return 'm'
    return 'g'


def neighbours(arm, st):
    res = []
    d = st['decls']
    n = len(d)
    for i in range(n):
        for j in range(i + 1, n):
            if klass(arm, d[i]) == klass(arm, d[j]) != 'm':
                s = dict(assign=list(st['assign']), decls=list(d))
                s['decls'][i], s['decls'][j] = s['decls'][j], s['decls'][i]
                res.append(s)
    for i in range(n):
        if klass(arm, d[i]) == 'm':
            continue
        for pos in (0, n - 1):
            if pos == i:
                continue
            s = dict(assign=list(st['assign']), decls=list(d))
            x = s['decls'].pop(i)
            s['decls'].insert(pos, x)
            if s['decls'] != d:
                res.append(s)
    for p in arm.shadowable:
        if p not in d:
            for pos in (0, n):
                s = dict(assign=list(st['assign']), decls=list(d))
                s['decls'].insert(pos, p)
                res.append(s)
    for i, nm in enumerate(d):
        if nm in arm.removable and nm not in arm.orig_decls:
            s = dict(assign=list(st['assign']), decls=list(d))
            s['decls'].pop(i)
            res.append(s)
    bs = st.get('bs') or {}
    dr = st.get('dir') or []

    def cp():
        return dict(assign=list(st['assign']), decls=list(d), bs={k: list(v) for k, v in bs.items()}, dir=list(dr))

    for k in range(len(arm.sites)):
        s = cp()
        s['dir'] = sorted(set(dr) ^ {k})
        res.append(s)

    for idx, names in arm.block_names.items():
        curb = bs.get(str(idx), [])
        for nm in names:
            if nm not in curb:
                for pos in (0, len(curb)):
                    s = cp()
                    s['bs'][str(idx)] = curb[:pos] + [nm] + curb[pos:]
                    res.append(s)
            else:
                s = cp()
                rest_ = [x for x in curb if x != nm]
                if rest_:
                    s['bs'][str(idx)] = rest_
                else:
                    del s['bs'][str(idx)]
                res.append(s)
        if len(curb) == 2:
            s = cp()
            s['bs'][str(idx)] = [curb[1], curb[0]]
            res.append(s)
    cands = arm.candidates()
    for x, lp in enumerate(arm.loops):
        for v in cands[x]:
            if v != st['assign'][x]:
                s = dict(assign=list(st['assign']), decls=list(d))
                s['assign'][x] = v
                if arm.valid(s):
                    res.append(s)
    out = []
    seen = set()
    for s in res:
        s.setdefault('bs', {k: list(v) for k, v in bs.items()})
        s.setdefault('dir', list(dr))
        k = json.dumps(s, sort_keys=True)
        if k not in seen:
            seen.add(k)
            out.append(s)
    return out


def main():
    import concurrent.futures as cf
    from pr import build, base, compile_in_build, env
    import lever_lib as LL
    candf, sweeps, seed, outf = sys.argv[1:5]
    statef = sys.argv[5] if len(sys.argv) > 5 else None
    random.seed(int(seed))
    jobs = int(os.environ.get('JOBS', '2'))
    verify_every = int(os.environ.get('VERIFY', '6'))
    plateau = float(os.environ.get('PLATEAU', '0'))
    text0 = open(candf).read()
    addr, fn = '0043ca30', 'FUN_0043ca30'
    a0 = int(addr, 16)
    fs = A.fn_scope_decls(text0)
    bnds = A.arm_bounds(text0)
    arms = [A.Arm(text0, b, fs) for b in bnds]
    head = text0[:bnds[0][0]]
    tail = text0[bnds[-1][2]:]
    jtv = struct.unpack('<49I', LL.retail_stream(env, 0x7BC480, 196, 196)[:196])
    starts = sorted(set(v - a0 for v in jtv))
    startof = {s: v - a0 for s, v in enumerate(jtv)}

    def arm_of(off):
        k = None
        for s in starts:
            if s <= off:
                k = s
        return k

    def render(state):
        return head + ''.join(a.render(s) for a, s in zip(arms, state)) + tail

    def evaluate(state):
        obj, err = compile_in_build(build(base, addr, render(state)))
        if obj is None:
            return None
        b, rels = obj.function(fn)
        r = env.retail.bytes_at(a0, len(b) + 4)
        import edits2 as E2
        R = [LL.decode(r[i:i + 4], a0 + i)[0] for i in range(0, len(b), 4)]
        O = [LL.decode(b[i:i + 4])[0] for i in range(0, len(b), 4)]
        n_, cost = E2.edits(R, O, {v['offset'] // 4 for v in rels})
        cnt = collections.Counter(arm_of(i * 4) for i in cost)
        per = [cnt[startof[a.state]] if a.state is not None and a.state in startof else None for a in arms]
        return sum(cnt.values()), per

    state = [a.init_state() for a in arms]
    if statef and os.path.exists(statef):
        try:
            st = json.load(open(statef))
            if len(st) == len(arms) and all(len(s['assign']) == len(a.loops) for s, a in zip(st, arms)):
                state = st
        except Exception:
            pass
    r = evaluate(state)
    if r is None:
        sys.exit('base does not compile')
    cur, per = r
    print('arms', len(arms), 'start', cur, flush=True)
    movable = [i for i, a in enumerate(arms) if a.state is not None and a.state >= 5]
    nb = {}

    def refresh(ai):
        lst = neighbours(arms[ai], state[ai])
        random.shuffle(lst)
        nb[ai] = lst

    for ai in movable:
        refresh(ai)

    def eval_props(props):
        """props: {arm: state}; returns {arm: edits} or None entries for arms in a failing compile (bisect)."""
        if not props:
            return {}
        cand = list(state)
        for ai, s in props.items():
            cand[ai] = s
        r = evaluate(cand)
        if r is not None:
            return {ai: r[1][ai] for ai in props}
        if len(props) == 1:
            return {ai: None for ai in props}
        keys = list(props)
        h = len(keys) // 2
        out = eval_props({k: props[k] for k in keys[:h]})
        out.update(eval_props({k: props[k] for k in keys[h:]}))
        return out

    t0 = time.time()
    rounds = 0
    best = [cur, None]
    total_sweeps = int(sweeps)
    with cf.ThreadPoolExecutor(max_workers=jobs) as pool:
        while rounds < total_sweeps:
            batches = []
            for _ in range(jobs):
                props = {}
                for ai in movable:
                    if per[ai] and nb[ai]:
                        props[ai] = nb[ai].pop()
                batches.append(props)
            if not any(batches):
                print('neighbourhoods exhausted', cur, flush=True)
                break
            results = list(pool.map(eval_props, batches))
            gains = {}
            for props, res in zip(batches, results):
                for ai, e in res.items():
                    ok = e is not None and (e < per[ai] or (plateau and e == per[ai] and per[ai] and random.random() < plateau))
                    if ok and (ai not in gains or e < gains[ai][1]):
                        gains[ai] = (props[ai], e)
            changed = []
            if gains:
                order = sorted(gains, key=lambda a: per[a] - gains[a][1], reverse=True)
                if plateau and len(order) > 2:
                    order = order[:2]
                # whole set first, then one by one (the function-scope helpers couple the arms, so verify every acceptance)
                cand = list(state)
                for ai in order:
                    cand[ai] = gains[ai][0]
                v = evaluate(cand) if len(order) > 1 else None
                if v is not None and (v[0] < cur or (plateau and v[0] == cur)):
                    state, (cur, per) = cand, v
                    changed = list(order)
                else:
                    for ai in order:
                        cand = list(state)
                        cand[ai] = gains[ai][0]
                        v = evaluate(cand)
                        if v is not None and (v[0] < cur or (plateau and v[0] == cur)):
                            state, (cur, per) = cand, v
                            changed.append(ai)
            for ai in set(changed):
                refresh(ai)
            rounds += 1
            if cur < best[0]:
                best[0] = cur
                best[1] = [dict(assign=list(s['assign']), decls=list(s['decls']), bs={k: list(v) for k, v in (s.get('bs') or {}).items()}, dir=list(s.get('dir') or [])) for s in state]
                open(outf + '.best.c', 'w').write(render(best[1]))
                json.dump(best[1], open(outf + '.best.json', 'w'))
            json.dump(state, open(outf + '.json', 'w'))
            open(outf, 'w').write(render(state))
            left = sum(len(nb[a]) for a in movable)
            print('round', rounds, 'total', cur, 'changed', sorted(set(changed)), 'neighbours left', left, int(time.time() - t0), flush=True)
    v = evaluate(state)
    if v is not None:
        cur, per = v
    open(outf, 'w').write(render(state))
    print('final', cur, flush=True)


if __name__ == '__main__':
    main()
