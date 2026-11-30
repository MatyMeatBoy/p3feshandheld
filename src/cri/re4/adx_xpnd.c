/* P4 twin port: src/cri/re4/adx_xpnd.c -> src/cri/re4/adx_xpnd.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_xpnd.c */
#include "cri_xpt.h"
#include "adx_b.h"
#include <string.h>
#define ADXPD_STAT_STOP 0

typedef struct ADXPD_OBJ {
	Sint32 used;        /* 0x00 */
	Sint32 id;          /* 0x04 */
	Sint32 x08;         /* 0x08 */
	Sint32 stat;        /* 0x0C */
	Sint32 nblk;        /* 0x10 decoded blocks */
	Sint32 mode;        /* 0x14 */
	void *in;           /* 0x18 */
	Sint32 nblk_in;     /* 0x1C */
	Sint16 *out0;       /* 0x20 */
	Sint16 *out1;       /* 0x24 */
	Sint16 dly[2][2];   /* 0x28 */
	Sint16 k1;          /* 0x30 */
	Sint16 k2;          /* 0x32 */
	Sint16 ext1;        /* 0x34 */
	Sint16 ext2;        /* 0x36 */
	Sint16 ext3;        /* 0x38 */
	Sint16 pad3a;
} ADXPD_OBJ;

extern void ADX_GetCoefficient(Sint32 cutoff, Sint32 sfreq, Sint16 *k1, Sint16 *k2);

// FUN_0054CE38
void ADXPD_Stop(ADXPD pd)
{
	pd->stat = ADXPD_STAT_STOP;
	memset(pd->dly, 0, sizeof(pd->dly));
}

// FUN_0054CD40
void ADXPD_Destroy(ADXPD pd)
{
	if (pd != NULL) {
		pd->used = 0;
		memset(pd, 0, sizeof(ADXPD_OBJ));
	}
}

// FUN_0054CD20
void func_0054cd20(ADXPD pd, Sint16 *e1, Sint16 *e2, Sint16 *e3)
{
	*e1 = pd->ext1;
	*e2 = pd->ext2;
	*e3 = pd->ext3;
}

// FUN_0054CCE8
void ADXPD_GetDly(ADXPD pd, Sint16 d0[2], Sint16 d1[2])
{
	d0[0] = pd->dly[0][0];
	d1[0] = pd->dly[0][1];
	d0[1] = pd->dly[1][0];
	d1[1] = pd->dly[1][1];
}

// FUN_0054CCC0
void ADXPD_SetDly(ADXPD pd, Sint16 d0[2], Sint16 d1[2])
{
	pd->dly[0][0] = d0[0];
	pd->dly[0][1] = d1[0];
	pd->dly[1][0] = d0[1];
	pd->dly[1][1] = d1[1];
}

// FUN_0054CC98
void ADXPD_SetCoef(ADXPD pd, Sint32 sfreq, Sint32 cutoff)
{
	ADX_GetCoefficient(cutoff, sfreq, &pd->k1, &pd->k2);
}
