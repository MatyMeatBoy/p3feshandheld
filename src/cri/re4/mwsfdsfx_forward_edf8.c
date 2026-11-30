/* P4 twin port: src/cri/re4/mwsfdsfx_forward_edf8.c -> src/cri/re4/mwsfdsfx_forward_edf8.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mwsfdsfx_forward_edf8.c */
#include "cri_xpt.h"
extern Uint32 MWSFSFX_SetOutBufSize();

extern Uint32 func_00564dd0();

extern Uint32 func_00583198();

extern Uint32 func_00589030();

extern Uint32 func_00589108();

// FUN_00564DB8
Uint32 func_00564db8(Uint32 a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return func_00564dd0(a0, a1, a2, 0);
}

// FUN_005830D0
Uint32 func_005830d0(Uint32 a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return func_00583198(a0, a1, a2, 0);
}

// FUN_00589000
Uint32 SFBUF_RingGetWrite(Uint32 a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return func_00589030(a0, a1, a2, 0);
}

// FUN_005890D8
Uint32 SFBUF_RingAddWrite(Uint32 a0, Uint32 a1, Uint32 a2, Uint32 a3)
{
	return func_00589108(a0, a1, a2, 0);
}
