/* P4 twin port: src/cri/re4/mwsfdsvr_state_9ae0.c -> src/cri/re4/mwsfdsvr_state_9ae0.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mwsfdsvr_state_9ae0.c */
#include "cri_xpt.h"
Uint32 func_0056dec0(void);
void CFT_SetMaxAlpha(Uint32 value);

// FUN_0056DE98
void func_0056de98(void)
{
	*(Uint32 *)func_0056dec0() = 0;
	CFT_SetMaxAlpha(0x80);
}

// FUN_0056DED0
void CFT_SetMaxAlpha(Uint32 value)
{
	*(Uint32 *)func_0056dec0() = value;
}

// FUN_0056DEF8
Uint32 __cp_eh_info(void)
{
	return *(Uint32 *)func_0056dec0();
}
