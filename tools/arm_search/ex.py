import sys
sys.path.insert(0,'tools/arm_search'); sys.path.insert(0,'tools')
from pr import region
t=open('src/Yajima/y_stparts.c','rb').read().decode('latin-1').replace('\r\n','\n')
a,b=region(t,sys.argv[1])
open(sys.argv[2],'w',encoding='latin-1').write('\n'.join(t.split('\n')[a:b+1])+'\n')
print(a,b)
