/* P4 twin port: src/cri/re4/acssbadx_bdda8.c -> src/cri/re4/acssbadx_bdda8.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/acssbadx_bdda8.c */
#include "cri_xpt.h"
extern Uint8 D_007c0560[];
extern Uint8 D_007c0598[];
extern Uint8 D_007c05d0[];
extern void func_00531a10(const void *message);
extern void func_00531d68(Uint32 *object);
extern void func_00532440(Uint32 *object);
extern void func_00532768(Uint32 *object);
extern void func_00533f10(Uint32 *object);
extern void func_00535178(Uint32 *object);
extern void func_005355b8(Uint32 *object);
extern void ADXSTM_SetBufSize(Uint32 *object);
extern Uint32 func_00547bc0(Uint32 source, Uint32 size, Uint32 limit);
extern Uint32 func_00547f30(Uint32 size, Uint32 limit);
extern void func_00548048(Uint32 handle);
extern void func_00552bd0(Uint32 handle);

// FUN_00532118
Uint32 *ACSSBADX_Create(Uint32 *object, Uint32 size)
{
	if (object == NULL) {
		func_00531a10(D_007c0560);
		return NULL;
	}
	if (size < 12) {
		func_00531a10(D_007c0598);
		return NULL;
	}
	func_00532440(object);
	return object;
}

// FUN_00531A90
void func_00531a90(Uint32 *object)
{
	if (object != NULL) {
		func_00531d68(object);
	}
}

// FUN_00532180
void func_00532180(Uint32 *object)
{
	if (object != NULL) {
		func_00532440(object);
	}
}

// FUN_005324C0
void func_005324c0(Uint32 *object)
{
	if (object != NULL) {
		func_00532768(object);
	}
}

// FUN_005327F0
void func_005327f0(Uint32 *object)
{
	if (object != NULL) {
		func_00533f10(object);
	}
}

// FUN_00534A60
void func_00534a60(Uint32 *object)
{
	if (object != NULL) {
		func_00535178(object);
	}
}

// FUN_00535250
void func_00535250(Uint32 *object)
{
	if (object != NULL) {
		func_005355b8(object);
	}
}

// FUN_00586428
void func_00586428(Uint32 *object)
{
	if (object != NULL) {
		ADXSTM_SetBufSize(object);
	}
}

/* Layout read off this unit's retail accesses (offsets from the object base). */
typedef struct AcssbadxBdda8ObjectObj {
	Uint8 pad_00[0x4];
	Uint32 field_04;  /* 0x04 */
	Uint32 field_08;  /* 0x08 */
} AcssbadxBdda8ObjectObj;

/* Layout read off this unit's retail accesses (offsets from the object base). */
typedef struct AcssbadxBdda8SourceObj {
	Uint32 field_00;  /* 0x00 */
	Uint8 pad_04[0x4];
	Uint32 field_08;  /* 0x08 */
} AcssbadxBdda8SourceObj;

// FUN_005321A8
Uint32 ACSSBADX_CreateHndl(AcssbadxBdda8ObjectObj *object, const AcssbadxBdda8SourceObj *source, Uint32 size, Uint32 limit)
{
	if (source->field_08 != 0) {
		object->field_04 = func_00547f30(size, limit - 12);
	} else {
		object->field_04 = func_00547bc0(source->field_00, size, limit - 12);
	}
	if (object->field_04 == 0) {
		func_00531a10(D_007c05d0);
		return 0;
	}
	object->field_08 = source->field_00;
	return 1;
}

// FUN_00532230
void func_00532230(AcssbadxBdda8ObjectObj *object)
{
	if (object->field_04 != 0) {
		func_00548048(object->field_04);
		object->field_04 = 0;
	}
}

// FUN_00532580
void func_00532580(AcssbadxBdda8ObjectObj *object)
{
	if (object->field_04 != 0) {
		func_00552bd0(object->field_04);
		object->field_04 = 0;
	}
}
