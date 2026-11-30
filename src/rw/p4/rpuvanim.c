/* P4 twin port: src/rw/rpuvanim.c -> src/rw/p4/rpuvanim.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/rw/p4/rpuvanim.c */
#include "include_asm.h"
#include "type.h"
extern s32 D_007ce8b4;
#define _rpUVAnimMaterialExtOffset D_007ce8b4
extern s32 UVAnimOpen(s32 value);
extern s32 UVAnimClose(s32 value);
extern s32 UVAnimConstructor(s32 value);
extern s32 func_004b8920(s32 value);
extern s32 func_004b89d0(s32 value, s32 arg1);
extern s32 func_004b8e70(s32 value, s32 arg1);
extern s32 func_004b8c30(s32 value, s32 arg1);
extern s32 UVAnimSize(s32 value);
extern s32 func_004ca520(s32, s32, s32 (*)(s32), s32 (*)(s32));
extern s32 func_00494db0(s32, s32, s32 (*)(s32), s32 (*)(s32), s32 (*)(s32, s32));
extern s32 func_00494de0(s32, s32 (*)(s32, s32), s32 (*)(s32, s32), s32 (*)(s32));

/* schedule bracket as measured in the P4 twin (same compiler build) */
#pragma schedule on
#pragma no_branch_likely on
// FUN_004B8830
s32 RpUVAnimPluginAttach(void)
{
    s32 result;

    if (func_004ca520(0, 0x135, UVAnimOpen, UVAnimClose) < 0) {
        return 0;
    }
    _rpUVAnimMaterialExtOffset = func_00494db0(0x30, 0x135, UVAnimConstructor,
                               func_004b8920, func_004b89d0);
    result = func_00494de0(0x135, func_004b8e70, func_004b8c30,
                            UVAnimSize) >= 0;
    if (result != 0) {
        result = _rpUVAnimMaterialExtOffset >= 0;
    }
    return result;
}
#pragma no_branch_likely off
#pragma schedule off
