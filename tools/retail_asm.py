"""Retail bytes of one function -> m2c-readable assembly (for functions the split asm no longer holds).

    python tools/retail_asm.py FUN_003f39a0 003f39a0 > build/m2c/FUN_003f39a0.s
    python tools/m2c_decompile.py - FUN_003f39a0 --asm build/m2c/FUN_003f39a0.s

The function window comes from tools/slus21621_functions.json; branches get `.LXXXXXXXX` labels and jal targets
`func_XXXXXXXX` names (m2c does not need the project's names).
"""
import sys
sys.path.insert(0,'tools')
import lever_lib as L
import rabbitizer
name=sys.argv[1]; addr=int(sys.argv[2],16)
env=L.Env.get()
win=env.window(addr)
data=env.retail.bytes_at(addr,win)

words=[int.from_bytes(data[o:o+4],'little') for o in range(0,len(data)-len(data)%4,4)]
# trim trailing nops after final jr $ra delay slot
end=len(words)
for i in range(len(words)-1,-1,-1):
    if words[i]!=0: end=i+1; break
# find the last jr $ra; keep through its delay slot
last=0
for i,w in enumerate(words[:end]):
    if w==0x03e00008: last=i+2
words=words[:max(last,1)]
labels=set()
ins_list=[]
for i,w in enumerate(words):
    pc=addr+i*4
    ins=rabbitizer.Instruction(w,vram=pc,category=rabbitizer.InstrCategory.R5900)
    ins_list.append(ins)
    if ins.isValid() and ins.isBranch():
        imm=w&0xffff
        if imm&0x8000: imm-=0x10000
        labels.add(pc+4+imm*4)
out=['.set noat','.set noreorder','','glabel %s'%name]
for i,(w,ins) in enumerate(zip(words,ins_list)):
    pc=addr+i*4
    if pc in labels: out.append('.L%08X:'%pc)
    if not ins.isValid():
        out.append('    .word 0x%08X'%w); continue
    if ins.isBranch():
        imm=w&0xffff
        if imm&0x8000: imm-=0x10000
        tgt=pc+4+imm*4
        txt=ins.disassemble(immOverride='.L%08X'%tgt)
    elif ins.isJumpWithAddress():
        tgt=((pc+4)&0xf0000000)|((w&0x3ffffff)<<2)
        txt=ins.disassemble(immOverride='func_%08X'%tgt)
    else:
        txt=ins.disassemble()
    out.append('    /* %X %08X %08X */  %s'%(pc-0x100000+0x100000,pc,w,txt))
out.append('endlabel %s'%name)
print('\n'.join(out))
