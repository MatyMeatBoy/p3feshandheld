/* P4 twin port: src/cri/re4/adx_amp.c -> src/cri/re4/adx_amp.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_amp.c */
#include "cri_xpt.h"
#include "sj.h"
#include <string.h>

typedef struct {
	Sint8 used;         /* 0x00 */
	Sint8 stat;         /* 0x01 */
	Sint8 nch;          /* 0x02 */
	Sint8 rsv;          /* 0x03 */
	SJ sji[2];          /* 0x04 */
	SJ sjo[2];          /* 0x0C */
	Sint32 nsmpl[2];    /* 0x14 */
	Sint32 rsv1C;       /* 0x1C */
	Sint32 sfreq;       /* 0x20 */
	Float32 vol;        /* 0x24 */
	Sint32 rsv28;       /* 0x28 */
	Sint32 total;       /* 0x2C */
} ADXAMP_OBJ;

// FUN_005358E0
void ADXAMP_Start(ADXAMP_OBJ *amp)
{
	SJCK ck;
	Sint32 i;
	SJ sj;
	Sint32 n;

	for (i = 0; i < amp->nch; i++) {
		amp->nsmpl[i] = 0;
	}
	amp->total = 0;
	for (i = 0; i < amp->nch; i++) {
		sj = amp->sji[i];
		SJ_Reset(sj);
		n = SJ_GetNumData(sj, 0);
		SJ_GetChunk(sj, 0, n, &ck);
		memset(ck.data, 0, ck.len);
		SJ_UngetChunk(sj, 0, &ck);
	}
	for (i = 0; i < amp->nch; i++) {
		sj = amp->sjo[i];
		SJ_Reset(sj);
		n = SJ_GetNumData(sj, 0);
		SJ_GetChunk(sj, 0, n, &ck);
		memset(ck.data, 0, ck.len);
		SJ_UngetChunk(sj, 0, &ck);
	}
	amp->stat = 2;
}
