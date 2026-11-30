/* P4 twin port: src/cri/re4/sfx_set.c -> src/cri/re4/sfx_set.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfx_set.c */
#include "cri_xpt.h"

typedef struct {
	Sint32 flg;
	Sint32 a;
	Sint32 b;
} SFX_TAGBLK;

typedef struct {
	Sint32 pad0;
	Sint32 compo_mode;
	Sint32 fxtype;
	Sint32 outbuf_width;
	Sint32 outbuf_height;
	/* P4 9.44 order (retail 0052BAF0/0052B950): the tag block sits at 0x14
	 * (`addiu $s1, $t0, 0x14`, `sw 4($s1)`/`sw 8($s1)`/`sw ($s1)`) and
	 * unit_width follows it at 0x20, with sfxz at 0x24 in both orders.
	 * sfx.h still carries the 9.31 order (unit_width at 0x14, tag at 0x18);
	 * it needs the same swap, left out of scope here. */
	SFX_TAGBLK tag;
	Sint32 unit_width;
	void *sfxz;
	Sint32 pad2C[3];
	void *coladj;
} SFX_OBJ;

typedef struct {
	Sint32 a;
	Sint32 b;
} SFX_TAGINF;

extern void *SJ_SearchTag(SFX_TAGINF *inf, const Char8 *tag, const Char8 *name, SFX_TAGINF *out);
extern void SFXZ_SetTagInf(void *sfxz, Sint32 a, Sint32 b);

// FUN_0059FE60
void SFX_SetTagInf(SFX_OBJ *sfx, Sint32 a, Sint32 b)
{
	SFX_TAGINF inf;
	SFX_TAGINF out;
	SFX_TAGBLK *tag = &sfx->tag;
	void *sfxz = sfx->sfxz;

	tag->a = a;
	tag->b = b;
	inf.a = a;
	inf.b = b;
	if (SJ_SearchTag(&inf, "SFXZ", "SFXINFE", &out) == NULL) {
		SFXZ_SetTagInf(sfxz, 0, 0);
	} else {
		SFXZ_SetTagInf(sfxz, out.a, out.b);
	}
	tag->flg = 1;
}
