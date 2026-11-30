/* P4 twin port: src/cri/re4/mwsfdsvm.c -> src/cri/re4/mwsfdsvm.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mwsfdsvm.c */
#include "cri_voice_internal.h"
#include "cri_xpt.h"
#include <stdarg.h>
#include <stdio.h>
#include <string.h>
extern void SVM_Init(void);
Sint32 mwg_main_fid;
Sint32 mwg_idle_fid;
Sint32 mwg_vsync_fid;
Sint32 mwg_vbin_fid;

// FUN_00585210
void MWSFSVM_Init(void)
{
	SVM_Init();
	mwg_vbin_fid = 0;
	mwg_vsync_fid = 0;
	mwg_idle_fid = 0;
	mwg_main_fid = 0;
}
