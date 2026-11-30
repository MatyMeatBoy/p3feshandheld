/* P4 twin port: src/cri/re4/adx_sje.c -> src/cri/re4/adx_sje.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_sje.c */
#include <string.h>
#include "cri_xpt.h"
#include "sj.h"
#define ADXSJE_MAX_OBJ 8
#define ADXSJE_MAX_FLT 16
#define ADXSJE_MAX_NCH 2
#define ADXSJE_BLK_NSMPL 32

typedef struct {
	Sint8 used;                 /* 0x00 */
	Sint8 x01;
	Sint16 x02;
	Sint16 c1;                  /* 0x04 */
	Sint16 c2;                  /* 0x06 */
	Sint16 h1;                  /* 0x08 */
	Sint16 h2;                  /* 0x0A */
} ADXSJE_IIRFLT;

typedef struct {
	Sint8 used;                 /* 0x00 */
	Sint8 x01;
	Sint16 x02;
	Sint16 c1;                  /* 0x04 */
	Sint16 c2;                  /* 0x06 */
	Sint16 h1;                  /* 0x08 */
	Sint16 h2;                  /* 0x0A */
	Sint32 x0c;
	Sint32 x10;
	Sint32 nsmpl;               /* 0x14 */
	Sint16 buf[ADXSJE_BLK_NSMPL]; /* 0x18 prediction residuals */
	Sint8 q[ADXSJE_BLK_NSMPL];  /* 0x58 quantised residuals */
	Sint32 maxabs;              /* 0x78 */
	Sint16 scale;               /* 0x7C */
	Float64 invscale;           /* 0x80 */
	ADXSJE_IIRFLT *iir;         /* 0x88 */
	Sint32 x8c;
} ADXSJE_PRDFLT;

typedef struct {
	Sint8 used;                 /* 0x00 */
	Sint8 stat;                 /* 0x01 1: header, 2: encoding, 3: done */
	Sint8 nch;                  /* 0x02 */
	Sint8 stopflg;              /* 0x03 */
	SJ sji[ADXSJE_MAX_NCH];     /* 0x04 PCM inputs */
	SJ sjo;                     /* 0x0C encoded output */
	Sint32 x10[6];
	Sint32 x28;
	Sint32 nbyte;               /* 0x2C bytes written */
	Sint32 nsmpl;               /* 0x30 samples encoded */
	Sint32 x34;
	Sint32 x38;
	Sint32 total;               /* 0x3C samples to encode */
	Sint32 x40;
	Sint32 blksmpl;             /* 0x44 samples per block */
	Sint32 hdrlen;              /* 0x48 */
	Sint32 fmt;                 /* 0x4C */
	Sint32 blksz;               /* 0x50 */
	Sint32 bps;                 /* 0x54 */
	Sint32 nch32;               /* 0x58 */
	Sint32 sfreq;               /* 0x5C */
	Sint32 x60;
	Sint32 cutoff;              /* 0x64 */
	Sint32 x68;
	Sint32 nloop;               /* 0x6C */
	Sint32 lptype;              /* 0x70 */
	Sint32 lpstart;             /* 0x74 */
	Sint32 lpstartbyte;         /* 0x78 */
	Sint32 lpend;               /* 0x7C */
	ADXSJE_PRDFLT *prd[ADXSJE_MAX_NCH]; /* 0x80 */
	Sint16 hist1[ADXSJE_MAX_NCH]; /* 0x88 decoder history handed to the block */
	Sint16 hist2[ADXSJE_MAX_NCH]; /* 0x8C */
	Sint16 pcm[ADXSJE_MAX_NCH][ADXSJE_BLK_NSMPL]; /* 0x90 */
	Sint16 res[ADXSJE_MAX_NCH][ADXSJE_BLK_NSMPL]; /* 0x110 residuals */
	Sint16 scl[ADXSJE_MAX_NCH][ADXSJE_BLK_NSMPL]; /* 0x190 scaled residuals */
	Sint16 deq[ADXSJE_MAX_NCH][ADXSJE_BLK_NSMPL]; /* 0x210 dequantised */
	Sint16 scale[ADXSJE_MAX_NCH]; /* 0x290 */
	Sint16 pad294[2];
	Float64 invscale[ADXSJE_MAX_NCH]; /* 0x298 */
	Uint8 data[ADXSJE_MAX_NCH][16]; /* 0x2A8 encoded block bodies */
	Sint16 first[ADXSJE_MAX_NCH]; /* 0x2C8 first samples (decoder history seed) */
	Sint16 first2[ADXSJE_MAX_NCH]; /* 0x2CC */
	Sint16 key;                 /* 0x2D0 scale scrambling sequence */
	Sint16 keymul;              /* 0x2D2 */
	Sint16 keyadd;              /* 0x2D4 */
	Sint8 ainf_flg;             /* 0x2D6 */
	Uint8 ainf_id[16];          /* 0x2D7 */
	Sint8 pad2e7;
	Sint16 ainf_vol;            /* 0x2E8 */
	Sint16 ainf_pan[2];         /* 0x2EA */
	Sint8 cinf_flg;             /* 0x2EE */
	Sint8 pad2ef;
	void *cinf;                 /* 0x2F0 */
	Sint32 cinf_len;            /* 0x2F4 */
} ADXSJE_OBJ;

typedef ADXSJE_OBJ *ADXSJE;

static ADXSJE_IIRFLT adxsje_iirflt_obj[ADXSJE_MAX_FLT];
static ADXSJE_OBJ adxsje_obj[ADXSJE_MAX_OBJ];
void ADXSJE_ExecHndl(void *obj);

// FUN_00545B90
void ADXSJE_ExecServer(void)
{
	Sint32 i;

	for (i = 0; i < ADXSJE_MAX_OBJ; i++) {
		if (adxsje_obj[i].used == 1) {
			ADXSJE_ExecHndl(&adxsje_obj[i]);
		}
	}
}

// FUN_00545448
void ADXSJE_Start(ADXSJE sje)
{
	Sint32 ch;
	Sint32 n;
	SJCK ck;

	for (ch = 0; ch < sje->nch32; ch++) {
		n = sje->x68 << 1;
		if (n <= 0) {
			continue;
		}
		SJ_GetChunk(sje->sji[ch], SJ_CK_FREE, n, &ck);
		if (ck.len != n) {
			SJ_UngetChunk(sje->sji[ch], SJ_CK_FREE, &ck);
			for (;;) {
			}
		}
		memset(ck.data, 0, ck.len);
		SJ_PutChunk(sje->sji[ch], SJ_CK_DATA, &ck);
	}
	sje->x28 = 0;
	sje->nbyte = 0;
	sje->nsmpl = 0;
	sje->stopflg = 0;
	sje->stat = 1;
}

// FUN_00543AA8
ADXSJE_IIRFLT *adxsje_iirflt_create(void)
{
	ADXSJE_IIRFLT *iir;
	Sint32 i;

	for (i = 0; i < ADXSJE_MAX_FLT; i++) {
		iir = &adxsje_iirflt_obj[i];
		if (iir->used == 0) {
			break;
		}
	}
	return (i < ADXSJE_MAX_FLT) ? iir : NULL;
}

// FUN_00543C90
void adxsje_prdflt_destroy(ADXSJE_PRDFLT *prd)
{
	if (prd == NULL) {
		return;
	}
	prd->used = 0;
	memset(prd, 0, sizeof(ADXSJE_PRDFLT));
}
