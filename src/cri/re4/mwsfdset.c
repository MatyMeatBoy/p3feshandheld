/* P4 twin port: src/cri/re4/mwsfdset.c -> src/cri/re4/mwsfdset.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mwsfdset.c */
#include "mwsfd.h"
#include "sfd.h"
#include "lsc.h"

// FUN_005847D0
void MWSFLSC_SetFlowLimit(MWPLY_OBJ *mwply, Sint32 nsct)
{
	if (mwply->lsc != NULL) {
		LSC_SetFlowLimit(mwply->lsc, nsct);
	}
}
