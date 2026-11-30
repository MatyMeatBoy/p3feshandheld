"""dumpfn.py ADDR FN CAND.c OUT.txt: compile CAND.c like probefn.py and write our decoded instructions (offset text) to OUT.txt"""
import sys
sys.path.insert(0,'tools/arm_search'); sys.path.insert(0,'tools')
from pr import *
import lever_lib as LL
addr,fn,candf,outf=sys.argv[1:5]
cand=open(candf,encoding='latin-1').read().replace('\r\n','\n')
obj,err=compile_in_build(build(base,addr,cand))
if obj is None: print(err[:3000]); sys.exit(1)
b,rels=obj.function(fn)
open(outf,'w').write('\n'.join('%05x %s'%(i,LL.decode(b[i:i+4])[0]) for i in range(0,len(b),4)))
print(len(b)//4)
