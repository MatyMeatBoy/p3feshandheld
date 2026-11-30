/* P4 twin port: src/cri/re4/mps_lib.c -> src/cri/re4/mps_lib.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mps_lib.c */
#include "cri_xpt.h"
#include "mps.h"
static MPS mpslib_hn_last;

// FUN_00577DB0
Sint32 MPSLIB_CheckHn(MPS mps)
{
	mpslib_hn_last = mps;
	if (mps == NULL) {
		return -1;
	}
	if (mps->used == MPS_HN_FREE) {
		return -1;
	}
	return 0;
}
