/* P4 twin port: src/cri/libadxe/adx_sjd.c -> src/cri/libadxe/adx_sjd.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/adx_sjd.c */
#include "../../../cri/mwlib/ee/lib/libadxe/adx_sjd.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_bsc.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_crs.h"
#include "../../../cri/mwlib/ee/lib/libadxe/sj_rbf.h"

extern Sint32 func_0054b2e8(ADXB adxb);

extern Sint32 func_0054b088(ADXB adxb);

extern Sint32 func_0054b3a0(ADXB adxb);

extern Sint32 func_0054b4d0(ADXB adxb);

extern Sint32 func_00548678(ADXB adxb);

extern Sint32 func_0054a3c0(ADXB adxb);

extern Sint32 func_0054a530(ADXB adxb);

extern Sint32 func_00553028(ADXB adxb);

extern Sint32 func_00553590(ADXB adxb);

extern Sint32 func_00553658(ADXB adxb);

extern Sint32 func_00553188(ADXB adxb);

extern Sint32 func_005383f8(ADXB adxb);

extern Sint32 func_005380e0(ADXB adxb);

extern Sint32 func_00537f30(ADXB adxb);

extern Sint32 ADXB_GetNumChan(ADXB adxb);

extern Sint32 ADXB_GetOutBps(ADXB adxb);

extern Sint32 ADXB_GetTotalNumSmpl(ADXB adxb);

extern Sint32 ADXB_GetAinfLen(ADXB adxb);

extern Sint32 ADXB_TakeSnapshot(ADXB adxb);

extern Sint32 func_00543328(ADXB adxb);

extern Sint32 func_00543038(ADXB adxb);

extern Sint32 func_00543098(ADXB adxb);

extern Sint32 func_00543020(ADXB adxb);

// FUN_00532268
Sint32 func_00532268(ADXSJD sjd)
{
    return func_0054b2e8(sjd->adxb);
}

// FUN_00532280
Sint32 func_00532280(ADXSJD sjd)
{
    return func_0054b088(sjd->adxb);
}

// FUN_00532298
Sint32 func_00532298(ADXSJD sjd)
{
    return func_0054b3a0(sjd->adxb);
}

// FUN_005322B0
Sint32 func_005322b0(ADXSJD sjd)
{
    return func_0054b4d0(sjd->adxb);
}

// FUN_005322C8
Sint32 func_005322c8(ADXSJD sjd)
{
    return func_00548678(sjd->adxb);
}

// FUN_005322E0
Sint32 func_005322e0(ADXSJD sjd)
{
    return func_0054a3c0(sjd->adxb);
}

// FUN_005322F8
Sint32 func_005322f8(ADXSJD sjd)
{
    return func_0054a530(sjd->adxb);
}

// FUN_005325F0
Sint32 func_005325f0(ADXSJD sjd)
{
    return func_00553028(sjd->adxb);
}

// FUN_00532640
Sint32 func_00532640(ADXSJD sjd)
{
    return func_00553590(sjd->adxb);
}

// FUN_00532658
Sint32 func_00532658(ADXSJD sjd)
{
    return func_00553658(sjd->adxb);
}

// FUN_00532670
Sint32 func_00532670(ADXSJD sjd)
{
    return func_00553188(sjd->adxb);
}

// FUN_00542F70
Sint32 func_00542f70(ADXSJD sjd)
{
    return func_005383f8(sjd->adxb);
}

// FUN_00542FA8
Sint32 func_00542fa8(ADXSJD sjd)
{
    return func_005380e0(sjd->adxb);
}

// FUN_005430E8
Sint32 func_005430e8(ADXSJD sjd)
{
    return func_00537f30(sjd->adxb);
}

// FUN_00543118
Sint32 func_00543118(ADXSJD sjd)
{
    return ADXB_GetNumChan(sjd->adxb);
}

// FUN_00543130
Sint32 ADXSJD_GetOutBps(ADXSJD sjd)
{
    return ADXB_GetOutBps(sjd->adxb);
}

// FUN_00543178
Sint32 func_00543178(ADXSJD sjd)
{
    return ADXB_GetTotalNumSmpl(sjd->adxb);
}

// FUN_00543250
Sint32 func_00543250(ADXSJD sjd)
{
    return ADXB_GetAinfLen(sjd->adxb);
}

// FUN_005433A8
Sint32 ADXSJD_TakeSnapshot(ADXSJD sjd)
{
    return ADXB_TakeSnapshot(sjd->adxb);
}

// FUN_00549690
Sint32 func_00549690(ADXSJD sjd)
{
    return func_00543328(sjd->adxb);
}

// FUN_0054A910
Sint32 func_0054a910(ADXSJD sjd)
{
    return func_00543038(sjd->adxb);
}

// FUN_0054AA30
Sint32 func_0054aa30(ADXSJD sjd)
{
    return func_00543098(sjd->adxb);
}

// FUN_0054B070
Sint32 func_0054b070(ADXSJD sjd)
{
    return func_00543020(sjd->adxb);
}
