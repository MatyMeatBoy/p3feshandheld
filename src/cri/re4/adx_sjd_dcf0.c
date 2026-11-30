/* P4 twin port: src/cri/re4/adx_sjd_dcf0.c -> src/cri/re4/adx_sjd_dcf0.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_sjd_dcf0.c */
#include "cri_xpt.h"
extern void ADXB_SetAhxDecSmpl(void *adxb, Sint32 nsmpl);
extern void ADXB_SetAc3DecSmpl(void *adxb, Sint32 nsmpl);
extern void ADXB_AhxTermSupply(void *adxb);
extern void func_00535e28(void *adxb);

/* Layout read off this unit's retail accesses (offsets from the object base). */
typedef struct AdxSjdDcf0SjdObj {
	Uint8 pad_00[0x4];
	void * field_04;  /* 0x04 */
	Uint8 pad_08[0x30];
	Sint32 field_38;  /* 0x38 */
} AdxSjdDcf0SjdObj;

// FUN_00542060
void ADXSJD_SetMaxDecSmpl(AdxSjdDcf0SjdObj *sjd, Sint32 nsmpl)
{
	sjd->field_38 = nsmpl;
	ADXB_SetAhxDecSmpl(sjd->field_04, nsmpl);
	ADXB_SetAc3DecSmpl(sjd->field_04, nsmpl);
}

// FUN_005420A0
void ADXSJD_TermSupply(AdxSjdDcf0SjdObj *sjd)
{
	ADXB_AhxTermSupply(sjd->field_04);
	func_00535e28(sjd->field_04);
}
