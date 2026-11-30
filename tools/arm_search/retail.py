import sys
sys.path.insert(0,'tools/arm_search'); sys.path.insert(0,'tools')
from probe import *
addr=int(sys.argv[1],16); w=env.window(addr)
r=L.retail_stream(env,addr,w,w)
out=[]
for i in range(0,len(r),4):
    out.append('%05x %s'%(i,L.decode(r[i:i+4],addr+i)[0]))
open(sys.argv[2],'w').write('\n'.join(out))
print(len(out))
