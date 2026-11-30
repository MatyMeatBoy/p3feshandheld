/* P4 twin port: src/cri/re4/sfd_mpv.c -> src/cri/re4/sfd_mpv.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfd_mpv.c */
#include "cri_xpt.h"
#include "sfd.h"
#include "mpv.h"
#include <string.h>
#define SFMPV_TR 2
#define SFMPV_WK(sfd) ((SFMPV_WORK *)(sfd)->tr[SFMPV_TR].hn)
#define SFMPV_BUFIN(sfd) ((sfd)->tr[SFMPV_TR].bufin)
#define SFMPV_DLM_END 0x80
extern Sint32 SFBUF_GetRingBufSiz(SFD sfd, Sint32 n);
extern Sint32 SFBUF_RingGetDataSiz(SFD sfd, Sint32 n);
extern Sint32 MPV_SetCond(MPV mpv, Sint32 id, Sint32 val);
extern Sint32 MPV_GetCond(MPV mpv, Sint32 id, Sint32 *val);
static inline Sint32 sfmpv_SetPicUsrBuf(SFD sfd, void *buf, Sint32 num, Sint32 siz);
static inline void sfmpv_AddRtot(SFD sfd, Sint32 nbyte);

// FUN_0058E530
Sint32 SFD_SetMpvCond(SFD sfd, Sint32 id, Sint32 val)
{
	MPV hn;

	if (sfd == NULL) {
		hn = NULL;
	} else {
		if (SFLIB_CheckHn(sfd) != 0) {
			return SFLIB_SetErr(NULL, 0xFF000181);
		}
		hn = SFMPV_WK(sfd)->mpv;
	}
	if (id == 5) {
		val = 0;
	}
	if (MPV_SetCond(hn, id, val) != 0) {
		return SFLIB_SetErr(sfd, 0xFF000F12);
	}
	return 0;
}

// FUN_0058E5E8
Sint32 SFMPV_SaveCond(SFD sfd, Sint32 *tbl, Sint32 size)
{
	MPV hn = SFMPV_WK(sfd)->mpv;
	Sint32 i;
	Sint32 n;

	if (hn == NULL) {
		return 0;
	}
	n = ((Uint32)size / sizeof(Sint32) > 16) ? 16 : (Uint32)size / sizeof(Sint32);
	for (i = 0; i < n; i++) {
		MPV_GetCond(hn, i, &tbl[i]);
	}
	return n;
}

// FUN_0058E670
void SFMPV_RestoreCond(SFD sfd, Sint32 *tbl, Sint32 n)
{
	MPV hn = SFMPV_WK(sfd)->mpv;
	Sint32 i;

	if (hn == NULL) {
		return;
	}
	for (i = 0; i < n; i++) {
		MPV_SetCond(hn, i, tbl[i]);
	}
}

// FUN_0058E800
Sint32 SFD_SetPicUsrBuf(SFD sfd, void *buf, Sint32 num, Sint32 siz)
{
	if (SFLIB_CheckHn(sfd) != 0) {
		return SFLIB_SetErr(NULL, 0xFF000185);
	}
	return sfmpv_SetPicUsrBuf(sfd, buf, num, siz);
}

// FUN_0058F4C0
inline Sint32 sfmpv_ChkRingSpace(SFD sfd)
{
	Sint32 n = SFMPV_BUFIN(sfd);

	if (SFBUF_GetRingBufSiz(sfd, n) - SFBUF_RingGetDataSiz(sfd, n) < sfd->prm.unit) {
		return SFLIB_SetErr(sfd, 0xFF000F1C);
	}
	return 0;
}

// FUN_0058FE08
inline void sfmpv_SkipEndcode(SFD sfd, SJ sj)
{
	SJCK ck;

	for (;;) {
		SJ_GetChunk(sj, 1, 4, &ck);
		if (ck.len != 4) {
			break;
		}
		if (MPV_CheckDelim(ck.data) != SFMPV_DLM_END) {
			break;
		}
		SJ_PutChunk(sj, 0, &ck);
		sfmpv_AddRtot(sfd, 4);
	}
	SJ_UngetChunk(sj, 1, &ck);
}
