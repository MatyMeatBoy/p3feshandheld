/* P4 twin port: src/cri/libadxe/dvci.c -> src/cri/libadxe/dvci.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/dvci.c */
#include "../../../cri/mwlib/ee/lib/libadxe/dvci.h"
#include "../../../cri/mwlib/ee/lib/libadxe/dvci_sub.h"
#include <eetypes.h>
#include <eekernel.h>
#include <stdio.h>

extern void dvci_call_errfn(DVCI dvci, const char *msg);

// FUN_00559FD8
void dvci_to_large_to_yen(Sint8 *fname)
{
    Uint32 len;
    Uint32 lp;

    len = strlen(fname);
    
    for (lp = 0; lp < len; lp++) 
    {
        if (fname[lp] == '/') 
        {
            fname[lp] = '\\';
        }
        
        if ((fname[lp] >= 'a') && (fname[lp] <= 'z')) 
        {
            fname[lp] -= ' ';
        }
    } 
}

extern void dvci_free(DVCI dvci);

extern void dvCiStopTr(void *obj);

// FUN_0055A368
void dvCiClose(void *obj)
{
    DVCI dvci;

    dvci = obj;
    
    if (dvci != NULL) 
    {
        if ((dvci->stat != 0) && (dvci->stat != 1)) 
        {
            dvCiStopTr(dvci);
        }
        
        dvci->used = FALSE;
        
        dvci_free(dvci);
    }
}

// FUN_0055E640
Sint32 dvCiTell(void *obj)
{
    DVCI dvci;

    dvci = obj;
    
    if (dvci == NULL) 
    {
        dvci_call_errfn(dvci, "E01100306:handl is null.");
        
        return 0;
    }

    return dvci->req_nsct;
}
