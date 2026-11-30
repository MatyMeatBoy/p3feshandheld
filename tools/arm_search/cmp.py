import re,sys,collections
def slots(path):
    L=open(path).read().split('\n')
    A=[]  # (code, slot) address-taken
    D=collections.defaultdict(list)
    for l in L:
        off=int(l[:5],16)
        mm=re.search(r'addiu \$\w+, \$sp, (0x[0-9A-Fa-f]+)',l)
        if mm and int(mm.group(1),16)>=0xc8: A.append((off,int(mm.group(1),16)))
        for m2 in re.finditer(r'(-?0x[0-9A-Fa-f]+)\(\$sp\)',l):
            o=int(m2.group(1),16)
            if o>=0xc8: D[o].append(off)
    return A,D
a,_=slots(sys.argv[1]); b,_=slots(sys.argv[2])
print('%-8s %-6s | %-8s %-6s'%('retail','slot','ours','slot'))
n=max(len(a),len(b))
for i in range(n):
    x=a[i] if i<len(a) else ('','')
    y=b[i] if i<len(b) else ('','')
    f=lambda v: ('%05x %-6s'%(v[0],hex(v[1])) if v[0]!='' else ' '*12)
    print(f(x),'|',f(y))
