/* P4 twin port: src/cri/re4/mwsfdsl_forward_03c0.c -> src/cri/re4/mwsfdsl_forward_03c0.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mwsfdsl_forward_03c0.c */
#include "cri_xpt.h"
extern Uint32 func_0055d7c0();
extern Uint32 func_0055d790();
extern Uint32 LSC_GetStmId();
extern Uint32 LSC_GetStmFname();
extern Uint32 LSC_GetStmStat();
extern Uint32 LSC_GetStmRdSct();

/* Layout read off this unit's retail accesses (offsets from the object base). */
typedef struct MwsfdslForward03c0A0Obj {
	Uint8 pad_00[0x48];
	Uint32 field_48;  /* 0x48 */
} MwsfdslForward03c0A0Obj;

// FUN_005843E8
Uint32 func_005843e8(MwsfdslForward03c0A0Obj *a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return func_0055d7c0(a0->field_48, a1, a2, a3);
}

// FUN_00584730
Uint32 func_00584730(MwsfdslForward03c0A0Obj *a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return func_0055d790(a0->field_48, a1, a2, a3);
}

// FUN_00584748
Uint32 func_00584748(MwsfdslForward03c0A0Obj *a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return LSC_GetStmId(a0->field_48, a1, a2, a3);
}

// FUN_00584760
Uint32 func_00584760(MwsfdslForward03c0A0Obj *a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return LSC_GetStmFname(a0->field_48, a1, a2, a3);
}

// FUN_00584778
Uint32 func_00584778(MwsfdslForward03c0A0Obj *a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return LSC_GetStmStat(a0->field_48, a1, a2, a3);
}

// FUN_00584790
Uint32 func_00584790(MwsfdslForward03c0A0Obj *a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return LSC_GetStmRdSct(a0->field_48, a1, a2, a3);
}
