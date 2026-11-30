/* P4 twin port: src/cri/re4/pl2enc.c -> src/cri/re4/pl2enc.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/pl2enc.c */
#include "cri_xpt.h"
extern void (*pl2enc_err_func)(void *obj, Char8 *msg);
extern void *pl2enc_err_obj;

// FUN_0055EB08
void pl2enc_err(Char8 *msg)
{
	if (pl2enc_err_func != NULL) {
		pl2enc_err_func(pl2enc_err_obj, msg);
	}
}
