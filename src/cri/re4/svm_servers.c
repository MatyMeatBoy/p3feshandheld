/* P4 twin port: src/cri/re4/svm_servers.c -> src/cri/re4/svm_servers.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/svm_servers.c */
#include "cri_xpt.h"
extern Sint32 SVM_ExecSvrFunc(Sint32 svtype);
extern Sint32 SVM_GotoSvrBorder(Sint32 svtype);

extern Sint32 func_00565260(Sint32 svtype);

extern Sint32 func_00565650(Sint32 svtype);

extern Sint32 func_00585e70(Sint32 svtype);

// FUN_005653C0
Sint32 func_005653c0(void)
{
	return func_00565260(0);
}

// FUN_00565678
Sint32 func_00565678(void)
{
	return func_00565650(0);
}

// FUN_005860D0
Sint32 func_005860d0(void)
{
	return func_00585e70(0);
}

extern Sint32 func_00565260(Sint32 svtype);

// FUN_00565450
Sint32 func_00565450(void)
{
	return func_00565260(6);
}

// FUN_00585628
Sint32 func_00585628(void)
{
	return SVM_GotoSvrBorder(6);
}
