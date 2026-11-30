/* P4 twin port: src/cri/re4/acssbadx_be0e8.c -> src/cri/re4/acssbadx_be0e8.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/acssbadx_be0e8.c */
#include "cri_xpt.h"
extern Uint32 D_007c0670[];
extern Uint32 D_007c06a8[];
extern Uint32 D_007c06e0[];
extern void func_00531a10(const void *message);
extern void func_00532768(Uint32 *object);
extern Uint32 aixp_Create(Uint32 source, Uint32 offset, Uint32 size, Uint32 limit);
extern Uint32 aixp_Create3D(Uint32 source, Uint32 size, Uint32 limit);

// FUN_00532458
Uint32 *func_00532458(Uint32 *object, Uint32 size)
{
	if (object == NULL) {
		func_00531a10(D_007c0670);
		return NULL;
	}
	if (size < 16) {
		func_00531a10(D_007c06a8);
		return NULL;
	}
	func_00532768(object);
	return object;
}

/* Layout read off this unit's retail accesses (offsets from the object base). */
typedef struct AcssbadxBe0e8ObjectObj {
	Uint8 pad_00[0x4];
	Uint32 field_04;  /* 0x04 */
	Uint32 field_08;  /* 0x08 */
	Uint32 field_0c;  /* 0x0c */
} AcssbadxBe0e8ObjectObj;

/* Layout read off this unit's retail accesses (offsets from the object base). */
typedef struct AcssbadxBe0e8SourceObj {
	Uint32 field_00;  /* 0x00 */
	Uint32 field_04;  /* 0x04 */
	Uint32 field_08;  /* 0x08 */
} AcssbadxBe0e8SourceObj;

// FUN_005324E8
Uint32 func_005324e8(AcssbadxBe0e8ObjectObj *object, const AcssbadxBe0e8SourceObj *source, Uint32 size, Uint32 limit)
{
	if (source->field_08 != 0) {
		object->field_04 = aixp_Create3D(source->field_04, size, limit - 16);
	} else {
		object->field_04 = aixp_Create(source->field_04, source->field_00, size, limit - 16);
	}
	if (object->field_04 == 0) {
		func_00531a10(D_007c06e0);
		return 0;
	}
	object->field_0c = source->field_04;
	object->field_08 = source->field_00;
	return 1;
}
