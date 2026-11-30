/* P4 twin port: src/cri/re4/acssbadx_get_decoder.c -> src/cri/re4/acssbadx_get_decoder.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/acssbadx_get_decoder.c */
#include "cri_xpt.h"
extern Uint32 D_007c0520[];

/* Layout read off this unit's retail accesses (offsets from the object base). */
typedef struct AcssbadxGetDecoderObjectObj {
	Uint32 field_00;  /* 0x00 */
	Uint32 field_04;  /* 0x04 */
	Uint32 field_08;  /* 0x08 */
} AcssbadxGetDecoderObjectObj;

// FUN_00532440
void func_00532440(AcssbadxGetDecoderObjectObj *object)
{
	object->field_08 = 0;
	object->field_04 = 0;
	object->field_00 = (Uint32)D_007c0520;
}
