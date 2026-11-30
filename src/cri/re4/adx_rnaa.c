/* P4 twin port: src/cri/re4/adx_rnaa.c -> src/cri/re4/adx_rnaa.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_rnaa.c */
#include "cri_xpt.h"

typedef struct AXRNA_OBJ *AXRNA;

extern void AXRNA_SetPlaySw(AXRNA rna, Sint32 sw);
extern void AXRNA_SetTransSw(AXRNA rna, Sint32 sw);
extern void AXRNA_Destroy(AXRNA rna);

// FUN_00541A10
void ADXRNA_Destroy(AXRNA rna)
{
	AXRNA_SetPlaySw(rna, 0);
	AXRNA_SetTransSw(rna, 0);
	AXRNA_Destroy(rna);
}
