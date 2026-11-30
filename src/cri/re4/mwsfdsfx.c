/* P4 twin port: src/cri/re4/mwsfdsfx.c -> src/cri/re4/mwsfdsfx.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mwsfdsfx.c */
#include "mwsfd.h"
#include "sfd.h"
#include <string.h>
Sint32 SFD_SetUsrSj(SFD sfd, Sint32 chno, void *sj, void *prm);
void SFX_Init(void);
void SFX_SetErrFn(void (*fn)(void *obj, const Char8 *msg), void *obj);

extern Bool mwsftag_IsNoAinf(MWPLY mwply);

// FUN_005834A0
Sint32 MWSFTAG_SetAinfSj(MWPLY mwply)
{
	if (mwsftag_IsNoAinf(mwply) == TRUE) {
		return 0;
	}
	if (mwply->ainf_sj == NULL) {
		return 0;
	}
	return (SFD_SetUsrSj(mwply->sfd, 2, mwply->ainf_sj, NULL) != 0) ? -1 : 0;
}

extern void mwsfsfx_SfxErrCbFn(void *obj, const Char8 *msg);

// FUN_00582798
void MWSFSFX_Init(void)
{
	SFX_Init();
	SFX_SetErrFn(mwsfsfx_SfxErrCbFn, NULL);
}
