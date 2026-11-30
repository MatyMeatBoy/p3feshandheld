/* P4 twin port: src/cri/libadxe/adx_fs.c -> src/cri/libadxe/adx_fs.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/adx_fs.c */
#include "../../../cri/mwlib/ee/lib/libadxe/adx_fs.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_crs.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_errs.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_fcch.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_fini.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_stmc.h"
static Sint32 *buf;

extern void adxf_CloseLdptnwHn(void);

extern Sint32 ADXF_Stop(ADXF adxf);

extern Sint32 ADXF_GetStat(ADXF adxf);

// FUN_0053C200
void ADXF_StopPtLd(void)
{
    if ((adxf_ldptnw_hn != NULL) && (adxf_ldptnw_ptid >= 0)) 
    {
        if (ADXF_GetStat(adxf_ldptnw_hn) != ADXF_STAT_STOP) 
        {
            ADXF_Stop(adxf_ldptnw_hn);
        }
        
        adxf_CloseLdptnwHn();
    }
}

// FUN_0053C758
Sint32 ADXF_GetPtinfoSize(Sint32 ptid)
{
    ADXF_PTINFO *info;

    info = adxf_ptinfo[ptid];
    
    return info->size;
}

// FUN_0053CD60
void adxf_CloseSjStm(ADXF adxf)
{
    SJ sj;
    if ((adxf->sj != NULL) && (adxf->sjflag == 0))
    {
        if (adxf_ocbi_fg == 1)
        {
            ADXF_Ocbi(adxf->buf, adxf->bsize);
        }
        /* Retail at 0x4C89F0 stores first: `sw $zero,8($s0)` at +0x50 BEFORE */
        /* `lw $v0,12($v1)` at +0x54 / `jalr $v0` at +0x58; ours stored at +0x5c */
        /* after the call. Hoist the clear before SJ_Destroy like re4's */
        /* adxf_ReleaseSj (already exact at this address). */
        sj = adxf->sj;
        adxf->sj = NULL;
        SJ_Destroy(sj);
    }
}

// FUN_0053DAD8
Sint32 ADXF_GetNumReqSct(ADXF adxf, Sint32 *seekpos)
{
    if (adxf == NULL) 
    {
        ADXERR_CallErrFunc1((const Sint8*)"E9040830:'adxf' is NULL.(adxf_GetNumReqSct)");
        
        *seekpos = 0;
        
        return ADXF_ERR_PRM;
    }
    
    *seekpos = adxf->rdstpos;
    
    return adxf->rqsct;
}

// FUN_0053DBC8
Sint32 ADXF_GetStat(ADXF adxf)
{
    if (adxf == NULL)
    {
        ADXERR_CallErrFunc1((const Sint8*)"E9040832:'adxf' is NULL.(adxf_GetStat)");
        
        return ADXF_ERR_PRM;
    }
    
    return adxf->stat;
}

// FUN_0053DBF8
Sint32 adxf_ChkPrmGfr(Sint32 ptid, Sint32 flid)
{
    ADXF_PTINFO *info;

    if ((Uint32)ptid >= ADXF_PART_MAX) 
    {
        ADXERR_CallErrFunc1((const Sint8*)"E9040828:'ptid' is range outside.");
        
        return ADXF_ERR_PRM;
    }
    
    info = adxf_ptinfo[ptid];
    
    if (info == NULL) 
    {
        ADXERR_CallErrFunc1((const Sint8*)"E9040828:'ptid' is range outside.");
        
        return ADXF_ERR_PRM;
    }
    
    if ((flid < 0) || (flid >= info->nfile))
    {
        ADXERR_CallErrFunc1((const Sint8*)"E9040828:'flid' is range outside.");
        
        return ADXF_ERR_PRM;
    } 
    
    return ADXF_ERR_OK;
}

// FUN_0053DF90
void ADXF_SetReqRdSct(ADXF adxf, Sint32 nsct)
{
    if (adxf->stat == ADXF_STAT_READING) 
    {
        ADXERR_CallErrFunc1((const Sint8*)"E0041201:state is reading(ADXF_SetReqRdSct)");
    }
    else 
    {
        adxf->rqrdsct = nsct;
    }
}
