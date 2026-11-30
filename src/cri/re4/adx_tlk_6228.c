/* P4 twin port: src/cri/re4/adx_tlk_6228.c -> src/cri/re4/adx_tlk_6228.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_tlk_6228.c */
#include "cri_xpt.h"
extern void func_00539848(void);
extern void func_00539850(void);
void *func_00547500(void);

// FUN_005474C8
void *func_005474c8(void)
{
	void *buffer;

	func_00539848();
	buffer = func_00547500();
	func_00539850();
	return buffer;
}
