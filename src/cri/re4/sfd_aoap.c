/* P4 twin port: src/cri/re4/sfd_aoap.c -> src/cri/re4/sfd_aoap.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfd_aoap.c */
#include "cri_xpt.h"
#include "sfd.h"
#define SFAOAP_TR 7
#define SFAOAP_COND 6

// FUN_00588360
void SFAOAP_SetSpeed(SFD sfd, Sint32 speed)
{
	SFAOAP *aoap;

	if (SFSET_GetCond(sfd, SFAOAP_COND) != 0) {
		aoap = sfd->tr[SFAOAP_TR].hn;
		if (aoap->SetSpeed != NULL) {
			aoap->SetSpeed(sfd, speed);
		}
	}
}

// FUN_005882F0
Sint32 SFD_GetOutVol(SFD sfd)
{
	SFAOAP *aoap;

	if (SFLIB_CheckHn(sfd) != 0) {
		SFLIB_SetErr(NULL, 0xFF0001A4);
		return 0;
	}
	if (SFSET_GetCond(sfd, SFAOAP_COND) == 0) {
		return 0;
	}
	aoap = sfd->tr[SFAOAP_TR].hn;
	return aoap->GetOutVol(sfd);
}

// FUN_005881F8
Sint32 SFD_GetOutPan(SFD sfd, Sint32 ch)
{
	SFAOAP *aoap;

	if (SFLIB_CheckHn(sfd) != 0) {
		SFLIB_SetErr(NULL, 0xFF0001A2);
		return 0;
	}
	if (SFSET_GetCond(sfd, SFAOAP_COND) == 0) {
		return 0;
	}
	aoap = sfd->tr[SFAOAP_TR].hn;
	return aoap->GetOutPan(sfd, ch);
}
