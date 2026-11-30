/* P4 twin port: src/cri/libadxe/adx_tlk.c -> src/cri/libadxe/adx_tlk.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/adx_tlk.c */
#include "../../../cri/mwlib/ee/lib/libadxe/adx_tlk.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_amp.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_crs.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_dcd.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_dcd3.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_errs.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_inis.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_rnap.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_sjd.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_stmc.h"
#include "../../../cri/mwlib/ee/lib/libadxe/lsc.h"
#include "../../../cri/mwlib/ee/lib/libadxe/ps2_rna.h"
#include "../../../cri/mwlib/ee/lib/libadxe/sjr_clt.h"
#include <stdio.h>
extern Sint32 adxt_time_mode;
extern Sint32 adxt_time_unit;

// FUN_00548800
void ADXT_SetTimeMode(Sint32 mode)
{
    if (mode == 1) 
    {
        adxt_time_unit = 5994;
    }
    else if (mode == 2) 
    {
        adxt_time_unit = 5000;
    }
    
    adxt_time_mode = mode;
}

extern Sint32 func_00543178(ADXSJD sjd);

// FUN_00548888
void ADXT_GetTimeSfreq(ADXT adxt, Sint32 *ncount, Sint32 *tscale)
{
    if ((adxt->stat == ADXT_STAT_PLAYING) || (adxt->stat == ADXT_STAT_DECEND))
    {
        ADXRNA_GetTime(adxt->rna, ncount, tscale);
    } 
    else if (adxt->stat == ADXT_STAT_PLAYEND) 
    {
        *ncount = func_00543178(adxt->sjd);
        
        *tscale = ADXSJD_GetSfreq(adxt->sjd);
        
        *ncount *= 16 / ADXSJD_GetOutBps(adxt->sjd);
    } 
    else
    {
        *ncount = 0;
        
        *tscale = 1;
    }

    *ncount += adxt->time_ofst;
}
