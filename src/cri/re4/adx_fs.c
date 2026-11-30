/* P4 twin port: src/cri/re4/adx_fs.c -> src/cri/re4/adx_fs.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_fs.c */
#include "adx_f.h"
#include <string.h>
extern void func_00546058(ADXSTM stm);

extern void adxf_SetCmdHstry(Sint32 cmd, Sint32 sub, ADXF adxf, Sint32 prm1, Sint32 prm2);

// FUN_0053B5D0
void adxf_SetCmdHstry(Sint32 cmd, Sint32 sub, ADXF adxf, Sint32 prm1, Sint32 prm2)
{
	ADXF_CMD_HSTRY *h;

	adxf_hstry_no %= ADXF_CMD_HSTRY_NUM;
	h = &adxf_cmd_hstry[adxf_hstry_no];
	if (sub == 0) {
		adxf_cmd_ncall[cmd]++;
	}
	h->cmd = cmd;
	h->sub = sub;
	h->ncall = adxf_cmd_ncall[cmd];
	h->adxf = adxf;
	h->prm1 = prm1;
	h->prm2 = prm2;
	adxf_hstry_no++;
}

// FUN_0053B6B0
Sint32 adxf_ChkPrmPt(Sint32 ptid, void *ptinfo)
{
	if ((Uint32)ptid >= ADXF_MAX_PTINFO) {
		ADXERR_CallErrFunc1("E9040801:partition ID is range outside.(adxf_ChkPrmPt)");
		return -3;
	}
	if (ptinfo == NULL) {
		ADXERR_CallErrFunc1("E9040802:'ptinfo' is NULL.(adxf_ChkPrmPt)");
		return -3;
	}
	return 0;
}

extern void ADXF_Stop(ADXF adxf);

extern void ADXF_Close(ADXF adxf);

// FUN_0053CE00
void ADXF_Close(ADXF adxf)
{
	ADXSTM stm;

	adxf_SetCmdHstry(ADXF_CMD_CLOSE, 0, adxf, -1, -1);
	if (adxf == NULL) {
		return;
	}
	if (adxf->stat == ADXF_STAT_READING) {
		ADXF_Stop(adxf);
	}
	if (adxf->stm != NULL) {
		adxf->used = 0;
		stm = adxf->stm;
		adxf->stm = NULL;
		ADXSTM_ReleaseFile(stm);
		func_00546058(stm);
	}
	memset(adxf, 0, sizeof(ADXF_OBJ));
	adxf_SetCmdHstry(ADXF_CMD_CLOSE, 1, adxf, -1, -1);
}

// FUN_0053CEE0
void ADXF_CloseAll(void)
{
	Sint32 i;
	ADXF adxf;

	for (i = 0; i < ADXF_MAX_OBJ; i++) {
		adxf = &adxf_obj[i];
		if (adxf->used == 1) {
			ADXF_Close(adxf);
		}
	}
}
