/* P4 twin port: src/cri/re4/adx_tlk.c -> src/cri/re4/adx_tlk.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_tlk.c */
#include <string.h>
#include "cri_xpt.h"
#include "sj.h"
#include "adx_t.h"
#include "adx_stm.h"
extern void ADXERR_CallErrFunc1(Char8 *msg);
extern void func_00552630(Char8 *msg);
extern void func_0055dbe8(Char8 *msg);
extern void ADXCRS_Lock(void);
extern void ADXCRS_Unlock(void);
extern Sint32 ADX_DecodeInfo(Uint8 *data, Sint32 len, Sint16 *hdrlen, Sint8 *fmt, Sint8 *bps, Sint8 *blksiz,
                             Sint8 *nch, Sint32 *sfreq, Sint32 *nsmpl, Sint32 *blksmpl);
extern Sint32 ADXSJD_GetTotalNumSmpl(void *sjd);
extern void ADXRNA_SetOutBalance(void *rna, Sint32 bal);
extern void ADXSTM_EntryEosFunc(ADXSTM stm, void (*fn)(ADXT adxt), void *obj);
#define ADXT_BSWAP_U16(p) ((Uint16)(((*(Uint16 *)(p)) >> 8) | ((*(Uint16 *)(p)) << 8)))
#define ADXT_STAT_PLAYEND 5
static Sint32 adxt_last_svrfreq;
extern Sint32 adxstm_seteos_sct;
Sint32 ADXT_GetOutPan(ADXT adxt, Sint32 ch);
void ADXT_SetOutPan(ADXT adxt, Sint32 ch, Sint32 pan);
Sint32 ADXT_GetOutBalance(ADXT adxt);
void ADXT_SetOutBalance(ADXT adxt, Sint32 bal);
void ADXT_SetLnkSw(ADXT adxt, Sint32 sw);
void ADXT_Stop(ADXT adxt);
void ADXT_Destroy(ADXT adxt);

// FUN_00548278
void func_00548278(void)
{
	Sint32 i;

	for (i = 0; i < ADXT_MAX_OBJ; i++) {
		if (adxt_obj[i].used == 1) {
			ADXT_Destroy(&adxt_obj[i]);
		}
	}
}

extern void adxt_start_sjd(ADXT adxt, SJ sj);

extern void func_005465a0(ADXSTM stm);

extern void func_00546270(ADXSTM stm);

// FUN_00548410
void adxt_start_stm(ADXT adxt, void *fname, void *dir, Sint32 ofst, Sint32 nsct)
{
	ADXSTM_SetBufSize(adxt->stm, adxt->reload_nsct << 11, adxt->ibuf_nsct << 11);
	ADXSTM_SetEos(adxt->stm, adxstm_seteos_sct);
	ADXSTM_EntryEosFunc(adxt->stm, NULL, NULL);
	ADXSTM_Seek(adxt->stm, 0);
	func_005465a0(adxt->stm);
	func_00546270(adxt->stm);
	ADXSTM_BindFileNw(adxt->stm, fname, dir, ofst, nsct);
	ADXSTM_Start(adxt->stm);
	adxt_start_sjd(adxt, adxt->sjf);
}

void func_005486a8(ADXT adxt);

void func_0054a968(ADXT adxt, Sint32 sw);

// FUN_00548520
void ADXT_StartSj(ADXT adxt, SJ sj)
{
	if (adxt == NULL || sj == NULL) {
		ADXERR_CallErrFunc1("E02080812 adxt_StartSj: parameter error");
		return;
	}
	func_005486a8(adxt);
	ADXCRS_Lock();
	adxt_start_sjd(adxt, sj);
	adxt->mode = 3;
	func_0054a968(adxt, 1);
	ADXCRS_Unlock();
}

// FUN_005487A0
Sint32 func_005487a0(ADXT adxt)
{
	if (adxt == NULL) {
		ADXERR_CallErrFunc1("E02080814 adxt_GetStat: parameter error");
		return -1;
	}
	return adxt->stat;
}

// FUN_00553188
Sint32 func_00553188(ADXT adxt)
{
	if (adxt == NULL) {
		func_00552630("E2003050209 : NULL pointer is specified.");
		return -1;
	}
	return adxt->stat;
}

// FUN_0055D790
Sint32 func_0055d790(ADXT adxt)
{
	if (adxt == NULL) {
		func_0055dbe8("E2005012809: Illigal parameter lsc=NULL\n");
		return -1;
	}
	return adxt->stat;
}

extern Sint32 func_00543178(void *sjd);

extern Sint32 ADXSJD_GetSfreq(void *sjd);

extern Sint32 func_00543118(void *sjd);

extern Sint32 func_00543380(void *sjd);

extern Sint32 func_00543388(void *sjd);

// FUN_00548EF0
Sint32 func_00548ef0(ADXT adxt)
{
	if (adxt == NULL) {
		ADXERR_CallErrFunc1("E02080817 adxt_GetNumSmpl: parameter error");
		return -1;
	}
	if (adxt->stat >= ADXT_ISTAT_PREP) {
		return func_00543178(adxt->sjd);
	}
	return 0;
}

// FUN_00548F78
Sint32 func_00548f78(ADXT adxt)
{
	if (adxt == NULL) {
		ADXERR_CallErrFunc1("E02080819 adxt_GetSfreq: parameter error");
		return -1;
	}
	if (adxt->stat >= ADXT_ISTAT_PREP) {
		return ADXSJD_GetSfreq(adxt->sjd);
	}
	return 0;
}

// FUN_00549000
Sint32 func_00549000(ADXT adxt)
{
	if (adxt == NULL) {
		ADXERR_CallErrFunc1("E02080820 adxt_GetNumChan: parameter error");
		return -1;
	}
	if (adxt->stat >= ADXT_ISTAT_PREP) {
		return func_00543118(adxt->sjd);
	}
	return 0;
}

// FUN_00549088
Sint32 func_00549088(ADXT adxt)
{
	if (adxt == NULL) {
		ADXERR_CallErrFunc1("E02080822 adxt_GetHdrLen: parameter error");
		return -1;
	}
	if (adxt->stat >= ADXT_ISTAT_PREP) {
		return func_00543380(adxt->sjd);
	}
	return 0;
}

// FUN_00549110
Sint32 func_00549110(ADXT adxt)
{
	if (adxt == NULL) {
		ADXERR_CallErrFunc1("E02080821 adxt_GetFmtBps: parameter error");
		return -1;
	}
	if (adxt->stat >= ADXT_ISTAT_PREP) {
		return func_00543388(adxt->sjd);
	}
	return 0;
}

// FUN_00549310
Sint32 ADXT_GetOutPan(ADXT adxt, Sint32 ch)
{
	if (adxt == NULL) {
		ADXERR_CallErrFunc1("E02080826 adxt_GetOutPan: parameter error");
		return 0;
	}
	return adxt->outpan[ch];
}

// FUN_00549838
void ADXT_SetSvrFreq(ADXT adxt, Sint32 freq)
{
	if (adxt == NULL) {
		ADXERR_CallErrFunc1("E02080840 adxt_SetSvrFreq: parameter error");
		return;
	}
	adxt->svrfreq = freq;
	adxt_last_svrfreq = freq;
}

// FUN_00549E68
Bool ADXT_IsCompleted(ADXT adxt)
{
	if (adxt == NULL) {
		ADXERR_CallErrFunc1("E02080802 adxt_IsCompleted: parameter error");
		/* P4: 9.44 reports the parameter error as -1 rather than FALSE;
		 * retail loads `addiu $v0, $zero, -1` on this path at 0x004D5B14. */
		return -1;
	}
	if (adxt->stat == ADXT_STAT_PLAYEND) {
		return TRUE;
	}
	return FALSE;
}

// FUN_0054A030
Sint32 ADXT_GetErrCode(ADXT adxt)
{
	if (adxt == NULL) {
		ADXERR_CallErrFunc1("E02080843 adxt_GetErrCode: parameter error");
		return -1;
	}
	return adxt->errcode;
}

// FUN_0054A108
Sint32 func_0054a108(ADXT adxt)
{
	if (adxt == NULL) {
		ADXERR_CallErrFunc1("E02080829 adxt_GetLpCnt: parameter error");
		return -1;
	}
	return adxt->lpcnt;
}

// FUN_0054A2B8
SJ func_0054a2b8(ADXT adxt)
{
	if (adxt == NULL) {
		ADXERR_CallErrFunc1("E02080833 adxt_GetInputSj: parameter error");
		return NULL;
	}
	return adxt->sji;
}

// FUN_0054A328
void func_0054a328(ADXT adxt, Sint32 sw)
{
	if (adxt == NULL) {
		ADXERR_CallErrFunc1("E02080830 adxt_SetWaitPlayStart: parameter error");
		return;
	}
	adxt->pausesw = sw;
}

// FUN_0054A568
Sint32 ADXT_GetStatPause(ADXT adxt)
{
	if (adxt == NULL) {
		ADXERR_CallErrFunc1("E02080847 adxt_GetStatPause: parameter error");
		return 0;
	}
	return adxt->x72;
}

// FUN_0054ABA8
Bool ADXT_IsHeader(Uint8 *data, Sint32 size, Sint32 *hdrsiz)
{
	Sint16 hdrlen;
	Sint8 fmt;
	Sint8 bps;
	Sint8 blksiz;
	Sint8 nch;
	Sint32 sfreq;
	Sint32 nsmpl;
	Sint32 blksmpl;

	if (size < 2) {
		return FALSE;
	}
	if (ADXT_BSWAP_U16(data) != 0x8000) {
		return FALSE;
	}
	if (ADX_DecodeInfo(data, size, &hdrlen, &fmt, &bps, &blksiz, &nch, &sfreq, &nsmpl, &blksmpl) < 0) {
		return FALSE;
	}
	*hdrsiz = hdrlen;
	return TRUE;
}

// FUN_00549390
void ADXT_SetOutBalance(ADXT adxt, Sint32 bal)
{
	if (adxt == NULL) {
		ADXERR_CallErrFunc1("E02080870 adxt_SetOutBalance: parameter error");
		return;
	}
	if (bal < -15) {
		adxt->outbal = -15;
	} else if (bal > 15) {
		adxt->outbal = 15;
	} else {
		adxt->outbal = bal;
	}
	if (adxt_output_mono_flag == 0) {
		ADXRNA_SetOutBalance(adxt->rna, adxt->outbal);
	} else {
		ADXRNA_SetOutBalance(adxt->rna, -128);
	}
}

// FUN_00549450
Sint32 ADXT_GetOutBalance(ADXT adxt)
{
	if (adxt == NULL) {
		ADXERR_CallErrFunc1("E02080871 adxt_GetOutBalance: parameter error");
		return 0;
	}
	return adxt->outbal;
}

// FUN_0054AE80
void ADXT_SetOutputMono(Sint32 flag)
{
	Sint32 i;
	Sint32 ch;
	ADXT adxt;

	adxt_output_mono_flag = flag;
	for (i = 0; i < ADXT_MAX_OBJ; i++) {
		adxt = &adxt_obj[i];
		if (adxt->used == 1) {
			for (ch = 0; ch < adxt->maxnch; ch++) {
				ADXT_SetOutPan(adxt, ch, ADXT_GetOutPan(adxt, ch));
			}
			ADXT_SetOutBalance(adxt, ADXT_GetOutBalance(adxt));
		}
	}
}
