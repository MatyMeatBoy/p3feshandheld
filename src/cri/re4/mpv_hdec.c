/* P4 twin port: src/cri/re4/mpv_hdec.c -> src/cri/re4/mpv_hdec.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mpv_hdec.c */
#include "cri_xpt.h"
#include "sj.h"
#include "mpv.h"
#include "mpv_bit.h"
extern SJ func_00561970(void *buf, Sint32 bsize);
#define MPV_HDR_SEQ 1
#define MPV_HDR_PIC 3
extern void *memcpy(void *dst, const void *src, Uint32 n);

extern Sint32 mpvhdec_DecSeqUdsc(MPV mpv, Char8 *buf, Sint32 len);

// FUN_0057A8F0
Sint32 mpvhdec_AnalyUd(MPV mpv, Uint8 *buf, Sint32 len)
{
	SJCK ck;
	SJCK ck2;
	Sint32 ret;
	Sint32 ret2;
	Sint32 type;
	Sint32 n;
	SJ sj;
	Sint32 siz;
	int i;

	ret2 = 0;
	ret = 0;
	type = mpv->hdrtype;
	/* n has one definition (below): a second one would be range-split into a temporary that ranks
	 * above type/ret/ret2 (CRI pass 11) */
	for (i = 4; i < len - 3; i++) {
		if (MPV_CheckDelim(buf + i) != 0) {
			break;
		}
	}
	if (i == len - 3) {
		ret = -1;
	}
	n = i;
	if (type == MPV_HDR_SEQ) {
		ret2 = mpvhdec_DecSeqUdsc(mpv, (Char8 *)buf, i);
	}
	sj = mpv->usr[type].sj;
	if (sj != NULL) {
		SJ_GetChunk(sj, SJ_CK_FREE, n, &ck);
		memcpy(ck.data, buf, ck.len);
		SJ_PutChunk(sj, SJ_CK_DATA, &ck);
		if (ck.len < n) {
			SJ_GetChunk(sj, SJ_CK_FREE, n - ck.len, &ck2);
			memcpy(ck2.data, buf + ck.len, ck2.len);
			SJ_PutChunk(sj, SJ_CK_DATA, &ck2);
		}
		if (mpv->usr[type].func != NULL) {
			mpv->usr[type].func(mpv->usr[type].obj, type);
		}
	}
	if (type == MPV_HDR_PIC && mpv->picusr_buf != NULL) {
		siz = mpv->picusr_bufsiz;
		if (n < siz) {
			siz = n;
		}
		mpv->picusr_len = siz;
		memcpy(mpv->picusr_buf, buf, mpv->picusr_len);
	}
	if (ret2 != 0) {
		return ret2;
	}
	return ret;
}

Sint32 MPV_DecodePicAtrSj(MPV mpv, SJ sj);

// FUN_005796D0
Sint32 MPV_DecodePicAtr(MPV mpv, SJCK *ck, Sint32 *used)
{
	Sint32 ret;
	SJ sj;

	sj = func_00561970(ck->data, ck->len);
	if (sj == NULL) {
		return -1;
	}
	ret = MPV_DecodePicAtrSj(mpv, sj);
	*used = ck->len - SJ_GetNumData(sj, SJ_CK_DATA);
	SJ_Destroy(sj);
	return ret;
}
