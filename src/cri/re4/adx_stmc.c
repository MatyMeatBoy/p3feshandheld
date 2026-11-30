/* P4 twin port: src/cri/re4/adx_stmc.c -> src/cri/re4/adx_stmc.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_stmc.c */
#include "cri_xpt.h"
#include "sj.h"
#include "adx_stm.h"
#include "adx_t.h"
#include <string.h>
extern void func_00545bf0(void);
extern void func_00545c08(void);
extern void func_00545c38(void);
extern void func_00564978(void);
extern void func_00545c40(void);
extern void func_00564990(void);
extern void func_0053e0b8(void);
#define ADXSTM_SCT_SHIFT 11

typedef struct ADXSTM_OBJ {
	Sint8 used;                /* 0x00 */
	Sint8 stat;                /* 0x01 */
	Sint8 rd_flg;              /* 0x02 read request outstanding */
	Sint8 rtry_cnt;            /* 0x03 */
	SJ sj;                     /* 0x04 */
	void *fs;                  /* 0x08 */
	Sint32 ofst;               /* 0x0C file offset (sectors) */
	Sint32 fsize;              /* 0x10 bytes */
	Sint32 nsct;               /* 0x14 */
	Sint32 rd_max;             /* 0x18 chunk request size */
	Sint32 rd_min;             /* 0x1C buffer level below which reads are issued */
	Sint32 rd_nsct;            /* 0x20 sectors of the outstanding request */
	SJCK ck;                   /* 0x24 */
	Sint32 rd_lim;             /* 0x2C sectors per request */
	Sint32 eos_nsct;           /* 0x30 */
	Sint32 rd_byte;            /* 0x34 total bytes read */
	void (*eos_func)(void *obj); /* 0x38 */
	void *eos_obj;             /* 0x3C */
	Sint32 buf_size;           /* 0x40 */
	Sint8 x44;                 /* 0x44 */
	Sint8 bind_req;            /* 0x45 */
	Sint8 release_req;         /* 0x46 */
	Sint8 start_req;           /* 0x47 */
	Sint8 stop_req;            /* 0x48 */
	Sint8 bound;               /* 0x49 */
	Sint8 rtim;                /* 0x4A */
	Uint8 pad4b;
	Sint32 x4c;
	const Char8 *fname;        /* 0x50 */
	void *dir;                 /* 0x54 */
	Sint32 pos;                /* 0x58 */
	Uint32 lim_nsct;           /* 0x5C */
} ADXSTM_OBJ;

extern void adxstm_stop_nw(ADXSTM stm);

// FUN_005465D0
void adxstm_stop_nw(ADXSTM stm)
{
	func_00545bf0();
	if (stm->stat == ADXSTM_STAT_EXEC && stm->rd_flg == 1) {
		stm->stop_req = 1;
		if (stm->start_req == 1) {
			stm->start_req = 0;
		}
	} else {
		stm->stat = ADXSTM_STAT_PREP;
	}
	func_00545c08();
}

extern void ADXSTM_Stop(ADXSTM stm);

extern void func_005465a0(ADXSTM stm);

extern void adxstm_release_nw(ADXSTM stm);

// FUN_005462A0
void adxstm_release_nw(ADXSTM stm)
{
	func_005465a0(stm);
	func_00545bf0();
	if (stm->bound == 1) {
		stm->release_req = 1;
	}
	stm->bind_req = 0;
	func_00545c08();
}

extern void adxstm_release(ADXSTM stm);

extern void func_00546270(ADXSTM stm);

// FUN_00546310
void adxstm_release(ADXSTM stm)
{
	ADXSTM_Stop(stm);
	func_00546270(stm);
	for (;;) {
		if (stm->bound == 0) {
			break;
		}
		func_0053e0b8();
	}
}

extern void adxstm_BindFileNw(ADXSTM stm, const Char8 *fname, void *dir, Sint32 ofst, Sint32 nsct);

extern void func_00546238(ADXSTM stm, const Char8 *fname, void *dir, Sint32 ofst, Sint32 nsct);

extern void func_00565058(ADXSTM stm, const Char8 *fname, void *dir, Sint32 ofst, Sint32 nsct);

// FUN_00546150
void adxstm_BindFileNw(ADXSTM stm, const Char8 *fname, void *dir, Sint32 ofst, Sint32 nsct)
{
	func_00545bf0();
	stm->ofst = ofst;
	stm->fsize = nsct << ADXSTM_SCT_SHIFT;
	stm->nsct = nsct;
	stm->fname = fname;
	stm->dir = dir;
	stm->bind_req = 1;
	func_00545c08();
}

// FUN_005460E0
void ADXSTM_BindFileNw(ADXSTM stm, const Char8 *fname, void *dir, Sint32 ofst, Sint32 nsct)
{
	func_00545c38();
	adxstm_BindFileNw(stm, fname, dir, ofst, nsct);
	func_00545c40();
}

// FUN_005461C8
void func_005461c8(ADXSTM stm, const Char8 *fname, void *dir, Sint32 ofst, Sint32 nsct)
{
	func_00545c38();
	func_00546238(stm, fname, dir, ofst, nsct);
	func_00545c40();
}

// FUN_00564FE8
void func_00564fe8(ADXSTM stm, const Char8 *fname, void *dir, Sint32 ofst, Sint32 nsct)
{
	func_00564978();
	func_00565058(stm, fname, dir, ofst, nsct);
	func_00564990();
}

extern void ADXSTM_ReleaseFile(ADXSTM stm);

// FUN_00546088
void ADXSTM_Destroy(ADXSTM stm)
{
	if (stm == NULL) {
		return;
	}
	ADXSTM_Stop(stm);
	ADXSTM_ReleaseFile(stm);
	stm->used = 0;
	memset(stm, 0, sizeof(ADXSTM_OBJ));
}
