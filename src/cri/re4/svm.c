/* P4 twin port, whole unit: src/cri/re4/svm.c -> src/cri/re4/svm.c. Functions with a marker are P4's
 * matched C retargeted to P3 addresses by tools/port_p4.py; the others are the same
 * source kept as codegen context (P4 names, no marker).
 * Check with: python tools/verify.py src/cri/re4/svm.c */
#include "cri_xpt.h"
#include <stdarg.h>
#include <stdio.h>
#include <string.h>
#define SVM_MAX_SVTYPE 8
#define SVM_MAX_SVR_FUNC 6
#define SVM_SVTYPE_MAIN 5
#define SVM_ERR_MSG_LEN 128
typedef struct {
	Sint32 (*func)(void *obj);
	void *obj;
} SvmSvrFunc;
typedef struct {
	void (*func)(void *obj);
	void *obj;
} SvmVoidFunc;
typedef struct {
	void (*func)(void *obj, Char8 *msg);
	void *obj;
} SvmErrFunc;
const Char8 *const svm_build = "\nSVM/PS2EE Ver.1.58 Build:Feb 28 2005 19:25:09\n";
Sint32 svm_init_level = 0;
Sint32 svm_lock_level = 0;
Sint32 svm_locking_type = 0;
SvmVoidFunc svm_post_waitv_func;
SvmVoidFunc svm_pre_waitv_func;
static Sint32 (*svm_tas_fptr)(Sint32 *flag);
Char8 svmerr_msg[SVM_ERR_MSG_LEN];
static SvmErrFunc svm_err_func;
SvmVoidFunc svm_unlock_func;
static SvmVoidFunc svm_lock_func;
SvmVoidFunc svm_goto_border_func[SVM_MAX_SVTYPE];
SvmSvrFunc svm_svr_ftbl[SVM_MAX_SVTYPE][SVM_MAX_SVR_FUNC];
static Sint32 svm_svr_exec_flag[SVM_MAX_SVTYPE];
Sint32 svm_exec_cnt[SVM_MAX_SVTYPE];
// FUN_00564B50
void svm_call_err1(Char8 *msg)
{
	strncpy(svmerr_msg, msg, SVM_ERR_MSG_LEN - 1);
	if (svm_err_func.func != NULL) {
		svm_err_func.func(svm_err_func.obj, svmerr_msg);
	}
}
extern void svm_unlock(void);
extern void svm_lock(void);
// FUN_005655E8
Sint32 func_005655e8(Sint32 *flag)
{
	Sint32 ret;

	if (svm_tas_fptr != NULL) {
		ret = svm_tas_fptr(flag);
	} else {
		Sint32 old;

		svm_lock();
		old = *flag;
		*flag = 1;
		ret = (old != 1);
		svm_unlock();
	}
	return ret;
}

// FUN_005654A8
void svm_clear(void)
{
	Sint32 i;
	Sint32 *p;

	memset(svm_svr_exec_flag, 0, sizeof(svm_svr_exec_flag));
	memset(&svm_lock_func, 0, sizeof(svm_lock_func));
	memset(&svm_unlock_func, 0, sizeof(svm_unlock_func));
	memset(&svm_pre_waitv_func, 0, sizeof(svm_pre_waitv_func));
	memset(&svm_post_waitv_func, 0, sizeof(svm_post_waitv_func));
	p = svm_exec_cnt;
	for (i = 0; i < SVM_MAX_SVR_FUNC; i++) {
		*p++ = 0;
	}
	svm_tas_fptr = NULL;
}
// FUN_005651F0
void SVM_SetCbErr(void (*func)(void *obj, Char8 *msg), void *obj)
{
	svm_lock();
	svm_err_func.func = func;
	svm_err_func.obj = obj;
	svm_unlock();
}

// FUN_005651B0
void SVM_GotoSvrBorder(Sint32 svtype)
{
	if (svm_goto_border_func[svtype].func != NULL) {
		svm_goto_border_func[svtype].func(svm_goto_border_func[svtype].obj);
	}
}
