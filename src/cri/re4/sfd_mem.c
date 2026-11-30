/* P4 twin port: src/cri/re4/sfd_mem.c -> src/cri/re4/sfd_mem.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfd_mem.c */
#include "cri_xpt.h"

typedef struct {
	Uint8 pad[0x1F44];
	void *sfbuf;
} SFD_OBJ;

#define SFBUF_SetPrepFlg func_00589cb0

// FUN_0058C140
Sint32 SFMEM_ExecServer(SFD_OBJ *sfd)
{
	SFBUF_SetPrepFlg(sfd, sfd->sfbuf, 1);
	return 0;
}
