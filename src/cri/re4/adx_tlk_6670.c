/* P4 twin port: src/cri/re4/adx_tlk_6670.c -> src/cri/re4/adx_tlk_6670.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_tlk_6670.c */
#include "adx_t.h"
extern void func_00539848(void);
extern void func_00545c38(void);
extern void func_005546f0(void);
extern void func_0055ea80(void);
extern void func_005617c0(void);
extern void func_00539850(void);
extern void func_00545c40(void);
extern void func_00554708(void);
extern void func_0055ea98(void);
extern void func_005617d8(void);
void func_0053f080(ADXT adxt, void (*func)(), void *obj);
void func_00546708(ADXT adxt, void (*func)(), void *obj);
void ADXT_GetTimeSfreq(ADXT adxt, void (*func)(), void *obj);
void func_005489a0(ADXT adxt, void (*func)(), void *obj);
void adxt_GetTime(ADXT adxt, void (*func)(), void *obj);
void ADXT_SetOutPan(ADXT adxt, void (*func)(), void *obj);
void func_0054aa30(ADXT adxt, void (*func)(), void *obj);
void func_0054ab78(ADXT adxt, void (*func)(), void *obj);
void func_0054b0d8(ADXT adxt, void (*func)(), void *obj);
void ADXT_StartMem2(ADXT adxt, void (*func)(), void *obj);
void func_0054b520(ADXT adxt, void (*func)(), void *obj);
void func_00554138(ADXT adxt, void (*func)(), void *obj);
void func_0055f218(ADXT adxt, void (*func)(), void *obj);
void func_00561c18(ADXT adxt, void (*func)(), void *obj);
void func_00561ee8(ADXT adxt, void (*func)(), void *obj);
void func_00561fd8(ADXT adxt, void (*func)(), void *obj);
void func_005628d0(ADXT adxt, void (*func)(), void *obj);
void func_00562aa0(ADXT adxt, void (*func)(), void *obj);
void func_00563268(ADXT adxt, void (*func)(), void *obj);
void func_005636d0(ADXT adxt, void (*func)(), void *obj);
void func_00563848(ADXT adxt, void (*func)(), void *obj);

// FUN_0053F030
void func_0053f030(ADXT adxt, void (*func)(), void *obj)
{
	func_00539848();
	func_0053f080(adxt, func, obj);
	func_00539850();
}

// FUN_005466B8
void ADXSTM_EntryEosFunc(ADXT adxt, void (*func)(), void *obj)
{
	func_00545c38();
	func_00546708(adxt, func, obj);
	func_00545c40();
}

// FUN_00548838
void func_00548838(ADXT adxt, void (*func)(), void *obj)
{
	func_00539848();
	ADXT_GetTimeSfreq(adxt, func, obj);
	func_00539850();
}

// FUN_00548950
void func_00548950(ADXT adxt, void (*func)(), void *obj)
{
	func_00539848();
	func_005489a0(adxt, func, obj);
	func_00539850();
}

// FUN_00548AE8
void func_00548ae8(ADXT adxt, void (*func)(), void *obj)
{
	func_00539848();
	adxt_GetTime(adxt, func, obj);
	func_00539850();
}

// FUN_00549160
void func_00549160(ADXT adxt, void (*func)(), void *obj)
{
	func_00539848();
	ADXT_SetOutPan(adxt, func, obj);
	func_00539850();
}

// FUN_0054A9E0
void func_0054a9e0(ADXT adxt, void (*func)(), void *obj)
{
	func_00539848();
	func_0054aa30(adxt, func, obj);
	func_00539850();
}

// FUN_0054AB28
void func_0054ab28(ADXT adxt, void (*func)(), void *obj)
{
	func_00539848();
	func_0054ab78(adxt, func, obj);
	func_00539850();
}

// FUN_0054B088
void func_0054b088(ADXT adxt, void (*func)(), void *obj)
{
	func_00539848();
	func_0054b0d8(adxt, func, obj);
	func_00539850();
}

// FUN_0054B3A0
void func_0054b3a0(ADXT adxt, void (*func)(), void *obj)
{
	func_00539848();
	ADXT_StartMem2(adxt, func, obj);
	func_00539850();
}

// FUN_0054B4D0
void func_0054b4d0(ADXT adxt, void (*func)(), void *obj)
{
	func_00539848();
	func_0054b520(adxt, func, obj);
	func_00539850();
}

// FUN_005540E8
void func_005540e8(ADXT adxt, void (*func)(), void *obj)
{
	func_005546f0();
	func_00554138(adxt, func, obj);
	func_00554708();
}

// FUN_0055F1C8
void func_0055f1c8(ADXT adxt, void (*func)(), void *obj)
{
	func_0055ea80();
	func_0055f218(adxt, func, obj);
	func_0055ea98();
}

// FUN_00561BC8
void func_00561bc8(ADXT adxt, void (*func)(), void *obj)
{
	func_005617c0();
	func_00561c18(adxt, func, obj);
	func_005617d8();
}

// FUN_00561E98
void func_00561e98(ADXT adxt, void (*func)(), void *obj)
{
	func_005617c0();
	func_00561ee8(adxt, func, obj);
	func_005617d8();
}

// FUN_00561F88
void func_00561f88(ADXT adxt, void (*func)(), void *obj)
{
	func_005617c0();
	func_00561fd8(adxt, func, obj);
	func_005617d8();
}

// FUN_00562880
void func_00562880(ADXT adxt, void (*func)(), void *obj)
{
	func_005617c0();
	func_005628d0(adxt, func, obj);
	func_005617d8();
}

// FUN_00562A50
void func_00562a50(ADXT adxt, void (*func)(), void *obj)
{
	func_005617c0();
	func_00562aa0(adxt, func, obj);
	func_005617d8();
}

// FUN_00563218
void func_00563218(ADXT adxt, void (*func)(), void *obj)
{
	func_005617c0();
	func_00563268(adxt, func, obj);
	func_005617d8();
}

// FUN_00563680
void func_00563680(ADXT adxt, void (*func)(), void *obj)
{
	func_005617c0();
	func_005636d0(adxt, func, obj);
	func_005617d8();
}

// FUN_005637F8
void func_005637f8(ADXT adxt, void (*func)(), void *obj)
{
	func_005617c0();
	func_00563848(adxt, func, obj);
	func_005617d8();
}
