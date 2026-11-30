/* P4 twin port: src/cri/re4/mpv_deli_error_4b18.c -> src/cri/re4/mpv_deli_error_4b18.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mpv_deli_error_4b18.c */
#include "cri_xpt.h"

typedef struct {
	void (*callback)(void *user);
	void *user;
	Sint32 error;
} MPV_DLM_ERROR;

extern MPV_DLM_ERROR D_007b29e8;
extern void func_00578ed8(MPV_DLM_ERROR *state, Sint32 error);

// FUN_00578E88
Sint32 MPVERR_SetCode(Uint8 *hn, Sint32 error)
{
	if (hn == NULL) {
		func_00578ed8(&D_007b29e8, error);
	} else {
		func_00578ed8((MPV_DLM_ERROR *)(hn + 0x250), error);
	}
	return error;
}
