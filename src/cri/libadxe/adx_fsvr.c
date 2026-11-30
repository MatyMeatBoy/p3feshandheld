/* P4 twin port: src/cri/libadxe/adx_fsvr.c -> src/cri/libadxe/adx_fsvr.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/adx_fsvr.c */
#include "../../../cri/mwlib/ee/lib/libadxe/adx_fsvr.h"
#include "../../../cri/mwlib/ee/lib/libadxe/adx_stmc.h"
extern void func_0053b598(void);
extern void func_0053e088(void);
extern void func_00539848(void);
extern void func_00545c38(void);

extern void func_0053b2a0(void);

extern void func_0053b5a0(void);

extern void ADXF_StopPtLd(void);

extern void func_0053e0a0(void);

extern void ADXF_CloseAll(void);

extern void func_0053d730(void);

extern void func_0053e0e0(void);

extern void func_00539850(void);

extern void func_0053e1b8(void);

extern void func_0053f618(void);

extern void cvFs_async_request_pump(void);

extern void func_00545c40(void);

extern void func_00546e60(void);

extern void func_00548278(void);

extern void func_00548300(void);

extern void func_00549ec8(void);

// FUN_0053B278
void func_0053b278(void)
{
    func_0053b598();
    func_0053b2a0();
    func_0053b5a0();
}

// FUN_0053C1D8
void func_0053c1d8(void)
{
    func_0053e088();
    ADXF_StopPtLd();
    func_0053e0a0();
}

// FUN_0053CEB8
void func_0053ceb8(void)
{
    func_0053e088();
    ADXF_CloseAll();
    func_0053e0a0();
}

// FUN_0053D708
void func_0053d708(void)
{
    func_0053e088();
    func_0053d730();
    func_0053e0a0();
}

// FUN_0053E0B8
void func_0053e0b8(void)
{
    func_00539848();
    func_0053e0e0();
    func_00539850();
}

// FUN_0053E190
void func_0053e190(void)
{
    func_00539848();
    func_0053e1b8();
    func_00539850();
}

// FUN_0053F5F0
void func_0053f5f0(void)
{
    func_00539848();
    func_0053f618();
    func_00539850();
}

// FUN_00546D90
void func_00546d90(void)
{
    func_00545c38();
    cvFs_async_request_pump();
    func_00545c40();
}

// FUN_00546E38
void func_00546e38(void)
{
    func_00545c38();
    func_00546e60();
    func_00545c40();
}

// FUN_00548250
void func_00548250(void)
{
    func_00539848();
    func_00548278();
    func_00539850();
}

// FUN_005482D8
void func_005482d8(void)
{
    func_00539848();
    func_00548300();
    func_00539850();
}

// FUN_00549EA0
void ADXT_ExecServer(void)
{
    func_00539848();
    func_00549ec8();
    func_00539850();
}
