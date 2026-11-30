/* P4 twin port: src/cri/re4/mwsfdsst.c -> src/cri/re4/mwsfdsst.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mwsfdsst.c */
#include "cri_xpt.h"
#include "sj.h"
#include "mwsfd.h"
extern MWSST_IF *func_005851b0(void);
#define MWSST_CALL(func, args) \
	do { \
		MWSST_IF *ifc = func_005851b0(); \
		MWSST hn = sst->hn; \
		if (ifc != NULL && ifc->func != NULL) { \
			ifc->func args; \
		} \
	} while (0)

extern Bool mwsst_IsValid(MWSST sst);

// FUN_005851D0
Bool mwsst_IsValid(MWSST sst)
{
	if (func_005851b0() == NULL) {
		return FALSE;
	}
	if (sst->used != 1) {
		return FALSE;
	}
	if (sst->hn == NULL) {
		return FALSE;
	}
	return TRUE;
}

// FUN_00584CD8
void mwsst_Stop(MWSST sst)
{
	if (mwsst_IsValid(sst) == TRUE) {
		MWSST_CALL(Stop, (hn));
	}
}

// FUN_00584D30
Sint32 MWSST_GetOutVol(MWSST sst)
{
	Sint32 vol = 0;
	MWSST hn;
	MWSST_IF *ifc;

	if (mwsst_IsValid(sst) != TRUE) {
		return 0;
	}
	ifc = func_005851b0();
	hn = sst->hn;
	if (ifc != NULL && ifc->GetOutVol != NULL) {
		vol = ifc->GetOutVol(hn);
	}
	return vol;
}

// FUN_00584E68
void MWSST_SetOutVol(MWSST sst, Sint32 vol)
{
	if (mwsst_IsValid(sst) == TRUE) {
		MWSST_CALL(SetOutVol, (hn, vol));
	}
}

// FUN_00584E08
void MWSST_Pause(MWSST sst, Sint32 sw)
{
	if (mwsst_IsValid(sst) == TRUE) {
		MWSST_CALL(Pause, (hn, sw));
	}
}

// FUN_00584EC8
Sint32 MWSST_GetStat(MWSST sst)
{
	Sint32 stat = 0;
	MWSST hn;
	MWSST_IF *ifc;

	if (mwsst_IsValid(sst) != TRUE) {
		return 0;
	}
	ifc = func_005851b0();
	hn = sst->hn;
	if (ifc != NULL && ifc->GetStat != NULL) {
		stat = ifc->GetStat(hn);
	}
	return stat;
}

// FUN_00584C80
void MWSST_StartSj(MWSST sst)
{
	if (mwsst_IsValid(sst) == TRUE) {
		MWSST_IF *ifc = func_005851b0();
		MWSST hn = sst->hn;
		SJ sj = sst->sj;
		if (ifc != NULL && ifc->StartSj != NULL) {
			ifc->StartSj(hn, sj);
		}
	}
}
