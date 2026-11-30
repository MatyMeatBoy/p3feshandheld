/* P4 twin port: src/cri/re4/sud_lib.c -> src/cri/re4/sud_lib.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sud_lib.c */
#include "cri_xpt.h"
#include <string.h>
#include <stdio.h>

// FUN_005A1380
Bool SUD_AnalyTypeCcs(Uint8 *dat, Sint32 size)
{
	if (dat == NULL || size < 0) {
		return FALSE;
	}
	return strncmp((Char8 *)dat + 0x13, "C", 1) == 0;
}

// FUN_005A1340
Bool SUD_AnalyTypeDivField(Uint8 *dat, Sint32 size)
{
	if (dat == NULL || size < 0) {
		return FALSE;
	}
	return strncmp((Char8 *)dat + 0x12, "D", 1) == 0;
}
