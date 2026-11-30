#include "temporary.h"
#include "Main/Social/sfl_res.h"
extern f32 sinf(f32);
extern f32 cosf(f32);
extern f32 FUN_0016bc00(u32 param_1,u32 param_2);
void* kwlnTaskGetWorkData(KwlnTask* task);
typedef int (*code)(...);
float gHalfPi;
float fGpffff81fc;
float gPI2;
float fGpffff82cc;
float fGpffff8328;
float fGpffffad78;
u32 uGpffffad78;
/* FUSION_EXACT_PROTOS */
extern f32 pscModelPanelScale(const f32 *value,f32 scale);
extern void pscModelScreenPos(s32 unused,const f32 *source,f32 scale,void *viewport);
extern void FUN_004c2f30(void *out,const void *left,const void *right);
f32 FUN_0016ba00(u32 param_1, u32 param_2);
f32 FUN_0016ba80(u32 param_1, u32 param_2);
f32 FUN_0016bb00(u32 param_1, u32 param_2);
f32 FUN_0016bb80(u32 param_1, u32 param_2);
u32 FUN_00417160(void *param_1);
u32 FUN_00417330(u64 param_1,u32 param_2);
u32 FUN_00417380(void);
u32 FUN_004173e0(void);
u64 Y_Misc_UpdateFclCmbEffCalcTask(void);
u64 Y_Misc_UpdateFclCmbEffDrawTask(void);
u64 Y_Misc_UpdateFclCmbEffDraw3DTask(void);
u64 Y_Misc_UpdateFclCmbEffDraw2DLowTask(void);
u64 Y_Misc_UpdateFclCmbEffDrawSpTask(void);
void Y_Misc_DestroyFclCmbEffCalcTask(void);
u32 FUN_004176f0(int param_1,u16 param_2,int param_3);
u64 FUN_004177e0(int param_1);
u32 FUN_004178c0(int param_1);
int * FUN_00418030(void);
void FUN_004180a0(u32 *param_1);
void FUN_004180e0(u32 *param_1,s16 param_2);
u64 FUN_00418130(u64 param_1,char *param_2);
u64 FUN_00418230(u64 param_1,u8 *param_2);
u8 FUN_00418390(int param_1,int *param_2);
u8 func_00418510(int param_1,int *param_2);
u32 FUN_00418880(int param_1,int *param_2);
u32 FUN_00418c10(u64 param_1,int *param_2);
u8 FUN_00418c70(int param_1,int *param_2);
u8 FUN_00419050(int param_1,int *param_2);
u32 FUN_004195f0(int param_1,int *param_2);
u32 FUN_00419730(u64 param_1,int *param_2);
u32 FUN_00419790(int param_1,int param_2);
u32 FUN_004198f0(int param_1,int param_2);
u32 FUN_00419a30(u64 param_1,int *param_2);
u32 FUN_00419a70(u64 param_1,int *param_2);
u32 FUN_00419b00(int param_1);
u32 FUN_00419b20(int param_1);
u32 FUN_00419b40(int param_1);
u32 FUN_00419b80(int param_1);
u32 FUN_00419c10(int param_1,int *param_2);
u8 FUN_00419f20(int param_1,int *param_2);
u32 FUN_0041a2c0(int param_1,int *param_2);
u32 FUN_0041a310(u64 param_1,int param_2);
u8 FUN_0041a3f0(u64 param_1,int param_2);
u32 func_0041a730(u64 param_1,int param_2);
u8 FUN_0041a900(u64 param_1,int param_2);
u8 FUN_0041abc0(int param_1,int *param_2);
u32 FUN_0041ae20(int param_1);
u8 FUN_0041aff0(int param_1,int param_2);
u8 FUN_0041b530(int param_1);
void FUN_0041b550(int param_1);
u8 FUN_0041b5c0(int param_1,u32 *param_2);
u64 FUN_0041b810(int param_1);
u64 FUN_0041b950(int param_1);
u64 FUN_0041ba60(int param_1);
u64 FUN_0041baf0(int param_1);
void *FUN_0041bc90(void *param_1,void *param_2,void *param_3,int param_4,void *param_5);
u32 FUN_0041be50(int param_1);
void FUN_0041beb0(int param_1);
void FUN_0041bee0(int param_1);
void FUN_0041bf10(int param_1,u32 param_2);
void FUN_0041bf80(u32 *param_1);
void FUN_0041c140(u32 param_1,u32 param_2,u32 param_3,int param_4);
NmContext* FUN_003c44d0(u32 workSize, NmCallback onCreate, NmCallback onDestroy, NmCallback onCheck);
extern void *mdlCreateFromRmdMemory(u16 type, u16 id, void *rmdMemory, u32 rmdSize, u32 readMode);
void FUN_0041c180(int param_1,int param_2,int param_3);
typedef struct {
  f32 x;
  f32 y;
} FclEffectVec2;
/* FUSION_GLOBALS */
u32 LAB_00417fb0[];
u32 LAB_0041b798[];
#include "Kosaka/k_assert.h"






















 





/* measured opt_loop_invariants: off nd11/obj308, on nd10/obj308; retained */























/* measured opt_loop_invariants: off nd51/obj452, on nd49/obj452; retained */


/* measured opt_loop_invariants: off MISMATCH nd24/obj80, on MATCH nd0/obj80; retained */
/* measured opt_loop_invariants: off MISMATCH nd33/obj452, on MATCH nd0/obj452; retained */





























