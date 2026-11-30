/* P4 twin port: src/cri/re4/sfd_tim_interval_6630.c -> src/cri/re4/sfd_tim_interval_6630.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfd_tim_interval_6630.c */
#include "cri_xpt.h"
extern Uint32 func_0059a910();

// FUN_0059A9A0
Uint32 func_0059a9a0(Uint32 a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	Uint32 result = func_0059a910(0x5dc0, a1, a2, a3);
	*(Uint32 *)a3 = a0;
	return result;
}

// FUN_0059A9D8
Uint32 func_0059a9d8(Uint32 a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	Uint32 result = func_0059a910(0x7530, a1, a2, a3);
	*(Uint32 *)a3 = a0;
	return result;
}
