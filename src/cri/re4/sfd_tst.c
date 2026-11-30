/* P4 twin port: src/cri/re4/sfd_tst.c -> src/cri/re4/sfd_tst.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfd_tst.c */
#include "cri_xpt.h"
#include "sfd.h"
#include <string.h>
#include <stdio.h>

typedef struct {
	Sint64 cnt;
	Sint64 unit;
} SFTST_TIME;

#define SFTST_HIST_NUM 60

typedef struct {
	Sint32 tstflg;             /* 0x000 */
	Sint32 pastat;             /* 0x004 pause */
	Sint32 adjmode;            /* 0x008 */
	Sint32 adjflg;             /* 0x00C */
	Sint32 movave_range;       /* 0x010 */
	Sint32 hist_idx;           /* 0x014 */
	Sint32 hist[SFTST_HIST_NUM]; /* 0x018 */
	SFTST_TIME mt;             /* 0x108 last master time */
	SFTST_TIME hlp;            /* 0x118 last helper time */
	SFTST_TIME out;            /* 0x128 last output time */
	SFTST_TIME tolerance;      /* 0x138 */
	SFTST_TIME excesserr;      /* 0x148 */
	SFTST_TIME adjstart;       /* 0x158 */
	SFTST_TIME adjpoff;        /* 0x168 */
	Sint64 base_hlp;           /* 0x178 helper time at the last base (-1: none) */
	Sint64 base_out;           /* 0x180 output time at the last base */
	Sint64 mt_max;             /* 0x188 */
	Sint32 adj_limit;          /* 0x190 */
	Sint32 adj_front;          /* 0x194 */
	Sint32 adj_rear;           /* 0x198 */
	Sint32 resethist;          /* 0x19C */
	Sint32 excesserr_cnt;      /* 0x1A0 */
	Sint32 movave_1st;         /* 0x1A4 */
	Sint32 movave_2nd;         /* 0x1A8 */
	Sint32 diff_l_max;         /* 0x1AC */
	Sint32 diff_l_min;         /* 0x1B0 */
	Sint32 diff_a_max;         /* 0x1B4 */
	Sint32 diff_a_min;         /* 0x1B8 */
	Sint32 rsv;                /* 0x1BC */
} SFTST_WORK;

typedef SFTST_WORK *SFTST;

// FUN_0059BDD0
void sftst_ResetHist(SFTST tst)
{
	memset(tst->hist, 0, sizeof(tst->hist));
	tst->hist_idx = 0;
	tst->resethist++;
}

// FUN_0059BE98
void SFTST_GoNextFrame(SFTST tst, SFTST_TIME *frm)
{
	if (tst->adjflg == 0) {
		tst->out.cnt += tst->out.unit * frm->cnt / frm->unit;
	}
}
