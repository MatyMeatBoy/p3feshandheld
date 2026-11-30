/* P4 twin port: src/cri/re4/adx_cs_8c78.c -> src/cri/re4/adx_cs_8c78.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_cs_8c78.c */
#include "cri_xpt.h"
extern Uint32 D_00793f44;
extern void ACSSVR_Finish();
extern Uint32 ACSSVR_CreatSnd();
extern void ACSSVR_DestroySnd();

// FUN_0054D010
void func_0054d010(Uint32 a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	ACSSVR_Finish(D_00793f44, a1, a2, a3);
}

// FUN_0054D030
Uint32 func_0054d030(Uint32 a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return ACSSVR_CreatSnd(D_00793f44, a0, a1, a2);
}

extern void func_00534db0();

extern void func_00534e28();

// FUN_0054D060
void func_0054d060(Uint32 a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	func_00534db0(D_00793f44, a0, a2, a3);
}

// FUN_0054D080
void func_0054d080(Uint32 a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	func_00534e28(D_00793f44, a0, a2, a3);
}
