/* P4 twin port: src/cri/re4/acssnd_bedf0.c -> src/cri/re4/acssnd_bedf0.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/acssnd_bedf0.c */
#include "cri_xpt.h"
extern Char8 D_007c0af8[];
extern void func_00531a10(const void *message);

// FUN_005331F0
Uint32 *ACSSND_GetCprm(Uint32 *object)
{
	if (object[0x50 / 4] == 0) {
		func_00531a10(D_007c0af8);
		return NULL;
	}
	return object + 0x78 / 4;
}
