/* P4 twin port: src/cri/re4/sfd_ply.c -> src/cri/re4/sfd_ply.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfd_ply.c */
#include "cri_xpt.h"
#include "sfd.h"
#define SFD_STAT_STOP 1
#define SFD_STAT_PLAYING 4
#define SFD_REQ_STOP 1
#define SFD_HN_MAX 8

typedef struct {
	Sint32 ndecpic;            /* 0x950 decoded pictures (SFPLY_AddDecPic) */
	Sint32 nskippic;           /* 0x954 skipped pictures (SFPLY_AddSkipPic) */
	Sint32 x08;
	Sint32 x0c;
	Sint32 x10;
	Sint32 x14;
	Sint32 getfrm;             /* 0x968 a frame is held by the user */
	Sint32 nbpa;               /* 0x96C buffering pauses so far */
	Sint32 bpa;                /* 0x970 buffering pause active */
	Sint32 x24;                /* 0x974 */
	Sint32 x28;
	Sint32 x2c;
	Sint64 cnt64[12];          /* 0x980 */
	Sint32 rsv[4];             /* 0x9E0 */
} SFPLY_PLYINF;

#define PLYINF(sfd) ((SFPLY_PLYINF *)&(sfd)->plyinf)
extern Sint32 SFBUF_SetSupplySj(SFD sfd, SFBUF_SUP *sup);
extern void SFBUF_SetTermFlg(SFD sfd, Sint32 buf, Sint32 flg);
extern Sint32 SFTIM_GetTimeSub(SFD sfd, Sint32 *ncount, Sint32 *tscale);
extern Bool SFTIM_IsStagnant(SFD sfd);
extern Sint32 SFD_CmpTime(Sint32 a, Sint32 aunit, Sint32 b, Sint32 bunit);
extern Sint32 SFTRN_GetPrepFlg(SFD sfd, Sint32 id);

// FUN_00597E20
Sint32 SFD_SetSupplySj(SFD sfd, SFBUF_SUP *sup)
{
	if (SFLIB_CheckHn(sfd) != 0) {
		return SFLIB_SetErr(NULL, 0xFF000139);
	}
	return SFBUF_SetSupplySj(sfd, sup);
}

// FUN_00597878
Sint32 SFD_GetSupplyInf(SFD sfd, SFBUF_RINF *inf)
{
	if (SFLIB_CheckHn(sfd) != 0) {
		return SFLIB_SetErr(NULL, 0xFF000134);
	}
	return SFTRN_CallTrtTrif(sfd, 0, 9, (Sint32)inf, 0);
}

// FUN_005978E8
Sint32 SFD_AddSupply(SFD sfd, Sint32 adr, Sint32 nbyte)
{
	if (SFLIB_CheckHn(sfd) != 0) {
		return SFLIB_SetErr(NULL, 0xFF000135);
	}
	return SFTRN_CallTrtTrif(sfd, 0, 10, adr, nbyte);
}

// FUN_00597968
Sint32 SFD_TermSupply(SFD sfd)
{
	Sint32 buf;

	if (SFLIB_CheckHn(sfd) != 0) {
		return SFLIB_SetErr(NULL, 0xFF000135);
	}
	buf = sfd->tr[0].bufout;
	if (SFBUF_GetTermFlg(sfd, buf) == 1) {
		return 0;
	}
	SFBUF_SetTermFlg(sfd, buf, 1);
	sfd->chg_flg = 1;
	return 0;
}

// FUN_00597448
Sint32 sfply_StopTr(SFD sfd)
{
	Sint32 ret;

	if (sfd->stat == SFD_STAT_PLAYING) {
		ret = SFTRN_CallTrtTrif(sfd, 7, 7, 0, 0);
		if (ret != 0) {
			return ret;
		}
	}
	sfd->stat = SFD_STAT_STOP;
	sfd->req = SFD_REQ_STOP;
	return 0;
}

extern Sint32 sfply_StopHn(SFD sfd);

// FUN_00597368
Sint32 SFD_Stop(SFD sfd)
{
	Sint32 ret;

	if (SFLIB_CheckHn(sfd) != 0) {
		return SFLIB_SetErr(NULL, 0xFF000133);
	}
	ret = sfply_StopHn(sfd);
	sfd->chg_flg = 1;
	return ret;
}

// FUN_00597100
void SFPLY_AddDecPic(SFD sfd, Sint32 n, void *arg)
{
	void (*fn)(SFD sfd, void *arg, SFD_PLYINF *inf);
	SFD_PLYINF *inf = &sfd->plyinf;

	PLYINF(sfd)->ndecpic += n;
	fn = (void (*)(SFD, void *, SFD_PLYINF *))SFSET_GetCond(sfd, 0x24);
	if (fn != NULL) {
		fn(sfd, arg, inf);
	}
}

extern Bool sfply_IsTermAny(SFD sfd);

// FUN_005966C0
Bool sfply_IsTermAny(SFD sfd)
{
	Uint32 i;

	if (SFSET_GetCond(sfd, 5) && SFTRN_GetTermFlg(sfd, 6)) {
		return 1;
	}
	if (SFSET_GetCond(sfd, 6) && SFTRN_GetTermFlg(sfd, 7)) {
		return 1;
	}
	for (i = 0; i < SFD_BUF_NUM; i++) {
		if (SFBUF_GetTermFlg(sfd, i)) {
			return 1;
		}
	}
	return 0;
}

extern Bool sfply_IsVidBufFull(SFD sfd);

// FUN_00596760
Bool sfply_IsVidBufFull(SFD sfd)
{
	SFBUF_RING *ring = &sfd->buf[sfd->tr[2].bufin].u.ring;
	Sint32 ndata;

	ndata = SJ_GetNumData(ring->sup.sj, 1);
	if (ndata >= ring->sup.size * 80 / 100 || ndata >= SFSET_GetCond(sfd, 0x46)) {
		return 1;
	}
	return 0;
}

extern Bool sfply_IsAudBufFull(SFD sfd);

// FUN_005965E0
Bool sfply_IsBpaOff(SFD sfd)
{
	Sint32 t;
	Sint32 u;
	Sint32 a;
	Sint32 b;
	SFTIM tim;

	if (sfply_IsTermAny(sfd)) {
		return 1;
	}
	if (SFSET_GetCond(sfd, 5) == 1) {
		if (sfply_IsVidBufFull(sfd)) {
			return 1;
		}
	}
	if (SFSET_GetCond(sfd, 6) == 1) {
		if (sfply_IsAudBufFull(sfd)) {
			return 1;
		}
	}
	SFTIM_GetTime(sfd, &t, &u);
	tim = SFD_TIM(sfd);
	a = tim->x284;
	b = tim->x288;
	a -= UTY_MulDiv(SFSET_GetCond(sfd, 0x45), b, 1000000);
	if (SFD_CmpTime(t, u, a, b)) {
		return 1;
	}
	return 0;
}

// FUN_00596A40
Bool sfply_IsStagnant(SFD sfd)
{
	SFPLY_PLYINF *info = PLYINF(sfd);
	if (sfd->stat != SFD_STAT_PLAYING || sfd->pause_sw == 1 || info->bpa == 1) {
		return 0;
	}
	if (SFTIM_IsStagnant(sfd)) {
		return 1;
	}
	return 0;
}

extern Sint32 func_0059a028(SFD sfd, Sint32 *ncount, Sint32 *tscale);

// FUN_00596A98
Bool sfply_IsOverTime(SFD sfd)
{
	Sint32 t;
	Sint32 u;
	SFPLY_PLYINF *info;

	info = PLYINF(sfd);
	if (sfd->stat != SFD_STAT_PLAYING || sfd->pause_sw == 1 || info->bpa == 1) {
		return 0;
	}
	if (func_0059a028(sfd, &t, &u) != 0) {
		return 0;
	}
	if (t < 0) {
		return 0;
	}
	if (SFD_CmpTime(SFSET_GetCond(sfd, 0x36), 1000, t, u)) {
		return 1;
	}
	return 0;
}

// FUN_00595F58
Bool sfply_IsPrepared(SFD sfd)
{
	Bool vprep;
	Bool aprep;

	if (SFSET_GetCond(sfd, 5) == 0) {
		vprep = 1;
	} else {
		vprep = SFTRN_GetPrepFlg(sfd, 6);
		vprep |= SFTRN_GetTermFlg(sfd, 6);
	}
	if (SFSET_GetCond(sfd, 6) == 0) {
		aprep = 1;
	} else {
		aprep = SFTRN_GetPrepFlg(sfd, 7);
		aprep |= SFTRN_GetTermFlg(sfd, 7);
	}
	if (vprep == 0 || aprep == 0) {
		return 0;
	}
	return 1;
}

extern void sfply_ExecOne(SFD sfd);

// FUN_00595C60
Sint32 SFD_ExecOne(SFD sfd)
{
	if (SFLIB_CheckHn(sfd) != 0) {
		return SFLIB_SetErr(NULL, 0xFF000138);
	}
	sfply_ExecOne(sfd);
	return 0;
}

extern Bool sfply_IsHnSvrWait(SFD sfd);

// FUN_00595BE8
Bool SFD_IsSvrWait(void)
{
	SFD *tbl = SFLIB_libwork.hn;
	Sint32 i;
	SFD sfd;

	for (i = 0; i < SFD_HN_MAX; i++, tbl++) {
		sfd = *tbl;
		if (SFLIB_CheckHn(sfd) != 0) {
			continue;
		}
		if (!sfply_IsHnSvrWait(sfd)) {
			return 0;
		}
	}
	return 1;
}
