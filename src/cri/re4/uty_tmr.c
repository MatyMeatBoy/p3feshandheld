/* P4 twin port: src/cri/re4/uty_tmr.c -> src/cri/re4/uty_tmr.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/uty_tmr.c */
#include "cri_xpt.h"
static Sint64 utytmr_unit;

// FUN_005A1B80
Sint64 UTY_GetTmrUnit(void)
{
	return utytmr_unit;
}
