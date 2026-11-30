/* P4 twin port: src/cri/re4/adx_tsvr.c -> src/cri/re4/adx_tsvr.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_tsvr.c */
#include <string.h>
#include "cri_xpt.h"
#include "sj.h"
#include "adx_t.h"
#include "adx_stm.h"
extern void ADXERR_CallErrFunc1(Char8 *msg);
extern Sint32 ADXSJD_GetStat(void *sjd);
extern void ADXSJD_SetMaxDecSmpl(void *sjd, Sint32 nsmpl);
extern Sint32 ADXSJD_GetLpEndPos(void *sjd);
extern Sint32 ADXSJD_GetLpStartPos(void *sjd);
extern Sint32 ADXSJD_GetLpStartOfst(void *sjd);
extern void ADXSJD_SetTrapNumSmpl(void *sjd, Sint32 nsmpl);
extern void ADXSJD_SetTrapDtLen(void *sjd, Sint32 len);
extern void ADXSJD_SetTrapCnt(void *sjd, Sint32 cnt);
extern void ADXSJD_EntryTrapFunc(void *sjd, void (*fn)(void *obj), void *obj);
extern Sint32 ADXSJD_GetTotalNumSmpl(void *sjd);
extern Sint32 ADXSJD_GetDecNumSmpl(void *sjd);
extern void ADXSJD_Stop(void *sjd);
extern void ADXSJD_Start(void *sjd);
extern void func_00542bc8(void *sjd);
extern void ADXSJD_SetDecPos(void *sjd, Sint32 pos);
extern void ADXSJD_TakeSnapshot(void *sjd);
extern void ADXSJD_RestoreSnapshot(void *sjd);
extern Sint32 ADX_DecodeFooter(Uint8 *data, Sint32 len, Sint16 *ofst);
extern Sint32 ADX_ScanInfoCode(Uint8 *data, Sint32 len, Sint16 *ofst);
extern void ADXT_SetLnkSw(ADXT adxt, Sint32 sw);
void adxt_trap_entry(void *obj);

extern void func_0054a928(ADXT adxt, Sint32 sw);

extern Sint32 func_00543178(void *sjd);

// FUN_0054B9F0
void adxt_nlp_trap_entry(void *obj)
{
	ADXT p;
	void *sjd;
	SJ sji;
	SJCK ck;
	SJCK ck3;
	SJCK ck2;
	SJCK ck4;
	Sint16 ofst;
	Sint16 ofst2;
	Sint32 ofst1;
	Sint32 n1;
	Sint32 n2;
	Sint32 ofst2v;
	Sint32 t;
	Sint32 z;

	p = obj;
	sjd = p->sjd;
	sji = p->sji;
	if (p->lnksw == 0) {
		return;
	}
	ofst2 = 0;
	SJ_GetChunk(sji, SJ_CK_DATA, 0x7FFFFFFF, &ck);
	SJ_GetChunk(sji, SJ_CK_DATA, 0x7FFFFFFF, &ck2);
	if (ADX_DecodeFooter(ck.data, ck.len, &ofst) != 0) {
		func_0054a928(p, 0);
		SJ_UngetChunk(sji, SJ_CK_DATA, &ck2);
		SJ_UngetChunk(sji, SJ_CK_DATA, &ck);
		return;
	}
	ofst1 = ofst;
	n1 = ADX_ScanInfoCode(ck.data + ofst1, ck.len - ofst1, &ofst);
	if (n1 == 0) {
		n2 = -1;
	} else {
		n2 = ADX_ScanInfoCode(ck2.data, ck2.len, &ofst2);
	}
	/* COMPILER-DIFF: M1 (rA use of the lha temp kept to the RA by a dead conditional): the
	 * original colours the `lha ofst` temporary r4, i.e. its web had a physical-r0 neighbour (an
	 * addi/base use) that left no instruction. `z = 0; if (z != 0)` is kept by the frontend (own-
	 * local constants are not propagated into relational compares) and folded away only by the
	 * post-RA peephole (`li; cmpi; bt` -> nothing, the arm deleted), so the arm's `addi ofst1,t,4`
	 * exists at RA time (t no-r0 -> r4) and leaves no code. */
	t = ofst;
	z = 0;
	if (z != 0) {
		ofst1 = t + 4;
	}
	ofst1 += t;
	ofst2v = ofst2;
	if (n1 != 0 && n2 != 0) {
		SJ_UngetChunk(sji, SJ_CK_DATA, &ck2);
		SJ_UngetChunk(sji, SJ_CK_DATA, &ck);
		func_0054a928(p, 0);
		return;
	}
	if (n1 == 0) {
		SJ_UngetChunk(sji, SJ_CK_DATA, &ck2);
		SJ_SplitChunk(&ck, ofst1, &ck, &ck3);
		SJ_PutChunk(sji, SJ_CK_FREE, &ck);
		SJ_UngetChunk(sji, SJ_CK_DATA, &ck3);
	} else {
		SJ_PutChunk(sji, SJ_CK_FREE, &ck);
		SJ_SplitChunk(&ck2, ofst2v, &ck2, &ck4);
		SJ_PutChunk(sji, SJ_CK_FREE, &ck2);
		SJ_UngetChunk(sji, SJ_CK_DATA, &ck4);
	}
	p->decsmpl += ADXSJD_GetDecNumSmpl(sjd);
	ADXSJD_Stop(sjd);
	ADXSJD_Start(sjd);
	func_00542bc8(sjd);
	if (ADXSJD_GetStat(sjd) != 2) {
		func_0054a928(p, 0);
		return;
	}
	ADXSJD_SetMaxDecSmpl(sjd, p->maxdecsmpl);
	ADXSJD_SetTrapNumSmpl(sjd, func_00543178(sjd));
	ADXSJD_SetTrapDtLen(sjd, 0);
	ADXSJD_SetTrapCnt(sjd, 0);
}

// FUN_0054B748
void adxt_trap_entry(void *obj)
{
	ADXT adxt;
	void *sjd;
	SJ sji;
	Sint32 lpstart;
	Sint32 lpstartofst;
	Sint32 lpend;
	SJCK ck;

	adxt = obj;
	sjd = adxt->sjd;
	sji = adxt->sji;
	lpstart = ADXSJD_GetLpStartPos(sjd);
	lpstartofst = ADXSJD_GetLpStartOfst(sjd);
	lpend = ADXSJD_GetLpEndPos(sjd);
	if ((adxt->mode == 2 || adxt->mode == 3) && adxt->lpsw == 0) {
		ADXSJD_SetTrapNumSmpl(adxt->sjd, -1);
		return;
	}
	SJ_GetChunk(sji, SJ_CK_DATA, adxt->lpendmod, &ck);
	if (ck.len < adxt->lpendmod) {
		ADXERR_CallErrFunc1("E8101201 adxt_trap_entry: not enough data");
	}
	SJ_PutChunk(sji, SJ_CK_FREE, &ck);
	ADXSJD_SetTrapCnt(sjd, 0);
	ADXSJD_SetTrapNumSmpl(sjd, adxt->trapnsmpl = lpend - lpstart);
	ADXSJD_SetTrapDtLen(sjd, lpstartofst);
	ADXSJD_SetDecPos(sjd, lpstart);
	if (adxt->mode == 2) {
		SJ_Reset(sji);
		SJ_GetChunk(sji, SJ_CK_DATA, lpstartofst, &ck);
		SJ_PutChunk(sji, SJ_CK_FREE, &ck);
	}
	ADXSJD_RestoreSnapshot(sjd);
	adxt->lpcnt++;
}

// FUN_0054B690
void adxt_trap_entry_lps(void *obj)
{
	ADXT p;
	void *sjd;
	Sint32 lpstart;
	Sint32 lpstartofst;
	Sint32 lpend;

	p = obj;
	sjd = p->sjd;
	lpstart = ADXSJD_GetLpStartPos(sjd);
	lpstartofst = ADXSJD_GetLpStartOfst(sjd);
	lpend = ADXSJD_GetLpEndPos(sjd);
	ADXSJD_TakeSnapshot(sjd);
	ADXSJD_SetTrapCnt(sjd, 0);
	ADXSJD_SetTrapNumSmpl(sjd, p->trapnsmpl = lpend - lpstart);
	ADXSJD_SetTrapDtLen(sjd, lpstartofst);
	ADXSJD_SetDecPos(sjd, lpstart);
	ADXSJD_EntryTrapFunc(sjd, adxt_trap_entry, p);
}
