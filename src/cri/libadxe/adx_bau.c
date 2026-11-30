/* P4 twin port: src/cri/libadxe/adx_bau.c -> src/cri/libadxe/adx_bau.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/adx_bau.c */
#include "../../../cri/mwlib/ee/lib/libadxe/adx_bau.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_xpnd.h"
extern Sint16 ulaw_exp_table[256];

extern void* AU_GetInfo(void *hdr, Sint32 hdrlen, Sint32 *sfreq, Sint32 *nch, Sint32 *bps, Sint32 *nsmpl, Sint32 *cdc);

// FUN_00536D80
Sint32 ADX_DecodeInfoAu(Sint8 *ibuf, Sint32 ibuflen, Sint16 *dlen, Sint8 *code, Sint8 *bps, Sint8 *blksize, Sint8 *nch, Sint32 *sfreq, Sint32 *total_nsmpl, Sint32 *nsmpl_blk, Sint32 *cdc)
{
	Sint8 *dt;
	Sint32 lsfreq;
	Sint32 lnch;
	Sint32 lbps;
	Sint32 lnsmpl;
    
    if (ibuflen < 8) 
    {
        *dlen = 0;
        
        return -1;
    }
    
    dt = AU_GetInfo(ibuf, ibuflen, &lsfreq, &lnch, &lbps, &lnsmpl, cdc);
    
    if (dt == NULL) 
    {
        return -1;
    }

    *dlen = dt - ibuf;
    
    if ((*dlen * 1024) <= 0)
    {
        return -1;
    }
    
    *sfreq = lsfreq;
    
    *nch = lnch;
    
    *bps = lbps;
    
    *total_nsmpl = lnsmpl;
    
    *code = -1;
    
    *blksize = (*nch * *bps) / 8;
    
    *nsmpl_blk = 1;

    return 0;
}

// FUN_005366D0
void ADXB_ExecOneAiff16(ADXB adxb)
{
	AdxDecPara *dp;
	Uint16 *pcmbuf;
	Uint16 *pcmbuf_l;
	Uint16 *pcmbuf_r;
    Uint16 tmp;
	Uint16 *ibuf;
	Sint32 i;
	Sint32 ndata;

    dp = &adxb->dp;

    ibuf = (Uint16*)dp->ibuf;
    
    if ((adxb->stat == 1) && (ADXPD_GetStat(adxb->xpd) == 0)) 
    {
        adxb->getwrfunc(adxb->getwrobj, &adxb->dp.wpos, &adxb->dp.nroom, &adxb->dp.lp_nsmpl);

        ndata = dp->pcmbsize - dp->wpos;
        
        ndata = (dp->nroom < ndata) ? dp->nroom : ndata;
        ndata = (dp->niblk < ndata) ? dp->niblk : ndata;

        pcmbuf = (Uint16*)dp->pcmbuf;
        
        pcmbuf_l = &pcmbuf[dp->wpos];
        
        if (adxb->nch == 2) 
        {
            pcmbuf_r = &pcmbuf[dp->pcmbdist + dp->wpos];
            
            for (i = 0; i < ndata; i++) 
            {
                tmp = ibuf[i * 2];
                
                pcmbuf_l[i] = (tmp / 256) | (tmp * 256);
                
                tmp = ibuf[(i * 2) + 1];
                
                pcmbuf_r[i] = (tmp / 256) | (tmp * 256);
            }
        } 
        else 
        {
            for (i = 0; i < ndata; i++)
            {
                tmp = ibuf[i];
                
                pcmbuf_l[i] = (tmp / 256) | (tmp * 256);
            }
        }
        
        adxb->total_decsmpl = ndata;
        /* retail multiplies `ndata * nch` then `sll 1` (`sra 0x18` + `sll 1` at
         * 0x004C2440/0x004C2450), not `(nch << 1)` first (`sra 0x17`). */
        adxb->total_decdtlen = ndata * adxb->nch * 2;
        
        adxb->stat = 2;
    }
    
    if (adxb->stat == 2)
    {
        adxb->addwrfunc(adxb->addwrobj, adxb->total_decdtlen, adxb->total_decsmpl);
        
        adxb->stat = 3;
    }
}

// FUN_00536F90
void func_00536f90(ADXB adxb)
{
	AdxDecPara *dp;
	Uint16 *pcmbuf;
	Uint16 *pcmbuf_l;
	Uint16 *pcmbuf_r;
    Uint16 tmp;
	Uint16 *ibuf;
	Sint32 i;
	Sint32 ndata;

    dp = &adxb->dp;

    ibuf = (Uint16*)dp->ibuf;
    
    if ((adxb->stat == 1) && (ADXPD_GetStat(adxb->xpd) == 0)) 
    {
        adxb->getwrfunc(adxb->getwrobj, &adxb->dp.wpos, &adxb->dp.nroom, &adxb->dp.lp_nsmpl);

        ndata = dp->pcmbsize - dp->wpos;
        
        ndata = (dp->nroom < ndata) ? dp->nroom : ndata;
        ndata = (dp->niblk < ndata) ? dp->niblk : ndata;

        pcmbuf = (Uint16*)dp->pcmbuf;
        
        pcmbuf_l = &pcmbuf[dp->wpos];
        
        if (adxb->nch == 2) 
        {
            pcmbuf_r = &pcmbuf[dp->pcmbdist + dp->wpos];
            
            for (i = 0; i < ndata; i++) 
            {
                tmp = ibuf[i * 2];
                
                pcmbuf_l[i] = (tmp / 256) | (tmp * 256);
                
                tmp = ibuf[(i * 2) + 1];
                
                pcmbuf_r[i] = (tmp / 256) | (tmp * 256);
            }
        } 
        else 
        {
            for (i = 0; i < ndata; i++)
            {
                tmp = ibuf[i];
                
                pcmbuf_l[i] = (tmp / 256) | (tmp * 256);
            }
        }
        
        adxb->total_decsmpl = ndata;
        /* retail multiplies `ndata * nch` then `sll 1` (`sra 0x18` + `sll 1` at
         * 0x004C2440/0x004C2450), not `(nch << 1)` first (`sra 0x17`). */
        adxb->total_decdtlen = ndata * adxb->nch * 2;
        
        adxb->stat = 2;
    }
    
    if (adxb->stat == 2)
    {
        adxb->addwrfunc(adxb->addwrobj, adxb->total_decdtlen, adxb->total_decsmpl);
        
        adxb->stat = 3;
    }
}

// FUN_005372A8
void ADXB_ExecOneAuUlaw(ADXB adxb)
{
	AdxDecPara *dp;
	Uint16 *pcmbuf;
	Uint16 *pcmbuf_l;
	Uint16 *pcmbuf_r;
	Uint8 *ibuf;
	Sint32 i;
	Sint32 ndata;

    dp = &adxb->dp;

    ibuf = (Uint8*)dp->ibuf;
    
    if ((adxb->stat == 1) && (ADXPD_GetStat(adxb->xpd) == 0)) 
    {
        adxb->getwrfunc(adxb->getwrobj, &adxb->dp.wpos, &adxb->dp.nroom, &adxb->dp.lp_nsmpl);

        ndata = dp->pcmbsize - dp->wpos;
        
        ndata = (dp->nroom < ndata) ? dp->nroom : ndata;
        ndata = (dp->niblk < ndata) ? dp->niblk : ndata;

        pcmbuf = (Uint16*)dp->pcmbuf;
        
        pcmbuf_l = &pcmbuf[dp->wpos];
        
        if (adxb->nch == 2) 
        {
            pcmbuf_r = &pcmbuf[dp->pcmbdist + dp->wpos];
            
            for (i = 0; i < ndata; i++) 
            {
                pcmbuf_l[i] = ulaw_exp_table[ibuf[i * 2]];
                pcmbuf_r[i] = ulaw_exp_table[ibuf[(i * 2) + 1]];
            }
        } 
        else 
        {
            for (i = 0; i < ndata; i++)
            {
                pcmbuf_l[i] = ulaw_exp_table[ibuf[i]];
            }
        }
        
        adxb->total_decsmpl = ndata;
        adxb->total_decdtlen = ndata * adxb->nch;
        
        adxb->stat = 2;
    }
    
    if (adxb->stat == 2)
    {
        adxb->addwrfunc(adxb->addwrobj, adxb->total_decdtlen, adxb->total_decsmpl);
        
        adxb->stat = 3;
    }
}
