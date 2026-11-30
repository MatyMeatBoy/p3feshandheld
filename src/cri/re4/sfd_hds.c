/* P4 twin port: src/cri/re4/sfd_hds.c -> src/cri/re4/sfd_hds.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfd_hds.c */
#include "cri_xpt.h"
#include "sfd.h"
#include "sfh.h"
#define SFHDS_SFH_NUM 0x20
#define SFHDS_SFH_WORK_SIZE 0x204
static Uint8 sfhds_sfhlib_work[SFHDS_SFH_WORK_SIZE];

extern void sfhds_DoProcessHdr(SFH sfh, SFHDS_FHD *fhd);

// FUN_0058B560
void SFHDS_ProcessHdr(SFHDS_FHD *fhd)
{
	SFH sfh;

	sfh = SFH_Create(fhd->raw, fhd->rawsiz);
	if (sfh != NULL) {
		sfhds_DoProcessHdr(sfh, fhd);
		SFH_Destroy(sfh);
	}
}

// FUN_0058B278
Bool SFHDS_IsSfdHeader(void *data, Sint32 size)
{
	SFH sfh;
	Sint32 flag;

	sfh = SFH_Create(data, size);
	if (sfh == NULL) {
		return 0;
	}
	if (SFH_IsSfdHeader(sfh, &flag) == 0) {
		flag = 0;
	}
	SFH_Destroy(sfh);
	return flag;
}

// FUN_0058B248
Sint32 sfhds_GetStartCode(Uint8 *p)
{
	Sint32 code;

	code = (p[0] << 8) | p[1];
	code <<= 8;
	code |= p[2];
	code <<= 8;
	code |= p[3];
	return code;
}

// FUN_0058B108
void SFHDS_Init(void)
{
	SFH_Init(SFHDS_SFH_NUM, sfhds_sfhlib_work);
}
