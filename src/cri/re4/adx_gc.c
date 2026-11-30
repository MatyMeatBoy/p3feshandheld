/* P4 twin port: src/cri/re4/adx_gc.c -> src/cri/re4/adx_gc.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_gc.c */
#include "cri_xpt.h"

typedef struct {
	Uint8 pad[0xC];
	void *rna;
} ADXT_OBJ;

extern void func_00560500(void *rna, Sint32 flg);

// FUN_00541948
void func_00541948(ADXT_OBJ *adxt, Sint32 flg)
{
	func_00560500(adxt->rna, flg);
}
