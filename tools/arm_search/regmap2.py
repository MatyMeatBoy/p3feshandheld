"""regmap2.py RETAIL.txt OURS.txt: skeleton-align two dumped streams and count (ours reg -> retail reg) substitutions per saved register."""
import sys,re,difflib,collections
sys.path.insert(0,'tools/arm_search')
from skeldiff import skel
R=[l for l in open(sys.argv[1]).read().split('\n') if l]
O=[l for l in open(sys.argv[2]).read().split('\n') if l]
rs=[skel(l.split(' ',1)[1]) for l in R]; os_=[skel(l.split(' ',1)[1]) for l in O]
sm=difflib.SequenceMatcher(None,rs,os_,autojunk=False)
S=re.compile(r'^\$(s[0-7]|fp|f2\d|f3\d)$')
c=collections.Counter()
for tag,i1,i2,j1,j2 in sm.get_opcodes():
    if tag!='equal': continue
    for k in range(i2-i1):
        a=re.findall(r'\$\w+',R[i1+k].split(' ',1)[1]); b=re.findall(r'\$\w+',O[j1+k].split(' ',1)[1])
        if len(a)!=len(b): continue
        for x,y in zip(a,b):
            if x!=y and (S.match(x) or S.match(y)): c[(y,x)]+=1
for (y,x),n in c.most_common(30): print('ours %s -> retail %s  x%d'%(y,x,n))
