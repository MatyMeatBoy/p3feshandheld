"""Hunks of a retail/ours diff that are NOT pure register renames (opcode, immediate or count differs).
usage: struct.py ADDR FN CAND.c LO HI"""
import sys,re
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
r=env.retail.bytes_at(a,len(b)+4)
pairs=L.align(L.decode(r,a), L.decode(b), {v['offset']//4 for v in rels})[0]
def norm(s):
    s=re.sub(r'\$[a-z0-9]+','R',s)
    s=re.sub(r'\.[+-]\d+','.X',s)
    s=re.sub(r'-0x[0-9A-F]+\(\$gp\)|0x0\(\$gp\)','GP',s)
    return s
n=0
for tag,i1,i2,j1,j2 in pairs:
    if tag=='reloc': continue
    if not (lo<=i1*4<hi): continue
    R=[norm(L.decode(r[i*4:i*4+4],a+i*4)[0]) for i in range(i1,i2)]
    O=[norm(L.decode(b[j*4:j*4+4])[0]) for j in range(j1,j2)]
    if R==O: continue
    n+=1
    win=max(i2-i1,j2-j1)
    for z in range(win):
        i=(i1+z)*4; j=(j1+z)*4
        print(f'{i:5x} {L.decode(r[i:i+4],a+i)[0] if i<(i2*4) else "":38} {(L.decode(b[j:j+4])[0]) if j<(j2*4) else ""}')
    print('---')
print('structural hunks',n)
