/* P4 twin port: src/cri/re4/sfd_buf_pair_59c0.c -> src/cri/re4/sfd_buf_pair_59c0.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfd_buf_pair_59c0.c */
#include "cri_xpt.h"
extern Uint32 func_00589018();
extern Uint32 SFBUF_RingGetWrite();

// FUN_00589D30
Uint32 SFBUF_RingGetDataSiz(Uint32 a0, Uint32 a1)
{
	Uint32 parts[8];

	func_00589018(a0, a1, parts);
	return parts[1] + parts[3];
}

// FUN_00589D58
Uint32 func_00589d58(Uint32 a0, Uint32 a1)
{
	Uint32 parts[8];

	SFBUF_RingGetWrite(a0, a1, parts);
	return parts[1] + parts[3];
}
