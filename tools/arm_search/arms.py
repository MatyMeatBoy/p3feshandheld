import sys,struct,collections
sys.path.insert(0,'tools/arm_search'); sys.path.insert(0,'tools')
from pr import *
addr,fn,candf=sys.argv[1:4]
cand=open(candf,encoding='latin-1').read().replace('\r\n','\n')
full=build(base,addr,cand)
obj,err=compile_in_build(full)
if obj is None: print(err[:3000]); sys.exit(1)
a=int(addr,16); w=env.window(a)
b,rels=obj.function(fn)
r=L.retail_stream(env,a,w,len(b))
jt=struct.unpack('<49I',L.retail_stream(env,0x7BC480,196,196)[:196])
starts=sorted(set(x-a for x in jt))
names={}
for s,v in enumerate(jt): names.setdefault(v-a,[]).append(s)
pairs=L.align(L.decode(r,a), L.decode(b), {v['offset']//4 for v in rels})[0]
cnt=collections.Counter(); hunks=collections.Counter(); ours=collections.Counter()
def arm(off):
    k=None
    for s in starts:
        if s<=off: k=s
    return k
for tag,i1,i2,j1,j2 in pairs:
    if tag in ('reloc','equal'): continue
    k=arm(i1*4)
    cnt[k]+=max(i2-i1,j2-j1); hunks[k]+=1
cum={}
c=0
for tag,i1,i2,j1,j2 in pairs:
    cum[i1*4]=c
    c+=(j2-j1)-(i2-i1)
cum[len(r)]=c
def cumat(off):
    k=max(x for x in cum if x<=off)
    return cum[k]
mp={}
for s in starts+[len(r)]: mp[s]=cumat(s)
tot=0
print('arm(states)  start   size  edits hunks  oursSizeDelta')
for i,s in enumerate(starts):
    e=starts[i+1] if i+1<len(starts) else len(r)
    ds=''
    ds=str(mp[e]-mp[s])
    print('%-12s %05x %6d %6d %5d %s'%(names.get(s),s,e-s,cnt[s],hunks[s],ds))
    tot+=cnt[s]
print('total edits',tot)
