/* P4 twin port: src/cri/re4/acssnd_be380.c -> src/cri/re4/acssnd_be380.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/acssnd_be380.c */
#include "cri_xpt.h"
extern Uint32 func_00553230(Uint32 handle, Uint32 channel);
extern Uint32 func_00549530(Uint32 handle);
extern Uint32 func_005540e8(Uint32 handle, Sint32 channel, Sint32 gain);

/* Layout read off this unit's retail accesses (offsets from the object base). */
typedef struct AcssndBe380ObjectObj {
	Uint8 pad_00[0x4];
	Uint32 field_04;  /* 0x04 */
} AcssndBe380ObjectObj;

// FUN_005326F0
Uint32 func_005326f0(AcssndBe380ObjectObj *object)
{
	return func_00549530(func_00553230(object->field_04, 0));
}

// FUN_00532718
Uint32 func_00532718(AcssndBe380ObjectObj *object, Sint32 channel, Sint32 gain)
{
	if (gain < -960) {
		gain = -960;
	}
	return func_005540e8(object->field_04, channel, gain);
}
