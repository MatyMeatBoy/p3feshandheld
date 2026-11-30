"""Give call-free `for` loops their own counter variable (retail colours them from the caller-saved registers).
usage: python tools/arm_search/loopvars.py CAND.c OUT.c [SEED PROB] ; also importable: eligible(text)/apply(text, picks)  (PROB<1 = random subset of eligible loops)"""
import sys,re,random
N=chr(10)
t=open(sys.argv[1]).read()
seed=int(sys.argv[3]) if len(sys.argv)>3 else 0
prob=float(sys.argv[4]) if len(sys.argv)>4 else 1.0
random.seed(seed)
L=t.split(N)
CALL=re.compile(r'\b(?!sizeof\b|if\b|for\b|while\b|switch\b|return\b)[A-Za-z_]\w*\s*\(')
hdr=[i for i,l in enumerate(L) if l=='{'][0]
sw=[i for i in range(hdr,len(L)) if L[i].startswith('    switch (')][0]
labels=[i for i in range(sw+2,len(L)) if re.match(r'^    (case \d+:|default:)\s*$',L[i])]
out=list(L); n=[0]
# process from the end so indices stay valid: find loops
loops=[]
for i,l in enumerate(L):
    m=re.match(r'^(\s*)for \((\w+) = [^;]+; \2 [<>=!]+ [^;]+; \2(\+\+|--)\) \{$',l)
    if m and m.group(2) in ('i','j','k'):
        ind=m.group(1); depth=1; e=i+1
        while e<len(L) and depth>0:
            depth+=L[e].count('{')-L[e].count('}'); e+=1
        body=N.join(L[i+1:e-1])
        # nested loops with the same counter are not renamed independently
        if CALL.search(l.replace(m.group(0),'',0)[len(ind)+4:].split(';',1)[1]) or CALL.search(body): continue
        loops.append((i,e,m.group(2)))
# keep outermost eligible only
loops2=[]
for lp in loops:
    if not any(o[0]<lp[0]<o[1] for o in loops2): loops2.append(lp)
decl_at={}
cnt=0
for i,e,v in loops2:
    if random.random()>prob: continue
    cnt+=1; nv='lp%d'%cnt
    for z in range(i,e): out[z]=re.sub(r'\b%s\b'%v,nv,out[z])
    # enclosing arm label
    lab=max(x for x in labels if x<i)
    decl_at.setdefault(lab,[]).append(nv)
# insert declarations right after the opening brace of the arm block (arms are braced; else add a block)
for lab in sorted(decl_at,reverse=True):
    k=lab+1
    if out[k]=='    {':
        for nv in reversed(decl_at[lab]): out.insert(k+1,'        s32 %s;'%nv)
    else:
        print('unbraced arm at',lab+1)
        # find body end
        nxt=min([x for x in labels if x>lab]+[len(out)-1])
open(sys.argv[2],'w').write(N.join(out))
print('renamed',cnt,'loops')
