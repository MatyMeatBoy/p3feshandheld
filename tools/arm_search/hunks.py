import sys,collections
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
pairs=L.align(L.decode(r,a), L.decode(b), {v['offset']//4 for v in rels})[0]
rows=[]
for tag,i1,i2,j1,j2 in pairs:
    if tag in ('reloc','equal'): continue
    if not (lo<=i1*4<hi): continue
    rows.append((max(i2-i1,j2-j1),i1*4,i2-i1,j2-j1,tag))
rows.sort(reverse=True)
for x in rows[:int(sys.argv[6]) if len(sys.argv)>6 else 25]: print('%4d edits at %05x  retail %d ours %d %s'%(x[0],x[1],x[2],x[3],x[4]))
print(len(rows),'hunks')
