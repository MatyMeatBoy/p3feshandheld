/* P4 twin port: src/cri/re4/adx_errs.c -> src/cri/re4/adx_errs.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_errs.c */
#include "cri_xpt.h"
#include <string.h>
extern void SVM_CallErr(Char8 *fmt, ...);
extern void (*adxerr_func)(void *obj, Char8 *msg);
extern void *adxerr_obj;
static Char8 adxerr_msg[256];

extern void adxerr_itoa(Sint32 val, Char8 *str, Sint32 len);

// FUN_0053AFD8
void ADXERR_ItoA2(Sint32 a, Sint32 b, Char8 *str, Sint32 len)
{
	adxerr_itoa(a, str, len);
	strncat(str, " ", len - strlen(str) - 1);
	adxerr_itoa(b, str + strlen(str), 4 - strlen(str));
}

// FUN_0053AE60
void ADXERR_CallErrFunc2(Char8 *msg1, Char8 *msg2)
{
	strncpy(adxerr_msg, msg1, 255);
	strncat(adxerr_msg, msg2, 255);
	if (adxerr_func != NULL) {
		adxerr_func(adxerr_obj, adxerr_msg);
	}
	SVM_CallErr(adxerr_msg);
}

// FUN_0053AE08
void ADXERR_CallErrFunc1(Char8 *msg)
{
	strncpy(adxerr_msg, msg, 255);
	if (adxerr_func != NULL) {
		adxerr_func(adxerr_obj, adxerr_msg);
	}
	SVM_CallErr(adxerr_msg);
}
