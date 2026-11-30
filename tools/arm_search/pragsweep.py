"""pragsweep.py ADDR FN CAND.c [JOBS]: try each single/pair function-level opt pragma toggle on top of CAND.c (which already holds its marker line and
any pragmas) and print the verify score of each.  Bounded: ~40 compiles.  Uses probefn's scorer."""
import sys, itertools, concurrent.futures as cf
sys.path.insert(0, 'tools/arm_search'); sys.path.insert(0, 'tools')
from pr import build, base, compile_in_build, env, marker_map
import lever_lib as LL

def main():
    addr, fn, candf = sys.argv[1:4]
    jobs = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    text = open(candf, encoding='latin-1').read().replace('\r\n', '\n')
    nl = text.index('\n') + 1
    a = int(addr, 16); w = env.window(a)
    opts = ['opt_propagation', 'opt_lifetimes', 'opt_dead_assignments', 'opt_common_subs', 'opt_loop_invariants', 'opt_strength_reduction',
            'opt_unroll_loops', 'opt_pulloutconstants', 'opt_dead_code', 'opt_vectorize_loops']
    sets = [()]
    for o in opts:
        for v in ('on', 'off'):
            sets.append(((o, v),))
    def score(s):
        pr = ''.join('#pragma %s %s\n' % x for x in s)
        obj, err = compile_in_build(build(base, addr, text[:nl] + pr + text[nl:]))
        if obj is None:
            return s, None
        sc = LL.score_symbol(env, obj, fn, a, w, marker_map)
        if sc.get('error'):
            return s, None
        return s, (sc['edits'], sc['nd'], sc['obj_insns'] == sc['retail_insns'])
    with cf.ThreadPoolExecutor(max_workers=jobs) as pool:
        for s, r in pool.map(score, sets):
            print(s, r, flush=True)

if __name__ == '__main__':
    main()
