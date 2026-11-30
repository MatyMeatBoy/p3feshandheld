/* P4 twin port: src/cri/re4/sfd_trn_27700.c -> src/cri/re4/sfd_trn_27700.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfd_trn_27700.c */
#include "cri_xpt.h"
extern void func_0059bb10(Sint32 object, Sint32 row, Sint32 slot, Sint32 value);
extern void sftrn_ConnBufTrn(Sint32 object, Sint32 row, Sint32 value);

// FUN_0059BA70
void func_0059ba70(Sint32 object)
{
	sftrn_ConnBufTrn(object, 7, 8);
}

// FUN_0059BA90
void func_0059ba90(Sint32 object, Sint32 row, Sint32 value)
{
	func_0059bb10(object, row, 0, value);
}

// FUN_0059BAB0
void func_0059bab0(Sint32 object, Sint32 row, Sint32 value)
{
	func_0059bb10(object, row, 0, value);
}

// FUN_0059BAD0
void func_0059bad0(Sint32 object, Sint32 row, Sint32 value)
{
	func_0059bb10(object, row, 1, value);
}

// FUN_0059BAF0
void func_0059baf0(Sint32 object, Sint32 row, Sint32 value)
{
	func_0059bb10(object, row, 2, value);
}
