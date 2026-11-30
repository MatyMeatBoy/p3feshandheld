import sys,re,struct,difflib
sys.path.insert(0,'tools/arm_search'); sys.path.insert(0,'tools')
from pr import *
addr,fn,candf,lo,hi=sys.argv[1:6]
lo=int(lo,16); hi=int(hi,16)
cand=open(candf,encoding='latin-1').read().replace('\r\n','\n')
full=build(base,addr,cand)
obj,err=compile_in_build(full)
a=int(addr,16); w=env.window(a)
b,rels=obj.function(fn)
r=L.retail_stream(env,a,w,len(b))
names={}
for f in ('config/symbol_addrs.txt','config/symbols_recovered.txt'):
    for l in open(f,errors='ignore'):
        m=re.match(r'^(\w+)\s*=\s*(0x[0-9A-Fa-f]+)',l)
        if m: names[m.group(1)]=int(m.group(2),16)
rev={}
for k,v in names.items(): rev.setdefault(v,k)
rc=[]
for i in range(0,len(r),4):
    wd=struct.unpack('<I',r[i:i+4])[0]
    if wd>>26==3 and lo<=i<hi:
        t=(wd&0x3ffffff)<<2
        rc.append((i,rev.get(t,hex(t))))
oc=[]
relmap={x['offset']:x['symbol'] for x in rels if x['type']=='R_MIPS_26'}
# ours: position map unknown; list all ours calls in order with offset, then pick ones aligned by order count
allr=[(i,rev.get((struct.unpack('<I',r[i:i+4])[0]&0x3ffffff)<<2,'?')) for i in range(0,len(r),4) if struct.unpack('<I',r[i:i+4])[0]>>26==3]
allo=[(o,s) for o,s in sorted(relmap.items())]
# index of first retail call in range
k0=[i for i,(o,s) in enumerate(allr) if lo<=o<hi]
k1=k0[-1]+1 if k0 else 0
# ours: find slice by matching count: use alignment of names globally
def norm(s):
    m=re.match(r'^(?:FUN|func)_([0-9a-fA-F]{8})$',s)
    if m: return 'F'+m.group(1).lower()
    if s in names: return 'F%08x'%names[s]
    return s
rn=[norm(s) for o,s in allr]; on=[norm(s) for o,s in allo]
sm=difflib.SequenceMatcher(None,rn,on,autojunk=False)
for tag,i1,i2,j1,j2 in sm.get_opcodes():
    if tag=='equal': continue
    if i1<=(k0[0] if k0 else 0)-1 and i2<=(k0[0] if k0 else 0): continue
    if k0 and (i2<k0[0] or i1>k0[-1]+1): continue
    print(tag,'retail',[(hex(allr[x][0]),rn[x]) for x in range(i1,i2)],'ours',on[j1:j2])
