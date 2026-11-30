"""redarm.py: reduced single-arm compile (0.4 s instead of 13 s); opcode-skeleton comparison with the retail arm.
usage (repo root): python tools/arm_search/redarm.py ARM CAND.c [--hunks]; import redarm as R; R.ctx(text, arm, pad) prints retail/ours context per hunk.
Every hunk reports 2 artifact edits (the arm-final `b; nop` the reduced function lacks). Use it for statement-order / expression-shape questions;
(register-blind: only opcodes and operand shapes; colours are not reproduced by a one-arm function)"""
import sys,re,difflib,struct
sys.path.insert(0,'tools/arm_search'); sys.path.insert(0,'tools')
from pr import *
import lever_lib as LL
addr='0043ca30'; fn='FUN_0043ca30'; a0=0x43ca30
jtv=struct.unpack('<49I',LL.retail_stream(env,0x7BC480,196,196)[:196])
starts=sorted(set(v-a0 for v in jtv))
def retail_arm(state):
    s=jtv[state]-a0
    k=starts.index(s); e=starts[k+1] if k+1<len(starts) else None
    raw=env.retail.bytes_at(a0,env.window(a0))
    e=e if e else len(raw)
    return [LL.decode(raw[o:o+4],a0+o)[0] for o in range(s,e,4)]
def skel(s):
    s=re.sub(r'\$\w+','R',s)
    s=re.sub(r'\.[+-]\d+','.X',s)
    s=re.sub(r'-?0x[0-9A-Fa-f]+(?=\()','',s)
    s=re.sub(r'(?<![\w$])-?(0x[0-9A-Fa-f]+|\d+)\b','I',s)
    return s
def reduced(text,state):
    m=re.search(r'^    case %d:\s*\n'%state,text,re.M)
    n=re.search(r'^    (case \d+:|default:)',text[m.end():],re.M)
    arm=text[m.start():m.end()+n.start()]
    head=text[:text.index("    switch (work->state)")]
    return head+"    switch (work->state)\n    {\n"+arm+"    default:\n        break;\n    }\n    return 0;\n}\n"
def compile_arm(text,state):
    full=build(base,addr,reduced(text,state))
    obj,err=compile_in_build(full)
    if obj is None: return None,err[:800]
    b,rels=obj.function(fn)
    ins=[LL.decode(b[k:k+4])[0] for k in range(0,len(b),4)]
    return ins,None
def trim(ins):
    s=next(i for i,x in enumerate(ins) if x.startswith('beq ') and i>3)+4
    e=len(ins)
    for i in range(len(ins)-1,-1,-1):
        if ins[i].startswith('ld $ra'): e=i-1; break
    return ins[s:e]
def score(text,state,show=False):
    ins,err=compile_arm(text,state)
    if ins is None: print(err); return None
    r=[skel(x) for x in retail_arm(state)]
    o=[skel(x) for x in trim(ins)]
    sm=difflib.SequenceMatcher(None,r,o,autojunk=False)
    ed=0
    for tag,i1,i2,j1,j2 in sm.get_opcodes():
        if tag=='equal': continue
        ed+=max(i2-i1,j2-j1)
        if show: print(tag,i1,i2,j1,j2,'|',retail_arm(state)[i1:i2][:6],'|',trim(ins)[j1:j2][:6])
    return ed,len(r),len(o)
if __name__=='__main__':
    st=int(sys.argv[1]); t=open(sys.argv[2]).read()
    print(score(t,st,'--hunks' in sys.argv))

def ctx(text,state,pad=5):
    ins,err=compile_arm(text,state)
    R_=retail_arm(state); O=trim(ins)
    r=[skel(x) for x in R_]; o=[skel(x) for x in O]
    sm=difflib.SequenceMatcher(None,r,o,autojunk=False)
    for tag,i1,i2,j1,j2 in sm.get_opcodes():
        if tag=='equal': continue
        if i1>=len(r)-3: continue
        print('--',tag,i1,i2,j1,j2)
        print('  retail:'); [print('   ',x) for x in R_[max(0,i1-pad):i2+pad]]
        print('  ours:'); [print('   ',x) for x in O[max(0,j1-pad):j2+pad]]
