/* P4 twin port: src/cri/re4/sfd_buf.c -> src/cri/re4/sfd_buf.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfd_buf.c */
#include "cri_xpt.h"
#include "sj.h"
#include "sfd.h"
extern Sint32 SJRBF_GetFlowCnt(SJ sj, Sint32 id, Sint32 dir);
extern Sint32 SJMEM_GetBufSize(SJ sj);
extern SJ func_00561970(void *buf, Sint32 bsize);
extern const SJUUID *sfbuf_sjmem_uuid;
extern const SJUUID *sfbuf_sjrbf_uuid;

extern Bool sfbuf_IsSjmem(SJ sj);

extern Bool sfbuf_IsSjrbf(SJ sj);

// FUN_00589EC8
Bool sfbuf_IsSjrbf(SJ sj)
{
	if (SJ_GetUuid(sj) == sfbuf_sjrbf_uuid) {
		return 1;
	}
	return 0;
}

// FUN_00589F00
Bool sfbuf_IsSjmem(SJ sj)
{
	if (SJ_GetUuid(sj) == sfbuf_sjrbf_uuid) {
		return 1;
	}
	return 0;
}

// FUN_00589D80
void SFBUF_GetFlowCnt(SJ sj, Sint32 *wcnt, Sint32 *rcnt)
{
	if (sfbuf_IsSjrbf(sj)) {
		*wcnt = SJRBF_GetFlowCnt(sj, 1, 1);
		*rcnt = SJRBF_GetFlowCnt(sj, 0, 1);
	} else if (sfbuf_IsSjmem(sj)) {
		*wcnt = SJMEM_GetBufSize(sj);
		*rcnt = *wcnt - SJ_GetNumData(sj, 1);
	} else {
		*wcnt = 0;
		*rcnt = 0;
	}
}

// FUN_00589E38
void SFBUF_Init(void *work)
{
	Uint8 dmy[8];
	SJ sj;

	sj = SJRBF_Create(dmy, 8, 0);
	sfbuf_sjrbf_uuid = SJ_GetUuid(sj);
	SJ_Destroy(sj);
	sj = func_00561970(dmy, 8);
	sfbuf_sjmem_uuid = SJ_GetUuid(sj);
	SJ_Destroy(sj);
}
