/* P4 twin port: src/cri/re4/ps2_rna_buffer_c9e0.c -> src/cri/re4/ps2_rna_buffer_c9e0.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/ps2_rna_buffer_c9e0.c */
#include "cri_xpt.h"
extern Sint32 DAT_007a93f0;
extern Sint32 DAT_007a93f8;
extern void *DAT_007a9424;

// FUN_00560D50
void func_00560d50(void *buffer)
{
	if (DAT_007a93f8 != 1 || DAT_007a93f0 > 0) {
		DAT_007a9424 = buffer;
	}
}

// FUN_00560D80
void *func_00560d80(void)
{
	if (DAT_007a93f8 == 1 && DAT_007a93f0 <= 0) {
		return NULL;
	}
	return DAT_007a9424;
}
