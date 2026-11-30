/* P4 twin port: src/cri/libadxe/adx_tlk2.c -> src/cri/libadxe/adx_tlk2.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/adx_tlk2.c */
#include "../../../cri/mwlib/ee/lib/libadxe/adx_tlk2.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_crs.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_errs.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_fs.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_stmc.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_tlk.h"
#include "../../../cri/mwlib/ee/lib/libadxe/lsc.h"

extern void ADXT_StartMem2(ADXT adxt, void *adxdat, Sint32 datlen);

// FUN_0054B388
void ADXT_StartMem(ADXT adxt, void *adxdat)
{
    ADXT_StartMem2(adxt, adxdat, ADXT_MAX_DATASIZE);
}
