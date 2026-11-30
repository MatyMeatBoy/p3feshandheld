/* P4 twin port: src/cri/re4/sfx_cnv.c -> src/cri/re4/sfx_cnv.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfx_cnv.c */
#include "cri_xpt.h"
#include "sfx.h"

// FUN_0059EAF8
Sint32 sfxcnv_IsCnvUpHalf(SFX_OBJ *sfx)
{
	switch (sfx->compo) {
	case SFX_COMPO_YCC420PLN:
	case SFX_COMPO_0x31:
	case SFX_COMPO_0x41:
	case SFX_COMPO_0x51:
	case SFX_COMPO_0x61:
	case SFX_COMPO_0x71:
	case SFX_COMPO_0xF1:
	case SFX_COMPO_0x111:
	case SFX_COMPO_0x1001:
		return 0;
	case SFX_COMPO_YCC420PLN_UPHALF:
	case SFX_COMPO_0x101:
		return 1;
	default:
		SFXLIB_Error(NULL, NULL, "E201312: sfxcnv_IsCnvUpHalf : compo is invalid.");
		break;
	}
	return 0;
}
