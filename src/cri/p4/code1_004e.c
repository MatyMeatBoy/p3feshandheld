/* P4 twin port: src/promoted/code1_004e.c -> src/cri/p4/code1_004e.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/p4/code1_004e.c */
#include "include_asm.h"
#include "type.h"
extern s32 DAT_0079a328;
extern s8 DAT_0079a330;
extern void memset(void *, s32, s32);
extern void func_005546f0(void);
extern void func_00554708(void);

// FUN_00554778
void func_00554778(void) {
    s32 value;

    func_005546f0();
    value = DAT_0079a328 - 1;
    DAT_0079a328 = value;
    if (value == 0) {
        memset(&DAT_0079a330, 0, 0x6570);
    }
    func_00554708();
}
