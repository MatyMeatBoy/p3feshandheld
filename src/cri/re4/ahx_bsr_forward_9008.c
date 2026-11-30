/* P4 twin port: src/cri/re4/ahx_bsr_forward_9008.c -> src/cri/re4/ahx_bsr_forward_9008.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/ahx_bsr_forward_9008.c */
#include "cri_xpt.h"
#include <string.h>
extern Uint32 D_00793f44;
extern Uint32 func_00535170();
extern Uint32 ACSVHL_EnableVoiceHighlight();
extern Uint32 D_00796f50;
extern Uint8 DAT_00796fe0[];

extern Uint32 func_00535330();

extern Uint32 func_00535340();

extern Uint32 func_00535388();

extern Uint32 func_00535390();

extern Uint32 func_00535398();

// FUN_0054D468
Uint32 func_0054d468(void)
{
	return func_00535330(func_00535170(D_00793f44));
}

// FUN_0054D490
Uint32 func_0054d490(void)
{
	return func_00535340(func_00535170(D_00793f44));
}

// FUN_0054D560
Uint32 func_0054d560(void)
{
	return func_00535388(func_00535170(D_00793f44));
}

// FUN_0054D588
Uint32 func_0054d588(void)
{
	return func_00535390(func_00535170(D_00793f44));
}

// FUN_0054D5B0
Uint32 func_0054d5b0(void)
{
	return func_00535398(func_00535170(D_00793f44));
}

// FUN_0054D618
void func_0054d618(void)
{
	if (D_00796f50 == 0) {
		memset(DAT_00796fe0, 0, 0x2c0);
	}
	++D_00796f50;
}

// FUN_0054D668
void func_0054d668(void)
{
	--D_00796f50;
	if (D_00796f50 == 0) {
		memset(DAT_00796fe0, 0, 0x2c0);
	}
}
