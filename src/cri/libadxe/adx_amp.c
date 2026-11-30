/* P4 twin port: src/cri/libadxe/adx_amp.c -> src/cri/libadxe/adx_amp.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/adx_amp.c */
#include "../../../cri/mwlib/ee/lib/libadxe/adx_amp.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_crs.h"

extern void adxamp_extract(ADXAMP amp);

// FUN_00535D18
void ADXAMP_ExecHndl(ADXAMP amp) 
{
    if (amp->stat == 2)
    {
        adxamp_extract(amp);
    }
}
