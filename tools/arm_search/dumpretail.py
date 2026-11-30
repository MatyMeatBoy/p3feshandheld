"""dumpretail.py ADDR OUT.txt: write the retail function at ADDR (verify window) as `offset text` lines."""
import sys
sys.path.insert(0,'tools/arm_search'); sys.path.insert(0,'tools')
from pr import *
import lever_lib as LL
a=int(sys.argv[1],16); w=env.window(a)
raw=env.retail.bytes_at(a,w)
open(sys.argv[2],'w').write('\n'.join('%05x %s'%(o,LL.decode(raw[o:o+4],a+o)[0]) for o in range(0,w,4)))
print(w//4)
