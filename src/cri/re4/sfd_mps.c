/* P4 twin port: src/cri/re4/sfd_mps.c -> src/cri/re4/sfd_mps.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfd_mps.c */
#include "cri_xpt.h"
#include "sfd.h"
#include "mps.h"
#include "sj.h"
extern void MEM_Copy(void *dst, const void *src, Uint32 nbytes);
extern Sint32 SFPTS_IsPtsQueFull(SFD sfd, Sint32 strm);
extern Sint32 SFPTS_WritePtsQue(SFD sfd, Sint32 strm, SFPTS_ENT *in, Sint32 *full);
extern Sint32 (*SFPLY_SetPtsInfo)(SFPLY_PTSM *ptsm, SFPTS_ENT *ent);
#define SFMPS_TR 1
#define SFD_ERR_SETELEMOUTSJ 0xFF000171
#define SFMPS_WK(sfd) ((SFMPS_WORK *)(sfd)->tr[SFMPS_TR].hn)

// FUN_0058D378
Sint32 sfmps_CopyDstBuft(SFD sfd, Sint32 buf, Uint8 *data, Sint32 len, Sint64 pts)
{
	SFBUF_RINF inf;
	SFPTS_ENT ent;
	SFPTS_ENT ent2;
	Sint32 full;
	Sint32 ret;
	Uint8 *p1;
	Sint32 n1;
	Uint8 *p2;
	Sint32 rsv;

	ret = SFBUF_RingGetWrite(sfd, buf, &inf);
	if (ret != 0) {
		return ret;
	}
	p1 = inf.ck1.data;
	n1 = inf.ck1.len;
	p2 = inf.ck2.data;
	rsv = inf.rsv[1];
	if (len > n1 + inf.ck2.len) {
		return 0;
	}
	if (buf == 1) {
		if (pts >= 0) {
			if (SFPTS_IsPtsQueFull(sfd, buf) != 0) {
				return 0;
			}
			ent.pts = pts;
			ent.pos = (Uint32)p1;
			ent.len = len;
			ret = SFPTS_WritePtsQue(sfd, buf, &ent, &full);
			if (ret != 0) {
				return ret;
			}
		}
	} else if (buf == 2) {
		if (SFPLY_SetPtsInfo != NULL) {
			ent2.pts = pts;
			ent2.pos = len;
			if (SFPLY_SetPtsInfo(&sfd->ptsm, &ent2) == -1) {
				return 0;
			}
		}
	}
	if (len <= n1) {
		MEM_Copy(p1, data, len);
	} else {
		MEM_Copy(p1, data, n1);
		MEM_Copy(p2, data + n1, len - n1);
	}
	ret = SFBUF_RingAddWrite(sfd, buf, len, rsv);
	if (ret != 0) {
		return ret;
	}
	return 1;
}

extern void sfmps_TermIfInTerm(SFD sfd, Sint32 *term);

// FUN_0055E390
Sint32 sfmps_IsInTerm(SFD sfd)
{
	Sint32 term;

	sfmps_TermIfInTerm(sfd, &term);
	return term;
}

// FUN_0058C228
Sint32 SFD_SetElementOutSj(SFD sfd, Sint32 stmid, void *sj, void (*fn)(void *obj, Sint32 stmid), void *obj)
{
	SFMPS_WORK *wk;

	if (SFLIB_CheckHn(sfd) != 0) {
		return SFLIB_SetErr(NULL, SFD_ERR_SETELEMOUTSJ);
	}
	if (stmid < SFMPS_STMID_MIN || stmid > SFMPS_STMID_MAX) {
		return 0;
	}
	wk = SFMPS_WK(sfd);
	wk->outsj[stmid - SFMPS_STMID_MIN] = sj;
	wk->outobj = obj;
	wk->outfn = fn;
	return 0;
}
