/* P4 twin port: src/cri/re4/acssnd_be3f8.c -> src/cri/re4/acssnd_be3f8.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/acssnd_be3f8.c */
#include "cri_xpt.h"
extern Uint8 D_007c0758[];
extern Uint8 D_007c0790[];
extern void func_00531a10(const void *message);
extern void func_00533f10(Uint32 *object);

// FUN_00532788
Uint32 *ACSSND_Create(Uint32 *object, Uint32 size)
{
	if (object == NULL) {
		func_00531a10(D_007c0758);
		return NULL;
	}
	if (size < 208) {
		func_00531a10(D_007c0790);
		return NULL;
	}
	func_00533f10(object);
	return object;
}
