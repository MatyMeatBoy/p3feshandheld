/* P4 twin port: src/cri/libadxe/dvci_sub.c -> src/cri/libadxe/dvci_sub.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/dvci_sub.c */
#include "../../../cri/mwlib/ee/lib/libadxe/dvci_sub.h"
#include "../../../cri/mwlib/ee/lib/libadxe/dvci.h"
#include <stdio.h>
extern sceCdRMode dvg_ci_cdrmode;
extern Sint32 dvg_ci_rdmode_ex;

// FUN_0055B5F0
void dvCiSetRdMode(Sint32 nrtry, Sint32 speed, Sint32 dtype, Sint32 ex)
{
    dvg_ci_rdmode_ex = ex;
    dvg_ci_cdrmode.trycount = nrtry;
    
    dvg_ci_cdrmode.spindlctrl = speed;
    
    dvg_ci_cdrmode.datapattern = dtype;
}
