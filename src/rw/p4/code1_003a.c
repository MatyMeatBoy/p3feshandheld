/* P4 twin port: src/promoted/code1_003a.c -> src/rw/p4/code1_003a.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/rw/p4/code1_003a.c */
#include "include_asm.h"
#include "type.h"
extern s32 func_004ca520(s32 a, s32 b, void *c, void *d);
extern s32 func_00492c30(s32 a, s32 b, void *c, void *d, s32 e);
extern s32 func_00474bb0(s32 arg0);
extern s32 func_00474c60(s32 arg0);
extern s32 func_004734b0(s32 arg0);
extern u8 *PTankAtomicDestruct(u8 *arg0);

/* schedule bracket as measured in the P4 twin (same compiler build) */
extern s32 iGpffffba84;
extern s32 iGpffffba80;


#pragma schedule on
// FUN_00473590
s32 func_00473590(void) {
    iGpffffba84 = func_004ca520(4, 0x12F, (void *)func_00474bb0, (void *)func_00474c60);
    if (iGpffffba84 < 0) {
        return 0;
    }
    iGpffffba80 = func_00492c30(4, 0x12F, (void *)func_004734b0, (void *)PTankAtomicDestruct, 0);
    return iGpffffba80 >= 0;
}
#pragma schedule off
