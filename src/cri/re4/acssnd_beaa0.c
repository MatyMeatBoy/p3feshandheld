/* P4 twin port: src/cri/re4/acssnd_beaa0.c -> src/cri/re4/acssnd_beaa0.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/acssnd_beaa0.c */
#include "cri_xpt.h"
extern Char8 D_007c0960[];
extern Char8 D_007c0998[];
extern Char8 D_007c09c8[];
extern Char8 D_007c09f8[];
extern void func_00531a10(const void *message);
extern void *strncpy(void *destination, const void *source, Uint32 length);
extern void ACSSND_Start(Uint32 *object, Uint32 *request);

// FUN_00532E10
void ACSSND_StartFname(Uint32 *object, const void *filename)
{
	if (object[0x50 / 4] == 0) {
		func_00531a10(D_007c0960);
		return;
	}
	object[0x30 / 4] = 0;
	strncpy((void *)object[0x34 / 4], filename, 0x100);
	ACSSND_Start(object, object + 0x30 / 4);
}

// FUN_00532E70
void ACSSND_StartAfs(Uint32 *object, Uint32 archive, Uint32 index)
{
	if (object[0x50 / 4] == 0) {
		func_00531a10(D_007c0998);
		return;
	}
	object[0x38 / 4] = archive;
	object[0x3c / 4] = index;
	object[0x30 / 4] = 1;
	ACSSND_Start(object, object + 0x30 / 4);
}

// FUN_00532EC0
void ACSSND_StartMem(Uint32 *object, Uint32 memory, Uint32 size)
{
	if (object[0x50 / 4] == 0) {
		func_00531a10(D_007c09c8);
		return;
	}
	object[0x40 / 4] = memory;
	object[0x44 / 4] = size;
	object[0x30 / 4] = 2;
	ACSSND_Start(object, object + 0x30 / 4);
}

// FUN_00532F10
void ACSSND_StartMemIdx(Uint32 *object, Uint32 memory, Uint32 index)
{
	if (object[0x50 / 4] == 0) {
		func_00531a10(D_007c09f8);
		return;
	}
	object[0x48 / 4] = memory;
	object[0x4c / 4] = index;
	object[0x30 / 4] = 3;
	ACSSND_Start(object, object + 0x30 / 4);
}
