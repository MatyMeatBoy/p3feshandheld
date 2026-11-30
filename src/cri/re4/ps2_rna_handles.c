/* P4 twin port: src/cri/re4/ps2_rna_handles.c -> src/cri/re4/ps2_rna_handles.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/ps2_rna_handles.c */
#include "cri_xpt.h"
extern Uint32 func_0055ed88();
extern Uint32 func_0055f1c8();
extern Uint32 func_0055f2c8();

/* Layout read off this unit's retail accesses (offsets from the object base). */
typedef struct Ps2RnaHandlesA0Obj {
	Uint8 pad_00[0xe8];
	Uint32 field_e8;  /* 0xe8 */
} Ps2RnaHandlesA0Obj;

// FUN_0055F608
Uint32 func_0055f608(Ps2RnaHandlesA0Obj *a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return func_0055ed88(a0->field_e8, a1, a2, a3);
}

// FUN_0055F640
Uint32 func_0055f640(Ps2RnaHandlesA0Obj *a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return func_0055f1c8(a0->field_e8, a1, a2, a3);
}

// FUN_0055F658
Uint32 func_0055f658(Ps2RnaHandlesA0Obj *a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return func_0055f2c8(a0->field_e8, a1, a2, a3);
}
