/* P4 twin port: src/cri/re4/adx_bau.c -> src/cri/re4/adx_bau.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_bau.c */
#include "cri_xpt.h"
#include "adx_b.h"
#include <string.h>

// FUN_00536D28
Sint32 ADXB_CheckAu(Uint8 *buf)
{
	if (memcmp(buf, ".snd", 4) == 0 || memcmp(buf, ".sd", 4) == 0) {
		return 1;
	}
	return 0;
}
