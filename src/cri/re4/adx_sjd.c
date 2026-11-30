/* P4 twin port: src/cri/re4/adx_sjd.c -> src/cri/re4/adx_sjd.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_sjd.c */
#include "adx_sjd_internal.h"
#include <string.h>
#define ADXSJD_MAX_OBJ 16
#define ADXSJD_STAT_STOP 0
#define ADXSJD_STAT_PREP 1
#define ADXSJD_STAT_DECODE 2
#define ADXSJD_STAT_END 3
extern void ADXCRS_Lock(void);
extern void ADXCRS_Unlock(void);
extern void ADXB_Destroy(ADXB adxb);
extern void ADXB_Stop(ADXB adxb);
extern Sint32 ADXB_GetTotalNumSmpl(ADXB adxb);
extern Sint32 ADXB_GetLpStartOfst(ADXB adxb);
extern Sint32 ADXB_GetAinfLen(ADXB adxb);
extern Sint16 ADXB_GetDefOutVol(ADXB adxb);
extern Sint16 ADXB_GetDefPan(ADXB adxb, Sint32 ch);
extern Sint32 ADXB_GetDecNumSmpl(ADXB adxb);
extern Sint32 ADXB_GetDecDtLen(ADXB adxb);
extern void *ADXB_GetPcmBuf(ADXB adxb);
extern void *SJRBF_GetBufPtr(SJ sj);
ADXSJD_OBJ adxsjd_obj[ADXSJD_MAX_OBJ];
void func_00542bc8(ADXSJD sjd);

// FUN_005432C0
Sint32 ADXSJD_GetDefPan(ADXSJD sjd, Sint32 ch)
{
	if (ADXB_GetAinfLen(sjd->adxb) > 0 && (sjd->stat == ADXSJD_STAT_DECODE || sjd->stat == ADXSJD_STAT_END)) {
		return ADXB_GetDefPan(sjd->adxb, ch);
	}
	return -128;
}

// FUN_00543268
Sint32 ADXSJD_GetDefOutVol(ADXSJD sjd)
{
	if (ADXB_GetAinfLen(sjd->adxb) > 0 && (sjd->stat == ADXSJD_STAT_DECODE || sjd->stat == ADXSJD_STAT_END)) {
		return ADXB_GetDefOutVol(sjd->adxb);
	}
	return 0;
}

// FUN_005431F0
Sint32 ADXSJD_GetLpStartOfst(ADXSJD sjd)
{
	if (sjd == NULL) {
		return 0;
	}
	return ADXB_GetLpStartOfst(sjd->adxb);
}

// FUN_00542F00
void ADXSJD_ExecServer(void)
{
	Sint32 i;

	for (i = 0; i < ADXSJD_MAX_OBJ; i++) {
		if (adxsjd_obj[i].used == 1) {
			func_00542bc8(&adxsjd_obj[i]);
		}
	}
}

extern void adxsjd_pad_out(ADXSJD sjd);

// FUN_00542A88
void adxsjd_rawexec_end(ADXSJD sjd)
{
	ADXB adxb;
	Sint32 rem;
	Sint32 nbyte;
	Sint32 nsmpl;

	adxb = sjd->adxb;
	rem = ADXB_GetTotalNumSmpl(adxb);
	nbyte = ADXB_GetDecDtLen(adxb);
	nsmpl = ADXB_GetDecNumSmpl(adxb);
	rem -= sjd->decpos;
	if (nsmpl < rem) {
		rem = nsmpl;
	}
	sjd->dec_nsmpl += rem;
	sjd->dec_nbyte += nbyte;
	sjd->decpos += rem;
}

extern void adxsjd_decode(ADXSJD sjd);

extern void adxsjd_skip_out(ADXSJD sjd);

// FUN_00596008
void ADXSJD_ExecHndl(ADXSJD sjd)
{
	adxsjd_pad_out(sjd);
	adxsjd_decode(sjd);
	adxsjd_skip_out(sjd);
}

// FUN_00542438
void *adxsjd_get_wr(void *obj, Sint32 *pos, Sint32 *nsmpl, Sint32 *trap)
{
	/* the typed copy of the `void *` handle is a kept user copy (`mr r31, r3`) that ranks s r31 above
	 * trap r30 / nsmpl r29; a typed parameter gets r29 below them */
	ADXSJD s = obj;
	SJ sjo0;
	Sint32 i;
	Sint32 n;

	sjo0 = s->sjo[0];
	for (i = 0; i < ADXB_GetNumChan(s->adxb); i++) {
		SJ_GetChunk(s->sjo[i], SJ_CK_FREE, 0x4000, &s->outck[i]);
	}
	*pos = (s->outck[0].data - (Uint8 *)SJRBF_GetBufPtr(sjo0)) / 2;
	n = s->maxdecsmpl;
	if (s->outck[0].len / 2 < n) {
		n = s->outck[0].len / 2;
	}
	*nsmpl = n;
	if (s->trap_nsmpl >= 0) {
		*trap = s->trap_nsmpl - s->trap_cnt;
	} else {
		*trap = 0x1FFFFFFF;
	}
	return ADXB_GetPcmBuf(s->adxb);
}

// FUN_00542100
void ADXSJD_Stop(ADXSJD sjd)
{
	ADXB_Stop(sjd->adxb);
	sjd->stat = ADXSJD_STAT_STOP;
}

extern void adxsjd_reset(ADXSJD sjd);

// FUN_005420D0
void ADXSJD_Start(ADXSJD sjd)
{
	adxsjd_reset(sjd);
	sjd->stat = ADXSJD_STAT_PREP;
}

// FUN_00541FA8
void ADXSJD_Destroy(ADXSJD sjd)
{
	ADXB adxb;

	if (sjd == NULL) {
		return;
	}
	adxb = sjd->adxb;
	if (adxb != NULL) {
		sjd->adxb = NULL;
		ADXB_Destroy(adxb);
	}
	ADXCRS_Lock();
	memset(sjd, 0, sizeof(ADXSJD_OBJ));
	ADXCRS_Unlock();
}
