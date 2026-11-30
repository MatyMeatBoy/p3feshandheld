"""Per-loop counter variable search: each `for` loop whose counter is i/j/k/lpN/m/n may use any of {i,j,k,m,n} (nested loops must differ),
accept by total arm edits; 2 compiles in parallel. usage: python tools/arm_search/loopsearch2.py CAND.c ROUNDS SEED OUT.c"""
import sys,re,random,time
sys.path.insert(0,'tools/arm_search'); sys.path.insert(0,'tools')
from pr import *
import lever_lib as LL
import concurrent.futures as cf
N=chr(10)
candf,rounds,seed,outf=sys.argv[1:5]
random.seed(int(seed)); rounds=int(rounds)
addr='0043ca30'; fn='FUN_0043ca30'
a0=int(addr,16); w=env.window(a0)
L=open(candf).read().split(N)
hdr=[i for i,l in enumerate(L) if l=='{'][0]
sw=[i for i in range(hdr,len(L)) if L[i].startswith('    switch (')][0]
labels=[i for i in range(sw+2,len(L)) if re.match(r'^    (case \d+:|default:)\s*$',L[i])]
POOL=['i','j','k','m','n']
loops=[]
for i,l in enumerate(L):
    m=re.match(r'^(\s*)for \((\w+) = [^;]+; \2 [<>=!]+ [^;]+; \2(\+\+|--)\) \{$',l)
    if m and (m.group(2) in POOL or re.match(r'lp\d+$',m.group(2))):
        depth=1; e=i+1
        while e<len(L) and depth>0:
            depth+=L[e].count('{')-L[e].count('}'); e+=1
        loops.append(dict(s=i,e=e,var=m.group(2),arm=max(x for x in labels if x<i)))
def nested(a,b): return a['s']<b['s']<a['e'] or b['s']<a['s']<b['e']
def apply(assign):
    out=list(L); used={}
    for lp,v in zip(loops,assign):
        if v!=lp['var']:
            for z in range(lp['s'],lp['e']): out[z]=re.sub(r'\b%s\b'%lp['var'],v,out[z])
        used.setdefault(lp['arm'],set()).add(v)
    for arm in sorted(used,reverse=True):
        # declare m/n if not declared in the arm block or function scope
        for nv in ('n','m'):
            if nv in used[arm] and not any(re.match(r'^\s+s32 %s;'%nv,L[z]) for z in range(arm+1,min(arm+30,len(L)))):
                out.insert(arm+2,'        s32 %s;'%nv)
    return N.join(out)
def valid(assign):
    for x in range(len(loops)):
        for y in range(x+1,len(loops)):
            if nested(loops[x],loops[y]) and assign[x]==assign[y]: return False
    return True
def total(text):
    obj,err=compile_in_build(build(base,addr,text))
    if obj is None: return None
    b,rels=obj.function(fn)
    r=LL.retail_stream(env,a0,w,len(b))
    pairs=LL.align(LL.decode(r,a0),LL.decode(b),{v['offset']//4 for v in rels})[0]
    return sum(max(i2-i1,j2-j1) for tag,i1,i2,j1,j2 in pairs if tag not in ('reloc','equal'))
cur=[lp['var'] for lp in loops]
curtot=total(apply(cur)); print('loops',len(loops),'start',curtot,flush=True)
t0=time.time()
with cf.ThreadPoolExecutor(max_workers=2) as pool:
    for rd in range(rounds):
        cands=[]
        tries=0
        while len(cands)<2 and tries<50:
            tries+=1
            s=list(cur)
            for x in random.sample(range(len(loops)),min(len(loops),random.randint(1,3))): s[x]=random.choice(POOL)
            if valid(s) and s!=cur: cands.append(s)
        res=[r for r in pool.map(lambda s:(total(apply(s)),s),cands) if r[0] is not None]
        if res:
            b=min(res,key=lambda r:r[0])
            if b[0]<curtot: curtot,cur=b[0],b[1]
        open(outf,'w').write(apply(cur))
        print('round',rd,'total',curtot,int(time.time()-t0),flush=True)
