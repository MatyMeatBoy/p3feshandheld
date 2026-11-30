/* P4 twin port: src/cri/libadxe/adx_inis.c -> src/cri/libadxe/adx_inis.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/adx_inis.c */
#include "../../../cri/mwlib/ee/lib/libadxe/adx_inis.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_crs.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_errs.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_rnap.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_sjd.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_stmc.h"
#include "../../../cri/mwlib/ee/lib/libadxe/lsc_ini.h"
extern Sint32 adxt_init_cnt;
extern Uint32 adxt_vsync_cnt;

extern void MWSFSVM_Error(const Sint8 *msg);

// FUN_0053E9D8
void func_0053e9d8(void *obj, const Char8 *msg)
{
    ADXERR_CallErrFunc1((const Sint8*)msg);
}

// FUN_0053E9F0
void func_0053e9f0(void *obj, const Char8 *msg)
{
    ADXERR_CallErrFunc1((const Sint8*)msg);
}

// FUN_00547650
void func_00547650(void *obj, const Char8 *msg)
{
    ADXERR_CallErrFunc1((const Sint8*)msg);
}

// FUN_0055F670
void func_0055f670(void *obj, const Char8 *msg)
{
    ADXERR_CallErrFunc1((const Sint8*)msg);
}

// FUN_0057F750
void func_0057f750(void *obj, const Char8 *msg)
{
    MWSFSVM_Error((const Sint8*)msg);
}

// FUN_005827C0
void mwsfsfx_SfxErrCbFn(void *obj, const Char8 *msg)
{
    MWSFSVM_Error((const Sint8*)msg);
}

// FUN_0053EA08
void ADXT_VsyncProc(void) 
{
    adxt_vsync_cnt++; 
    
    ADXT_ExecServer();
}

extern void ADXT_Init(void);

// FUN_0053EC00
void ADXT_ResetLibrary(void)
{
    adxt_init_cnt = 0;
    
    ADXT_Init();
}
