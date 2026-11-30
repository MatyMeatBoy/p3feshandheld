/* P4 twin port: src/cri/re4/adx_bahx.c -> src/cri/re4/adx_bahx.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_bahx.c */
#include "adx_b.h"
void (*ahxsetsjifunc)(void *ahx, void *sji);
void (*ahxsetdecsmplfunc)(void *ahx, Sint32 nsmpl);
void (*ahxexecfunc)(ADXB_OBJ *adxb);

// FUN_00536058
void ADXB_ExecOneAhx(ADXB_OBJ *adxb)
{
	ahxexecfunc(adxb);
}

// FUN_00535FF0
void ADXB_SetAhxDecSmpl(ADXB_OBJ *adxb, Sint32 nsmpl)
{
	if (adxb->ahx != NULL) {
		ahxsetdecsmplfunc(adxb->ahx, nsmpl);
	}
	adxb->nsmpl = nsmpl;
	adxb->nsmpl96 = nsmpl / 96;
}

// FUN_00535FC0
void func_00535fc0(void *decoder, void *sji)
{
	if (((ADXB_OBJ *)decoder)->ahx != NULL) {
		ahxsetsjifunc(((ADXB_OBJ *)decoder)->ahx, sji);
	}
}

// FUN_00536080
void ADXB_AhxTermSupply(void *decoder, void *sji)
{
	if (((ADXB_OBJ *)decoder)->ahx != NULL) {
		ahxsetsjifunc(((ADXB_OBJ *)decoder)->ahx, sji);
	}
}
