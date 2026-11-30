"""Per-arm loop-counter and arm-local declaration search for FUN_0043ca30.

usage: [JOBS=1|2] python tools/arm_search/loopdecl.py CAND.c ROUNDS SEED OUT.c [STATE.json]

For every case arm: each `for (X = ...; X <op> ...; X++/--)` loop may use any counter of POOL (nested loops differ, a name is only
reused where the arm never reads it outside the loops that use it), and the arm may declare an ordered subset of POOL at block scope
(arm-local variables get their own vreg, so call-free loops land in caller-saved registers and the colour order follows declaration order).
Accept by the total edit instructions of the whole function (every arm's colouring depends on the function-scope declarations too).
JOBS parallel compiles (default 2); progress and the state are streamed to disk."""
import sys, re, json, random, time, struct, collections, os
sys.path.insert(0, 'tools/arm_search'); sys.path.insert(0, 'tools')
POOL = ['i', 'j', 'k', 'm', 'n']

FOR = re.compile(r'^([ \t]*)for \((\w+) = [^;\n]+; \2 (?:<|<=|>|>=|!=) [^;\n]+; \2(?:\+\+|--)\)[ \t]*(\{)?[ \t]*\n', re.M)


def arm_bounds(text):
    """[(label_start, body_start, body_end, state)] per case arm, by text offsets."""
    res = []
    ms = list(re.finditer(r'^    (case (\d+):|default:)[ \t]*\n', text, re.M))
    sw_end = text.rindex('\n    }\n')
    for idx, m in enumerate(ms):
        end = ms[idx + 1].start() if idx + 1 < len(ms) else sw_end + 1
        res.append((m.start(), m.end(), end, int(m.group(2)) if m.group(2) else None))
    return res


def find_loops(body):
    loops = []
    for m in FOR.finditer(body):
        k = body.find('{', m.start())
        if k < 0:
            continue
        between = body[m.end() - 1 if m.group(3) else m.end(): k]
        if m.group(3) is None and between.strip():
            continue
        d = 0
        e = k
        while True:
            c = body[e]
            if c == '{':
                d += 1
            elif c == '}':
                d -= 1
                if d == 0:
                    break
            e += 1
        loops.append(dict(s=m.start(), e=e + 1, var=m.group(2)))
    return loops


def nested(a, b):
    return a['s'] < b['s'] < a['e'] or b['s'] < a['s'] < b['e']


class Arm:
    def __init__(self, text, b):
        self.label_s, self.body_s, self.body_e, self.state = b
        self.label = text[self.label_s:self.body_s]
        self.body = text[self.body_s:self.body_e]
        self.loops = find_loops(self.body)
        self.has_block = self.body.startswith('    {\n')
        self.decl_end = 0
        if self.has_block:
            pos = len('    {\n')
            while True:
                m = re.match(r'        [A-Za-z_][\w \*]*;\n', self.body[pos:])
                if not m:
                    break
                pos += m.end()
            self.decl_end = pos
        self.declared = set(re.findall(r'^        s32 (\w+);', self.body[:self.decl_end], re.M)) if self.has_block else set()

    def candidates(self):
        return [POOL if lp['var'] in POOL else [lp['var']] for lp in self.loops]

    def render(self, assign, decls):
        body = self.body
        for lp, v in sorted(zip(self.loops, assign), key=lambda x: -x[0]['s']):
            if v != lp['var']:
                part = body[lp['s']:lp['e']]
                part = re.sub(r'\b%s\b' % lp['var'], v, part)
                body = body[:lp['s']] + part + body[lp['e']:]
        add = [d for d in decls if d not in self.declared]
        for v in assign:
            if v in ('m', 'n') and v not in self.declared and v not in add:
                add.append(v)
        if add:
            decl_text = ''.join('        s32 %s;\n' % d for d in add)
            if self.has_block:
                body = '    {\n' + decl_text + body[len('    {\n'):]
            else:
                body = '    {\n' + decl_text + ''.join(('    ' + l if l.strip() else l) for l in body.splitlines(True)) + '    }\n'
        return self.label + body

    def _decl_line(self, p):
        ls = self.body.rfind('\n', 0, p) + 1
        return re.match(r'\s+s32 \w+;', self.body[ls:ls + 40]) is not None

    def outside(self):
        """names of POOL used outside every loop that uses that name (declaration lines excepted)."""
        res = set()
        for name in POOL:
            spans = [(lp['s'], lp['e']) for lp in self.loops if lp['var'] == name]
            for m in re.finditer(r'\b%s\b' % name, self.body):
                p = m.start()
                if any(a <= p < b for a, b in spans) or self._decl_line(p):
                    continue
                res.add(name)
                break
        return res

    def valid(self, assign):
        for x in range(len(self.loops)):
            for y in range(x + 1, len(self.loops)):
                if nested(self.loops[x], self.loops[y]) and assign[x] == assign[y]:
                    return False
        out = self.outside()
        for lp, v in zip(self.loops, assign):
            if v != lp['var'] and (v in out or lp['var'] in out):
                return False
        return True


def main():
    import concurrent.futures as cf
    from pr import build, base, compile_in_build, env
    import lever_lib as LL
    candf, rounds, seed, outf = sys.argv[1:5]
    statef = sys.argv[5] if len(sys.argv) > 5 else None
    random.seed(int(seed))
    rounds = int(rounds)
    text0 = open(candf).read()
    addr = '0043ca30'
    fn = 'FUN_0043ca30'
    a0 = int(addr, 16)
    bnds = arm_bounds(text0)
    arms = [Arm(text0, b) for b in bnds]
    head = text0[:bnds[0][0]]
    tail = text0[bnds[-1][2]:]
    jtv = struct.unpack('<49I', LL.retail_stream(env, 0x7BC480, 196, 196)[:196])
    starts = sorted(set(v - a0 for v in jtv))

    def arm_of(off):
        k = None
        for s in starts:
            if s <= off:
                k = s
        return k

    def render(state):
        out = [head]
        for a, st in zip(arms, state):
            out.append(a.render(st['assign'], st['decls']))
        out.append(tail)
        return ''.join(out)

    def total(text):
        obj, err = compile_in_build(build(base, addr, text))
        if obj is None:
            return None
        b, rels = obj.function(fn)
        r = env.retail.bytes_at(a0, len(b) + 4)
        pairs = LL.align(LL.decode(r, a0), LL.decode(b), {v['offset'] // 4 for v in rels})[0]
        return sum(max(i2 - i1, j2 - j1) for tag, i1, i2, j1, j2 in pairs if tag not in ('reloc', 'equal'))

    state = [dict(assign=[lp['var'] for lp in a.loops], decls=[]) for a in arms]
    if statef:
        try:
            st = json.load(open(statef))
            if len(st) == len(arms) and all(len(s['assign']) == len(a.loops) for s, a in zip(st, arms)):
                state = st
        except Exception:
            pass
    cur = total(render(state))
    print('arms', len(arms), 'loops', sum(len(a.loops) for a in arms), 'start', cur, flush=True)
    movable = [i for i, a in enumerate(arms) if a.state is not None and a.state >= 5]

    def mutate(ai):
        a = arms[ai]
        st = state[ai]
        for _ in range(20):
            s = dict(assign=list(st['assign']), decls=list(st['decls']))
            r = random.random()
            cands = a.candidates()
            if r < 0.5 and a.loops:
                x = random.randrange(len(a.loops))
                if len(cands[x]) > 1:
                    s['assign'][x] = random.choice(cands[x])
                    if random.random() < 0.4:
                        y = random.randrange(len(a.loops))
                        if len(cands[y]) > 1 and not nested(a.loops[x], a.loops[y]):
                            s['assign'][y] = s['assign'][x]
            elif r < 0.7:
                free = [p for p in POOL if p not in s['decls']]
                if free:
                    s['decls'].insert(random.randrange(len(s['decls']) + 1), random.choice(free))
            elif r < 0.85 and len(s['decls']) > 1:
                i = random.randrange(len(s['decls']))
                j = random.randrange(len(s['decls']))
                s['decls'][i], s['decls'][j] = s['decls'][j], s['decls'][i]
            elif s['decls']:
                s['decls'].pop(random.randrange(len(s['decls'])))
            if s != st and a.valid(s['assign']):
                return s
        return None

    t0 = time.time()
    jobs = int(os.environ.get('JOBS', '2'))
    with cf.ThreadPoolExecutor(max_workers=jobs) as pool:
        for rd in range(rounds):
            picks = random.sample(movable, jobs)
            news = []
            for ai in picks:
                s = mutate(ai)
                if s is not None:
                    news.append((ai, s))
            if not news:
                continue

            def run(item):
                ai, s = item
                cand = list(state)
                cand[ai] = s
                return total(render(cand)), ai, s

            res = list(pool.map(run, news))
            good = sorted([(t, ai, s) for t, ai, s in res if t is not None and t <= cur], key=lambda x: x[0])
            improved = [g for g in good if g[0] < cur]
            if len(improved) >= 2 and improved[0][1] != improved[1][1]:
                cand = list(state)
                for t, ai, s in improved[:2]:
                    cand[ai] = s
                tt = total(render(cand))
                if tt is not None and tt < improved[0][0]:
                    state, cur = cand, tt
                    good = []
            if good:
                t, ai, s = good[0]
                if t < cur or random.random() < 0.5:
                    state = list(state)
                    state[ai] = s
                    cur = t
            json.dump(state, open(outf + '.json', 'w'))
            print('round', rd, 'total', cur, int(time.time() - t0), flush=True)
            open(outf, 'w').write(render(state))
    open(outf, 'w').write(render(state))


if __name__ == '__main__':
    main()
