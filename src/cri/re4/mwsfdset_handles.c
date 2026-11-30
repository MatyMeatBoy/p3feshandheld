/* P4 twin port: src/cri/re4/mwsfdset_handles.c -> src/cri/re4/mwsfdset_handles.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mwsfdset_handles.c */
#include "cri_xpt.h"
extern Uint32 func_00586308();

/* Layout read off this unit's retail accesses (offsets from the object base). */
typedef struct MwsfdsetHandlesA0Obj {
	Uint8 pad_00[0x40];
	Uint32 field_40;  /* 0x40 */
} MwsfdsetHandlesA0Obj;

// FUN_00581748
Uint32 func_00581748(MwsfdsetHandlesA0Obj *a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return func_00586308(a0->field_40, a1, a2, a3);
}
