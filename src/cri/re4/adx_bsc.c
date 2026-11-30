/* P4 twin port: src/cri/re4/adx_bsc.c -> src/cri/re4/adx_bsc.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_bsc.c */
#include "cri_xpt.h"
#include "adx_b.h"
extern void ADXPD_Reset(ADXPD pd);
extern void ADXPD_Stop(ADXPD pd);
extern void ADXPD_Destroy(ADXPD pd);
extern void func_0054cd20(ADXPD pd, Sint16 *e1, Sint16 *e2, Sint16 *e3);
extern void ADXPD_SetExtPrm(ADXPD pd, Sint16 e1, Sint16 e2, Sint16 e3);
extern void ADXPD_GetDly(ADXPD pd, Sint16 *d0, Sint16 *d1);
extern void ADXPD_SetDly(ADXPD pd, Sint16 *d0, Sint16 *d1);
extern void *memset(void *dst, int c, Uint32 n);
static void (*pl2resetfunc)(ADXB adxb);

// FUN_005383A8
void ADXB_Reset(ADXB adxb)
{
	if (adxb->stat == ADXB_STAT_DONE) {
		ADXPD_Reset(adxb->pd);
		adxb->x8c = 0;
		adxb->stat = ADXB_STAT_STOP;
	}
}

// FUN_00538360
void ADXB_Stop(ADXB adxb)
{
	if (adxb->xdc != NULL) {
		pl2resetfunc(adxb);
	}
	ADXPD_Stop(adxb->pd);
	adxb->stat = ADXB_STAT_STOP;
}

// FUN_005380A0
void ADXB_RestoreSnapshot(ADXB adxb)
{
	ADXPD_SetDly(adxb->pd, adxb->dly[0], adxb->dly[1]);
	ADXPD_SetExtPrm(adxb->pd, adxb->extprm[0], adxb->extprm[1], adxb->extprm[2]);
}

// FUN_00538060
void ADXB_TakeSnapshot(ADXB adxb)
{
	ADXPD_GetDly(adxb->pd, adxb->dly[0], adxb->dly[1]);
	func_0054cd20(adxb->pd, &adxb->extprm[0], &adxb->extprm[1], &adxb->extprm[2]);
}

// FUN_005379B0
void ADXB_Destroy(ADXB adxb)
{
	ADXPD pd;

	if (adxb == NULL) {
		return;
	}
	pd = adxb->pd;
	adxb->pd = NULL;
	ADXPD_Destroy(pd);
	memset(adxb, 0, sizeof(ADXB_OBJ));
	adxb->used = 0;
}
