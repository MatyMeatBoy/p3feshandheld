/* P4 twin port: src/cri/re4/forward_005074f0.c -> src/cri/re4/forward_005074f0.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/forward_005074f0.c */
#include "cri_xpt.h"
extern Uint32 func_0056f5f0();

/* Layout read off this unit's retail accesses (offsets from the object base). */
typedef struct Forward005074f0A0Obj {
	Uint8 pad_00[0x3b0];
	Uint32 field_3b0;  /* 0x3b0 */
} Forward005074f0A0Obj;

// FUN_0057B890
Uint32 func_0057b890(Forward005074f0A0Obj *a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return func_0056f5f0(a0->field_3b0, a1, a2, a3);
}
