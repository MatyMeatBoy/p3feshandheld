/* P4 twin port: src/cri/re4/cri_cvfs.c -> src/cri/re4/cri_cvfs.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/cri_cvfs.c */
#include "cri_xpt.h"
#include <string.h>
#include <stdio.h>
#include "cvfs.h"
#define CVFS_MAX_DEV 32
#define CVFS_DEVNAME_LEN 12

typedef void (*CVFS_USRERRFN)(void *obj, const Char8 *msg, void *hn);

typedef struct {
	void (*ExecServer)(void);                                       /* 0x00 */
	void (*EntryErrFunc)(CVFS_ERRFUNC func, void *obj);             /* 0x04 */
	Sint32 (*GetFileSize)(const Char8 *fname);                      /* 0x08 */
	Sint32 (*GetFreeSize)(const Char8 *devname);                    /* 0x0C retail 004e262c lw $s0,0xc($s0) */
	void *(*Open)(const Char8 *fname, void *dir, Sint32 rw);        /* 0x10 */
	void (*Close)(void *hn);                                        /* 0x14 */
	Sint32 (*Seek)(void *hn, Sint32 pos, Sint32 type);              /* 0x18 */
	Sint32 (*Tell)(void *hn);                                       /* 0x1C */
	Sint32 (*ReqRd)(void *hn, Sint32 nsct, void *buf);              /* 0x20 */
	Sint32 (*ReqWr)(void *hn, Sint32 nsct, void *buf);              /* 0x24 */
	void (*StopTr)(void *hn);                                       /* 0x28 */
	Sint32 (*GetStat)(void *hn);                                    /* 0x2C */
	Sint32 (*GetSctLen)(void *hn);                                  /* 0x30 */
	void (*SetSctLen)(void *hn, Sint32 sctlen);                     /* 0x34 */
	Sint32 (*GetNumTr)(void *hn);                                   /* 0x38 */
	Sint32 (*ChangeDir)(const Char8 *dirname);                      /* 0x3C */
	Sint32 (*IsExistFile)(const Char8 *fname);                      /* 0x40 retail 004e28d8 lw $v0,0x40($s0) */
	Sint32 (*GetNumFiles)(void);                                    /* 0x44 retail 004e29d8 lw $s0,0x44($s0) */
	Sint32 (*LoadDirInfo)(const Char8 *name, void *inf, Sint32 num);/* 0x48 */
	Sint32 (*GetMaxByteRate)(void *hn);                             /* 0x4C retail 004e2b2c lw $v0,0x4c($v0) */
	Sint32 (*MakeDir)(const Char8 *dirname);                        /* 0x50 */
	Sint32 (*RemoveDir)(const Char8 *dname);                        /* 0x54 */
	Sint32 (*DeleteFile)(const Char8 *fname);                       /* 0x58 */
	Sint32 (*GetFileSizeEx)(const Char8 *fname, void *size);        /* 0x5C retail 004e2494 lw $v0,0x5c($s0) */
	Sint32 (*OptFn)(void *hn, Sint32 fnid, Sint32 a, Sint32 b);     /* 0x60 retail 004e2e7c lw $v0,0x60($v1) */
	Sint32 (*OptFn2)(void *hn, Sint32 fnid, Sint32 a, Sint32 b);    /* 0x64 retail 004e2ee4 lw $v0,0x64($v0) */
} CVFS_DEVIF;

typedef struct {
	CVFS_DEVIF *vtbl;          /* 0x00 */
	Char8 name[CVFS_DEVNAME_LEN]; /* 0x04 */
} CVFS_DEV;

CVFS_USRERRFN cvfs_errfn;
static void *cvfs_errobj;
static CVFS_DEV cvfs_tbl[CVFS_MAX_DEV];

// FUN_00556608
void cvFsExecServer(void)
{
	Sint32 i;
	CVFS_DEV *dev;

	for (i = 0; i < CVFS_MAX_DEV; i++) {
		dev = &cvfs_tbl[i];
		if (dev->vtbl != NULL && dev->vtbl->ExecServer != NULL) {
			dev->vtbl->ExecServer();
		}
	}
}

// FUN_005558E8
void cvFsCallUsrErrFn(void *obj, const Char8 *msg, void *hn)
{
	if (cvfs_errfn != NULL) {
		cvfs_errfn(cvfs_errobj, msg, hn);
	}
}
