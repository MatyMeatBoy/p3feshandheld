/* P4 twin port: src/cri/re4/adx_tlk_6808.c -> src/cri/re4/adx_tlk_6808.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_tlk_6808.c */
#include "adx_t.h"
extern char D_007c2e98[];
extern char D_007c2ec8[];
extern void ADXERR_CallErrFunc1(const char *message);
extern void func_00542f70(void *sjd, void (*callback)(), void *object);
extern void func_00542fa8(void *sjd, void (*callback)(), void *object);

// FUN_0054AB78
void func_0054ab78(ADXT adxt, void (*callback)(), void *object)
{
	if (adxt == NULL) {
		ADXERR_CallErrFunc1(D_007c2e98);
		return;
	}
	func_00542f70(adxt->sjd, callback, object);
}

// FUN_0054AF78
void func_0054af78(ADXT adxt, void (*callback)(), void *object)
{
	if (adxt == NULL) {
		ADXERR_CallErrFunc1(D_007c2ec8);
		return;
	}
	func_00542fa8(adxt->sjd, callback, object);
}
