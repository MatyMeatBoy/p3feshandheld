/* P4 twin port: src/cri/re4/forward_0050c8b0.c -> src/cri/re4/forward_0050c8b0.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/forward_0050c8b0.c */
#include "cri_xpt.h"
extern Uint32 SFD_TermSupply();
extern Uint32 func_00588270();
extern Uint32 SFD_GetOutVol();
extern Uint32 func_00588168();
extern Uint32 SFD_GetOutPan();

/* Layout read off this unit's retail accesses (offsets from the object base). */
typedef struct Forward0050c8b0A0Obj {
	Uint8 pad_00[0x3c];
	Uint32 field_3c;  /* 0x3c */
} Forward0050c8b0A0Obj;

// FUN_00580258
Uint32 func_00580258(Forward0050c8b0A0Obj *a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return SFD_TermSupply(a0->field_3c, a1, a2, a3);
}

// FUN_00580C20
Uint32 func_00580c20(Forward0050c8b0A0Obj *a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return func_00588270(a0->field_3c, a1, a2, a3);
}

// FUN_00580C38
Uint32 func_00580c38(Forward0050c8b0A0Obj *a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return SFD_GetOutVol(a0->field_3c, a1, a2, a3);
}

// FUN_00580C50
Uint32 func_00580c50(Forward0050c8b0A0Obj *a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return func_00588168(a0->field_3c, a1, a2, a3);
}

// FUN_00580C68
Uint32 func_00580c68(Forward0050c8b0A0Obj *a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return SFD_GetOutPan(a0->field_3c, a1, a2, a3);
}
