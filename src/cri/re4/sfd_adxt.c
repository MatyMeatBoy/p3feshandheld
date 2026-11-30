/* P4 twin port: src/cri/re4/sfd_adxt.c -> src/cri/re4/sfd_adxt.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfd_adxt.c */
#include <string.h>
#include "cri_xpt.h"
#include "sfd.h"
#include "adx_t.h"
#define SFADXT_TR 3
#define SFADXT_COND 6
#define SFADXT_FRMSIZ 18
#define SFADXT_WK(sfd) ((SFADXT_WORK *)(sfd)->tr[SFADXT_TR].hn)
#define SFADXT_TST(sfd) ((void *)(sfd)->tst)

typedef struct {
	Sint64 cnt;
	Sint64 unit;
} SFTST_TIME;

extern void ADXT_Stop(ADXT adxt);
extern Sint32 ADXT_GetSfreq(ADXT adxt);
extern Sint32 ADXT_GetNumSmpl(ADXT adxt);
extern Sint32 ADXT_GetNumChan(ADXT adxt);
extern void func_005497f8(ADXT adxt, Sint32 freq);
extern Bool ADXT_IsEndcode(Uint8 *data, Sint32 size, Sint32 *ecsiz);
extern void SFA_Init(void);
extern void SFA_Finish(void);
extern void SFTST_Create(void *tst);
extern void func_0059be10(void *tst, Sint32 flg);
extern void SFTST_SetTolerance(void *tst, SFTST_TIME *t);
extern void SFTST_SetExcessErr(void *tst, SFTST_TIME *t);
extern void SFTST_SetAdjStart(void *tst, SFTST_TIME *t);
extern void SFTST_SetAdjPoff(void *tst, SFTST_TIME *t);
extern void SFTST_SetMovaveRange(void *tst, Sint32 range);
extern void UTY_InitTmr(Sint32 ch);
extern void UTY_MemsetDword(void *p, Sint32 val, Sint32 n);
static SFADXT_PARA sfadxt_para;
void sfadxt_CopyData(SFD sfd, Uint8 *data, Sint32 len, Sint32 *nbyte);

extern SFSEE_AHDR *sfadxt_GetAhdr(SFD sfd);

// FUN_00587218
Sint32 sfadxt_GetAudioInf(SFD sfd, Sint32 *nch, Sint32 *sfreq)
{
	SFSEE_AHDR *ahdr;

	ahdr = sfadxt_GetAhdr(sfd);
	if (ahdr == NULL) {
		return -1;
	}
	*nch = ahdr->nch;
	*sfreq = ahdr->sfreq;
	return 0;
}

extern Bool sfadxt_IsDecoded(ADXT adxt);

extern void func_00548678(ADXT adxt);

// FUN_00587DE8
Sint32 SFADXT_Stop(SFD sfd)
{
	func_00548678(SFADXT_WK(sfd)->adxt);
	return 0;
}

// FUN_005878D8
Sint32 sfadxt_InitInf(SFD sfd, SFADXT_WORK *wk)
{
	void *tst;
	SFTST_TIME tolerance;
	SFTST_TIME excesserr;
	SFTST_TIME adjstart;
	SFTST_TIME adjpoff;

	if (sfadxt_para.buf == NULL || sfadxt_para.work == NULL) {
		return SFLIB_SetErr(NULL, 0xFF000C06);
	}
	wk->para = sfadxt_para;
	wk->adxt = NULL;
	wk->sj = NULL;
	wk->tcount = -1;
	wk->tunit = 1;
	wk->pause = 0;
	wk->discard = 0;
	wk->seekflg = 0;
	wk->smplofst = 0;
	wk->func = sfadxt_CopyData;
	wk->x40 = 0;
	wk->svrfreq = -1;
	wk->totbyte = 0;
	wk->x4c = 0;
	tst = SFADXT_TST(sfd);
	tolerance.cnt = SFSET_GetCond(sfd, 0x3F);
	tolerance.unit = 1000000;
	excesserr.cnt = SFSET_GetCond(sfd, 0x40);
	excesserr.unit = 1000000;
	adjstart.cnt = SFSET_GetCond(sfd, 0x41);
	adjstart.unit = 1000000;
	adjpoff.cnt = SFSET_GetCond(sfd, 0x42);
	adjpoff.unit = 1000000;
	SFTST_Create(tst);
	func_0059be10(tst, SFSET_GetCond(sfd, 0x48));
	SFTST_SetTolerance(tst, &tolerance);
	SFTST_SetExcessErr(tst, &excesserr);
	SFTST_SetAdjStart(tst, &adjstart);
	SFTST_SetAdjPoff(tst, &adjpoff);
	SFTST_SetMovaveRange(tst, SFSET_GetCond(sfd, 0x3E));
	UTY_InitTmr(SFSET_GetCond(sfd, 0x3D));
	return 0;
}

extern Sint32 sfadxt_CreateSub(SFD sfd);

// FUN_005883C8
Sint32 SFADXT_Create(SFD sfd)
{
	if (SFSET_GetCond(sfd, SFADXT_COND) == 0) {
		return 0;
	}
	return sfadxt_CreateSub(sfd);
}

// FUN_00586E78
Sint32 sfadxt_SearchEndcode(Uint8 *data, Sint32 lim, Sint32 *endflg)
{
	Uint8 *p;
	Sint32 ofs;
	Sint32 ecsiz;

	p = data;
	*endflg = 0;
	for (ofs = 0; ofs < lim; ofs += SFADXT_FRMSIZ) {
		if (ADXT_IsEndcode(p, SFADXT_FRMSIZ, &ecsiz)) {
			*endflg = 1;
			break;
		}
		p += SFADXT_FRMSIZ;
	}
	return ofs;
}

// FUN_00587638
void sfadxt_AnalyAhdr(SFD sfd)
{
	SFSEE_AHDR *ahdr;
	ADXT adxt;

	ahdr = sfadxt_GetAhdr(sfd);
	if (ahdr != NULL && ahdr->analyzed == 0) {
		adxt = SFADXT_WK(sfd)->adxt;
		if (sfadxt_IsDecoded(adxt)) {
			ahdr->sfreq = ADXT_GetSfreq(adxt);
			ahdr->nsmpl = ADXT_GetNumSmpl(adxt);
			ahdr->nch = ADXT_GetNumChan(adxt);
			ahdr->byterate = ahdr->sfreq * ahdr->nch * 9 / 16;
			ahdr->tunit = 1;
			ahdr->analyzed = 1;
		}
	}
}

// FUN_00587718
void sfadxt_UpdateSvrFreq(SFD sfd)
{
	SFADXT_WORK *wk;
	ADXT adxt;
	Sint32 freq;

	wk = SFADXT_WK(sfd);
	adxt = wk->adxt;
	freq = SFSET_GetCond(sfd, 0x1B);
	if (wk->svrfreq != freq) {
		wk->svrfreq = freq;
		func_005497f8(adxt, freq);
	}
}

extern void func_00553fa8(void);

extern void func_00555658(void);

extern void func_00541d00(void);

extern void func_0053ec20(void);

// FUN_00552658
Sint32 func_00552658(void)
{
	func_00553fa8();
	func_00555658();
	return 0;
}

// FUN_00586898
Sint32 func_00586898(void)
{
	func_00541d00();
	func_0053ec20();
	return 0;
}

// FUN_00586858
Sint32 SFADXT_Init(void)
{
	ADXT_Init();
	SFA_Init();
	UTY_MemsetDword(&sfadxt_para, 0, sizeof(sfadxt_para) / 4);
	return 0;
}

// FUN_00586800
void SFD_SetAdxtPara(SFADXT_PARA *para)
{
	sfadxt_para.bsize = para->bsize;
	sfadxt_para.xsize = para->xsize;
	sfadxt_para.buf = (void *)(((Uint32)para->buf + 31) & ~31);
	sfadxt_para.maxnch = para->maxnch;
	sfadxt_para.x10 = para->x10;
	sfadxt_para.worksize = para->worksize;
	sfadxt_para.work = (void *)(((Uint32)para->work + 31) & ~31);
}
