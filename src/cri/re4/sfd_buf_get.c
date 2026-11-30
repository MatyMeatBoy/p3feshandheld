/* P4 twin port: src/cri/re4/sfd_buf_get.c -> src/cri/re4/sfd_buf_get.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfd_buf_get.c */
#include "cri_xpt.h"
#include "sfd.h"
extern Sint32 func_00589030(SFD sfd, Sint32 n, SFBUF_RINF *inf, Sint32 mode);
extern Sint32 func_00589108(SFD sfd, Sint32 n, SFBUF_RINF *inf, Sint32 mode);

// FUN_00589018
Sint32 func_00589018(SFD sfd, Sint32 n, SFBUF_RINF *inf)
{
	return func_00589030(sfd, n, inf, 1);
}

// FUN_005890F0
Sint32 func_005890f0(SFD sfd, Sint32 n, SFBUF_RINF *inf)
{
	return func_00589108(sfd, n, inf, 1);
}
