/* P4 twin port: src/cri/libadxe/adx_bwav.c -> src/cri/libadxe/adx_bwav.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/adx_bwav.c */
#include "../../../cri/mwlib/ee/lib/libadxe/adx_bwav.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_xpnd.h"
#include "include_asm.h"

// FUN_00539248 NONMATCHING
INCLUDE_ASM("cri/libadxe/adx_bwav", FUN_00539248);

// FUN_005393C0 NONMATCHING
INCLUDE_ASM("cri/libadxe/adx_bwav", FUN_005393c0);

// FUN_00539558 NONMATCHING
INCLUDE_ASM("cri/libadxe/adx_bwav", FUN_00539558);

// FUN_00539760 NONMATCHING
// Residual: 1 word, bne vs bnel after the lh at +0x10. The three width routines above are retail's own assembly-only
// functions (ADXB_ExecOneWav16, 8 and 4 in the P4 twin); retail reaches 00539558 when 0x9C is 2, 005393c0 when it is 1
// and 00539248 when it is 0. With only their prototypes visible ee-gcc fills that delay slot as branch-likely.
#ifdef NON_MATCHING
void ADXB_ExecOneWav(ADXB adxb)
{
    if (adxb->cdctype == 2) 
    {                    
        ADXB_ExecOneWav4(adxb);
    }
    else if (adxb->cdctype == 1) 
    {
        ADXB_ExecOneWav8(adxb);
    }
    else if (adxb->cdctype == 0)
    { 
        ADXB_ExecOneWav16(adxb);
    }
}
#else
INCLUDE_ASM("cri/libadxe/adx_bwav", ADXB_ExecOneWav);
#endif
