"""Per-arm coordinate descent for FUN_0043ca30.
usage: python tools/arm_search/search.py BASE.c ITERS SEED JOBS OUT.c [STATE.json]
Each arm keeps an ordered list of function-scope variables it redeclares locally ([] = uses the function-scope one)."""
import sys,re,json,random,struct,collections,time
sys.path.insert(0,'tools/arm_search'); sys.path.insert(0,'tools')
from pr import *
import concurrent.futures as cf
N=chr(10)
basef,iters,seed,jobs,outf=sys.argv[1:6]
statef=sys.argv[6] if len(sys.argv)>6 else None
iters=int(iters); jobs=int(jobs); random.seed(int(seed))
addr='0043ca30'; fn='FUN_0043ca30'
DECL=[('i','s32 i;'),('k','s32 k;'),('j','s32 j;'),('alpha','u32 alpha;'),('stepStart','s16 stepStart;'),('stepEnd','s16 stepEnd;'),
      ('count','s8 count;'),('done','s8 done;'),('cell','YMapSpriteCell *cell;'),('sprite','MaestroRenderNode* sprite;'),
      ('raster','RwRaster* raster;'),('position','YajimaVec2 position;'),('visible','s8 visible;'),('last','s8 last;')]
DT=dict(DECL)
t=open(basef).read()
L=t.split(N)
hdr=[i for i,l in enumerate(L) if l=='{'][0]
j=hdr+1
fs=[]
while L[j].startswith('    ') and not L[j].startswith('     ') and L[j].rstrip().endswith(';') and 'work = ' not in L[j]:
    fs.append(L[j]); j+=1
body_start=j
sw=[i for i in range(body_start,len(L)) if L[i].startswith('    switch (')][0]
prefix=L[:sw+2]
labels=[i for i in range(sw+2,len(L)) if re.match(r'^    (case \d+:|default:)\s*$',L[i])]
end=[i for i in range(len(L)-1,sw,-1) if L[i]=='    }'][0]
suffix=L[end:]
arms=[]
for idx,li in enumerate(labels):
    nxt=labels[idx+1] if idx+1<len(labels) else end
    body=L[li+1:nxt]
    text=N.join(body)
    used=[n for n,_ in DECL if re.search(r'\b%s\b'%n,text)]
    arms.append(dict(label=L[li],body=body,used=used))
nar=len(arms)
# arm start offsets in retail order -> map arm index to jump-table start via state number
def armstate(a):
    m=re.match(r'^    case (\d+):',a['label']); return int(m.group(1)) if m else None
a0=int(addr,16); w=env.window(a0)
import lever_lib as LL
jtv=struct.unpack('<49I',LL.retail_stream(env,0x7BC480,196,196)[:196])
startof={s:v-a0 for s,v in enumerate(jtv)}
starts=sorted(set(startof.values()))
def armrange(s):
    o=startof[s]; k=starts.index(o); return o,(starts[k+1] if k+1<len(starts) else w)
def render(state):
    res=list(prefix)
    # drop function-scope decls of the shadowable vars? keep all (they stay declared; unused arms use them)
    res=[l for l in res]
    for a,st in zip(arms,state):
        res.append(a['label'])
        body=a['body']
        if not st:
            res.extend(body); continue
        if body and body[0]=='    {':
            res.append('    {')
            for n in st: res.append('        '+DT[n])
            res.extend(body[1:])
        else:
            res.append('    {')
            for n in st: res.append('        '+DT[n])
            res.extend(['    '+b if b else b for b in body])
            res.append('    }')
    res.extend(suffix)
    return N.join(res)
rstream=None
def score(text):
    full=build(base,addr,text)
    obj,err=compile_in_build(full)
    if obj is None: return None,err[:500]
    b,rels=obj.function(fn)
    r=L_.retail_stream(env,a0,w,len(b))
    pairs=L_.align(L_.decode(r,a0),L_.decode(b),{v['offset']//4 for v in rels})[0]
    cnt=collections.Counter()
    for tag,i1,i2,j1,j2 in pairs:
        if tag in ('reloc','equal'): continue
        off=i1*4
        k=None
        for s in starts:
            if s<=off: k=s
        cnt[k]+=max(i2-i1,j2-j1)
    # missing size penalty if instruction counts differ hugely
    return cnt,len(b)
L_=LL
state=[[] for _ in arms]
if statef:
    try: state=json.load(open(statef))
    except Exception: pass
def per_arm(cnt):
    res=[]
    for a in arms:
        s=armstate(a)
        if s is None or s not in startof: res.append(None); continue
        res.append(cnt[startof[s]])
    return res
t0=time.time()
cnt,size=score(render(state))
cur=per_arm(cnt)
curtot=sum(x for x in cur if x is not None)
print('start total',curtot,'size',size,flush=True)
def mutate(st,a):
    used=a['used']
    if not used: return st
    r=random.random()
    st=list(st)
    if not st or r<0.2:
        k=random.randint(1,len(used))
        st=random.sample(used,k) if random.random()<0.5 else ([u for u in used if random.random()<0.7] or list(used))
        if random.random()<0.5: random.shuffle(st)
        return st
    if r<0.55 and len(st)>1:
        i=random.randrange(len(st)); jx=random.randrange(len(st)); st[i],st[jx]=st[jx],st[i]; return st
    if r<0.8:
        i=random.randrange(len(st)); x=st.pop(i); st.insert(random.randrange(len(st)+1),x); return st
    if r<0.9:
        missing=[u for u in used if u not in st]
        if missing: st.insert(random.randrange(len(st)+1),random.choice(missing))
        return st
    if len(st)>1: st.pop(random.randrange(len(st)))
    return st
mut_arms=[i for i,a in enumerate(arms) if a['used']]
def worker(chosen):
    cand=[list(s) for s in state]
    for ai in chosen: cand[ai]=mutate(cand[ai],arms[ai])
    c,sz=score(render(cand))
    return cand,c,sz,chosen
it=0
with cf.ThreadPoolExecutor(max_workers=jobs) as pool:
    while it<iters:
        pool_arms=list(mut_arms); random.shuffle(pool_arms)
        per=max(2,len(pool_arms)//jobs//2)
        subsets=[pool_arms[k*per:(k+1)*per] for k in range(jobs)]
        res=list(pool.map(worker,subsets))
        it+=jobs
        # candidates
        cands=[]
        for cand,c,sz,ch in res:
            if c is None: continue
            pa=per_arm(c); tot=sum(x for x in pa if x is not None)
            cands.append((tot,cand,pa))
        # merged
        merged=[list(s) for s in state]
        for cand,c,sz,ch in res:
            if c is None: continue
            pa=per_arm(c)
            for ai in ch:
                if pa[ai] is not None and pa[ai]<cur[ai]: merged[ai]=cand[ai]
        if merged!=state:
            c,sz=score(render(merged))
            if c is not None:
                pa=per_arm(c); cands.append((sum(x for x in pa if x is not None),merged,pa))
        if cands:
            cands.sort(key=lambda x:x[0])
            tot,cand,pa=cands[0]
            if tot<curtot:
                state=cand; cur=pa; curtot=tot
        json.dump(state,open(outf+'.json','w'))
        print('it',it,'total',curtot,'t',int(time.time()-t0),flush=True)
open(outf,'w').write(render(state))
