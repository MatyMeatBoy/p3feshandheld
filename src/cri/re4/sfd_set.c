/* P4 twin port: src/cri/re4/sfd_set.c -> src/cri/re4/sfd_set.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfd_set.c */
#include "cri_xpt.h"
#include "sfd.h"

// FUN_005994F0
Sint32 SFD_GetPlyInf(SFD sfd, SFD_PLYINF *inf)
{
	if (SFLIB_CheckHn(sfd) != 0) {
		return SFLIB_SetErr(NULL, 0xFF000119);
	}
	*inf = sfd->plyinf;
	return 0;
}

extern Sint32 SFSET_GetCond(SFD sfd, Sint32 id);

// FUN_00599368
Sint32 SFD_GetCond(SFD sfd, Sint32 id, Sint32 *val)
{
	if (sfd == NULL) {
		*val = SFLIB_libwork.cond[id];
	} else {
		if (SFLIB_CheckHn(sfd) != 0) {
			return SFLIB_SetErr(NULL, 0xFF000113);
		}
		*val = SFSET_GetCond(sfd, id);
	}
	return 0;
}

extern Sint32 sfset_IsSettable(SFD sfd, Sint32 id, Sint32 val);

// FUN_00599240
void SFSET_SetCond(SFD sfd, Sint32 id, Sint32 val)
{
	if (sfset_IsSettable(sfd, id, val)) {
		sfd->cond[id] = val;
	}
}

// FUN_00599290
void sfset_SetCondDef(SFD sfd, Sint32 id, Sint32 val)
{
	if (sfset_IsSettable(sfd, id, val)) {
		sfd->cond_def[id] = val;
	}
}

// FUN_005990C0
Sint32 SFD_GetHnStat(SFD sfd)
{
	if (SFLIB_CheckHn(sfd) != 0) {
		SFLIB_SetErr(NULL, 0xFF000111);
	}
	return sfd->stat;
}
