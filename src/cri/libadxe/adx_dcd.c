/* P4 twin port: src/cri/libadxe/adx_dcd.c -> src/cri/libadxe/adx_dcd.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/adx_dcd.c */
#include "../../../cri/mwlib/ee/lib/libadxe/adx_dcd.h"
#include <mathf.h>

// FUN_00539BE0
Sint32 ADX_DecodeInfoExADPCM2(Sint8 *ibuf, Sint32 ibuflen, Sint16 *cof) 
{
	Sint32 dlen; 

    if (ibuflen < 18) 
    {
        return -1;
    }
    
    if (BSWAP_U16_EX(((Uint16*)ibuf)[0]) != 0x8000) 
    {
        return -2;
    }
    
    // Retail isolates the high byte with `lbu 3(a3)` (0x4C58A8 90e30003), not
    // `srl 8`: the halfword-plus-byte form forces `lhu 2(a3)`+`lbu 3(a3)`.
    // Value is still BSWAP(((Uint16*)ibuf)[1]): ((half<<8)&0xFF00)|byte3.
    if ((Sint16)((((Uint16*)ibuf)[1] << 8) & 0xFF00 | (Uint8)ibuf[3]) < 14)
    {
        return -1;
    }

    *cof = BSWAP_U16_EX(((Uint16*)ibuf)[8]);
    
    return 0;
}
