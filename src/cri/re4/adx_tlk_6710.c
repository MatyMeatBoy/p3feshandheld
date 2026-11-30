/* P4 twin port: src/cri/re4/adx_tlk_6710.c -> src/cri/re4/adx_tlk_6710.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_tlk_6710.c */
#include "adx_t.h"
extern char D_007c2e38[];
extern char D_007c2e68[];
extern void ADXERR_CallErrFunc1(const char *message);
extern Sint32 ADXSJD_GetDecNumSmpl(void *sjd);
extern Sint32 func_00542f60(void *sjd);

// FUN_0054AA80
Sint32 func_0054aa80(ADXT adxt)
{
	if (adxt == NULL) {
		ADXERR_CallErrFunc1(D_007c2e38);
		return -1;
	}
	return ADXSJD_GetDecNumSmpl(adxt->sjd);
}

// FUN_0054AAF0
Sint32 func_0054aaf0(ADXT adxt)
{
	if (adxt == NULL) {
		ADXERR_CallErrFunc1(D_007c2e68);
		return -1;
	}
	return func_00542f60(adxt->sjd);
}
