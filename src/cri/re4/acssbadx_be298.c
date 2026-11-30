/* P4 twin port: src/cri/re4/acssbadx_be298.c -> src/cri/re4/acssbadx_be298.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/acssbadx_be298.c */
#include "cri_xpt.h"
extern Uint8 D_007c1ad8[];
extern Uint8 DAT_007a08b0[];
extern Uint8 D_007c6960[];
extern Uint8 D_007c6ab8[];
extern Uint8 D_007b29e8[];
extern void cvFsDelDev(const void *message);
extern void func_00557e50(const void *message);
extern void func_005617f0(const void *message);
extern void func_00578d80(const void *message);

// FUN_0053B2A0
void func_0053b2a0(void)
{
	cvFsDelDev(D_007c1ad8);
}

// FUN_00557F60
void func_00557f60(void)
{
	func_00557e50(DAT_007a08b0);
}

// FUN_00562220
void func_00562220(void)
{
	func_005617f0(D_007c6960);
}

// FUN_00562E28
void func_00562e28(void)
{
	func_005617f0(D_007c6ab8);
}

// FUN_00578D60
void func_00578d60(void)
{
	func_00578d80(D_007b29e8);
}
