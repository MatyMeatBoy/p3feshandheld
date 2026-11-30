/* P4 twin port: src/cri/re4/sfd_cre.c -> src/cri/re4/sfd_cre.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfd_cre.c */
#include "cri_xpt.h"
#include "sfd.h"
#include "mps.h"
#include "mpv.h"
#include <string.h>

// FUN_0058AA20
Uint8 *sfcre_SearchDelim(Uint8 *p, Sint32 n, Uint32 code)
{
	while (n >= 4) {
		if (MPS_CheckDelim(p) == code) {
			return p;
		}
		p++;
		n--;
	}
	return NULL;
}

// FUN_0058A740
void sfcre_MpsMuxRate(Uint8 *p, Sint32 n, Sint32 *mux_rate)
{
	MPS mps;
	Sint32 len;
	Sint32 flags;
	MPS_PACKHD packhd;

	mps = MPS_Create();
	if (mps != NULL) {
		MPS_DecHd(mps, p, n, &len, &flags);
		if (flags & 0x10000) {
			MPS_GetPackHd(mps, &packhd);
			MPS_Destroy(mps);
			*mux_rate = packhd.mux_rate;
		}
	}
}

extern void sfcre_AnalyCreInf(Uint8 *data, Sint32 size, SFD_CREINF *inf);

// FUN_0058A3E8
void SFD_AnalyCreInf(void *data, Sint32 size, SFD_CREINF *inf)
{
	Sint32 cs;

	SFLIB_LockCs(&cs);
	sfcre_AnalyCreInf(data, size, inf);
	if (inf->vtrif != NULL || inf->atrif != NULL || inf->packsiz == -1) {
		inf->creatable = 1;
	}
	if (inf->vtrif != NULL || inf->atrif != NULL) {
		inf->avail = 1;
	}
	SFLIB_UnlockCs(&cs);
}
