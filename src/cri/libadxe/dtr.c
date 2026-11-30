/* P4 twin port: src/cri/libadxe/dtr.c -> src/cri/libadxe/dtr.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/dtr.c */
#include "../../../cri/mwlib/ee/lib/libadxe/dtr.h"
#include "../../../cri/mwlib/ee/lib/libadxe/dtx.h"
#include <stdio.h>
#include <eetypes.h>
#include <eekernel.h>
#include <sifrpc.h>

extern void func_005617c0(void);

extern void func_005617d8(void);

// FUN_00559370
void DTR_Destroy(DTR dtr) 
{
    func_005617c0();
    
    dtr->used = FALSE;
    
    func_005617d8();
}
