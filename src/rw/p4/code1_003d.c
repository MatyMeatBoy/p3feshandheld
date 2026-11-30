/* P4 twin port: src/promoted/code1_003d.c -> src/rw/p4/code1_003d.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/rw/p4/code1_003d.c */
#include "include_asm.h"
#include "type.h"
extern s32 func_00492c30();
extern s32 func_00492cc0();
extern s32 func_00493c50();
extern s32 func_00499250();
extern s32 func_004992b0();

extern s32 func_004a4d50(s32 arg0, s32 arg1);

extern u8 *pluginObjectDestroy(u8 *arg0, s32 arg1);

extern u8 *pluginGeometryCopy(u8 *arg0);

extern u8 *pluginAtomicCopy(u8 *arg0);

extern u8 *pluginSectorCopy(u8 *arg0);

extern s32 initAtomicMeshCache(u8 *arg0);

extern s32 initSectorMeshCache(u8 *arg0);

/* schedule bracket as measured in the P4 twin (same compiler build) */
extern s32 iGpffffbba0;

extern s32 iGpffffbb98;

extern s32 iGpffffbb9c;

#pragma schedule on
#pragma no_branch_likely on
// FUN_004A5100
s32 func_004a5100(void) {
    s32 flags;
    s32 ok;
    s32 aggregate;

    ok = 0;
    flags = 0;
    iGpffffbba0 = func_00493c50(4, 0x50F, func_004a4d50, pluginObjectDestroy, pluginGeometryCopy);
    iGpffffbb9c = func_00492c30(4, 0x50F, func_004a4d50, pluginObjectDestroy, pluginAtomicCopy);
    iGpffffbb98 = func_00499250(4, 0x50F, func_004a4d50, pluginObjectDestroy, pluginSectorCopy);
    flags |= func_00492cc0(0x50F, initAtomicMeshCache);
    aggregate = flags | func_004992b0(0x50F, initSectorMeshCache);
    if ((aggregate | (iGpffffbb98 | (iGpffffbba0 | iGpffffbb9c))) >= 0) {
        ok = 1;
    }
    return ok;
}
#pragma schedule off
#pragma no_branch_likely off
