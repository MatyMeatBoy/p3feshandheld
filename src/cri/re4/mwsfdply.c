/* P4 twin port: src/cri/re4/mwsfdply.c -> src/cri/re4/mwsfdply.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mwsfdply.c */
#include "cri_xpt.h"
#include "mwsfd.h"
#include <string.h>
#include <stdio.h>
extern Sint32 MWSTM_GetStat(void *stm);
extern Sint32 SFD_TermSupply(void *sfd);
extern Sint32 SFD_Start(void *sfd);
extern void MWSFD_SetFlowLimit(MWPLY mwply, Sint32 min_nsct, Sint32 max_nsct);

// FUN_00580958
void mwPlyChkSupply(MWPLY mwply)
{
	void *sfd = mwply->sfd;

	if (mwply->stm != NULL) {
		if (MWSTM_GetStat(mwply->stm) == 3) {
			SFD_TermSupply(sfd);
		}
	}
}

// FUN_00580900
void MWSFPLY_SetFlowLimit(MWPLY mwply)
{
	Sint32 n = mwply->flow_nsct;

	MWSFD_SetFlowLimit(mwply, (Sint32)(0.8 * n), n);
}

// FUN_00580130
Sint32 mwPlySfdStart(MWPLY mwply)
{
	if (SFD_Start(mwply->sfd) != 0) {
		MWSFLIB_SetErrCode(-0x133);
		MWSFSVM_Error("E20010703G mwPlySfdStart: ");
		return -0x133;
	}
	return 0;
}
