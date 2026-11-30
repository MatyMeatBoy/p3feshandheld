/* P4 twin port: src/cri/re4/mwsfdsfx_forward_ea28.c -> src/cri/re4/mwsfdsfx_forward_ea28.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mwsfdsfx_forward_ea28.c */
#include "cri_xpt.h"
extern Uint32 SFX_SetCnvTable();

/* Layout read off this unit's retail accesses (offsets from the object base). */
typedef struct MwsfdsfxForwardEa28A0Obj {
	Uint8 pad_00[0xa8];
	Uint32 field_a8;  /* 0xa8 */
} MwsfdsfxForwardEa28A0Obj;

extern Uint32 func_0059fdf0();

extern Uint32 func_0059fe40();

extern Uint32 func_0059ff48();

extern Uint32 func_0059f090();

extern Uint32 func_0059f0a0();

extern Uint32 func_0059f0b0();

// FUN_00582D98
Uint32 func_00582d98(MwsfdsfxForwardEa28A0Obj *a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return func_0059fdf0(a0->field_a8, a1, a2, a3);
}

// FUN_00582DB0
Uint32 func_00582db0(MwsfdsfxForwardEa28A0Obj *a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return func_0059fe40(a0->field_a8, a1, a2, a3);
}

// FUN_005838A8
Uint32 func_005838a8(MwsfdsfxForwardEa28A0Obj *a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return func_0059ff48(a0->field_a8, a1, a2, a3);
}

// FUN_00583FD0
Uint32 func_00583fd0(MwsfdsfxForwardEa28A0Obj *a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return func_0059f090(a0->field_a8, a1, a2, a3);
}

// FUN_00583FE8
Uint32 func_00583fe8(MwsfdsfxForwardEa28A0Obj *a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return func_0059f0a0(a0->field_a8, a1, a2, a3);
}

// FUN_00584000
Uint32 func_00584000(MwsfdsfxForwardEa28A0Obj *a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return func_0059f0b0(a0->field_a8, a1, a2, a3);
}
