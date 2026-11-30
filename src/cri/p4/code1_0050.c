/* P4 twin port: src/promoted/code1_0050.c -> src/cri/p4/code1_0050.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/p4/code1_0050.c */
#include "include_asm.h"
#include "type.h"
extern void MWDMA_WaitEnd(s32 arg0);

// FUN_00580E78
void func_00580e78(void)
{
    MWDMA_WaitEnd(8);
    MWDMA_WaitEnd(9);
}
