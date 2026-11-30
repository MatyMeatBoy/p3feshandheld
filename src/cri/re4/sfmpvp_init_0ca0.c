/* P4 twin port: src/cri/re4/sfmpvp_init_0ca0.c -> src/cri/re4/sfmpvp_init_0ca0.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfmpvp_init_0ca0.c */
#include "cri_xpt.h"
extern Uint32 viBufStopDMA();

/* Layout read off this unit's retail accesses (offsets from the object base). */
typedef struct SfmpvpInit0ca0A2Obj {
	Uint8 pad_00[0x1fc0];
	Uint32 field_1fc0;  /* 0x1fc0 */
} SfmpvpInit0ca0A2Obj;

extern Uint32 func_005946a8();

extern Uint32 func_005947a8();

// FUN_00595010
Uint32 func_00595010(Uint32 a0, Uint32 a1, SfmpvpInit0ca0A2Obj *a2, Uint32 a3)
{
	func_005946a8(a2->field_1fc0 + 0x1198, a1, a2, a3);
	return 1;
}

// FUN_00595038
Uint32 func_00595038(Uint32 a0, Uint32 a1, SfmpvpInit0ca0A2Obj *a2, Uint32 a3)
{
	func_005947a8(a2->field_1fc0 + 0x1198, a1, a2, a3);
	return 1;
}
