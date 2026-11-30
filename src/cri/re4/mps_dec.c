/* P4 twin port: src/cri/re4/mps_dec.c -> src/cri/re4/mps_dec.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mps_dec.c */
#include "cri_xpt.h"
#include "mps.h"

// FUN_00575AA0
Sint32 MPS_DecHd(MPS mps, Uint8 *adr, Sint32 len, Sint32 *used, Sint32 *flags)
{
	*used = 0;
	*flags = 0;
	if (MPSLIB_CheckHn(mps) != 0) {
		return MPSLIB_SetErr(NULL, 0xFF020301);
	}
	return mps->dechd_func(mps, adr, len, used, flags);
}

// FUN_00575A50
void MPS_SetPesFn(MPS mps, void *fn, void *obj)
{
	if (MPSLIB_CheckHn(mps) == 0) {
		mps->pesfn = fn;
		mps->pesobj = obj;
	}
}

// FUN_00575A00
void MPS_SetPsMapFn(MPS mps, void *fn, void *obj)
{
	if (MPSLIB_CheckHn(mps) == 0) {
		mps->psmapfn = fn;
		mps->psmapobj = obj;
	}
}

// FUN_005759B0
void MPS_SetSystemFn(MPS mps, void *fn, void *obj)
{
	if (MPSLIB_CheckHn(mps) == 0) {
		mps->sysfn = fn;
		mps->sysobj = obj;
	}
}
