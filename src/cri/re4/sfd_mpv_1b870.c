/* P4 twin port: src/cri/re4/sfd_mpv_1b870.c -> src/cri/re4/sfd_mpv_1b870.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfd_mpv_1b870.c */
#include "cri_xpt.h"

typedef struct SFD_TAG *SFD;

typedef void *SJ;

extern Sint32 sfmpv_ConcatSub(SFD sfd);
extern void sfmpv_SkipEndcode(SFD sfd, SJ sj);

// FUN_0058FBE0
Sint32 func_0058fbe0(SFD sfd, SJ sj)
{
	if (sfmpv_ConcatSub(sfd) == -1) {
		return -1;
	}
	sfmpv_SkipEndcode(sfd, sj);
	return 0;
}
