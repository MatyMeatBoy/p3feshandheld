/* P4 twin port: src/cri/re4/sfd_trn.c -> src/cri/re4/sfd_trn.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfd_trn.c */
#include "cri_xpt.h"
#include "sfd.h"

extern Sint32 sftrn_CallInit(SFD_TR_IF **p, Sint32 ret);

// FUN_0059B4F0
Sint32 SFTRN_Init(SFTRN_TRIF_TBL *dst, SFTRN_TRIF_TBL *src)
{
	Sint32 ret;

	ret = 0;
	*dst = *src;
	ret = sftrn_CallInit(src->tbl, ret);
	return ret;
}
