/* P4 twin port: src/cri/re4/adx_tlk_6510.c -> src/cri/re4/adx_tlk_6510.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_tlk_6510.c */
#include "adx_t.h"
extern void func_0053e088(void);
extern void func_00539848(void);
extern void func_00545c38(void);
extern void func_005546f0(void);
extern void func_0055ea80(void);
extern void func_00564978(void);
extern void func_0053e0a0(void);
extern void func_00539850(void);
extern void func_00545c40(void);
extern void func_00554708(void);
extern void func_0055ea98(void);
extern void func_00564990(void);
extern void ADXF_SetReqRdSct(ADXT adxt, Sint32 ofst);
extern void func_0053ef40(ADXT adxt, Sint32 ofst);
extern void func_0053f2d8(ADXT adxt, Sint32 ofst);
extern void func_00546758(ADXT adxt, Sint32 ofst);
extern void func_00547178(ADXT adxt, Sint32 ofst);
extern void func_00547358(ADXT adxt, Sint32 ofst);
extern void func_00547418(ADXT adxt, Sint32 ofst);
extern void func_00547468(ADXT adxt, Sint32 ofst);
extern void ADXT_StartSj(ADXT adxt, Sint32 ofst);
extern void ADXT_SetOutBalance(ADXT adxt, Sint32 ofst);
extern void func_005494c0(ADXT adxt, Sint32 ofst);
extern void ADXT_SetSvrFreq(ADXT adxt, Sint32 ofst);
extern void func_00549a70(ADXT adxt, Sint32 ofst);
extern void func_00549e28(ADXT adxt, Sint32 ofst);
extern void func_0054a178(ADXT adxt, Sint32 ofst);
extern void func_0054a328(ADXT adxt, Sint32 ofst);
extern void func_0054a400(ADXT adxt, Sint32 ofst);
extern void func_0054a8c0(ADXT adxt, Sint32 ofst);
extern void func_0054a968(ADXT adxt, Sint32 ofst);
extern void func_0054af78(ADXT adxt, Sint32 ofst);
extern void func_0054b070(ADXT adxt, Sint32 ofst);
extern void func_0054b328(ADXT adxt, Sint32 ofst);
extern void ADXT_StartMem(ADXT adxt, Sint32 ofst);
extern void AIXP_GetStatPause(ADXT adxt, Sint32 ofst);
extern void func_00554048(ADXT adxt, Sint32 ofst);
extern void func_0055eaf0(ADXT adxt, Sint32 ofst);
extern void func_0055f308(ADXT adxt, Sint32 ofst);
extern void func_00564f38(ADXT adxt, Sint32 ofst);

// FUN_0053DF50
void func_0053df50(ADXT adxt, Sint32 ofst)
{
	func_0053e088();
	ADXF_SetReqRdSct(adxt, ofst);
	func_0053e0a0();
}

// FUN_0053EF00
void func_0053ef00(ADXT adxt, Sint32 ofst)
{
	func_00539848();
	func_0053ef40(adxt, ofst);
	func_00539850();
}

// FUN_0053F298
void func_0053f298(ADXT adxt, Sint32 ofst)
{
	func_00539848();
	func_0053f2d8(adxt, ofst);
	func_00539850();
}

// FUN_00546718
void ADXSTM_SetEos(ADXT adxt, Sint32 ofst)
{
	func_00545c38();
	func_00546758(adxt, ofst);
	func_00545c40();
}

// FUN_00547138
void func_00547138(ADXT adxt, Sint32 ofst)
{
	func_00545c38();
	func_00547178(adxt, ofst);
	func_00545c40();
}

// FUN_00547318
void func_00547318(ADXT adxt, Sint32 ofst)
{
	func_00545c38();
	func_00547358(adxt, ofst);
	func_00545c40();
}

// FUN_005473D8
void func_005473d8(ADXT adxt, Sint32 ofst)
{
	func_00545c38();
	func_00547418(adxt, ofst);
	func_00545c40();
}

// FUN_00547428
void func_00547428(ADXT adxt, Sint32 ofst)
{
	func_00545c38();
	func_00547468(adxt, ofst);
	func_00545c40();
}

// FUN_005484E0
void func_005484e0(ADXT adxt, Sint32 ofst)
{
	func_00539848();
	ADXT_StartSj(adxt, ofst);
	func_00539850();
}

// FUN_00549350
void func_00549350(ADXT adxt, Sint32 ofst)
{
	func_00539848();
	ADXT_SetOutBalance(adxt, ofst);
	func_00539850();
}

// FUN_00549480
void func_00549480(ADXT adxt, Sint32 ofst)
{
	func_00539848();
	func_005494c0(adxt, ofst);
	func_00539850();
}

// FUN_005497F8
void func_005497f8(ADXT adxt, Sint32 ofst)
{
	func_00539848();
	ADXT_SetSvrFreq(adxt, ofst);
	func_00539850();
}

// FUN_00549A30
void func_00549a30(ADXT adxt, Sint32 ofst)
{
	func_00539848();
	func_00549a70(adxt, ofst);
	func_00539850();
}

// FUN_00549DE8
void func_00549de8(ADXT adxt, Sint32 ofst)
{
	func_00539848();
	func_00549e28(adxt, ofst);
	func_00539850();
}

// FUN_0054A138
void func_0054a138(ADXT adxt, Sint32 ofst)
{
	func_00539848();
	func_0054a178(adxt, ofst);
	func_00539850();
}

// FUN_0054A2E8
void func_0054a2e8(ADXT adxt, Sint32 ofst)
{
	func_00539848();
	func_0054a328(adxt, ofst);
	func_00539850();
}

// FUN_0054A3C0
void func_0054a3c0(ADXT adxt, Sint32 ofst)
{
	func_00539848();
	func_0054a400(adxt, ofst);
	func_00539850();
}

// FUN_0054A880
void func_0054a880(ADXT adxt, Sint32 ofst)
{
	func_00539848();
	func_0054a8c0(adxt, ofst);
	func_00539850();
}

// FUN_0054A928
void func_0054a928(ADXT adxt, Sint32 ofst)
{
	func_00539848();
	func_0054a968(adxt, ofst);
	func_00539850();
}

// FUN_0054AF38
void func_0054af38(ADXT adxt, Sint32 ofst)
{
	func_00539848();
	func_0054af78(adxt, ofst);
	func_00539850();
}

// FUN_0054B030
void func_0054b030(ADXT adxt, Sint32 ofst)
{
	func_00539848();
	func_0054b070(adxt, ofst);
	func_00539850();
}

// FUN_0054B2E8
void func_0054b2e8(ADXT adxt, Sint32 ofst)
{
	func_00539848();
	func_0054b328(adxt, ofst);
	func_00539850();
}

// FUN_0054B348
void func_0054b348(ADXT adxt, Sint32 ofst)
{
	func_00539848();
	ADXT_StartMem(adxt, ofst);
	func_00539850();
}

// FUN_00553590
void func_00553590(ADXT adxt, Sint32 ofst)
{
	func_005546f0();
	AIXP_GetStatPause(adxt, ofst);
	func_00554708();
}

// FUN_00554008
void func_00554008(ADXT adxt, Sint32 ofst)
{
	func_005546f0();
	func_00554048(adxt, ofst);
	func_00554708();
}

// FUN_0055EAB0
void func_0055eab0(ADXT adxt, Sint32 ofst)
{
	func_0055ea80();
	func_0055eaf0(adxt, ofst);
	func_0055ea98();
}

// FUN_0055F2C8
void func_0055f2c8(ADXT adxt, Sint32 ofst)
{
	func_0055ea80();
	func_0055f308(adxt, ofst);
	func_0055ea98();
}

// FUN_00564EF8
void func_00564ef8(ADXT adxt, Sint32 ofst)
{
	func_00564978();
	func_00564f38(adxt, ofst);
	func_00564990();
}
