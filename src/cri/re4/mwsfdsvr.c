/* P4 twin port: src/cri/re4/mwsfdsvr.c -> src/cri/re4/mwsfdsvr.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mwsfdsvr.c */
#include "cri_xpt.h"
#include "sj.h"
#include "mwsfd.h"
#include "adx_stm.h"
extern Sint32 MWSTM_GetStat(ADXSTM stm);
extern void MWSTM_SetFileRange(ADXSTM stm, const Char8 *fname, void *dir, Sint32 ofst, Sint32 nsct);
extern Sint32 MWSTM_ReqStart(ADXSTM stm);
extern void MWSFCRE_SetSupplySj(MWPLY mwply);

// FUN_005860E8
void MWSFSVR_SetMwsfdSvrFlg(Sint32 flg)
{
	MWSFD_LIBWORK *lw;

	lw = MWSFLIB_GetLibWorkPtr();
	lw->svr_flg = flg;
}

// FUN_00585960
Sint32 mwsfd_StartStm(MWPLY mwply)
{
	if (MWSTM_GetStat(mwply->stm) == ADXSTM_STAT_EXEC) {
		return -1;
	}
	if (mwply->sji != NULL) {
		SJ_Reset(mwply->sji);
	}
	MWSTM_SetFileRange(mwply->stm, mwply->fname, mwply->dir, mwply->ofst, mwply->nsct);
	if (MWSTM_ReqStart(mwply->stm) == -1) {
		mwply->stat = MWSFD_STAT_ERROR;
		MWSFLIB_SetErrCode(-102);
		MWSFSVM_Error("E211141 MWSTM_ReqStart: can't start '%s'", mwply->fname);
		mwply->stm_start_req = 0;
		return -1;
	}
	MWSFCRE_SetSupplySj(mwply);
	return 1;
}
