/* P4 twin port: src/cri/libadxe/lsc.c -> src/cri/libadxe/lsc.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/lsc.c */
#include "../../../cri/mwlib/ee/lib/libadxe/lsc.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_stmc.h"
#include "../../../cri/mwlib/ee/lib/libadxe/lsc_crs.h"
#include "../../../cri/mwlib/ee/lib/libadxe/lsc_err.h"
#include "../../../cri/mwlib/ee/lib/libadxe/lsc_ini.h"
#include "../../../cri/mwlib/ee/lib/libadxe/lsc_svr.h"
#include <string.h>

extern void func_0055dbe8(Sint8 *fmt, ...);

// FUN_0055D6F0
void LSC_Pause(LSC lsc, Sint32 sw)
{
    if (lsc == NULL)
    {
        func_0055dbe8("E2005012808: Illigal parameter lsc=NULL\n");
        return;
    }

    if (sw == 1) 
    {
        lsc->pause = TRUE;
    } 
    else
    {
        lsc->pause = FALSE;
    }
}

extern void ADXERR_CallErrFunc1(Sint8 *fmt, ...);

// FUN_0053D938
Sint32 func_0053d938(LSC lsc) 
{
    if (lsc == NULL) 
    {
        ADXERR_CallErrFunc1("E9040827:'adxf' is NULL.(ADXF_Tell)");
        
        return -3;
    }
    
    return lsc->bufmin;
}

extern void func_0055dbe8(Sint8 *fmt, ...);

// FUN_0055D7F0
Sint32 LSC_GetStmId(LSC lsc, Sint32 no)
{
    Sint32 pos;
    
    if (lsc == NULL) 
    {
        func_0055dbe8("E2005012811: Illigal parameter lsc=NULL\n");
        
        return -1;
    }

    if ((no < 0) || (no >= lsc->nstm)) 
    {
        func_0055dbe8("E2005012812: Illigal parameter no=%d\n", no);
        
        return -1;
    }
    
    pos = (lsc->rpos + no) % LSC_STM_MAX;
    
    return lsc->sinfo[pos].sid;
}

extern void func_0055dbe8(Sint8 *fmt, ...);

// FUN_0055D880
Sint8* LSC_GetStmFname(LSC lsc, Sint32 sid)
{
    Sint32 i;

    if (lsc == NULL)
    {
        func_0055dbe8("E2005012813: Illigal parameter lsc=NULL\n");
        
        return NULL;
    }

    for (i = 0; i < LSC_STM_MAX; i++) 
    {
        if (lsc->sinfo[i].sid == sid) 
        {
            break;
        }
    }

    if (i == LSC_STM_MAX) 
    {
        func_0055dbe8("E2005012814: Can not find stream ID =%d\n", sid);
        
        return NULL;
    }

    return lsc->sinfo[i].fname;
}

extern void func_0055dbe8(Sint8 *fmt, ...);

// FUN_0055D9B0
Sint32 LSC_GetStmRdSct(LSC lsc, Sint32 sid)
{
    Sint32 i;

    if (lsc == NULL)
    {
        func_0055dbe8("E2005012817: Illigal parameter lsc=NULL\n");
        
        return 0;
    }

    for (i = 0; i < LSC_STM_MAX; i++) 
    {
        if (lsc->sinfo[i].sid == sid) 
        {
            break;
        }
    }

    if (i == LSC_STM_MAX) 
    {
        func_0055dbe8("E2005012818: Can not find stream ID =%d\n", sid);
        
        return 0;
    }

    return lsc->sinfo[i].rdsct;
}
