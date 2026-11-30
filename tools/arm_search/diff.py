import sys
sys.path.insert(0,'tools/arm_search'); sys.path.insert(0,'tools')
from pr import *
addr,fn,candf,lo,hi=sys.argv[1:6]
lo=int(lo,16); hi=int(hi,16)
cand=open(candf,encoding='latin-1').read().replace('\r\n','\n')
full=build(base,addr,cand)
obj,err=compile_in_build(full)
if obj is None: print(err[:3000]); sys.exit(1)
a=int(addr,16); w=env.window(a)
b,rels=obj.function(fn)
r=L.retail_stream(env,a,w,len(b))
pairs=L.align(L.decode(r,a), L.decode(b), {v['offset']//4 for v in rels})[0]
for tag,i1,i2,j1,j2 in pairs:
    if tag=='reloc': continue
    if not (lo<=i1*4<hi): continue
    win=max(i2-i1,j2-j1)
    for z in range(win):
        i=(i1+z)*4; j=(j1+z)*4
        print(f'{i:5x} {L.decode(r[i:i+4],a+i)[0] if i<(i2*4) else "":38} {(L.decode(b[j:j+4])[0]) if j<(j2*4) else ""}')
    print('---')
