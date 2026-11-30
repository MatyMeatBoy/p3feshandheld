/* P4 twin port: src/cri/re4/adx_tlk_6910.c -> src/cri/re4/adx_tlk_6910.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_tlk_6910.c */
#include "adx_t.h"
extern void func_0053b598(void);
extern void func_0053e088(void);
extern void func_00545c38(void);
extern void func_00539848(void);
extern void func_005546f0(void);
extern void func_005617c0(void);
extern void func_0053b5a0(void);
extern void func_0053e0a0(void);
extern void func_00545c40(void);
extern void func_00539850(void);
extern void func_00554708(void);
extern void func_005617d8(void);
Sint32 cvFs_open_image_and_add_volume(ADXT adxt, Sint32 nch, Sint32 nsmpl);
Sint32 adxt_InsertSilence(ADXT adxt, Sint32 nch, Sint32 nsmpl);

Sint32 func_0053d098(ADXT adxt, Sint32 nch, Sint32 nsmpl);

Sint32 func_0053d180(ADXT adxt, Sint32 nch, Sint32 nsmpl);

Sint32 func_0053d3d8(ADXT adxt, Sint32 nch, Sint32 nsmpl);

Sint32 func_0053d7e8(ADXT adxt, Sint32 nch, Sint32 nsmpl);

Sint32 func_00546f48(ADXT adxt, Sint32 nch, Sint32 nsmpl);

Sint32 func_00546ff8(ADXT adxt, Sint32 nch, Sint32 nsmpl);

Sint32 func_00547c18(ADXT adxt, Sint32 nch, Sint32 nsmpl);

Sint32 func_0054acd8(ADXT adxt, Sint32 nch, Sint32 nsmpl);

Sint32 func_00554820(ADXT adxt, Sint32 nch, Sint32 nsmpl);

Sint32 func_005623e0(ADXT adxt, Sint32 nch, Sint32 nsmpl);

Sint32 func_00562fe8(ADXT adxt, Sint32 nch, Sint32 nsmpl);

// FUN_0053B2C0
Sint32 cvFs_open_add_volume_wrapper(ADXT adxt, Sint32 nch, Sint32 nsmpl)
{
	Sint32 inserted;

	func_0053b598();
	inserted = cvFs_open_image_and_add_volume(adxt, nch, nsmpl);
	func_0053b5a0();
	return inserted;
}

// FUN_0053D040
Sint32 func_0053d040(ADXT adxt, Sint32 nch, Sint32 nsmpl)
{
	Sint32 inserted;

	func_0053e088();
	inserted = func_0053d098(adxt, nch, nsmpl);
	func_0053e0a0();
	return inserted;
}

// FUN_0053D128
Sint32 func_0053d128(ADXT adxt, Sint32 nch, Sint32 nsmpl)
{
	Sint32 inserted;

	func_0053e088();
	inserted = func_0053d180(adxt, nch, nsmpl);
	func_0053e0a0();
	return inserted;
}

// FUN_0053D380
Sint32 func_0053d380(ADXT adxt, Sint32 nch, Sint32 nsmpl)
{
	Sint32 inserted;

	func_0053e088();
	inserted = func_0053d3d8(adxt, nch, nsmpl);
	func_0053e0a0();
	return inserted;
}

// FUN_0053D790
Sint32 func_0053d790(ADXT adxt, Sint32 nch, Sint32 nsmpl)
{
	Sint32 inserted;

	func_0053e088();
	inserted = func_0053d7e8(adxt, nch, nsmpl);
	func_0053e0a0();
	return inserted;
}

// FUN_00546EF0
Sint32 func_00546ef0(ADXT adxt, Sint32 nch, Sint32 nsmpl)
{
	Sint32 inserted;

	func_00545c38();
	inserted = func_00546f48(adxt, nch, nsmpl);
	func_00545c40();
	return inserted;
}

// FUN_00546FA0
Sint32 ADXSTM_SetBufSize(ADXT adxt, Sint32 nch, Sint32 nsmpl)
{
	Sint32 inserted;

	func_00545c38();
	inserted = func_00546ff8(adxt, nch, nsmpl);
	func_00545c40();
	return inserted;
}

// FUN_00547BC0
Sint32 func_00547bc0(ADXT adxt, Sint32 nch, Sint32 nsmpl)
{
	Sint32 inserted;

	func_00539848();
	inserted = func_00547c18(adxt, nch, nsmpl);
	func_00539850();
	return inserted;
}

// FUN_0054AC80
Sint32 func_0054ac80(ADXT adxt, Sint32 nch, Sint32 nsmpl)
{
	Sint32 inserted;

	func_00539848();
	inserted = func_0054acd8(adxt, nch, nsmpl);
	func_00539850();
	return inserted;
}

// FUN_005547C8
Sint32 func_005547c8(ADXT adxt, Sint32 nch, Sint32 nsmpl)
{
	Sint32 inserted;

	func_005546f0();
	inserted = func_00554820(adxt, nch, nsmpl);
	func_00554708();
	return inserted;
}

// FUN_00562388
Sint32 func_00562388(ADXT adxt, Sint32 nch, Sint32 nsmpl)
{
	Sint32 inserted;

	func_005617c0();
	inserted = func_005623e0(adxt, nch, nsmpl);
	func_005617d8();
	return inserted;
}

// FUN_00562F90
Sint32 func_00562f90(ADXT adxt, Sint32 nch, Sint32 nsmpl)
{
	Sint32 inserted;

	func_005617c0();
	inserted = func_00562fe8(adxt, nch, nsmpl);
	func_005617d8();
	return inserted;
}
