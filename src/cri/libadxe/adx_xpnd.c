/* P4 twin port: src/cri/libadxe/adx_xpnd.c -> src/cri/libadxe/adx_xpnd.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/adx_xpnd.c */
#include "../../../cri/mwlib/ee/lib/libadxe/adx_xpnd.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_dcd.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_dcd3.h"
extern ADX_XPDOBJ adxpd_obj[16];

// FUN_00543A80
void ADXPD_Init(void) 
{
    memset(adxpd_obj, 0, 0xC0);
}

extern void ADXPD_ExecHndl(ADXPD xpd);

// FUN_0054CF88
void ADXPD_ExecServer(void) 
{
    ADXPD xpd;
    Sint32 no;

    for (no = 0; no < 16; no++) 
    {
        xpd = &adxpd_obj[no];

        if (xpd->used == TRUE)
        {
            ADXPD_ExecHndl(xpd);
        }
    }
}
