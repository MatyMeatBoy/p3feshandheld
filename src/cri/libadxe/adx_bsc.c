/* P4 twin port: src/cri/libadxe/adx_bsc.c -> src/cri/libadxe/adx_bsc.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/adx_bsc.c */
#include "../../../cri/mwlib/ee/lib/libadxe/adx_bsc.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_baif.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_bau.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_bsps.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_bwav.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_dcd.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_dcd3.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_xpnd.h"
extern ADX_BASIC adxb_obj[16];

// FUN_00538460
void ADXB_EvokeExpandSte(ADXB adxb, Sint32 nblk)
{
	AdxDecPara *dp;
	ADXPD xpd;
	Sint16 *obuf_l;

    dp = &adxb->dp;

    xpd = adxb->xpd;
    
    obuf_l = (Sint16*)dp->pcmbuf;
    
    obuf_l += dp->wpos;
    
    ADXPD_EntrySte(xpd, dp->ibuf, nblk * 2, obuf_l, obuf_l + dp->pcmbdist);
    
    ADXPD_Start(xpd);
}

extern void memcpy2(Sint16 *dst, const Sint16 *src, Sint32 nword);

// FUN_00538648
void ADXB_CopyExtraBufSte(Sint16 *obuf, Sint32 obsize, Sint32 obdist, Sint32 nxsmpl)
{
    memcpy2(obuf, &obuf[obsize], nxsmpl);
    memcpy2(&obuf[obdist], &obuf[obdist + obsize], nxsmpl);
}

// FUN_005386B8
void ADXB_CopyExtraBufMono(Sint16 *obuf, Sint32 obsize, Sint32 xsize, Sint32 nxsmpl)
{
    memcpy2(obuf, &obuf[obsize], nxsmpl);
}

extern void ADXB_ExecHndl(ADXB adxb);

// FUN_00538B00
void ADXB_ExecServer(void) 
{
    ADXB adxb;
	Sint32 no;
    
    for (no = 0; no < 16; no++) 
    {
        adxb = &adxb_obj[no];
        
        if (adxb->used == TRUE)
        {
            ADXB_ExecHndl(adxb);
        }
    }
}
