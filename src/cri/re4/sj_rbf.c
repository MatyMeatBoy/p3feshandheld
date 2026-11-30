/* P4 twin port: src/cri/re4/sj_rbf.c -> src/cri/re4/sj_rbf.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sj_rbf.c */
#include "cri_xpt.h"
#include "sj.h"
#include <string.h>

typedef struct {
	SJ_IF *vtbl;                              /* 0x00 */
	Sint32 used;                              /* 0x04 */
	const SJUUID *uuid;                       /* 0x08 */
	Sint32 ndata;                             /* 0x0C data bytes in the buffer */
	Sint32 nfree;                             /* 0x10 free bytes in the buffer */
	Sint32 wrofs;                             /* 0x14 next free (write) position */
	Sint32 rdofs;                             /* 0x18 next data (read) position */
	Uint8 *buf;                               /* 0x1C */
	Sint32 bsize;                             /* 0x20 */
	Sint32 xsize;                             /* 0x24 extra bytes mirroring the buffer start */
	Sint32 flow[2][2];                        /* 0x28 [id][0 = got, 1 = put] byte counters */
	void (*errfunc)(void *obj, Char8 *msg);   /* 0x38 */
	void *errobj;                             /* 0x3C */
} SJRBF_OBJ;

extern void sjrbf_GetChunk(SJRBF_OBJ *sj, Sint32 id, Sint32 nbyte, SJCK *ck);

extern void func_00539848(void);

extern void func_0053efc0(SJRBF_OBJ *sj, Sint32 id, Sint32 nbyte, SJCK *ck);

extern void func_00539850(void);

extern void func_0053f358(SJRBF_OBJ *sj, Sint32 id, Sint32 nbyte, SJCK *ck);

extern void func_0054b230(SJRBF_OBJ *sj, Sint32 id, Sint32 nbyte, SJCK *ck);

extern void func_0055ea80(void);

extern void func_0055f028(SJRBF_OBJ *sj, Sint32 id, Sint32 nbyte, SJCK *ck);

extern void func_0055ea98(void);

extern void func_005617c0(void);

extern void func_00561db8(SJRBF_OBJ *sj, Sint32 id, Sint32 nbyte, SJCK *ck);

extern void func_005617d8(void);

extern void func_005626e0(SJRBF_OBJ *sj, Sint32 id, Sint32 nbyte, SJCK *ck);

extern void func_00563530(SJRBF_OBJ *sj, Sint32 id, Sint32 nbyte, SJCK *ck);

// FUN_0053EF60
void func_0053ef60(SJRBF_OBJ *sj, Sint32 id, Sint32 nbyte, SJCK *ck)
{
	func_00539848();
	func_0053efc0(sj, id, nbyte, ck);
	func_00539850();
}

// FUN_0053F2F8
void func_0053f2f8(SJRBF_OBJ *sj, Sint32 id, Sint32 nbyte, SJCK *ck)
{
	func_00539848();
	func_0053f358(sj, id, nbyte, ck);
	func_00539850();
}

// FUN_0054B1D0
void func_0054b1d0(SJRBF_OBJ *sj, Sint32 id, Sint32 nbyte, SJCK *ck)
{
	func_00539848();
	func_0054b230(sj, id, nbyte, ck);
	func_00539850();
}

// FUN_0055EFC8
void func_0055efc8(SJRBF_OBJ *sj, Sint32 id, Sint32 nbyte, SJCK *ck)
{
	func_0055ea80();
	func_0055f028(sj, id, nbyte, ck);
	func_0055ea98();
}

// FUN_00561D58
void func_00561d58(SJRBF_OBJ *sj, Sint32 id, Sint32 nbyte, SJCK *ck)
{
	func_005617c0();
	func_00561db8(sj, id, nbyte, ck);
	func_005617d8();
}

// FUN_00562680
void func_00562680(SJRBF_OBJ *sj, Sint32 id, Sint32 nbyte, SJCK *ck)
{
	func_005617c0();
	func_005626e0(sj, id, nbyte, ck);
	func_005617d8();
}

// FUN_005634D0
void func_005634d0(SJRBF_OBJ *sj, Sint32 id, Sint32 nbyte, SJCK *ck)
{
	func_005617c0();
	func_00563530(sj, id, nbyte, ck);
	func_005617d8();
}

extern void sjrbf_Reset(SJRBF_OBJ *sj);

extern void func_0053b598(void);

extern void cvFs_add_default_device_inner(SJRBF_OBJ *sj);

extern void func_0053b5a0(void);

extern void func_0053b408(SJRBF_OBJ *sj);

extern void func_0053b528(SJRBF_OBJ *sj);

extern void func_0053e088(void);

extern void ADXF_Close(SJRBF_OBJ *sj);

extern void func_0053e0a0(void);

extern void func_00539848(void);

extern void func_0053f178(SJRBF_OBJ *sj);

extern void func_00539850(void);

extern void func_0053f5b0(SJRBF_OBJ *sj);

extern void func_00545c38(void);

extern void ADXSTM_Destroy(SJRBF_OBJ *sj);

extern void func_00545c40(void);

extern void adxstm_release_nw(SJRBF_OBJ *sj);

extern void adxstm_release(SJRBF_OBJ *sj);

extern void adxstm_stop_nw(SJRBF_OBJ *sj);

extern void func_00546668(SJRBF_OBJ *sj);

extern void cvFs_sync_open_wait(SJRBF_OBJ *sj);

extern void func_00547a58(SJRBF_OBJ *sj);

extern void ADXT_Destroy(SJRBF_OBJ *sj);

extern void func_005485d8(SJRBF_OBJ *sj);

extern void func_005486a8(SJRBF_OBJ *sj);

extern void ADXT_SetTimeMode(SJRBF_OBJ *sj);

extern void func_005497e0(SJRBF_OBJ *sj);

extern void func_005499b0(SJRBF_OBJ *sj);

extern void func_0054a090(SJRBF_OBJ *sj);

extern void func_0054a5c8(SJRBF_OBJ *sj);

extern void func_0054a6b0(SJRBF_OBJ *sj);

extern void func_0054afd8(SJRBF_OBJ *sj);

extern void func_0054ca08(SJRBF_OBJ *sj);

extern void func_005546f0(void);

extern void func_005555a0(SJRBF_OBJ *sj);

extern void func_00554708(void);

extern void func_0055ea80(void);

extern void func_0055eb68(SJRBF_OBJ *sj);

extern void func_0055ea98(void);

extern void func_0055ebd8(SJRBF_OBJ *sj);

extern void func_0055ed68(SJRBF_OBJ *sj);

extern void func_0055edb8(SJRBF_OBJ *sj);

extern void func_005617c0(void);

extern void func_00561ab0(SJRBF_OBJ *sj);

extern void func_005617d8(void);

extern void func_00561ca8(SJRBF_OBJ *sj);

extern void func_005624e0(SJRBF_OBJ *sj);

extern void func_005625b0(SJRBF_OBJ *sj);

extern void func_00563100(SJRBF_OBJ *sj);

extern void func_005632f8(SJRBF_OBJ *sj);

// FUN_0053B220
void cvFs_init_wrapper(SJRBF_OBJ *sj)
{
	func_0053b598();
	cvFs_add_default_device_inner(sj);
	func_0053b5a0();
}

// FUN_0053B3D8
void func_0053b3d8(SJRBF_OBJ *sj)
{
	func_0053b598();
	func_0053b408(sj);
	func_0053b5a0();
}

// FUN_0053B4F8
void func_0053b4f8(SJRBF_OBJ *sj)
{
	func_0053b598();
	func_0053b528(sj);
	func_0053b5a0();
}

// FUN_0053CDD0
void func_0053cdd0(SJRBF_OBJ *sj)
{
	func_0053e088();
	ADXF_Close(sj);
	func_0053e0a0();
}

// FUN_0053F148
void func_0053f148(SJRBF_OBJ *sj)
{
	func_00539848();
	func_0053f178(sj);
	func_00539850();
}

// FUN_0053F580
void func_0053f580(SJRBF_OBJ *sj)
{
	func_00539848();
	func_0053f5b0(sj);
	func_00539850();
}

// FUN_00546058
void func_00546058(SJRBF_OBJ *sj)
{
	func_00545c38();
	ADXSTM_Destroy(sj);
	func_00545c40();
}

// FUN_00546270
void func_00546270(SJRBF_OBJ *sj)
{
	func_00545c38();
	adxstm_release_nw(sj);
	func_00545c40();
}

// FUN_005462E0
void ADXSTM_ReleaseFile(SJRBF_OBJ *sj)
{
	func_00545c38();
	adxstm_release(sj);
	func_00545c40();
}

// FUN_005465A0
void func_005465a0(SJRBF_OBJ *sj)
{
	func_00545c38();
	adxstm_stop_nw(sj);
	func_00545c40();
}

// FUN_00546638
void ADXSTM_Stop(SJRBF_OBJ *sj)
{
	func_00545c38();
	func_00546668(sj);
	func_00545c40();
}

// FUN_00547598
void func_00547598(SJRBF_OBJ *sj)
{
	func_00545c38();
	cvFs_sync_open_wait(sj);
	func_00545c40();
}

// FUN_00547A28
void func_00547a28(SJRBF_OBJ *sj)
{
	func_00539848();
	func_00547a58(sj);
	func_00539850();
}

// FUN_00548048
void func_00548048(SJRBF_OBJ *sj)
{
	func_00539848();
	ADXT_Destroy(sj);
	func_00539850();
}

// FUN_005485A8
void func_005485a8(SJRBF_OBJ *sj)
{
	func_00539848();
	func_005485d8(sj);
	func_00539850();
}

// FUN_00548678
void func_00548678(SJRBF_OBJ *sj)
{
	func_00539848();
	func_005486a8(sj);
	func_00539850();
}

// FUN_005487D0
void func_005487d0(SJRBF_OBJ *sj)
{
	func_00539848();
	ADXT_SetTimeMode(sj);
	func_00539850();
}

// FUN_005497B0
void func_005497b0(SJRBF_OBJ *sj)
{
	func_00539848();
	func_005497e0(sj);
	func_00539850();
}

// FUN_00549980
void func_00549980(SJRBF_OBJ *sj)
{
	func_00539848();
	func_005499b0(sj);
	func_00539850();
}

// FUN_0054A060
void func_0054a060(SJRBF_OBJ *sj)
{
	func_00539848();
	func_0054a090(sj);
	func_00539850();
}

// FUN_0054A598
void func_0054a598(SJRBF_OBJ *sj)
{
	func_00539848();
	func_0054a5c8(sj);
	func_00539850();
}

// FUN_0054A680
void func_0054a680(SJRBF_OBJ *sj)
{
	func_00539848();
	func_0054a6b0(sj);
	func_00539850();
}

// FUN_0054AFA8
void func_0054afa8(SJRBF_OBJ *sj)
{
	func_00539848();
	func_0054afd8(sj);
	func_00539850();
}

// FUN_0054C9D8
void func_0054c9d8(SJRBF_OBJ *sj)
{
	func_00539848();
	func_0054ca08(sj);
	func_00539850();
}

// FUN_00555570
void func_00555570(SJRBF_OBJ *sj)
{
	func_005546f0();
	func_005555a0(sj);
	func_00554708();
}

// FUN_0055EB38
void func_0055eb38(SJRBF_OBJ *sj)
{
	func_0055ea80();
	func_0055eb68(sj);
	func_0055ea98();
}

// FUN_0055EBA8
void func_0055eba8(SJRBF_OBJ *sj)
{
	func_0055ea80();
	func_0055ebd8(sj);
	func_0055ea98();
}

// FUN_0055ED38
void func_0055ed38(SJRBF_OBJ *sj)
{
	func_0055ea80();
	func_0055ed68(sj);
	func_0055ea98();
}

// FUN_0055ED88
void func_0055ed88(SJRBF_OBJ *sj)
{
	func_0055ea80();
	func_0055edb8(sj);
	func_0055ea98();
}

// FUN_00561A80
void func_00561a80(SJRBF_OBJ *sj)
{
	func_005617c0();
	func_00561ab0(sj);
	func_005617d8();
}

// FUN_00561C78
void func_00561c78(SJRBF_OBJ *sj)
{
	func_005617c0();
	func_00561ca8(sj);
	func_005617d8();
}

// FUN_005624B0
void func_005624b0(SJRBF_OBJ *sj)
{
	func_005617c0();
	func_005624e0(sj);
	func_005617d8();
}

// FUN_00562580
void func_00562580(SJRBF_OBJ *sj)
{
	func_005617c0();
	func_005625b0(sj);
	func_005617d8();
}

// FUN_005630D0
void func_005630d0(SJRBF_OBJ *sj)
{
	func_005617c0();
	func_00563100(sj);
	func_005617d8();
}

// FUN_005632C8
void func_005632c8(SJRBF_OBJ *sj)
{
	func_005617c0();
	func_005632f8(sj);
	func_005617d8();
}
