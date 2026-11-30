/* P4 twin port: src/cri/re4/sfx_lib.c -> src/cri/re4/sfx_lib.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfx_lib.c */
#include "cri_xpt.h"
#include "sfx.h"
#include <string.h>
SFX_LIBWORK sfx_libwork;

typedef struct {
	void (*errfn)(void *obj, const Char8 *msg);
	void *errobj;
	Sint32 err_cnt;
} SFX_ERRAREA;

// FUN_0059FD10
void SFXLIB_Error(SFX_OBJ *sfx, SFX_FRM *frm, const Char8 *msg)
{
	void (*fn)(void *obj, const Char8 *msg);
	void *obj;
	SFX_ERRAREA *e = (SFX_ERRAREA *)&sfx_libwork.errfn;

	fn = e->errfn;
	obj = e->errobj;
	e->err_cnt++;
	if (fn != NULL) {
		fn(obj, msg);
	}
}

// FUN_0059FCC0
void SFX_Destroy(SFX_OBJ *sfx)
{
	SFXZ_OBJ *sfxz;
	SFXA_OBJ *sfxa;

	if (sfx == NULL) {
		return;
	}
	sfxz = sfx->sfxz;
	sfxa = sfx->sfxa;
	sfx->used = 0;
	SFXZ_Destroy(sfxz);
	SFXA_Destroy(sfxa);
	sfx_libwork.hn_cnt--;
}
