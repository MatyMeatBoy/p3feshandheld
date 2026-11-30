/* P4 twin port: src/cri/libadxe/htci_sub.c -> src/cri/libadxe/htci_sub.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/htci_sub.c */
#include "../../../cri/mwlib/ee/lib/libadxe/htci_sub.h"
#include "../../../cri/mwlib/ee/lib/libadxe/htci.h"
#include <stdio.h>
extern Sint32 htg_ci_open_mode;

// FUN_0055D0D8
void htCiSetOpenMode(Sint32 mode)
{
    if (mode != 0) 
    {
        if (mode == 1) 
        {
            htg_ci_open_mode = mode;
        }
        else 
        {
            htg_ci_open_mode = 0x8001;
        }
    }
    else 
    {
        htg_ci_open_mode = 0x8001;
    }
}
