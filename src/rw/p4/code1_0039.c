/* P4 twin port: src/promoted/code1_0039.c -> src/rw/p4/code1_0039.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/rw/p4/code1_0039.c */
#include "include_asm.h"
#include "type.h"
extern s32 iGpffffba40;
s32 func_00491a80(u32 *object, u32 *output);
s32 func_004accc0(u32 *object, u32 *output);
s32 func_0046bab0(u32 *object, u32 *output);
s32 func_004c2330(u32 *object, u32 *output);
s32 func_004c3970(u32 *object, u32 *output);
extern s32 func_004ca520(s32 arg0, s32 arg1, s32 (*arg2)(), s32 (*arg3)());
extern s32 func_004c7d00(s32 arg0, s32 (*arg1)(), s32 (*arg2)(), s32 (*arg3)());
extern s32 func_004cb9f0(s32 arg0, s32 arg1, s32 (*arg2)(), s32 (*arg3)(), s32 (*arg4)());
extern s32 func_00465a00();
extern s32 func_00465cf0();
extern s32 func_00465eb0();
extern s32 HAnimDestructor();
extern s32 func_00465bf0();
extern s32 func_00466130();

extern s32 HAnimClose(s32 arg0);

extern s32 HAnimConstructor(s32 arg0);

/* schedule bracket as measured in the P4 twin (same compiler build) */
#pragma schedule on
#pragma no_branch_likely on
// FUN_004661B0
s32 func_004661b0(void)
{
    s32 ok;

    if (func_004ca520(0, 0x11E, func_00465a00, HAnimClose) < 0) {
        return 0;
    }
    iGpffffba40 = func_004cb9f0(8, 0x11E, HAnimConstructor, HAnimDestructor, func_00465bf0);
    ok = func_004c7d00(0x11E, func_00465eb0, func_00465cf0, func_00466130) >= 0;
    if (ok != 0) {
        ok = iGpffffba40 >= 0;
    }
    return ok;
}

/* schedule bracket as measured in the P4 twin (same compiler build) */
#pragma optimization_level 2
#pragma optimization_level 3
// FUN_00474630
void thunk_FUN_00491a80(u32 *object, u32 *output)
{
    func_00491a80(object, output);
}
#pragma opt_common_subs off
#pragma opt_propagation off

/* schedule bracket as measured in the P4 twin (same compiler build) */
#pragma optimization_level 2
#pragma optimization_level 3
// FUN_004ACE60
void thunk_FUN_004accc0(u32 *object, u32 *output)
{
    func_004accc0(object, output);
}
#pragma opt_common_subs off
#pragma opt_propagation off

/* schedule bracket as measured in the P4 twin (same compiler build) */
#pragma optimization_level 2
#pragma optimization_level 3
// FUN_004ACE70
void thunk_FUN_0046bab0(u32 *object, u32 *output)
{
    func_0046bab0(object, output);
}
#pragma opt_common_subs off
#pragma opt_propagation off

/* schedule bracket as measured in the P4 twin (same compiler build) */
#pragma optimization_level 2
#pragma optimization_level 3
// FUN_004C2FB0
void thunk_FUN_004c2330(u32 *object, u32 *output)
{
    func_004c2330(object, output);
}
#pragma opt_common_subs off
#pragma opt_propagation off

/* schedule bracket as measured in the P4 twin (same compiler build) */
#pragma optimization_level 2
#pragma optimization_level 3
// FUN_004C3B60
void thunk_FUN_004c3970(u32 *object, u32 *output)
{
    func_004c3970(object, output);
}
#pragma opt_common_subs off
#pragma opt_propagation off
