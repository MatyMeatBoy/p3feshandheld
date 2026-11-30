/* P4 twin port: src/cri/libadxe/adx_stmc.c -> src/cri/libadxe/adx_stmc.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/adx_stmc.c */
#include "../../../cri/mwlib/ee/lib/libadxe/adx_stmc.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_crs.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_errs.h"

extern Sint32 func_00546410(const Sint8 *fname);

extern Sint32 func_005566d0(const Sint8 *fname);

// FUN_00546EC0
Sint32 func_00546ec0(const Sint8 *fname, Sint32 *fsize) 
{
    *fsize = func_00546410(fname);
    
    return 1;
}

// FUN_005472E8
Sint32 func_005472e8(const Sint8 *fname, Sint32 *fsize) 
{
    *fsize = func_005566d0(fname);
    
    return 1;
}
