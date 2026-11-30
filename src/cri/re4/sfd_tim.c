/* P4 twin port: src/cri/re4/sfd_tim.c -> src/cri/re4/sfd_tim.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfd_tim.c */
#include "cri_xpt.h"
#include "sfd.h"
#define SFTIM_TC2TIME_NUM 9
void sftim_Tc2Time59D(Sint32 prate, SFTIM_TC *tc, Sint32 *ncount, Sint32 *tscale);
void sftim_Tc2Time29D(Sint32 prate, SFTIM_TC *tc, Sint32 *ncount, Sint32 *tscale);
void sftim_Tc2Time23D(Sint32 prate, SFTIM_TC *tc, Sint32 *ncount, Sint32 *tscale);
static void sftim_Tc2Time59N(Sint32 prate, SFTIM_TC *tc, Sint32 *ncount, Sint32 *tscale);
static void sftim_Tc2Time29N(Sint32 prate, SFTIM_TC *tc, Sint32 *ncount, Sint32 *tscale);
void sftim_Tc2Time23N(Sint32 prate, SFTIM_TC *tc, Sint32 *ncount, Sint32 *tscale);
void sftim_Tc2TimeN(Sint32 prate, SFTIM_TC *tc, Sint32 *ncount, Sint32 *tscale);

typedef void (*SFTIM_TC2TIME_FN)(Sint32 prate, SFTIM_TC *tc, Sint32 *ncount, Sint32 *tscale);

extern const Sint32 SFTIM_prate[SFTIM_TC2TIME_NUM];
extern const SFTIM_TC2TIME_FN sftim_tc2time[SFTIM_TC2TIME_NUM][2];
extern Sint32 sftim_a_sample;
extern Sint64 sftim_as_pts;

// FUN_0059AD80
Sint32 SFD_GetFps(SFD sfd, Sint32 *fps)
{
	*fps = -1;
	if (SFLIB_CheckHn(sfd) != 0) {
		return SFLIB_SetErr(NULL, 0xFF00011B);
	}
	if (sfd->picrate == 0) {
		return 0;
	}
	*fps = SFTIM_prate[sfd->picrate];
	return 0;
}

// FUN_0059AD40
void SFTIM_GetTimeOneFrmVideo(SFD sfd, Sint32 *ncount, Sint32 *tscale)
{
	Sint32 picrate;

	picrate = sfd->picrate;
	if (picrate == 0) {
		*ncount = 0;
		*tscale = 29970;
		return;
	}
	*ncount = 1000;
	*tscale = SFTIM_prate[picrate];
}

// FUN_0059A870
void SFTIM_Tc2Time(SFTIM_TC *tc, Sint32 *ncount, Sint32 *tscale)
{
	SFTIM_TC2TIME_FN fn;
	Sint32 prate;

	prate = SFTIM_prate[tc->type];
	fn = sftim_tc2time[tc->type][tc->drop];
	if (fn == NULL) {
		SFLIB_SetErr(NULL, 0xFF000221);
		*ncount = 0;
		*tscale = 1;
		return;
	}
	fn(prate, tc, ncount, tscale);
}

// FUN_0059A600
Sint32 SFD_SetExtClockFn(SFD sfd, SFTIM_FN fn, Sint32 wrap, void *obj)
{
	SFTIM tim;

	if (SFLIB_CheckHn(sfd) != 0) {
		return SFLIB_SetErr(NULL, 0xFF000129);
	}
	tim = SFD_TIM(sfd);
	if (fn != NULL) {
		tim->extfn = fn;
		tim->ext_wrap = wrap;
		tim->ext_obj = obj;
		SFSET_SetCond(sfd, 0xF, 5);
		SFSET_SetCond(sfd, 0x47, 0);
	} else {
		SFSET_SetCond(sfd, 0x47, 1);
		SFSET_SetCond(sfd, 0xF, 1);
		tim->ext_obj = obj;
		tim->ext_wrap = wrap;
		tim->extfn = NULL;
	}
	return 0;
}

// FUN_0059A508
Sint32 SFD_SetUsrIsSkipFn(SFD sfd, Bool (*fn)())
{
	if (SFLIB_CheckHn(sfd) != 0) {
		return SFLIB_SetErr(NULL, 0xFF000124);
	}
	SFD_TIM(sfd)->isskipfn = fn;
	return 0;
}

extern Bool SFTIM_ChkRegularTime(SFD sfd, Sint32 *ncount, Sint32 *tscale);

// FUN_0059A298
Sint32 sftim_GetTimeNone(SFD sfd, Sint32 *ncount, Sint32 *tscale)
{
	if (!SFTIM_ChkRegularTime(sfd, ncount, tscale)) {
		return 0;
	}
	*ncount = -2;
	*tscale = 1;
	return 0;
}

extern Sint32 SFTIM_GetTimeSub(SFD sfd, Sint32 *ncount, Sint32 *tscale);

extern Sint32 func_0059a028(SFD sfd, Sint32 *ncount, Sint32 *tscale);

extern Sint32 func_0059a150(SFD sfd, Sint32 *ncount, Sint32 *tscale);

extern Sint32 func_0059a200(SFD sfd, Sint32 *ncount, Sint32 *tscale);

// FUN_00599FB0
Sint32 func_00599fb0(SFD sfd, Sint32 *ncount, Sint32 *tscale)
{
	if (SFLIB_CheckHn(sfd) != 0) {
		return SFLIB_SetErr(NULL, 0xFF000121);
	}
	return func_0059a028(sfd, ncount, tscale);
}

// FUN_0059A0D8
Sint32 func_0059a0d8(SFD sfd, Sint32 *ncount, Sint32 *tscale)
{
	if (SFLIB_CheckHn(sfd) != 0) {
		return SFLIB_SetErr(NULL, 0xFF000127);
	}
	return func_0059a150(sfd, ncount, tscale);
}

// FUN_0059A188
Sint32 func_0059a188(SFD sfd, Sint32 *ncount, Sint32 *tscale)
{
	if (SFLIB_CheckHn(sfd) != 0) {
		return SFLIB_SetErr(NULL, 0xFF000128);
	}
	return func_0059a200(sfd, ncount, tscale);
}

// FUN_00599EC8
Sint32 SFTIM_GetAudioStartSample(SFTIM tim, Sint32 sfreq)
{
	Sint64 pts;
	Sint32 smpl;

	pts = tim->as_pts;
	if (pts < 0) {
		return -1;
	}
	smpl = (Sint32)(pts * sfreq / 90000);
	sftim_as_pts = pts;
	sftim_a_sample = smpl;
	return smpl;
}

extern Bool sftim_ChkStagnant(SFD sfd);

// FUN_00599E08
Bool SFTIM_IsStagnant(SFD sfd)
{
	if (sftim_ChkStagnant(sfd)) {
		SFLIB_SetErr(sfd, 0xFF000222);
		return TRUE;
	}
	return FALSE;
}

extern void sftim_VbInHn(SFD sfd);

// FUN_00599B80
void SFTIM_VbIn(void)
{
	SFD *hn;
	Sint32 i;
	SFD sfd;

	SFTIM_LIBWK->vcnt++;
	hn = SFLIB_libwork.hn;
	for (i = 0; i < 8; i++) {
		sfd = hn[i];
		if (SFLIB_CheckHn(sfd) == -1) {
			continue;
		}
		sftim_VbInHn(sfd);
	}
}
