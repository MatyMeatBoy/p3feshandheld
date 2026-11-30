/* P4 twin port: src/cri/re4/adx_tlk_6388.c -> src/cri/re4/adx_tlk_6388.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_tlk_6388.c */
#include "adx_t.h"
extern void func_0053e088(void);
extern void func_00545c38(void);
extern void func_00539848(void);
extern void func_0055ea80(void);
extern void func_005617c0(void);
extern void func_0053e0a0(void);
extern void func_00545c40(void);
extern void func_00539850(void);
extern void func_0055ea98(void);
extern void func_005617d8(void);
extern Sint32 func_00541c60(void *rna, Sint32 nsmpl);
extern void ADXT_ExecServer(void);
extern void adxt_GetTime(ADXT adxt, Sint32 *ncount, Sint32 *tscale);
extern Sint32 adxt_time_mode;
extern Sint32 adxt_time_unit;
Sint32 func_0053c958(ADXT adxt, Sint32 nsmpl);
Sint32 func_0053ccc0(ADXT adxt, Sint32 nsmpl);
Sint32 ADXF_GetNumReqSct(ADXT adxt, Sint32 nsmpl);
Sint32 func_00546010(ADXT adxt, Sint32 nsmpl);
Sint32 cvFs_set_read_limit_inner(ADXT adxt, Sint32 nsmpl);
Sint32 func_00546558(ADXT adxt, Sint32 nsmpl);
Sint32 func_00547050(ADXT adxt, Sint32 nsmpl);
Sint32 func_00547248(ADXT adxt, Sint32 nsmpl);
Sint32 func_005472e8(ADXT adxt, Sint32 nsmpl);
Sint32 func_00547f78(ADXT adxt, Sint32 nsmpl);
Sint32 ADXT_GetOutPan(ADXT adxt, Sint32 nsmpl);
Sint32 func_00549638(ADXT adxt, Sint32 nsmpl);
Sint32 func_00549bb0(ADXT adxt, Sint32 nsmpl);
Sint32 func_0054a758(ADXT adxt, Sint32 nsmpl);
Sint32 func_0054a910(ADXT adxt, Sint32 nsmpl);
Sint32 func_0055ec38(ADXT adxt, Sint32 nsmpl);
Sint32 func_005619b8(ADXT adxt, Sint32 nsmpl);
Sint32 func_00563418(ADXT adxt, Sint32 nsmpl);
Sint32 func_00563ae0(ADXT adxt, Sint32 nsmpl);

// FUN_0053C910
Sint32 func_0053c910(ADXT adxt, Sint32 nsmpl)
{
	Sint32 n;

	func_0053e088();
	n = func_0053c958(adxt, nsmpl);
	func_0053e0a0();
	return n;
}

// FUN_0053CC78
Sint32 func_0053cc78(ADXT adxt, Sint32 nsmpl)
{
	Sint32 n;

	func_0053e088();
	n = func_0053ccc0(adxt, nsmpl);
	func_0053e0a0();
	return n;
}

// FUN_0053DA90
Sint32 func_0053da90(ADXT adxt, Sint32 nsmpl)
{
	Sint32 n;

	func_0053e088();
	n = ADXF_GetNumReqSct(adxt, nsmpl);
	func_0053e0a0();
	return n;
}

// FUN_00545FC8
Sint32 ADXSTM_Create(ADXT adxt, Sint32 nsmpl)
{
	Sint32 n;

	func_00545c38();
	n = func_00546010(adxt, nsmpl);
	func_00545c40();
	return n;
}

// FUN_005463A8
Sint32 cvFs_set_read_limit_wrapper(ADXT adxt, Sint32 nsmpl)
{
	Sint32 n;

	func_00545c38();
	n = cvFs_set_read_limit_inner(adxt, nsmpl);
	func_00545c40();
	return n;
}

// FUN_00546510
Sint32 func_00546510(ADXT adxt, Sint32 nsmpl)
{
	Sint32 n;

	func_00545c38();
	n = func_00546558(adxt, nsmpl);
	func_00545c40();
	return n;
}

// FUN_00547008
Sint32 func_00547008(ADXT adxt, Sint32 nsmpl)
{
	Sint32 n;

	func_00545c38();
	n = func_00547050(adxt, nsmpl);
	func_00545c40();
	return n;
}

// FUN_00547200
Sint32 func_00547200(ADXT adxt, Sint32 nsmpl)
{
	Sint32 n;

	func_00545c38();
	n = func_00547248(adxt, nsmpl);
	func_00545c40();
	return n;
}

// FUN_005472A0
Sint32 func_005472a0(ADXT adxt, Sint32 nsmpl)
{
	Sint32 n;

	func_00545c38();
	n = func_005472e8(adxt, nsmpl);
	func_00545c40();
	return n;
}

// FUN_00547F30
Sint32 func_00547f30(ADXT adxt, Sint32 nsmpl)
{
	Sint32 n;

	func_00539848();
	n = func_00547f78(adxt, nsmpl);
	func_00539850();
	return n;
}

// FUN_005492C8
Sint32 func_005492c8(ADXT adxt, Sint32 nsmpl)
{
	Sint32 n;

	func_00539848();
	n = ADXT_GetOutPan(adxt, nsmpl);
	func_00539850();
	return n;
}

// FUN_005495F0
Sint32 func_005495f0(ADXT adxt, Sint32 nsmpl)
{
	Sint32 n;

	func_00539848();
	n = func_00549638(adxt, nsmpl);
	func_00539850();
	return n;
}

// FUN_00549B68
Sint32 func_00549b68(ADXT adxt, Sint32 nsmpl)
{
	Sint32 n;

	func_00539848();
	n = func_00549bb0(adxt, nsmpl);
	func_00539850();
	return n;
}

// FUN_0054A710
Sint32 func_0054a710(ADXT adxt, Sint32 nsmpl)
{
	Sint32 n;

	func_00539848();
	n = func_0054a758(adxt, nsmpl);
	func_00539850();
	return n;
}

// FUN_0054A8C8
Sint32 func_0054a8c8(ADXT adxt, Sint32 nsmpl)
{
	Sint32 n;

	func_00539848();
	n = func_0054a910(adxt, nsmpl);
	func_00539850();
	return n;
}

// FUN_0055EBF0
Sint32 func_0055ebf0(ADXT adxt, Sint32 nsmpl)
{
	Sint32 n;

	func_0055ea80();
	n = func_0055ec38(adxt, nsmpl);
	func_0055ea98();
	return n;
}

// FUN_00561970
Sint32 func_00561970(ADXT adxt, Sint32 nsmpl)
{
	Sint32 n;

	func_005617c0();
	n = func_005619b8(adxt, nsmpl);
	func_005617d8();
	return n;
}

// FUN_005633D0
Sint32 func_005633d0(ADXT adxt, Sint32 nsmpl)
{
	Sint32 n;

	func_005617c0();
	n = func_00563418(adxt, nsmpl);
	func_005617d8();
	return n;
}

// FUN_00563A98
Sint32 func_00563a98(ADXT adxt, Sint32 nsmpl)
{
	Sint32 n;

	func_005617c0();
	n = func_00563ae0(adxt, nsmpl);
	func_005617d8();
	return n;
}

// FUN_0054A758
Sint32 func_0054a758(ADXT adxt, Sint32 nsmpl)
{
	Sint32 n;
	Sint32 mode;
	Sint32 ncount;
	Sint32 tscale;

	if (adxt->x72 == 0) {
		return 0;
	}

	n = func_00541c60(adxt->rna, nsmpl);
	ADXT_ExecServer();
	mode = adxt_time_mode;
	adxt_time_mode = 0;
	adxt_GetTime(adxt, &ncount, &tscale);
	adxt_time_mode = mode;
	adxt->x9c = (Uint32)(((Float32)ncount / (Float32)tscale) * (Float32)adxt_time_unit);
	adxt->startvsync = adxt_vsync_cnt;
	return n;
}
