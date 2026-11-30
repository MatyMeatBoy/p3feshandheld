/* P4 twin port: src/cri/re4/mwsfdcre.c -> src/cri/re4/mwsfdcre.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mwsfdcre.c */
#include "cri_xpt.h"
#include "sfd.h"
#include "lsc.h"
#include "mwsfd.h"
#include <string.h>
extern Sint32 MWSFSFX_CalcHnWorkSiz(Sint32 width, Sint32 height);
extern Bool MWSFTAG_IsUseAinfSj(MWSFD_CRPRM *prm);
#define MWSFD_AINFSJ_BSIZE 0x20000

// FUN_0057D960
Sint32 mwsfcre_ChkMallocFn(MWSFD_CRPRM *cprm)
{
	MWSFD_LIBWORK *lw = MWSFLIB_GetLibWorkPtr();
	Sint32 ret = 0;

	if (cprm->work == NULL) {
		if (lw->malloc_fn == NULL) {
			ret = -1;
		}
		if (lw->free_fn == NULL) {
			ret = -1;
		}
	}
	return ret;
}

// FUN_0057C628
Sint32 mwsfcre_CalcWorkSfx(MWSFD_CRPRM *cprm)
{
	Sint32 size = MWSFSFX_CalcHnWorkSiz(cprm->max_width, cprm->max_height);

	if (MWSFTAG_IsUseAinfSj(cprm) == TRUE) {
		size += MWSFD_AINFSJ_BSIZE;
	}
	return size;
}
