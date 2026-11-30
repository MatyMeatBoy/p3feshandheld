import sys
sys.path.insert(0,'tools/arm_search'); sys.path.insert(0,'tools')
from pr import *
addr,fn,candf,outf=sys.argv[1:5]
cand=open(candf,encoding='latin-1').read().replace('\r\n','\n')
full=build(base,addr,cand)
obj,err=compile_in_build(full)
if obj is None: print(err[:3000]); sys.exit(1)
b,rels=obj.function(fn)
out=[]
for i in range(0,len(b),4):
    out.append('%05x %s'%(i,L.decode(b[i:i+4])[0]))
open(outf,'w').write('\n'.join(out))
print(len(out))
