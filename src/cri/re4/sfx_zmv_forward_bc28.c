/* P4 twin port: src/cri/re4/sfx_zmv_forward_bc28.c -> src/cri/re4/sfx_zmv_forward_bc28.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfx_zmv_forward_bc28.c */
#include "cri_xpt.h"
extern Uint32 SFXA_SetLumiPrm();

/* Layout read off this unit's retail accesses (offsets from the object base). */
typedef struct SfxZmvForwardBc28A0Obj {
	Uint8 pad_00[0x30];
	Uint32 field_30;  /* 0x30 */
} SfxZmvForwardBc28A0Obj;

extern Uint32 func_0059e9d8();

extern Uint32 func_0059e9f8();

// FUN_0059FF98
Uint32 func_0059ff98(SfxZmvForwardBc28A0Obj *a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return func_0059e9d8(a0->field_30, a1, a2, a3);
}

// FUN_0059FFB0
Uint32 func_0059ffb0(SfxZmvForwardBc28A0Obj *a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return func_0059e9f8(a0->field_30, a1, a2, a3);
}
