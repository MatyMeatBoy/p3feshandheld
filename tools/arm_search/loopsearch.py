"""Choose which call-free loops get their own counter (loopvars.py), accept by total arm edits. 2 compiles in parallel.
usage: python tools/arm_search/loopsearch.py CAND.c ROUNDS SEED OUT.c"""
import sys,re,random,subprocess,os,struct,time
sys.path.insert(0,'tools/arm_search'); sys.path.insert(0,'tools')
from pr import *
import lever_lib as LL
import concurrent.futures as cf
N=chr(10)
candf,rounds,seed,outf=sys.argv[1:5]
random.seed(int(seed)); rounds=int(rounds)
addr='0043ca30'; fn='FUN_0043ca30'
a0=int(addr,16); w=env.window(a0)
t=open(candf).read()
L=t.split(N)
CALL=re.compile(r'\b(?!sizeof\b|if\b|for\b|while\b|switch\b|return\b)[A-Za-z_]\w*\s*\(')
hdr=[i for i,l in enumerate(L) if l=='{'][0]
sw=[i for i in range(hdr,len(L)) if L[i].startswith('    switch (')][0]
labels=[i for i in range(sw+2,len(L)) if re.match(r'^    (case \d+:|default:)\s*$',L[i])]
loops=[]
for i,l in enumerate(L):
    m=re.match(r'^(\s*)for \((\w+) = [^;]+; \2 [<>=!]+ [^;]+; \2(\+\+|--)\) \{$',l)
    if m and m.group(2) in ('i','j','k'):
        depth=1; e=i+1
        while e<len(L) and depth>0:
            depth+=L[e].count('{')-L[e].count('}'); e+=1
        body=N.join(L[i+1:e-1])
        if CALL.search(l.split(';',1)[1]) or CALL.search(body): continue
        loops.append((i,e,m.group(2)))
loops2=[]
for lp in loops:
    if not any(o[0]<lp[0]<o[1] for o in loops2): loops2.append(lp)
def apply(sel):
    out=list(L); decl={}
    for n,idx in enumerate(sorted(sel)):
        i,e,v=loops2[idx]; nv='lp%d'%(n+1)
        for z in range(i,e): out[z]=re.sub(r'\b%s\b'%v,nv,out[z])
        lab=max(x for x in labels if x<i); decl.setdefault(lab,[]).append(nv)
    for lab in sorted(decl,reverse=True):
        for nv in reversed(decl[lab]): out.insert(lab+2,'        s32 %s;'%nv)
    return N.join(out)
def total(text):
    full=build(base,addr,text)
    obj,err=compile_in_build(full)
    if obj is None: return None
    b,rels=obj.function(fn)
    r=LL.retail_stream(env,a0,w,len(b))
    pairs=LL.align(LL.decode(r,a0),LL.decode(b),{v['offset']//4 for v in rels})[0]
    return sum(max(i2-i1,j2-j1) for tag,i1,i2,j1,j2 in pairs if tag not in ('reloc','equal'))
cur=set(); curtot=total(apply(cur)); print('loops',len(loops2),'start',curtot,flush=True)
t0=time.time()
with cf.ThreadPoolExecutor(max_workers=2) as pool:
    for rd in range(rounds):
        cands=[]
        for _ in range(2):
            s=set(cur)
            for x in random.sample(range(len(loops2)),min(len(loops2),random.randint(1,3))): s^={x}
            cands.append(s)
        res=[r for r in pool.map(lambda s:(total(apply(s)),s),cands) if r[0] is not None]
        if res:
            b=min(res,key=lambda r:r[0])
            if b[0]<curtot: curtot,cur=b[0],b[1]
        open(outf,'w').write(apply(cur))
        print('round',rd,'total',curtot,sorted(cur),int(time.time()-t0),flush=True)
