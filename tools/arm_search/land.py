import sys
sys.path.insert(0,'tools/arm_search'); sys.path.insert(0,'tools')
from pr import region
p='src/Yajima/y_stparts.c'
raw=open(p,'rb').read().decode('latin-1')
crlf='\r\n' in raw
t=raw.replace('\r\n','\n')
a,b=region(t,sys.argv[1])
cand=open(sys.argv[2],encoding='latin-1').read().replace('\r\n','\n').rstrip('\n').split('\n')
lines=t.split('\n')
lines[a:b+1]=cand
out='\n'.join(lines)
if crlf: out=out.replace('\n','\r\n')
open(p,'wb').write(out.encode('latin-1'))
print('landed',a,b)
