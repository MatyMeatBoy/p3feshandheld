/* P4 twin port: src/cri/libadxe/sjx.c -> src/cri/libadxe/sjx.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/sjx.c */
#include "../../../cri/mwlib/ee/lib/libadxe/sjx.h"
#include "../../../cri/mwlib/ee/lib/libadxe/dtx.h"
#include <stdio.h>
extern SJX_OBJ sjx_obj[32];

extern int func_00541760(const char *format, ...);

// FUN_00564738
SJX SJX_Create(SJ sjsrc, SJ sjdst, Sint32 lin)
{
    Sint32 i;
	Sint32 arg[4];
	SJX sjx;

    for (i = 0; i < 32; i++)
    {
        sjx = &sjx_obj[i];

        if (sjx->used == FALSE) 
        {
            break;
        }
    }
    
    if (i == 32)
    {
        return NULL;
    }

    memset(sjx, 0, sizeof(SJX_OBJ));
    
    // Retail stores sjsrc (4) before lin (0xC) (0x004F0448 sw 4 then 0x004F044C
    // sw 0xC): sjsrc first, then lin, then sjdst.
    sjx->sjsrc = sjsrc;

    sjx->lin = lin;
    
    sjx->sjdst = sjdst;
    
    arg[0] = (Sint32)sjsrc;
    arg[1] = (Sint32)sjdst;
    arg[2] = lin;
    arg[3] = (Sint32)sjx;
    
    sjx->iopsjx = (void*)DTX_CallUrpc(SJX_DTXFNO_CREATE, arg, 4, arg, 1);
    
    if (sjx->iopsjx == NULL) 
    {
        func_00541760("E0100401: can't create SJX of IOP\n");
        
        return NULL;
    }

    sjx->used = TRUE;
    
    return sjx;
}
