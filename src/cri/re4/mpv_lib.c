/* P4 twin port: src/cri/re4/mpv_lib.c -> src/cri/re4/mpv_lib.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mpv_lib.c */
#include "cri_xpt.h"
#define MPV_OBJ_SIZE 0x1380
#define MPV_COND_NUM 16
#define MPV_STAT_READY 2

typedef struct {
	void (*func)(void *obj, Sint32 code);
	void *obj;
	Sint32 code;
	Sint32 reserved[2];
} MPVERR_INF;

typedef struct {
	Uint8 pad0[0x18];
	Sint32 cnt0;                    /* 0x18 */
	Sint32 cnt1;                    /* 0x1C */
	Uint8 pad20[0x2C - 0x20];
	Float64 *blk;                   /* 0x2C */
	void *tbl;                      /* 0x30 */
	Uint8 pad34[0x48 - 0x34];
	Uint8 *work;                    /* 0x48 */
} DCT_PA;

typedef struct {
	Sint32 x00, x04, x08, x0c, x10, x14, x18, x1c, x20, x24, x28, x2c, x30, x34;
	Sint32 x38;
	Sint32 x3c, x40, x44;
	Sint32 x48, x4c;
	Sint16 x50, x52;
	Uint8 x54;
	Sint8 x55, x56, x57;
	Uint8 x58, x59, x5a, x5b, x5c;
	Uint8 x5d;
	Sint8 x5e, x5f, x60;
	Uint8 x61;
	Uint8 x62, x63, x64;
	Uint8 pad65[0x80 - 0x65];
} MPV_PICATR;

typedef struct {
	Uint8 pad0[0x1100];
	Uint16 bitmsk[16];              /* 0x1100 */
	Sint8 zigzag[64];               /* 0x1120 */
	Uint8 scale[0x100];             /* 0x1160 */
	Uint8 group_tbl[32];            /* 0x1260 */
	Uint8 rl[0x30];                 /* 0x1280 */
	Uint8 vlc[0x1860 - 0x12B0];     /* 0x12B0 */
	Uint32 clip[0x60];              /* 0x1860 */
	Uint32 clip_base[0x1C60 - 0x19E0]; /* 0x19E0 */
} MPV_IXA;

typedef struct MPV_OBJ {
	Uint8 pad0[0x10];
	Uint32 *rl_8;                   /* 0x010 run/level VLC tables */
	Uint32 *rl_4;                   /* 0x014 */
	Uint32 *rl_2;                   /* 0x018 */
	Uint32 *rl_1;                   /* 0x01C */
	Uint32 *rl_0a;                  /* 0x020 */
	Uint32 *rl_0b;                  /* 0x024 */
	Uint32 *rl_0c;                  /* 0x028 */
	Sint8 *zigzag;                  /* 0x02C */
	Uint16 *bitmsk;                 /* 0x030 */
	Uint8 *scale;                   /* 0x034 */
	Uint8 *group_tbl;               /* 0x038 */
	void *rl;                       /* 0x03C */
	Uint8 *clip_base;               /* 0x040 */
	Uint8 pad44[0x78 - 0x44];
	DCT_PA dctpa;                   /* 0x078 DCT parameters (DCT_FsriInitPa) */
	Uint8 padC4[0x110 - 0xC4];
	Uint8 *mc_clip;                 /* 0x110 */
	Uint8 *mc_buf0;                 /* 0x114 */
	Uint8 *mc_work;                 /* 0x118 */
	Uint8 *mc_work2;                /* 0x11C */
	Uint8 pad120[0x188 - 0x120];
	Sint32 stat;                    /* 0x188 */
	Sint32 x18c;                    /* 0x18C */
	Sint32 cond[MPV_COND_NUM];      /* 0x190 */
	MPV_PICATR picatr;              /* 0x1D0 */
	MPVERR_INF errinf;              /* 0x250 */
	Uint8 pad264[0x2E4 - 0x264];
	Sint32 x2e4;                    /* 0x2E4 */
	Uint8 pad2E8[0x358 - 0x2E8];
	Sint32 x358;                    /* 0x358 */
	Sint32 x35c;                    /* 0x35C */
	Sint32 x360;                    /* 0x360 */
	Sint32 x364;                    /* 0x364 */
	Uint8 *tbl368[6];               /* 0x368 */
	Uint8 mcbuf[0x680 - 0x380];     /* 0x380 */
	Float64 blk[6][32];             /* 0x680 */
	Uint8 intra_iqm[64];            /* 0xC80 */
	Uint8 nintra_iqm[64];           /* 0xCC0 */
	Uint8 work[0x1300 - 0xD00];     /* 0xD00 */
	Sint32 x1300;                   /* 0x1300 */
	Sint32 x1304;                   /* 0x1304 */
	Uint8 pad1308[0x1314 - 0x1308];
	Sint32 x1314;                   /* 0x1314 */
	void *intra_func;               /* 0x1318 */
	void *nintra_func;              /* 0x131C */
	Sint32 pad1320;
	Sint32 x1324;                   /* 0x1324 */
	void *dctbl_y;                  /* 0x1328 */
	void *dctbl_c;                  /* 0x132C */
	void *m2v;                      /* 0x1330 */
	Uint8 pad1334[MPV_OBJ_SIZE - 0x1334];
} MPV_OBJ;

typedef MPV_OBJ *MPV;

typedef struct {
	Sint32 cond[MPV_COND_NUM + 1];  /* 0x00 default conditions (copy of mpvlib_cond_dfl) */
	Sint32 use_lc_work;             /* 0x44 place the work in the locked cache */
	Uint32 hid2;                    /* 0x48 */
	void *hn_end;                   /* 0x4C */
	MPV_IXA *ixa;                   /* 0x50 */
	Sint32 nhn;                     /* 0x54 */
	MPV_OBJ *hn;                    /* 0x58 */
} MPVLIB_WORK;

extern Sint32 MPVERR_SetCode(MPV mpv, Sint32 code);
static MPV mpvlib_mpvobj;
static MPVLIB_WORK mpvlib_libwork;

extern Sint32 MPVLIB_CheckHn(MPV mpv);

// FUN_0057B7F0
Sint32 MPVLIB_CheckHn(MPV mpv)
{
	mpvlib_mpvobj = mpv;
	if (mpv == NULL) {
		return -1;
	}
	if (mpv->stat != MPV_STAT_READY) {
		return -1;
	}
	return 0;
}

// FUN_0057B760
Sint32 MPV_GetCond(MPV mpv, Sint32 id, Sint32 *val)
{
	Sint32 *cond;

	if (mpv == NULL) {
		cond = mpvlib_libwork.cond;
	} else {
		if (MPVLIB_CheckHn(mpv) != 0) {
			return MPVERR_SetCode(NULL, 0xFF030210);
		}
		cond = mpv->cond;
	}
	*val = cond[id];
	return 0;
}
