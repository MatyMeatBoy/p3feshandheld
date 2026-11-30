/* P4 twin port: src/cri/re4/mwsfdsl_output_05b8.c -> src/cri/re4/mwsfdsl_output_05b8.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mwsfdsl_output_05b8.c */
#include "cri_xpt.h"
extern Uint32 MWSST_CalcAdxWorkSize(Uint32 *out0, Uint32 *out1, Uint32 *out2, Uint32 a3);

extern Uint32 func_005849a0(Uint32 *out0, Uint32 *out1, Uint32 *out2, Uint32 a3);

extern Uint32 func_005849d0(Uint32 *out0, Uint32 *out1, Uint32 *out2, Uint32 a3);

// FUN_00584928
Uint32 func_00584928(Uint32 a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	Uint32 output[3];

	return func_005849a0(&output[0], &output[1], &output[2], a3);
}

// FUN_00584950
Uint32 func_00584950(Uint32 a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	Uint32 output[3];

	return func_005849a0(&output[0], &output[1], &output[2], a3);
}

// FUN_00584978
Uint32 func_00584978(Uint32 a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	Uint32 output[3];

	return func_005849d0(&output[0], &output[1], &output[2], a3);
}
