/* P4 twin port: src/cri/re4/mwsfdsfx_get_e400.c -> src/cri/re4/mwsfdsfx_get_e400.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mwsfdsfx_get_e400.c */
#include "cri_xpt.h"
extern void SFD_GetCond();

// FUN_00582770
Uint32 func_00582770(void)
{
	Uint32 value;
	SFD_GetCond(0, 0x3d, &value);
	return value;
}
