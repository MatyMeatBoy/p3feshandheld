/* P4 twin port: src/cri/libadxe/htci.c -> src/cri/libadxe/htci.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/htci.c */
#include "../../../cri/mwlib/ee/lib/libadxe/htci.h"
#include "../../../cri/mwlib/ee/lib/libadxe/htci_sub.h"
#include <stdio.h>
extern CVF_FS_ERRFN htg_ci_err_func;
extern void *htg_ci_err_obj;

// FUN_00559DA8
void func_00559da8(HTCI htci, const char *msg)
{
    if (htg_ci_err_func != NULL) 
    { 
        htg_ci_err_func(htg_ci_err_obj, (const Sint8*)msg, htci);
    }
}

// FUN_0055B7C8
void func_0055b7c8(HTCI htci, const char *msg)
{
    if (htg_ci_err_func != NULL) 
    { 
        htg_ci_err_func(htg_ci_err_obj, (const Sint8*)msg, htci);
    }
}

// FUN_0055E1D8
void dvci_call_errfn(HTCI htci, const char *msg)
{
    if (htg_ci_err_func != NULL) 
    { 
        htg_ci_err_func(htg_ci_err_obj, (const Sint8*)msg, htci);
    }
}
