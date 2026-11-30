/* P4 twin port: src/cri/re4/svm_locks.c -> src/cri/re4/svm_locks.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/svm_locks.c */
#include "cri_xpt.h"
extern void func_00564888(Sint32 type);
extern void func_005648e8(Sint32 type);
extern void func_00565260(Sint32 type);

// FUN_00564978
void func_00564978(void)
{
	func_00564888(1);
}

// FUN_00564990
void func_00564990(void)
{
	func_005648e8(1);
}

// FUN_005653D8
void func_005653d8(void)
{
	func_00565260(1);
}

// FUN_005649A8
void func_005649a8(void)
{
	func_00564888(2);
}

// FUN_00564A20
void func_00564a20(void)
{
	func_005648e8(2);
}

// FUN_005653F0
void func_005653f0(void)
{
	func_00565260(2);
}

// FUN_005649C0
void func_005649c0(void)
{
	func_00564888(3);
}

// FUN_00564A38
void func_00564a38(void)
{
	func_005648e8(3);
}

// FUN_00565408
void func_00565408(void)
{
	func_00565260(3);
}

// FUN_005649D8
void func_005649d8(void)
{
	func_00564888(4);
}

// FUN_00564A50
void func_00564a50(void)
{
	func_005648e8(4);
}

// FUN_00565420
void func_00565420(void)
{
	func_00565260(4);
}

// FUN_005649F0
void func_005649f0(void)
{
	func_00564888(5);
}

// FUN_00564A68
void func_00564a68(void)
{
	func_005648e8(5);
}

// FUN_00565438
void func_00565438(void)
{
	func_00565260(5);
}

// FUN_00564A08
void func_00564a08(void)
{
	func_00564888(1000);
}
