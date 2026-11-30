/* P4 twin port: src/cri/re4/mwsfdsl.c -> src/cri/re4/mwsfdsl.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mwsfdsl.c */
#include "cri_xpt.h"
#include <stdio.h>

typedef struct {
	Uint8 pad0[0x30];
	void *sfd;              /* 0x30 */
	Uint8 pad34[8];
	void *sfd_944;          /* 0x3C in P4's 9.44 layout */
	Uint8 pad40[0x74 - 0x40];
	Sint8 linkstm;          /* 0x74 */
	Sint8 linkstm_req;      /* 0x75 */
} MWPLY_OBJ;

#define SFD_GetMvInf func_00599418
extern void func_00599418(void *sfd, void *mvinf);

// FUN_00581660
void MWSFD_GetMvInf(MWPLY_OBJ *mwply, void *mvinf)
{
	if (mwply->sfd_944 != NULL) {
		SFD_GetMvInf(mwply->sfd_944, mvinf);
	}
}
