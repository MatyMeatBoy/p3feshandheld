/* P4 twin port: src/cri/re4/mwsfdset_select_e1e8.c -> src/cri/re4/mwsfdset_select_e1e8.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mwsfdset_select_e1e8.c */
#include "cri_xpt.h"
extern Uint32 func_00599100();

/* Layout read off this unit's retail accesses (offsets from the object base). */
typedef struct MwsfdsetSelectE1e8A0Obj {
	Uint8 pad_00[0x3c];
	Uint32 field_3c;  /* 0x3c */
} MwsfdsetSelectE1e8A0Obj;

/* Layout read off this unit's retail accesses (offsets from the object base). */
typedef struct MwsfdsetSelectE1e8SettingsObj {
	Uint8 pad_00[0x3c];
	Uint32 field_3c;  /* 0x3c */
} MwsfdsetSelectE1e8SettingsObj;

// FUN_00582578
Uint32 func_00582578(MwsfdsetSelectE1e8A0Obj *a0, Uint32 a1)
{
	return func_00599100(a0->field_3c, 0x50, a1);
}

// FUN_00582598
Uint32 func_00582598(MwsfdsetSelectE1e8A0Obj *a0, Uint32 a1)
{
	return func_00599100(a0->field_3c, 0x49, a1);
}

// FUN_005825B8
Uint32 func_005825b8(MwsfdsetSelectE1e8A0Obj *a0, Uint32 a1)
{
	return func_00599100(a0->field_3c, 0x38, a1);
}

// FUN_005825D8
Uint32 func_005825d8(MwsfdsetSelectE1e8A0Obj *a0, Uint32 a1)
{
	return func_00599100(a0->field_3c, 0x39, a1);
}

// FUN_005825F8
Uint32 func_005825f8(MwsfdsetSelectE1e8SettingsObj *settings, Uint32 first, Uint32 second)
{
	func_00599100(settings->field_3c, 0x5d, first);
	return func_00599100(settings->field_3c, 0x5e, second);
}
