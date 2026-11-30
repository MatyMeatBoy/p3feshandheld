/* P4 twin port: src/cri/re4/mwsfdsvm_select_0fd0.c -> src/cri/re4/mwsfdsvm_select_0fd0.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mwsfdsvm_select_0fd0.c */
#include "cri_xpt.h"
extern Uint32 DAT_009a6ec4;
extern Uint32 D_009a6ec8;
extern Uint32 D_009a6ecc;
extern Uint32 func_00564dd0(Uint32 type, Uint32 callback, Uint32 obj, Uint32 name);
extern Uint32 func_00564ef8(Uint32 type, Uint32 fid);
extern Uint32 func_00565690(Uint32 (*callback)(Uint32, Uint32, Uint32, Uint32), Uint32 obj);
extern Uint32 func_005656a8(Uint32 (*callback)(Uint32, Uint32, Uint32, Uint32), Uint32 obj);
extern Uint32 func_00585468(Uint32 a0, Uint32 a1, Uint32 a2, Uint32 a3);
extern Uint32 func_00585480(Uint32 a0, Uint32 a1, Uint32 a2, Uint32 a3);

// FUN_00585340
Uint32 func_00585340(void)
{
	return func_00564ef8(2, DAT_009a6ec4);
}

// FUN_00585360
Uint32 func_00585360(Uint32 callback, Uint32 obj, Uint32 name)
{
	Uint32 fid = func_00564dd0(6, callback, obj, name);
	D_009a6ec8 = fid;
	return fid;
}

// FUN_00585398
Uint32 func_00585398(void)
{
	return func_00564ef8(6, D_009a6ec8);
}

// FUN_005853B8
Uint32 func_005853b8(Uint32 callback, Uint32 obj, Uint32 name)
{
	Uint32 fid = func_00564dd0(5, callback, obj, name);
	D_009a6ecc = fid;
	return fid;
}

// FUN_005853F0
Uint32 func_005853f0(void)
{
	return func_00564ef8(5, D_009a6ecc);
}

// FUN_00585410
Uint32 func_00585410(void)
{
	func_00565690(func_00585468, 0);
	return func_005656a8(func_00585480, 0);
}

// FUN_00585440
Uint32 func_00585440(void)
{
	func_00565690(0, 0);
	return func_005656a8(0, 0);
}
