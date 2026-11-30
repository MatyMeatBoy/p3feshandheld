"""Toggle `cell = &D_006B46D0[k]; cell->field` forms of direct `D_006B46D0[k].field` uses, accept by total arm edit instructions.
usage: python tools/arm_search/sites.py BASE.c ROUNDS SEED OUT.c   (2 parallel compiles; streams progress)"""
import sys,re,random,struct,collections,time
sys.path.insert(0,'tools/arm_search'); sys.path.insert(0,'tools')
from pr import *
import concurrent.futures as cf
import lever_lib as LL
N=chr(10)
basef,rounds,seed,outf=sys.argv[1:5]
random.seed(int(seed)); rounds=int(rounds)
addr='0043ca30'; fn='FUN_0043ca30'
a0=int(addr,16); w=env.window(a0)
jtv=struct.unpack('<49I',LL.retail_stream(env,0x7BC480,196,196)[:196])
starts=sorted(set(v-a0 for v in jtv))
def total_edits(text):
    full=build(base,addr,text)
    obj,err=compile_in_build(full)
    if obj is None: return None
    b,rels=obj.function(fn)
    r=LL.retail_stream(env,a0,w,len(b))
    pairs=LL.align(LL.decode(r,a0),LL.decode(b),{v['offset']//4 for v in rels})[0]
    tot=0
    for tag,i1,i2,j1,j2 in pairs:
        if tag in ('reloc','equal'): continue
        tot+=max(i2-i1,j2-j1)
    return tot
text0=open(basef).read()
L0=text0.split(N)
pat=re.compile(r'D_006B46D0\[(\d+)\]\.')
def find_sites(lines):
    sites=[]; i=0
    while i<len(lines):
        m=pat.search(lines[i])
        if m and 'cell = &D_006B46D0' not in lines[i]:
            k=m.group(1); j=i; last=i
            while j+1<len(lines) and j+1-last<=4 and not lines[j+1].lstrip().startswith(('case ','}','cell =')):
                j+=1
                mm=pat.search(lines[j])
                if mm and mm.group(1)==k: last=j
                elif mm and mm.group(1)!=k: break
            sites.append((i,last,k)); i=last+1
        else: i+=1
    return sites
def apply(lines,sel):
    out=list(lines); sites=find_sites(lines)
    for idx in sorted(sel,reverse=True):
        s,e,k=sites[idx]
        ind=re.match(r'^(\s*)',lines[s]).group(1)
        for z in range(s,e+1): out[z]=re.sub(r'D_006B46D0\[%s\]\.'%k,'cell->',out[z])
        out.insert(s,ind+'cell = &D_006B46D0[%s];'%k)
    return N.join(out)
sites=find_sites(L0)
print('sites',len(sites),flush=True)
cur=set(); curtot=total_edits(apply(L0,cur)); print('start',curtot,flush=True)
t0=time.time()
with cf.ThreadPoolExecutor(max_workers=2) as pool:
    for rd in range(rounds):
        cand=[]
        for _ in range(2):
            s=set(cur)
            for x in random.sample(range(len(sites)),min(len(sites),random.randint(1,4))): s^={x}
            cand.append(s)
        res=list(pool.map(lambda s:(total_edits(apply(L0,s)),s),cand))
        res=[r for r in res if r[0] is not None]
        if res:
            best=min(res,key=lambda r:r[0])
            if best[0]<curtot: curtot,cur=best[0],best[1]
        open(outf,'w').write(apply(L0,cur))
        print('round',rd,'total',curtot,'sel',sorted(cur),'t',int(time.time()-t0),flush=True)
