/* P4 twin port: src/cri/libadxe/sj_uni.c -> src/cri/libadxe/sj_uni.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/sj_uni.c */
#include "../../../cri/mwlib/ee/lib/libadxe/sj_uni.h"
extern Sint32 sjuni_init_cnt;
extern SJUNI_OBJ sjuni_obj[64];

// FUN_00562EC0
void SJUNI_Init(void) 
{ 
    if (sjuni_init_cnt == 0)
    {
        memset(sjuni_obj, 0, sizeof(sjuni_obj));
    }
    
    sjuni_init_cnt++;
}

// FUN_00562F40
void SJUNI_Finish(void)
{
    if (--sjuni_init_cnt == 0) 
    { 
        memset(sjuni_obj, 0, sizeof(sjuni_obj));
    }
}
