/* P4 twin port: src/cri/libadxe/lsc_svr.c -> src/cri/libadxe/lsc_svr.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/lsc_svr.c */
#include "../../../cri/mwlib/ee/lib/libadxe/lsc_svr.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_stmc.h"
#include "../../../cri/mwlib/ee/lib/libadxe/lsc_err.h"
#include "include_asm.h"

// FUN_0055DDC8 NONMATCHING
INCLUDE_ASM("cri/libadxe/lsc_svr", FUN_0055ddc8);

// FUN_0055DEF0 NONMATCHING
INCLUDE_ASM("cri/libadxe/lsc_svr", FUN_0055def0);

// FUN_0055DFB8 NONMATCHING
INCLUDE_ASM("cri/libadxe/lsc_svr", FUN_0055dfb8);

// FUN_0055E0C0 NONMATCHING
// Residual: 2 words, bne vs bnel after the two loads at +0x54 and +0x74. The three callees above are retail's own
// assembly-only functions (lsc_StatWait, lsc_StatRead and lsc_StatEnd in the P4 twin); with only their prototypes
// visible, ee-gcc fills those delay slots as branch-likely. Only bodies identical to retail's remove it.
#ifdef NON_MATCHING
void lsc_ExecHndl(LSC lsc) 
{
    if ((lsc->pause == TRUE) || (lsc->stat != LSC_STAT_EXEC) || (lsc->nstm <= 0)) 
    {
        return;
    }

    if (lsc->sinfo[lsc->rpos].stat == LSC_STM_STAT_READ)
    {
        lsc_StatRead(lsc);
    }

    if (lsc->sinfo[lsc->rpos].stat == LSC_STM_STAT_END) 
    {
        lsc_StatEnd(lsc);
    }

    if (lsc->sinfo[lsc->rpos].stat != LSC_STM_STAT_WAIT) 
    {
        return;
    }
    
    lsc_StatWait(lsc); 
}
#else
INCLUDE_ASM("cri/libadxe/lsc_svr", lsc_ExecHndl);
#endif
