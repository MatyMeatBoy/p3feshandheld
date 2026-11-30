/* P4 twin port: src/cri/libadxe/sj_rbf.c -> src/cri/libadxe/sj_rbf.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/sj_rbf.c */
#include "../../../cri/mwlib/ee/lib/libadxe/sj_rbf.h"
extern Sint32 sjrbf_init_cnt;
extern SJRBF_OBJ sjrbf_obj[256];

// FUN_005622B8
void SJRBF_Init(void) 
{
    if (sjrbf_init_cnt == 0) 
    {
        memset(sjrbf_obj, 0, sizeof(sjrbf_obj));
    }
    
    sjrbf_init_cnt++;
}

// FUN_00562338
void SJRBF_Finish(void) 
{
    if (--sjrbf_init_cnt == 0) 
    {
        memset(sjrbf_obj, 0, sizeof(sjrbf_obj));
    }
}
