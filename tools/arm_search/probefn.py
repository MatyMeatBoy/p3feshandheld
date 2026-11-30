"""probefn.py ADDR FN CAND.c [--diff] [--top N]: compile CAND.c (marker line + definition) in place of the function's stub/body
in src/Yajima/y_stparts.c (P3_SRC to override) and print the verify score; --diff prints the first differing rows (retail left, ours right)."""
import sys
sys.path.insert(0,'tools/arm_search'); sys.path.insert(0,'tools')
from pr import *
import lever_lib as LL
addr,fn,candf=sys.argv[1:4]
cand=open(candf,encoding='latin-1').read().replace('\r\n','\n')
full=build(base,addr,cand)
obj,err=compile_in_build(full)
if obj is None:
    print(err[:3500]); sys.exit(1)
a=int(addr,16); w=env.window(a)
sc=LL.score_symbol(env,obj,fn,a,w,marker_map)
print(sc)
if '--diff' in sys.argv:
    top=int(sys.argv[sys.argv.index('--top')+1]) if '--top' in sys.argv else 60
    b,rels=obj.function(fn)
    r=LL.retail_stream(env,a,w,len(b))
    pairs=LL.align(LL.decode(r,a),LL.decode(b),{v['offset']//4 for v in rels})[0]
    n=0
    for tag,i1,i2,j1,j2 in pairs:
        if tag=='reloc': continue
        for z in range(max(i2-i1,j2-j1)):
            i=(i1+z)*4; j=(j1+z)*4
            print(f'{i:5x} {LL.decode(r[i:i+4],a+i)[0] if i<i2*4 else "":38} {(LL.decode(b[j:j+4])[0]) if j<j2*4 else ""}')
            n+=1
        print('---')
        if n>top: break
