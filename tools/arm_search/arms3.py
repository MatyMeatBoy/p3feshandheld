"""arms3.py ADDR FN CAND.c: per-arm table with the colour-robust edit count of edits2.py (use this once the structure equals retail)."""
import sys,struct,collections
sys.path.insert(0,'tools/arm_search'); sys.path.insert(0,'tools')
from pr import *
import lever_lib as LL
import edits2 as E2
addr,fn,candf=sys.argv[1:4]
a0=int(addr,16)
t=open(candf,encoding='latin-1').read().replace('\r\n','\n')
obj,err=compile_in_build(build(base,addr,t))
if obj is None: print(err[:3000]); sys.exit(1)
b,rels=obj.function(fn)
r=env.retail.bytes_at(a0,len(b)+4)
R=[LL.decode(r[i:i+4],a0+i)[0] for i in range(0,len(b),4)]
O=[LL.decode(b[i:i+4])[0] for i in range(0,len(b),4)]
n,cost=E2.edits(R,O,{v['offset']//4 for v in rels})
jt=struct.unpack('<49I',LL.retail_stream(env,0x7BC480,196,196)[:196])
starts=sorted(set(x-a0 for x in jt))
names={}
for s,v in enumerate(jt): names.setdefault(v-a0,[]).append(s)
def arm(off):
    k=None
    for s in starts:
        if s<=off: k=s
    return k
cnt=collections.Counter(arm(i*4) for i in cost)
print('words ours',len(O),'retail',len(R))
for s in starts:
    if cnt[s]: print('%-10s %05x %5d'%(names.get(s),s,cnt[s]))
print('total',n)
