/* P4 twin port: src/cri/re4/adx_baif.c -> src/cri/re4/adx_baif.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_baif.c */
#include "cri_xpt.h"
#include "adx_b.h"
#include <string.h>
void ADXB_ExecOneAiff8(ADXB adxb);
void ADXB_ExecOneAiff16(ADXB adxb);

// FUN_005369E8
void ADXB_ExecOneAiff(ADXB adxb)
{
	if (adxb->x9c == 1) {
		ADXB_ExecOneAiff8(adxb);
	} else {
		ADXB_ExecOneAiff16(adxb);
	}
}
