/* P4 twin port: src/cri/re4/acssbadx_be010.c -> src/cri/re4/acssbadx_be010.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/acssbadx_be010.c */
#include "cri_xpt.h"
extern Uint32 func_00549480();
extern Uint32 func_00549530();

/* Layout read off this unit's retail accesses (offsets from the object base). */
typedef struct AcssbadxBe010ObjectObj {
	Uint8 pad_00[0x4];
	Uint32 field_04;  /* 0x04 */
} AcssbadxBe010ObjectObj;

// FUN_005323C0
void func_005323c0(AcssbadxBe010ObjectObj *object, Uint32 flag, Sint32 value)
{
	if (flag == 0) {
		func_00549480(object->field_04, value);
	}
}

// FUN_005323F0
Uint32 func_005323f0(AcssbadxBe010ObjectObj *object, Uint32 flag)
{
	if (flag == 0) {
		return func_00549530(object->field_04);
	}
	return 0;
}
