"""skeldiff.py RETAIL.txt OURS.txt [pad]: register- and offset-blind alignment of two dumped streams (lines `offset text`); prints the hunks with context."""
import sys,re,difflib
def skel(s):
    s=re.sub(r'\$\w+','R',s)
    s=re.sub(r'\.[+-]\d+','.X',s)
    s=re.sub(r'-?0x[0-9A-Fa-f]+(?=\()','',s)
    s=re.sub(r'(?<![\w$])-?(0x[0-9A-Fa-f]+|\d+)\b','I',s)
    return s
def main():
    R=[l for l in open(sys.argv[1]).read().split('\n') if l]
    O=[l for l in open(sys.argv[2]).read().split('\n') if l]
    pad=int(sys.argv[3]) if len(sys.argv)>3 else 3
    rs=[skel(l.split(' ',1)[1]) for l in R]; os_=[skel(l.split(' ',1)[1]) for l in O]
    sm=difflib.SequenceMatcher(None,rs,os_,autojunk=False)
    n=0
    for tag,i1,i2,j1,j2 in sm.get_opcodes():
        if tag=='equal': continue
        n+=max(i2-i1,j2-j1)
        print('--',tag,'retail',i1,i2,'ours',j1,j2)
        for l in R[max(0,i1-pad):i2+pad]: print('  R',l)
        for l in O[max(0,j1-pad):j2+pad]: print('  O',l)
    print('skeleton edits',n)


if __name__=='__main__':
    main()
