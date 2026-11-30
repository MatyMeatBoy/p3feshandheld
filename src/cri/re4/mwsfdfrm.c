/* P4 twin port: src/cri/re4/mwsfdfrm.c -> src/cri/re4/mwsfdfrm.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mwsfdfrm.c */
#include "cri_xpt.h"
#include "mwsfd.h"
#include <string.h>

// FUN_0057EA18
Sint32 func_0057ea18(Uint32 ptype)
{
	Sint32 ret;

	switch (ptype) {
	case 1:
		ret = 1;
		break;
	case 2:
		ret = 2;
		break;
	case 3:
		ret = 3;
		break;
	case 4:
		ret = 4;
		break;
	default:
		MWSFSVM_Error("mwl_convPtypeFromSFD : Invalid Ptype");
		ret = 1;
		break;
	}
	return ret;
}

// FUN_0057ED40
Sint32 func_0057ed40(Uint32 ptype)
{
	Sint32 ret;

	switch (ptype) {
	case 1:
		ret = 1;
		break;
	case 2:
		ret = 2;
		break;
	case 3:
		ret = 3;
		break;
	case 4:
		ret = 4;
		break;
	default:
		MWSFSVM_Error("mwl_convPtypeToSFD : Invalid Ptype");
		ret = 1;
		break;
	}
	return ret;
}
