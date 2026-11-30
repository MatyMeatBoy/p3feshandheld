"""Per-arm structure search for FUN_0043ca30: loop counters + ordered arm-local declarations.

usage: [JOBS=1|2] python tools/arm_search/armsearch.py CAND.c ROUNDS SEED OUT.c [STATE.json]

Every case arm of the function is mutated independently in one compile (arm colouring is separable: arms do not interfere except
through the function-scope variables); each arm whose own edit count drops is accepted, the merged state is recompiled to confirm.
Per arm the state is
  assign: the counter name of each `for (X = ..; X < ..; X++)` loop (any of i j k m n; nested loops differ; a name is only reused
          where the arm never reads it outside the loops that use it)
  decls:  the ordered block-scope declaration names of the arm: its own variables (point, fade, selected, ...) keep their text,
          and any function-scope helper the arm uses (i j k m n done cell sprite alpha count last stepStart stepEnd raster) may be
          redeclared at block scope (a block-scope copy gets its own vreg; vregs are numbered in declaration order, which sets the
          register colours, docs/matching-levers.md F.10).
Streams the state to OUT.c.json and the best verified source to OUT.c after every round."""
import sys, re, json, random, time, struct, collections, os
sys.path.insert(0, 'tools/arm_search'); sys.path.insert(0, 'tools')

SHADOW = ['i', 'j', 'k', 'm', 'n', 'done', 'cell', 'sprite', 'alpha', 'count', 'last', 'stepStart', 'stepEnd', 'raster']
COUNTERS = ['i', 'j', 'k', 'm', 'n']
FOR = re.compile(r'^([ \t]*)for \((\w+) = [^;\n]+; \2 (?:<|<=|>|>=|!=) [^;\n]+; \2(?:\+\+|--)\)[ \t]*(\{)?[ \t]*\n', re.M)
DECL = re.compile(r'^        ([A-Za-z_][\w ]*?[ \*]+)(\w+);[ \t]*\n')


def fn_scope_decls(text):
    """name -> declaration line of the function-scope helpers."""
    m = re.search(r'^u32 FUN_0043ca30\(KwlnTask\* task\)\n\{\n', text, re.M)
    pos = m.end()
    res = {}
    while True:
        mm = re.match(r'    ([A-Za-z_][\w ]*?[ \*]+)(\w+);[ \t]*\n', text[pos:])
        if not mm:
            break
        res[mm.group(2)] = '        %s%s;\n' % (mm.group(1), mm.group(2))
        pos += mm.end()
    return res


def arm_bounds(text):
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


BLOCK_NAMES = ['sprite', 'cell', 'alpha']


def parse_blocks(text):
    """[(start, end)] of every `{` that ends its line: start = index after the newline, end = index of the matching `}`."""
    res = []
    stack = []
    for m in re.finditer(r'[{}]', text):
        c = m.group(0)
        if c == '{':
            if text[m.end():m.end() + 1] == '\n':
                stack.append((m.end() + 1, True))
            else:
                stack.append((0, False))
        else:
            if not stack:
                continue
            s, ok = stack.pop()
            if ok:
                res.append((s, m.start()))
    res.sort()
    return res


SITE = re.compile(r'^( *)cell = &D_006B46D0\[(\d+)\];\n', re.M)


def cell_sites(text):
    """[(start, end, K, indent)] of every `cell = &D_006B46D0[K];` line and the statements that use it (up to the next assignment of
    `cell` or the end of the enclosing block); only sites whose uses are all `cell->field` are returned."""
    res = []
    for m in SITE.finditer(text):
        ind = len(m.group(1))
        pos = m.end()
        end = len(text)
        for lm in re.finditer(r'^( *)(\S.*)\n', text[pos:], re.M):
            li = len(lm.group(1))
            if li < ind or re.match(r'cell = ', lm.group(2)):
                end = pos + lm.start()
                break
        grp = text[m.end():end]
        bare = [x for x in re.finditer(r'\bcell\b(?!->)', grp)]
        if bare:
            continue
        res.append((m.start(), end, m.group(2), ind))
    return res


def nested(a, b):
    return a['s'] < b['s'] < a['e'] or b['s'] < a['s'] < b['e']


class Arm:
    def __init__(self, text, b, fs):
        self.label_s, self.body_s, self.body_e, self.state = b
        self.label = text[self.label_s:self.body_s]
        body = text[self.body_s:self.body_e]
        self.fs = fs
        self.has_block = body.startswith('    {\n')
        self.texts = {}
        names = []
        self.rest = body
        if self.has_block:
            pos = len('    {\n')
            while True:
                m = DECL.match(body[pos:])
                if not m or '=' in m.group(0) or m.group(1).split()[0] in ('return', 'goto', 'else', 'break', 'continue', 'case'):
                    break
                names.append(m.group(2))
                self.texts[m.group(2)] = '        %s%s;\n' % (m.group(1), m.group(2))
                pos += m.end()
            self.rest = body[pos:]
            self.close = ''
        self.orig_decls = list(names)
        # block-scope copies of temp-like helpers at the head of an inner block become part of the state (and stay removable)
        self.orig_bs = {}
        blocks = parse_blocks(self.rest)
        for idx in range(len(blocks) - 1, -1, -1):
            s, e = blocks[idx]
            pos = s
            got = []
            while True:
                mm = re.match(r' +([A-Za-z_][\w ]*?[ \*]+)(\w+);[ \t]*\n', self.rest[pos:e])
                if mm and mm.group(2) in BLOCK_NAMES and '=' not in mm.group(0):
                    self.texts[mm.group(2)] = '        %s%s;\n' % (mm.group(1), mm.group(2))
                    got.append(mm.group(2))
                    pos += mm.end()
                    continue
                break
            if got:
                self.orig_bs[str(idx)] = got
                self.rest = self.rest[:s] + self.rest[pos:]
        # loops are found in `rest`
        self.loops = find_loops(self.rest)
        self.sites = cell_sites(self.rest)
        self.blocks = parse_blocks(self.rest)
        self.block_names = {}
        for idx, (s, e) in enumerate(self.blocks):
            bt = self.rest[s:e]
            ok = []
            for n in BLOCK_NAMES:
                m = re.search(r'\b%s\b' % n, bt)
                if not m or not re.match(r'\s*=(?!=)', bt[m.end():]):
                    continue
                m2 = re.search(r'\b%s\b' % n, self.rest[e:])
                if m2 and not re.match(r'\s*=(?!=)', self.rest[e:][m2.end():]):
                    continue
                ok.append(n)
            if ok:
                self.block_names[idx] = ok
        used = set(re.findall(r'\b\w+\b', self.rest))
        self.shadowable = [n for n in SHADOW if n in used and (n in fs or n in COUNTERS)]
        for n in self.shadowable + BLOCK_NAMES:
            if n in fs or n in self.texts:
                self.texts.setdefault(n, fs.get(n))
            elif n in COUNTERS:
                self.texts.setdefault(n, '        s32 %s;\n' % n)
        # names that may be removed again (shadows of function-scope helpers)
        self.removable = set(n for n in SHADOW if n in fs or n in COUNTERS)

    def init_state(self):
        return dict(assign=[lp['var'] for lp in self.loops], decls=list(self.orig_decls), bs={k: list(v) for k, v in self.orig_bs.items()}, dir=[])

    def candidates(self):
        return [COUNTERS if lp['var'] in COUNTERS else COUNTERS + [lp['var']] if re.match(r'lp\d+$', lp['var']) else [lp['var']] for lp in self.loops]

    def render(self, st):
        rest = self.rest
        for lp, v in sorted(zip(self.loops, st['assign']), key=lambda x: -x[0]['s']):
            if v != lp['var']:
                part = re.sub(r'\b%s\b' % lp['var'], v, rest[lp['s']:lp['e']])
                rest = rest[:lp['s']] + part + rest[lp['e']:]
        dr = st.get('dir') or []
        if dr:
            sites = cell_sites(rest)
            for k in sorted((x for x in dr if x < len(sites)), reverse=True):
                s, e, kk, ind = sites[k]
                a = rest.index('\n', s) + 1
                grp = rest[a:e].replace('cell->', 'D_006B46D0[%s].' % kk)
                rest = rest[:s] + grp + rest[e:]
        bs = st.get('bs') or {}
        if bs:
            blocks = parse_blocks(rest)
            for idx in sorted((int(k) for k in bs), reverse=True):
                if not bs[str(idx)] or idx >= len(blocks):
                    continue
                s, e = blocks[idx]
                ls = rest.rfind('\n', 0, e) + 1
                ind = ' ' * (len(rest[ls:e]) - len(rest[ls:e].lstrip()) + 4)
                rest = rest[:s] + ''.join('%s%s\n' % (ind, self.texts[n].strip()) for n in bs[str(idx)]) + rest[s:]
        decls = list(st['decls'])
        for v in st['assign']:
            if v in ('m', 'n') and v not in decls:
                decls.append(v)
        dt = ''.join(self.texts.get(d) or '        s32 %s;\n' % d for d in decls)
        if self.has_block:
            return self.label + '    {\n' + dt + rest
        if decls:
            return self.label + '    {\n' + dt + ''.join(('    ' + l if l.strip() else l) for l in rest.splitlines(True)) + '    }\n'
        return self.label + rest

    def free(self, name):
        """True when `name` is used outside every original loop that uses it as its counter."""
        spans = [(lp['s'], lp['e']) for lp in self.loops if lp['var'] == name]
        for m in re.finditer(r'%s' % name, self.rest):
            p = m.start()
            if not any(s <= p < e for s, e in spans):
                return True
        return False

    def valid(self, st):
        a = st['assign']
        for x in range(len(self.loops)):
            for y in range(x + 1, len(self.loops)):
                if nested(self.loops[x], self.loops[y]) and a[x] == a[y]:
                    return False
        for lp, v in zip(self.loops, a):
            o = lp['var']
            if v == o:
                continue
            if self.free(o) or self.free(v):
                return False
            # v must not occur in this loop except as the counter of a nested loop that is itself renamed away
            inner = [(l2['s'], l2['e']) for l2, v2 in zip(self.loops, a) if l2 is not lp and nested(lp, l2) and l2['var'] == v and v2 != v]
            for m in re.finditer(r'%s' % v, self.rest[lp['s']:lp['e']]):
                p = lp['s'] + m.start()
                if not any(s <= p < e for s, e in inner):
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
    jobs = int(os.environ.get('JOBS', '2'))
    text0 = open(candf).read()
    addr, fn = '0043ca30', 'FUN_0043ca30'
    a0 = int(addr, 16)
    fs = fn_scope_decls(text0)
    bnds = arm_bounds(text0)
    arms = [Arm(text0, b, fs) for b in bnds]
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
        pairs = LL.align(LL.decode(r, a0), LL.decode(b), {v['offset'] // 4 for v in rels})[0]
        cnt = collections.Counter()
        for tag, i1, i2, j1, j2 in pairs:
            if tag in ('reloc', 'equal'):
                continue
            cnt[arm_of(i1 * 4)] += max(i2 - i1, j2 - j1)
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
    res = evaluate(state)
    if res is None:
        sys.exit('base does not compile')
    cur, per = res
    print('arms', len(arms), 'loops', sum(len(a.loops) for a in arms), 'start', cur, flush=True)
    movable = [i for i, a in enumerate(arms) if a.state is not None and a.state >= 5]

    def mutate(ai):
        a = arms[ai]
        st = state[ai]
        cands = a.candidates()
        for _ in range(30):
            s = dict(assign=list(st['assign']), decls=list(st['decls']))
            r = random.random()
            if r < 0.4 and a.loops:
                x = random.randrange(len(a.loops))
                if len(cands[x]) > 1:
                    s['assign'][x] = random.choice(cands[x])
                    if random.random() < 0.4:
                        y = random.randrange(len(a.loops))
                        if len(cands[y]) > 1 and not nested(a.loops[x], a.loops[y]):
                            s['assign'][y] = s['assign'][x]
            elif r < 0.55:
                free = [p for p in a.shadowable if p not in s['decls']]
                if free:
                    s['decls'].insert(random.randrange(len(s['decls']) + 1), random.choice(free))
            elif r < 0.75 and len(s['decls']) > 1:
                i = random.randrange(len(s['decls']))
                j = random.randrange(len(s['decls']))
                s['decls'][i], s['decls'][j] = s['decls'][j], s['decls'][i]
            elif r < 0.9 and len(s['decls']) > 1:
                i = random.randrange(len(s['decls']))
                x = s['decls'].pop(i)
                s['decls'].insert(random.randrange(len(s['decls']) + 1), x)
            else:
                rem = [i for i, d in enumerate(s['decls']) if d in a.removable and d not in a.orig_decls]
                if rem:
                    s['decls'].pop(random.choice(rem))
            if s != st and a.valid(s):
                return s
        return None

    t0 = time.time()
    with cf.ThreadPoolExecutor(max_workers=jobs) as pool:
        for rd in range(rounds):
            # one proposal set per job, every movable arm with remaining edits proposes a change
            proposals = []
            for _ in range(jobs):
                prop = {}
                for ai in movable:
                    if per[ai] and random.random() < 0.7:
                        s = mutate(ai)
                        if s is not None:
                            prop[ai] = s
                proposals.append(prop)

            def run(prop):
                cand = list(state)
                for ai, s in prop.items():
                    cand[ai] = s
                return evaluate(cand)

            results = list(pool.map(run, proposals))
            accepted = {}
            for prop, r in zip(proposals, results):
                if r is None:
                    continue
                tot, p2 = r
                for ai, s in prop.items():
                    d = p2[ai] - per[ai]
                    if d < 0 or (d == 0 and random.random() < 0.15):
                        if ai not in accepted or p2[ai] < accepted[ai][1]:
                            accepted[ai] = (s, p2[ai])
            if accepted:
                cand = list(state)
                for ai, (s, e) in accepted.items():
                    cand[ai] = s
                v = evaluate(cand)
                if v is not None and v[0] <= cur:
                    state, (cur, per) = cand, v
                elif v is not None:
                    # interaction: keep only the strict improvers, best first
                    strict = sorted([(e - per[ai], ai) for ai, (s, e) in accepted.items() if e < per[ai]])
                    cand = list(state)
                    for _, ai in strict[:max(1, len(strict) // 2)]:
                        cand[ai] = accepted[ai][0]
                    v = evaluate(cand)
                    if v is not None and v[0] <= cur:
                        state, (cur, per) = cand, v
            json.dump(state, open(outf + '.json', 'w'))
            open(outf, 'w').write(render(state))
            print('round', rd, 'total', cur, 'accepted', len(accepted), int(time.time() - t0), flush=True)
    open(outf, 'w').write(render(state))


if __name__ == '__main__':
    main()
