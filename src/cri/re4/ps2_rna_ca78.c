/* P4 twin port: src/cri/re4/ps2_rna_ca78.c -> src/cri/re4/ps2_rna_ca78.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/ps2_rna_ca78.c */
#include "cri_xpt.h"
extern Sint32 DAT_007a93f8;
extern Sint32 DAT_007a93f0;
extern void func_00541760(const Char8 *msg);
extern Char8 D_007c65f0[];
extern Char8 D_007c6610[];
extern Char8 D_007c6638[];
extern Char8 D_007c6660[];
extern Char8 D_007c6798[];

// FUN_00560BE0
void func_00560be0(void)
{
    if (DAT_007a93f8 != 1 || DAT_007a93f0 > 0) {
        func_00541760(D_007c65f0);
    }
}

// FUN_00560DE8
void func_00560de8(void)
{
    if (DAT_007a93f8 != 1 || DAT_007a93f0 > 0) {
        func_00541760(D_007c6610);
    }
}

// FUN_00560E30
void func_00560e30(void)
{
    if (DAT_007a93f8 != 1 || DAT_007a93f0 > 0) {
        func_00541760(D_007c6638);
    }
}

// FUN_005611E0
void func_005611e0(void)
{
    if (DAT_007a93f8 != 1 || DAT_007a93f0 > 0) {
        func_00541760(D_007c6660);
    }
}

// FUN_005615F8
void func_005615f8(void)
{
    if (DAT_007a93f8 != 1 || DAT_007a93f0 > 0) {
        func_00541760(D_007c6798);
    }
}
