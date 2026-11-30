/* P4 twin port: src/cri/libadxe/adx_rnap.c -> src/cri/libadxe/adx_rnap.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/adx_rnap.c */
#include "../../../cri/mwlib/ee/lib/libadxe/adx_rnap.h"
#include "../../../cri/mwlib/ee/lib/libadxe/ps2_rna.h"
#include <stdio.h>

// FUN_00540098
void func_00540098(void)
{
    PS2RNA_Init();
}
