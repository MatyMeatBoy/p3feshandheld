/* P4 twin port: src/cri/re4/muldiv.c -> src/cri/re4/muldiv.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/muldiv.c */
#include "cri_xpt.h"

// FUN_0057BAF0
Sint32 UTY_MulDiv(Sint32 a, Sint32 b, Sint32 c)
{
	if (c == 0) {
		if ((a ^ b) >= 0) {
			return 0x7FFFFFFF;
		}
		return (Sint32)0x80000000;
	}
	return (Sint32)(((Sint64)a * (Sint64)b) / c);
}
