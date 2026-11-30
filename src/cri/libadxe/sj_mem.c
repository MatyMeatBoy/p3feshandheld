/* P4 twin port: src/cri/libadxe/sj_mem.c -> src/cri/libadxe/sj_mem.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/sj_mem.c */
#include "../../../cri/mwlib/ee/lib/libadxe/sj_mem.h"
extern Sint32 sjmem_init_cnt;
extern SJMEM_OBJ sjmem_obj[32];

// FUN_005618A0
void SJMEM_Init(void) 
{
    if (sjmem_init_cnt == 0) 
    {
        memset(sjmem_obj, 0, sizeof(sjmem_obj));
    }
    
    sjmem_init_cnt++;
}

// FUN_00561920
void SJMEM_Finish(void)
{
    if (--sjmem_init_cnt == 0)
    {
        memset(sjmem_obj, 0, sizeof(sjmem_obj));
    }
}
