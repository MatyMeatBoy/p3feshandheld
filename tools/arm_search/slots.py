import re,sys,collections
def slots(path):
    L=open(path).read().split('\n')
    d=collections.defaultdict(list)
    for l in L:
        off=int(l[:5],16)
        for mm in re.finditer(r'(-?0x[0-9A-Fa-f]+)\(\$sp\)',l):
            o=int(mm.group(1),16)
            if o>=0xc8: d[o].append(off)
        mm=re.search(r'addiu \$\w+, \$sp, (0x[0-9A-Fa-f]+)',l)
        if mm:
            o=int(mm.group(1),16)
            if o>=0xc8: d[('a',o)].append(off)
    return d
def show(path):
    d=slots(path)
    keys=sorted(d,key=lambda k:(k[1] if isinstance(k,tuple) else k, isinstance(k,tuple)))
    for k in keys:
        v=d[k]
        print('%s%-6s n=%-3d %05x..%05x'%('A' if isinstance(k,tuple) else ' ',hex(k[1] if isinstance(k,tuple) else k),len(v),min(v),max(v)))
show(sys.argv[1])
