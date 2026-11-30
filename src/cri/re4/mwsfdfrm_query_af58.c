/* P4 twin port: src/cri/re4/mwsfdfrm_query_af58.c -> src/cri/re4/mwsfdfrm_query_af58.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mwsfdfrm_query_af58.c */
#include "cri_xpt.h"
extern Uint32 func_0059dcb8();
extern Uint32 func_0059dac0();
extern Uint32 func_0059db10();

// FUN_0057F0C0
Sint32 func_0057f0c0(Uint32 a0)
{
	Uint32 local;

	if (func_0059dcb8(a0, &local) == 1)
		return (Sint32)local;
	return -1;
}

// FUN_0057F2C8
Sint32 func_0057f2c8(Uint32 a0)
{
	Uint32 local;

	if (func_0059dac0(a0, &local) == 1)
		return (Sint32)local;
	return -1;
}

// FUN_0057F2F8
Sint32 func_0057f2f8(Uint32 a0)
{
	Uint32 local;

	if (func_0059db10(a0, &local) == 1)
		return (Sint32)local;
	return -1;
}
