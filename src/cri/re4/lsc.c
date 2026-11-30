/* P4 twin port: src/cri/re4/lsc.c -> src/cri/re4/lsc.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/lsc.c */
#include "cri_xpt.h"
#include "lsc.h"
#include <string.h>
void (*lsc_stat_func)(void *obj1, void *obj2);
void *lsc_stat_obj1;
void *lsc_stat_obj2;

// FUN_0055DB20
void LSC_CallStatFunc(void)
{
	if (lsc_stat_func != NULL) {
		lsc_stat_func(lsc_stat_obj1, lsc_stat_obj2);
	}
}

extern void func_0055dbe8(Char8 *fmt, ...);

// FUN_0055DA48
void LSC_SetFlowLimit(LSC lsc, Sint32 min_val)
{
	if (lsc == NULL) {
		func_0055dbe8("E2005012819: Illigal parameter lsc=NULL\n");
		return;
	}
	if (min_val < 0 || min_val > lsc->bufsize) {
		func_0055dbe8("E2005012820: Illigal parameter min_val=%d\n", min_val);
		return;
	}
	lsc->min_val = min_val;
}

extern void func_0055dbe8(Char8 *fmt, ...);

// FUN_0055D918
Sint32 LSC_GetStmStat(LSC lsc, Sint32 id)
{
	Sint32 i;

	if (lsc == NULL) {
		func_0055dbe8("E2005012815: Illigal parameter lsc=NULL\n");
		return -1;
	}
	for (i = 0; i < LSC_MAX_ENTRY; i++) {
		if (lsc->tbl[i].id == id) {
			break;
		}
	}
	if (i == LSC_MAX_ENTRY) {
		func_0055dbe8("E2005012816: Can not find stream ID =%d\n", id);
		return -1;
	}
	return lsc->tbl[i].stat;
}

extern void func_0055dbe8(Char8 *fmt, ...);

extern void lsc_ClearEntry(LSC lsc);

// FUN_0055D5C0
void lsc_ClearEntry(LSC lsc)
{
	if (lsc == NULL) {
		func_0055dbe8("E2005012805: Illigal parameter lsc=NULL\n");
		return;
	}
	if (lsc->stat == LSC_STAT_STOP) {
		lsc->wr_idx = 0;
		lsc->rd_idx = 0;
		lsc->num_stm = 0;
	}
}

extern void LSC_Stop(LSC lsc);

extern void func_0055dbe8(Char8 *fmt, ...);

// FUN_0055D668
void LSC_Stop(LSC lsc)
{
	if (lsc == NULL) {
		func_0055dbe8("E2005012807: Illigal parameter lsc=NULL\n");
		return;
	}
	if (lsc->stat == LSC_STAT_STOP) {
		return;
	}
	lsc->stat = LSC_STAT_STOP;
	if (lsc->stm != NULL && lsc->stm_start == 1) {
		ADXSTM_Stop(lsc->stm);
		lsc->stm_start = 0;
	}
	lsc->cur_nsct = 0;
	lsc_ClearEntry(lsc);
	lsc->pad34 = 0;
}

extern void func_0055dbe8(Char8 *fmt, ...);

// FUN_0055D428
Sint32 LSC_EntryFileRange(LSC lsc, Char8 *fname, void *dir, Sint32 ofst, Sint32 nsct)
{
	LSC_ENTRY *ent;
	Sint32 id;
	Sint32 pos;
	Uint32 len;
	Sint32 i;

	if (lsc == NULL) {
		func_0055dbe8("E2005012803: Illigal parameter lsc=NULL\n");
		return -1;
	}
	if (lsc->num_stm >= LSC_MAX_ENTRY) {
		return -1;
	}
	if (fname == NULL) {
		func_0055dbe8("E2005012804: Illigal parameter fname=%s\n", fname);
		return -1;
	}
	ent = &lsc->tbl[lsc->wr_idx];
	ent->fname = fname;
	pos = (lsc->wr_idx + 15) % LSC_MAX_ENTRY;
	id = (lsc->tbl[pos].id == LSC_ID_MAX) ? 0 : lsc->tbl[pos].id + 1;
	ent->id = id;
	len = strlen(fname);
	ent->fname_sum = 0;
	for (i = 0; i < len; i++) {
		ent->fname_sum += (Uint8)fname[i];
	}
	ent->ofst = ofst;
	ent->nsct = nsct;
	ent->pos = 0;
	ent->stat = LSC_ENT_WAIT;
	ent->dir = dir;
	lsc->num_stm++;
	lsc->wr_idx = (lsc->wr_idx + 1) % LSC_MAX_ENTRY;
	if (lsc->stat == LSC_STAT_PREP) {
		lsc->stat = LSC_STAT_EXEC;
	}
	return id;
}

// FUN_0055D3A8
void LSC_Destroy(LSC lsc)
{
	if (lsc == NULL) {
		return;
	}
	LSC_Stop(lsc);
	lsc->used = 0;
	memset(lsc, 0, sizeof(LSC_OBJ));
}

extern LSC lsc_SearchFreeObj(void);

extern void func_0055dbe8(Char8 *fmt, ...);

// FUN_0055D2A0
LSC LSC_Create(SJ sj)
{
	Sint32 msk;
	LSC_OBJ *lsc;
	Sint32 i;

	if (sj == NULL) {
		func_0055dbe8("E2005012801: Illigal parameter=sj (LSC_Create)\n");
		return NULL;
	}
	LSC_LockCrs(&msk);
	lsc = lsc_SearchFreeObj();
	if (lsc == NULL) {
		func_0055dbe8("E2005012802: Not enough instance (LSC_Create)\n");
	} else {
		lsc->sj = sj;
		lsc->stat = LSC_STAT_STOP;
		lsc->bufsize = SJ_GetNumData(sj, 0) + SJ_GetNumData(sj, 1);
		lsc->min_val = lsc->bufsize * 8 / 10;
		for (i = 0; i < LSC_MAX_ENTRY; i++) {
			lsc->tbl[i].stat = LSC_ENT_WAIT;
		}
		lsc->used = 1;
	}
	LSC_UnlockCrs(&msk);
	return lsc;
}
