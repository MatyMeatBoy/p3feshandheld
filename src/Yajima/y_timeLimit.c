#include "h_pad.h"
#include "nmMesWindowRecord.h"
/* W390 TU convergence: the 28 functions below moved here from y_runtime.c,
 * which is now deleted -- upstream splat.yaml places 0x0045A430..0x0045E7B0 in
 * Yajima/y_timeLimit and the rest of y_runtime in Yajima/y_misc.
 *
 * Measured trade, recorded so it is not mistaken for a regression to chase:
 * every function is byte-identical in SOURCE to its y_runtime original (verified
 * by diffing each block), and 265 of 378 Yajima markers still MATCH with none
 * lost and nothing over window.  Three functions moved on normalized_diff --
 * FUN_0045CE90 2022->2071, FUN_0045D990 900->947, Y_TimeLimit_UpdateMNameKeyProcTask 392->516 -- purely
 * because a smaller translation unit assigns $gp/small-data slots differently.
 * Adding y_timeLimit.h to the old y_runtime.c does NOT reproduce it, so it is the
 * TU boundary itself, not an include or a lost pragma.  These numbers should
 * settle once the remaining translation units converge on retail as well. */
#include "Yajima/y_timeLimit.h"
#include "include_asm.h"
#include "Yajima/y_misc_internal.h"
#include "h_maestro.h"
#include "h_snd.h"
#include "Yajima/y_misc_callees.h"
#include "Yajima/y_nameEntry.h"
#include "libm.h"
#include "uttmx.h"
#include "g_flags.h"
#include "Main/Battle/Data/datPersona.h"
#include "h_cutin.h"
#include "fr_font_internal.h"

/* Work of the name-entry launcher task (0x14 bytes). */
typedef struct YNameEntryLauncher {
    s32 phase;                  /* 0x00 */
    u32 unk_04;                 /* 0x04 */
    void *maestro;              /* 0x08 loaded maestro resource */
    s32 unk_0c;                 /* 0x0c */
    KwlnTask *screen;           /* 0x10 name-entry screen task */
} YNameEntryLauncher;



#include "temporary.h"
#include "itfMesRecords.h"
#include "Yajima/y_timeLimitTwinTypes.h"



typedef int (*code)(...);
typedef u8 bool;

#ifndef SQRT
#define SQRT(x) sqrtf(x)
#endif
extern f32 sqrtf(f32 value);
extern u32 gUnitRadiusTable;
extern s16 gNameEntryGrid[6][20];
/* Name entry screen state (file-local in the original: one reader unit). The cursor runs over 16 glyph slots: slots 0..7 are
 * sNameEntryRow0, 8..15 sNameEntryRow1 (two bytes per glyph, NUL after the eighth); the page selects the kana table. */
static u32 sMesAnimCache;
static s32 sRowIndex;
static s32 sNameEntryCursor;
static s32 sNameEntryPage;
static MaestroBlobNode* sTimeLimitMaestro;
static KwlnTask* sTimeLimitTask;
static char sNameEntryRow0[18];
static char sNameEntryRow1[18];
extern u32 DAT_007ce70c;
extern u32 gSmapMarkers;
extern u32 DAT_0095c258[];
extern u32 DAT_0095c25c[];
extern u32 DAT_0095c260[];
typedef struct YPositionWork {
  u8 pad_000[4];
  u32 resource;
  u8 pad_008[0xe6];
  s16 counter0;
  u8 pad_0f0[4];
  s16 counter1;
} YPositionWork;
extern u8 *iGpffffb9fc_ptr;
extern f32 gHalfPi;
extern f32 gPI2;
extern char gp0xffffae24[4];
extern u32 gp0xffffb9f7;
extern u32 iGpffffb418;
extern YTimerPulseCell gYTimerPulseCells[9]; // 006b4b80
/* One two-byte glyph of a typed name and its terminator: the text FUN_0045ce90 hands to the font (0x007ce6fc). */
extern char gNameEntryGlyphText[4];
extern u8* gNameEntryRowText[6];
extern s32 strncmp(const char* first, const char* second, size_t length);
extern char getCopCondition(int,int);





extern u8 FUN_0016c470(s16 id);


































float FUN_004693a0(int param_1);
float FUN_0047cfd0(u32 *param_1,u8 (*param_2) [12],u8 (*param_3) [12], int param_4,int param_5);
float FUN_004a9560(float param_1,int param_2,u8 *param_3);
float FUN_004aa2c0(void);
int * FUN_00496cd0(u32 param_1,u32 *param_2,u64 param_3,u16 *param_4);
int * func_004ac120(int *param_1,u64 param_2);
int * FUN_004ac240(int *param_1);
int FUN_0045edd0(u32 *param_1);
int FUN_0045f540(int param_1,int param_2);
int FUN_00465b40(int param_1);
int FUN_00468350(int param_1);
int FUN_0046ad20(int *param_1,int param_2);
int FUN_0046b060(int param_1,u32 *param_2,int param_3);
int FUN_004753d0(int param_1,u32 param_2);
int FUN_00475540(int param_1,u64 param_2,u64 param_3,u32 param_4);
int FUN_00489320(int *param_1);
int FUN_00489ae0(int param_1);
int FUN_0048a7a0(int param_1);
int FUN_0048d200(int param_1);
int FUN_0048e4f0(long param_1);
int FUN_0048e890(int *param_1,long param_2,u64 param_3,int param_4);
int FUN_0048ed20(int param_1,int param_2);
int func_0048ede0(int param_1);
int func_0048ee30(int param_1,int param_2);
int func_004912b0(int param_1);
int FUN_00492f80(int param_1,int param_2);
int FUN_00493cb0(u64 param_1);
int func_00495340(int *param_1,int param_2);
int func_004964f0(int param_1,char *param_2);
int FUN_00499400(int param_1,u64 param_2,int param_3,int param_4);
int FUN_0049c560(int param_1);
int FUN_0049c5c0(int param_1);
int FUN_0049c620(int param_1);
int FUN_0049d4d0(int param_1,int param_2,int *param_3,int *param_4,int *param_5,int *param_6);
int FUN_0049ecd0(int param_1);
int FUN_0049f340(int param_1);
int FUN_004a0ce0(int param_1,int *param_2,int param_3,u32 param_4);
int FUN_004a26d0(int param_1,int *param_2,int param_3,u32 param_4);
int FUN_004a5200(void);
int FUN_004a5290(void);
int FUN_004a5320(void);
int FUN_004a6630(int param_1,float *param_2,int param_3,int *param_4,int *param_5);
int FUN_004ab0e0(u64 param_1);
int FUN_004ace80(int param_1,float *param_2,u64 param_3,u32 *param_4,int *param_5);
long FUN_0045ec40(u16 param_1,u16 param_2,u32 *param_3,u32 param_4);
long FUN_0045efe0(u64 param_1);
long FUN_0045f140(u64 param_1,u16 param_2,u16 param_3,u64 param_4, u32 *param_5);
long FUN_00464280(u32 param_1);
long func_00464540(u64 param_1);
long FUN_00467c20(long param_1,u64 param_2,int param_3);
long func_0046bab0(long param_1,u64 param_2);
long FUN_0046bd00(long param_1,u64 param_2);
long FUN_0046bfb0(float param_1,long param_2,u8 *param_3,float *param_4,u32 param_5);
long FUN_00474260(u32 param_1,u32 param_2,u64 param_3,u64 param_4);
long FUN_00475d60(u64 param_1,u64 param_2,u64 param_3,u32 param_4, u32 param_5);
long FUN_0047ab70(void);
long FUN_0047b1a0(void);
long FUN_0047bb40(int param_1,int param_2,u32 param_3);
long FUN_0048a9a0(long param_1,u64 param_2);
long FUN_0048af80(u32 param_1);
long FUN_0048dab0(int param_1,long param_2,u64 param_3);
long func_00490050(u64 param_1);
long FUN_00490dc0(u64 param_1,int *param_2,int *param_3);
long func_00491880(void);
long FUN_00491b40(u64 param_1);
long FUN_00491de0(void);
long FUN_004920a0(u64 param_1);
long FUN_00494580(u64 param_1);
long func_004947c0(u8 param_1);
long func_00494be0(void);
long FUN_00494e30(u64 param_1);
long FUN_004954c0(u64 param_1,long param_2);
long FUN_00495b10(long param_1);
long func_00496230(u64 param_1,char *param_2,u32 param_3);
long FUN_00497130(u64 param_1,long param_2,u64 param_3,u64 param_4,long param_5);
long FUN_00498e70(int param_1);
long FUN_00499140(long param_1,u32 param_2);
long FUN_0049a080(long param_1);
long func_0049a400(u32 *param_1);
long FUN_0049c810(void);
long FUN_0049fe40(long param_1,int param_2,long param_3);
long FUN_0049fec0(long param_1,u32 param_2);
long FUN_004a35c0(long param_1,long param_2,u32 param_3);
long FUN_004a38f0(long param_1,long param_2,long param_3,long param_4);
long FUN_004a3a80(long param_1,long param_2,long param_3,long param_4);
long FUN_004a3c10(long param_1,long param_2,long param_3);
long FUN_004a3d70(long param_1,u32 param_2);
long FUN_004a3db0(long param_1,long param_2,long param_3);
long FUN_004a3e30(long param_1,int param_2,long param_3);
long func_004a5470(void);
long FUN_004a6ce0(u32 param_1,long param_2,u8 *param_3,u32 *param_4, u64 param_5);
long FUN_004a6eb0(float param_1,long param_2,u8 *param_3,float *param_4,float *param_5);
long FUN_004a7820(long param_1,u64 param_2,u32 param_3,u32 param_4);
long FUN_004a9490(long param_1);
long FUN_004a98a0(u64 param_1);
long func_004ac570(void);
long func_004ac5f0(long param_1);
long func_004ac710(long param_1);
long FUN_004acb90(u64 param_1);
long FUN_004aeea0(u64 param_1);
long FUN_004af210(int *param_1,int *param_2,u32 param_3,u64 param_4);
short * FUN_00496e80(int param_1,short param_2,short param_3);
u32 * func_0048f580(u64 param_1,int *param_2,int param_3,u32 param_4);
u32 * func_0048fbd0(u64 param_1,u64 param_2,u64 param_3,u32 param_4);
u32 * FUN_004a7e40(u32 *param_1,u32 param_2,u32 param_3,char *param_4);
u32 * FUN_004a8980(u32 *param_1,u64 param_2,u32 param_3,u64 param_4);
u32 * FUN_004a90f0(void);
u32 * FUN_004a9a80(u64 param_1);
u32 * FUN_004ab8c0(void);
u32 FUN_00465590(int param_1,u64 param_2);
u32 RpHAnimFrameGetHierarchy(int param_1);
u32 func_00466720(int param_1);
u32 FUN_00466730(u32 *param_1);
u32 func_00469030(int param_1);
u32 FUN_00469340(int param_1);
u32 FUN_004695f0(int param_1);
u32 FUN_00469650(int param_1);
u32 FUN_004696b0(int param_1);
u32 FUN_00469710(int param_1);
u32 FUN_004698e0(int param_1);
u32 FUN_00469a90(void);
u32 FUN_00469ce0(void);
u32 FUN_00469cf0(void);
u32 FUN_0046a6c0(int param_1,u64 param_2,u64 param_3,u64 param_4);
u32 _rpTeamDictionaryAtomicRights(int param_1,u64 param_2,u64 param_3,u64 param_4);
u32 FUN_0046a720(int param_1,u64 param_2,u64 param_3,u64 param_4);
u32 func_0046a750(u64 param_1);
u32 func_0046a890(u64 param_1);
u32 FUN_0046eb10(int param_1,u32 *param_2);
u32 FUN_00473600(int *param_1,u32 param_2);
u32 FUN_00473b10(int *param_1,u32 param_2);
u32 FUN_00473fb0(u32 param_1);
u32 func_00474640(int param_1,int *param_2,u32 param_3,u32 param_4);
u32 FUN_00474a80(int param_1);
u32 FUN_00478440(int param_1,u32 *param_2);
u32 FUN_00478e80(u64 param_1,u32 param_2);
u32 FUN_00479840(int param_1,u32 *param_2);
u32 FUN_0047a210(u64 param_1,int param_2);
u32 FUN_0047a510(u64 param_1,u64 param_2,u64 param_3,u32 param_4);
u32 FUN_0047abf0(int param_1,u32 *param_2);
u32 FUN_0047bd20(u64 param_1);
u32 FUN_0047de30(u32 *param_1,u64 param_2,u64 param_3,int param_4,int param_5);
u32 FUN_0047e9e0(u32 *param_1,float *param_2,float *param_3,int param_4,int param_5);
u32 FUN_0047fb10(u32 *param_1,u64 param_2,u64 param_3,int param_4,int param_5);
u32 FUN_00480c30(u32 *param_1,u64 param_2,u64 param_3,int param_4,int param_5);
u32 FUN_00481860(u32 *param_1,float *param_2,float *param_3,int param_4,int param_5);
u32 FUN_00482a50(u32 *param_1,u64 param_2,u64 param_3,int param_4,int param_5);
u32 FUN_00483170(u32 *param_1,u64 param_2,u64 param_3,int param_4,int param_5);
u32 FUN_004861b0(u64 param_1,u64 param_2,u32 param_3,u32 param_4);
u32 FUN_00486340(u32 param_1,int param_2,u32 param_3);
u32 FUN_00489020(int param_1);
u32 FUN_00489550(int *param_1,int param_2,long param_3,int param_4,long param_5,long param_6, long param_7,long param_8);
u32 FUN_004899f0(u64 param_1);
u32 FUN_00489a80(u64 param_1,u64 param_2,u64 param_3,u64 param_4);
u32 func_0048a1a0(void);
u32 func_0048a2c0(int param_1);
u32 func_0048a3d0(u32 *param_1);
u32 FUN_0048a3e0(int param_1);
u32 func_0048a480(int param_1);
u32 FUN_0048abf0(void);
u32 FUN_0048ac00(void);
u32 FUN_0048da30(u64 param_1);
u32 func_0048ef30(int param_1);
f32 FUN_0048ef60(int param_1, int param_2);
u32 func_0048ef80(int param_1,int param_2);
int FUN_0048efe0(int param_1);
u32 func_00491a80(u64 param_1);
u32 FUN_00492d50(u64 param_1);
u32 func_00493b60(u64 param_1);
u32 func_00494760(u64 param_1);
u32 func_00494cc0(u64 param_1);
u32 FUN_00495320(int *param_1,int param_2);
u32 FUN_00495c20(u64 param_1);
u32 func_00495c80(int *param_1);
u32 FUN_00497600(int param_1,u32 param_2,int *param_3,int param_4);
u32 FUN_004982b0(int *param_1,long param_2);
u32 FUN_00498e40(long param_1,long param_2);
u32 FUN_00499c20(code *param_1,u64 param_2);
u32 func_0049a170(u32 param_1);
u32 FUN_0049a290(int param_1);
u32 func_0049aeb0(u64 param_1);
u32 func_0049af20(int *param_1);
u32 func_0049c230(int param_1);
u32 FUN_0049c790(void);
u32 FUN_0049c7a0(u64 param_1,u32 *param_2);
u32 FUN_0049c8c0(void);
u32 FUN_0049cc70(int param_1);
u32 FUN_0049e6c0(int param_1);
u32 FUN_0049e780(int param_1);
u32 FUN_0049f5d0(int param_1,u32 *param_2);
u32 FUN_004a09d0(u64 param_1,u32 *param_2);
u32 FUN_004a1430(int param_1);
u32 FUN_004a2bb0(int param_1);
u32 FUN_004a4060(int param_1,int *param_2);
u32 FUN_004a42f0(int param_1);
u32 FUN_004a4f90(int param_1);
u32 FUN_004a5080(int param_1);
u32 FUN_004a5210(void);
u32 FUN_004a52a0(void);
u32 FUN_004a5330(void);
u32 FUN_004a5400(void);
u32 func_004a5540(u64 param_1);
u32 FUN_004a9330(void);
u32 FUN_004a9550(u32 param_1);
u32 FUN_004a96b0(int param_1);
u32 func_004a9bf0(void);
u32 func_004a9d80(float *param_1,float *param_2,float *param_3);
u32 func_004a9f20(float param_1,float param_2,float param_3,float param_4);
u32 func_004aa410(int param_1);
u32 FUN_004aa540(void);
u32 FUN_004aa6c0(void);
u32 FUN_004aada0(u32 param_1,u32 param_2);
u32 func_004aae00(u32 param_1,u32 param_2);
u32 FUN_004ab0c0(void);
u32 FUN_004ac870(void);
u32 FUN_004adb80(void);
u32 FUN_004ae010(int param_1);
u32 FUN_004ae8f0(int param_1);
u32 FUN_004ae900(int param_1);
u32 FUN_004af130(u64 param_1);
u64 FUN_0045ee00(u64 param_1,u64 param_2);
u64 FUN_0045f4e0(u64 param_1,int param_2);
u64 FUN_0045f580(u64 param_1,u64 param_2,int param_3,int param_4);
u64 FUN_0045f600(u64 param_1,u64 param_2,char *param_3,int param_4);
u64 func_00464020(u64 param_1,u64 param_2,u64 param_3,u64 param_4);
u64 func_00464120(u64 param_1,u64 param_2,u64 param_3,u64 param_4);
u64 FUN_004643b0(u64 param_1,int param_2,u32 param_3);
u64 FUN_004654a0(u64 param_1,u64 param_2);
u64 FUN_00465930(u64 param_1,u64 param_2);
u64 func_00465a00(u64 param_1);
u64 HAnimClose(s32 param_1);
u64 func_00465bf0(u64 param_1,int param_2);
u64 func_00465cf0(u64 param_1,u64 param_2,int param_3);
u64 func_00465eb0(u64 param_1,u64 param_2,u32 param_3);
u64 FUN_00466260(u32 param_1,u32 *param_2,u32 *param_3,u32 param_4,u64 param_5);
u64 func_00466480(u32 param_1,int param_2,u32 param_3,u64 param_4);
u64 func_00466640(u64 param_1);
u64 func_00466ef0(u32 *param_1);
u64 FUN_00467590(u64 param_1);
u64 FUN_00467600(u64 param_1);
u64 FUN_004676c0(u64 param_1);
u64 FUN_004677f0(u64 param_1);
u64 FUN_00467860(u64 param_1,u64 param_2);
u64 FUN_00467b40(u64 param_1,int *param_2);
u64 FUN_00467fd0(u64 param_1,u64 param_2,u64 param_3);
u64 FUN_00468560(u64 param_1,u64 param_2,u64 param_3);
u64 FUN_00468690(u64 param_1,u64 param_2,u64 param_3);
u64 FUN_004687e0(long param_1,int *param_2);
u64 func_00468dc0(u64 param_1);
u64 FUN_00468e30(u64 param_1);
u64 func_00468ea0(u64 param_1,int param_2);
u64 FUN_00469060(u64 param_1,long param_2);
u64 FUN_00469280(u64 param_1,u32 param_2);
u64 FUN_004692e0(float param_1,u64 param_2);
u64 FUN_00469400(u64 param_1,int param_2);
u64 FUN_004694b0(u64 param_1,u32 param_2);
u64 func_00469510(u64 param_1,u32 param_2);
u64 FUN_00469590(u32 param_1,u64 param_2);
u64 FUN_00469770(u64 param_1,int param_2);
u64 FUN_00469840(u64 param_1,u32 param_2,u32 param_3);
u64 FUN_00469940(u64 param_1,u32 *param_2,u32 *param_3);
u64 func_004699b0(u64 param_1,u32 param_2,u32 param_3);
u64 FUN_00469a10(u64 param_1,long param_2,long param_3);
u64 _rpMatFXPipelineWorldSectorSetup(u64 param_1);
u64 _rpMatFXPipelineAtomicSetup(u64 param_1);
u64 FUN_00469e30(u64 param_1,int param_2);
u64 FUN_00469fe0(u64 param_1);
u64 FUN_0046a040(u64 param_1,int param_2);
u64 FUN_0046a0f0(u64 param_1,u64 param_2,int param_3);
u64 FUN_0046a230(u64 param_1,u64 param_2,u64 param_3);
u64 FUN_0046a470(u64 param_1,int param_2);
u64 FUN_0046a600(u64 param_1);
u64 FUN_0046a660(u64 param_1);
u64 func_0046a830(u64 param_1);
u64 FUN_0046a970(u64 param_1,int param_2);
u64 FUN_0046aa80(u64 param_1,u32 *param_2);
u64 FUN_0046ac30(u64 param_1);
u64 FUN_0046ad80(u32 *param_1);
u64 FUN_0046afa0(u32 *param_1);
u64 FUN_0046b8e0(int param_1);
u64 FUN_0046c330(u64 param_1,u32 param_2);
u64 FUN_0046c5b0(int param_1);
u64 FUN_0046cd90(int param_1);
u64 FUN_0046d6f0(int param_1);
u64 FUN_0046e170(int param_1);
u64 FUN_0046eb90(int param_1,u32 *param_2);
u64 FUN_0046f400(u32 *param_1,u32 *param_2);
u64 FUN_0046fdd0(int param_1);
u64 FUN_00470200(float *param_1,float *param_2);
u64 FUN_004709e0(int param_1);
u64 FUN_00470e10(u32 *param_1,u32 *param_2);
u64 FUN_00471470(int param_1);
u64 FUN_004718a0(int param_1,u32 *param_2);
u64 FUN_00472270(int param_1);
u64 FUN_00472970(int param_1);
u64 FUN_004733c0(int param_1,int param_2);
u64 FUN_004734d0(u64 param_1);
u64 FUN_00474160(u64 param_1);
u64 func_004747f0(u64 param_1);
u64 FUN_00474820(int param_1,long param_2,u32 param_3);
u64 FUN_004748c0(int param_1,long param_2);
u64 FUN_004749a0(int param_1,long param_2);
u64 func_00474bb0(u64 param_1);
u64 func_00474c60(u64 param_1);
u64 FUN_00478520(int param_1);
u64 FUN_00478a70(void);
u64 FUN_00479900(int param_1);
u64 FUN_00479e50(void);
u64 FUN_0047a710(u64 param_1,int *param_2);
u64 FUN_0047b280(u64 param_1,float *param_2,u32 param_3,u8 *param_4);
u64 FUN_0047b750(u64 param_1,float *param_2,u32 param_3,float *param_4);
u64 FUN_0047be10(int param_1,int param_2,u64 param_3);
u64 FUN_00488cd0(u64 param_1);
u64 FUN_00488d40(u64 param_1);
u64 FUN_00489080(u64 param_1,int *param_2);
u64 FUN_00489160(u64 param_1,long param_2);
u64 FUN_00489730(u64 param_1);
u64 FUN_00489840(u64 param_1);
u64 FUN_004898e0(u64 param_1);
u64 FUN_00489960(u64 param_1);
u64 FUN_00489b70(u64 param_1,u64 param_2,u64 param_3);
u64 FUN_00489cd0(u64 param_1,u64 param_2,u64 param_3);
u64 FUN_00489f20(u64 param_1,u64 param_2,int param_3,u64 param_4,u64 param_5);
u64 FUN_0048a2a0(u64 param_1,u32 param_2);
u64 FUN_0048a2e0(u64 param_1,int param_2);
u64 FUN_0048a370(u64 param_1);
u64 FUN_0048a4b0(u64 param_1);
u64 FUN_0048a790(u64 param_1);
u64 FUN_0048a800(u64 param_1,int param_2);
u64 FUN_0048ac10(u64 param_1,long param_2);
u64 FUN_0048b910(u64 param_1,float *param_2);
u64 FUN_0048cf00(u64 param_1);
u64 FUN_0048cfa0(u64 param_1);
u64 FUN_0048d0e0(u64 param_1);
u64 FUN_0048d270(int param_1,int param_2,u64 param_3);
u64 FUN_0048d370(u64 param_1,int param_2,u32 *param_3);
u64 FUN_0048d480(float param_1,int param_2,long param_3,u64 param_4,long param_5);
u64 func_0048d960(u64 param_1);
u64 FUN_0048e020(int *param_1,u64 param_2);
u64 FUN_0048e2d0(int *param_1,u64 param_2);
u64 FUN_0048e750(long param_1,u64 param_2);
u64 FUN_0048eab0(u64 param_1,int param_2);
u64 FUN_0048eb50(u64 param_1,int param_2,int param_3);
u64 FUN_0048ec20(u64 param_1,u64 param_2,int param_3,int param_4);
u64 UserDataObjectStreamWrite(u64 param_1,u64 param_2,int param_3,int param_4);
u64 func_0048f340(u64 param_1,int param_2);
u64 FUN_0048f3c0(u64 param_1,u64 param_2,int param_3);
u64 func_0048f460(u64 param_1,int param_2);
u64 FUN_0048f4e0(u64 param_1,u64 param_2,int param_3);
u64 FUN_00490770(u64 param_1,u64 param_2,int param_3);
u64 func_00490810(u64 param_1);
u64 FUN_00490860(u64 param_1);
u64 FUN_004908d0(u64 param_1,int param_2);
u64 FUN_00490980(u64 param_1,u64 param_2);
u64 FUN_00490d00(u64 param_1);
u64 FUN_00490d40(u64 param_1);
u64 FUN_00490d90(u64 param_1);
u64 FUN_00491410(u64 param_1);
u64 FUN_004914d0(u64 param_1,int param_2);
u64 func_00491630(u64 param_1);
u64 RpClumpForAllAtomics(u64 param_1,code *param_2,u64 param_3);
u64 FUN_00491760(u64 param_1,code *param_2,u64 param_3);
u64 FUN_004917f0(u64 param_1,code *param_2,u64 param_3);
u64 func_004919b0(u64 param_1,int param_2,u32 param_3);
u64 func_00491ff0(u64 param_1,int param_2);
u64 FUN_00492020(u64 param_1,int param_2);
u64 FUN_00492060(u64 param_1,int param_2);
u64 RpAtomicSetFrame(u64 param_1);
u64 func_00492e20(u64 param_1,float *param_2);
u64 func_00493210(u64 param_1,u16 *param_2,u16 param_3,u16 param_4, u16 param_5);
u64 func_00493230(u64 param_1,int param_2,long param_3);
u64 FUN_004932c0(u64 param_1,code *param_2,u64 param_3);
u64 func_00493b40(u64 param_1);
u64 FUN_004948b0(u64 param_1);
u64 FUN_00494930(u64 param_1,int param_2);
u64 func_004949c0(u64 param_1,int param_2);
u64 FUN_00494a40(u64 param_1,u64 param_2,int param_3);
u64 FUN_00494ae0(u64 param_1,int param_2);
u64 FUN_00494b70(u64 param_1);
u64 FUN_00495260(u64 param_1);
u64 FUN_00495300(u64 param_1);
u64 FUN_00495a30(u64 param_1,int param_2);
u64 FUN_00495cf0(u64 param_1,u32 param_2,u16 param_3,u16 param_4, u16 param_5,u16 param_6,u16 param_7,u16 param_8, u16 param_9);
u64 func_00495f10(u64 param_1,code *param_2,u64 param_3);
u64 func_00495fb0(u32 *param_1,char *param_2,u64 param_3,u64 param_4);
u64 FUN_004967a0(u64 param_1);
u64 FUN_00496be0(u32 param_1,u32 *param_2,int param_3,u32 *param_4);
u64 FUN_00498720(int param_1,u64 param_2,u32 param_3);
u64 FUN_00499320(u64 param_1);
u64 FUN_00499a80(u64 param_1);
u64 FUN_00499af0(u64 param_1,int param_2);
u64 FUN_00499b90(u64 param_1);
u64 func_00499ca0(u64 param_1,code *param_2,u64 param_3);
u64 func_00499d30(u64 param_1);
u64 func_00499fd0(u64 param_1);
u64 FUN_0049a250(u64 param_1);
u64 func_0049a3d0(u64 param_1,code *param_2);
u64 FUN_0049a7c0(u64 param_1,code *param_2,u64 param_3);
u64 FUN_0049a870(u64 param_1,code *param_2,u64 param_3);
u64 FUN_0049aaf0(u64 param_1,int param_2);
u64 FUN_0049abf0(u64 param_1);
u64 FUN_0049ade0(u64 param_1,int param_2);
u64 FUN_0049ae30(u64 param_1);
u64 FUN_0049b180(u64 param_1);
u64 FUN_0049b2e0(u64 param_1);
u64 FUN_0049b3f0(u64 param_1,int param_2);
u64 FUN_0049b440(u64 param_1);
u64 FUN_0049b760(u64 param_1,int param_2);
u64 FUN_0049b7a0(u64 param_1);
u64 FUN_0049b850(u64 param_1,int param_2);
u64 FUN_0049bbc0(u64 param_1,u64 param_2);
u64 FUN_0049bbf0(u64 param_1,u64 param_2);
u64 FUN_0049bc20(u64 param_1,u64 param_2);
u64 func_0049bdc0(u64 param_1,u64 param_2,u64 param_3);
u64 FUN_0049c1e0(u64 param_1,int param_2);
u64 FUN_0049c240(u64 param_1,u64 param_2);
u64 FUN_0049c330(u64 param_1,code *param_2,u64 param_3);
u64 FUN_0049dc70(int param_1);
u64 FUN_0049e5a0(u64 param_1,int param_2);
u64 FUN_0049e830(u64 param_1,u64 param_2);
u64 func_0049e9f0(u64 param_1,u64 param_2);
u64 FUN_0049ee70(u64 param_1,u64 param_2);
u64 func_0049f040(u64 param_1,u64 param_2);
u64 FUN_0049faa0(u64 param_1);
u64 FUN_004a0430(u64 param_1,int param_2);
u64 FUN_004a0e00(int param_1);
u64 FUN_004a30d0(int param_1);
u64 FUN_004a3f20(u64 param_1);
u64 FUN_004a4d60(u64 param_1,int param_2);
u64 FUN_004a4da0(u64 param_1);
u64 FUN_004a4e40(u64 param_1);
u64 FUN_004a4ef0(u64 param_1);
u64 FUN_004a55b0(u64 param_1,float *param_2,float *param_3,float *param_4,float *param_5, float *param_6,float *param_7);
u64 func_004a5dd0(u64 param_1,u8 *param_2,u8 *param_3,u8 *param_4,u64 param_5);
u64 func_004a6200(u64 param_1,float *param_2,float *param_3,float *param_4,float *param_5);
u64 func_004a62e0(u64 param_1,long param_2);
u64 FUN_004a6360(u64 param_1,int param_2,u64 param_3);
u64 FUN_004a6530(u64 param_1,u64 param_2);
u64 func_004a6600(u64 param_1);
u64 FUN_004a7620(u64 param_1);
u64 func_004ab1b0(u64 param_1);
u64 func_004ab200(u32 param_1,u32 param_2,u64 param_3);
u64 func_004ab2c0(float param_1,float param_2,u64 param_3);
u64 func_004ab410(float param_1,float param_2,float param_3,float param_4,float param_5,float param_6, u64 param_7);
u64 func_004ab6a0(u64 param_1);
u64 FUN_004abd50(u64 param_1,u32 *param_2);
u64 FUN_004ac020(int *param_1,u64 param_2);
u64 FUN_004ac920(u64 param_1,int param_2,u64 param_3);
u64 FUN_004acb10(u64 param_1,u64 param_2);
u64 FUN_004ad480(u64 param_1,char *param_2);
u64 FUN_004ad5b0(u64 param_1,long param_2,u64 param_3);
u64 FUN_004ad6a0(int param_1);
u64 FUN_004ad700(u64 param_1,u64 param_2);
u64 FUN_004ad750(u64 param_1);
u64 FUN_004ad940(u64 param_1,u64 param_2);
u64 FUN_004adbd0(int *param_1);
u64 FUN_004adcc0(u64 param_1,u32 param_2);
u64 FUN_004addb0(u64 param_1,u64 param_2);
u64 FUN_004ade90(u64 param_1);
u64 FUN_004adf30(u64 param_1);
u64 FUN_004adfd0(u64 param_1,int param_2);
u64 FUN_004ae020(u64 param_1,u32 *param_2);
u64 func_004ae070(u32 param_1,u32 param_2,u64 param_3);
u64 func_004ae0c0(u32 param_1,u32 param_2,u64 param_3);
u64 func_004ae110(u64 param_1,u64 param_2);
u64 FUN_004ae150(u64 param_1,u64 param_2);
u32 FUN_004ae1d0(u32 param_1,u32 param_2);
u64 FUN_004ae1f0(int param_1,u32 *param_2);
u64 FUN_004ae270(u64 param_1,u64 param_2);
u64 FUN_004ae2f0(u64 param_1);
u64 FUN_004ae3b0(u64 param_1,u64 param_2);
u64 FUN_004ae690(u64 param_1);
u64 FUN_004ae790(u64 param_1);
u64 FUN_004ae960(u64 param_1,float *param_2,float *param_3);
u64 FUN_004aeb60(u64 param_1,code *param_2,u64 param_3);
u64 FUN_004aebf0(u64 param_1,u64 param_2,long param_3);
u32 FUN_004aef50(u32 param_1);
u64 func_004aef60(u64 param_1);
u64 FUN_004af340(u32 *param_1);
u64 FUN_004af760(u64 param_1);
u64 FUN_004af9d0(u64 param_1,float *param_2,float *param_3);
u64 FUN_004affe0(u64 param_1,u64 param_2,long param_3);
u8 * func_00493710(int param_1,int param_2,u32 param_3);
u8 * FUN_004aae60(void);
u8 ** FUN_0049ff00(void);
u8 ** FUN_004a3f10(void);
u8 FUN_0045ec20(void);
u8 func_0045f7d0(void);
u8 func_004661b0(void);
u8 func_00468c50(void);
u8 func_0046a530(void);
u8 func_00473590(void);
u8 FUN_00477050(int param_1);
u8 FUN_00479030(int param_1);
u8 FUN_0047a3d0(int param_1);
u8 func_00488fe0(void);
u8 FUN_0048ad20(void);
u8 func_0048dcf0(void);
u8 func_0048f030(void);
u8 FUN_004915c0(void);
u8 func_0049a980(void);
u8 FUN_0049be50(void);
u8 FUN_0049c6c0(void);
u8 func_004a5100(void);
u8 FUN_004a9bd0(int param_1);
u8 func_004aa390(float param_1);
u8 func_004aa3d0(float param_1);
u8 func_004aaa60(void);
u8 FUN_004aab40(long param_1);
u8 FUN_004aac70(u32 *param_1);
u8 func_004ac390(long param_1);
u8 func_004accc0(float *param_1,int *param_2);
u8 FUN_004ae1e0(int param_1);
u8 FUN_004ae4e0(int param_1);
u8 FUN_004ae5a0(long param_1);
void smapCellToWorld(void *param_1,u32 param_2,u32 param_3);
void func_00434f60(u8 param_1);
void FUN_00456410(char param_1);
void FUN_0045c8c0(KwlnTask *task, s32 index);
void Y_TimeLimit_DestroyMNameEntryTask(KwlnTask *task);
void func_0045edc0(void);
void FUN_0045f930(int param_1,float *param_2,code *param_3,u32 param_4);
void FUN_004606b0(int param_1,u64 param_2,code *param_3,u32 param_4);
void FUN_00460ec0(int param_1,u64 param_2,u32 param_3,code *param_4,u32 param_5);
void FUN_00461900(int param_1,float *param_2,u64 param_3,code *param_4,u32 param_5);
void FUN_00461d00(int param_1,u64 param_2,u32 param_3,code *param_4,u32 param_5);
void FUN_00461ea0(int param_1,float *param_2,u32 param_3,code *param_4,u32 param_5);
void FUN_00462bb0(int param_1,u64 param_2,u32 param_3,code *param_4,u32 param_5);
void FUN_00463490(int param_1,int param_2,float *param_3,u32 param_4,code *param_5, u32 param_6);
void FUN_00463b20(int param_1,int param_2,int param_3,u32 param_4,code *param_5, u32 param_6);
void FUN_00463f20(int param_1,u64 param_2,u64 param_3,u64 param_4, u64 param_5);
void FUN_00464850(float param_1,int param_2,int param_3,int param_4);
void FUN_00464e80(float param_1,int param_2,int param_3,int param_4);
void FUN_00465670(int param_1,int param_2);
void FUN_00468530(u64 param_1,u64 param_2,int param_3);
void FUN_00468660(u64 param_1,u64 param_2,int param_3);
void FUN_00468720(char *param_1,long param_2,int param_3);
void FUN_00469aa0(int param_1);
void FUN_00469b50(int param_1);
void FUN_00469bc0(int param_1);
void FUN_0046a8d0(int *param_1,int *param_2);
void FUN_0046a9e0(int *param_1);
void FUN_0046b1b0(u32 *param_1,int param_2,u32 *param_3);
void FUN_0046ea80(u64 param_1);
void FUN_00472130(u64 param_1);
void FUN_00472170(u64 param_1);
void FUN_004721b0(u64 param_1);
void FUN_004721f0(u64 param_1);
void FUN_00472230(u64 param_1);
void FUN_00473340(u64 param_1);
void FUN_00473380(u64 param_1);
void FUN_00474d30(int param_1,int param_2);
void FUN_00474f20(int param_1,u32 param_2);
void FUN_00475c20(int param_1);
void FUN_00475cb0(int param_1);
void FUN_00476140(u32 *param_1,long param_2,u32 param_3);
void FUN_00476490(u64 *param_1,long param_2,u64 *param_3);
void FUN_00476720(int param_1,long param_2,u64 *param_3);
void FUN_00476980(int param_1,long param_2,u64 *param_3);
void FUN_00476c20(int param_1,int param_2,long param_3);
void FUN_00477150(int *param_1,int param_2,u64 param_3,u64 param_4,u32 param_5);
void FUN_00477470(int *param_1,u64 param_2,u64 param_3,u64 param_4, u32 param_5);
void FUN_00477610(int *param_1,u64 param_2,u64 param_3,int param_4,int param_5);
void FUN_00477810(u32 *param_1,int param_2,int param_3);
void FUN_00477a20(u32 *param_1,int param_2,int param_3);
void FUN_00477c90(int *param_1,int param_2,int param_3);
void FUN_00477eb0(int *param_1,int param_2,int param_3);
void FUN_00478100(int *param_1,int param_2,int param_3);
void FUN_00478280(int *param_1,int param_2,int param_3);
void FUN_00478cc0(int param_1,u32 *param_2);
void FUN_00479170(int *param_1,int param_2,u64 param_3,u64 param_4,u32 param_5);
void FUN_00479590(int *param_1,u64 param_2,u64 param_3,u64 param_4, u32 param_5);
void FUN_0047a050(int param_1,u32 *param_2);
void FUN_0047bf80(int param_1);
void FUN_0047c240(u32 *param_1,float *param_2,float *param_3,int param_4,int param_5);
void FUN_0047c8c0(u32 *param_1,float *param_2,float *param_3,int param_4,int param_5);
void FUN_004838e0(u32 *param_1,int param_2,int param_3);
void FUN_00485070(u32 *param_1,int param_2,int param_3);
void FUN_00485110(u32 *param_1,int param_2,int param_3);
void FUN_00485440(u32 *param_1,int param_2,int param_3);
void FUN_00485750(int *param_1,int param_2,int param_3);
void FUN_00485e20(int *param_1,int param_2,int param_3);
void FUN_00485ef0(int *param_1,int param_2,int param_3);
void FUN_00485ff0(int *param_1,int param_2,int param_3);
void FUN_004866c0(int param_1);
void FUN_00486c80(int *param_1,float *param_2,float *param_3,int param_4,int param_5);
void FUN_00487030(int *param_1,float *param_2,float *param_3,int param_4,int param_5);
void FUN_00487280(int *param_1,float *param_2,float *param_3,int param_4,int param_5);
void FUN_004876f0(int *param_1,float *param_2,float *param_3,long param_4,int param_5);
void FUN_00487bf0(u32 *param_1,int param_2,int param_3);
void FUN_00488550(int *param_1,int param_2,int param_3,int param_4,u32 param_5);
void FUN_00489350(u64 param_1,long param_2);
void FUN_004893e0(int param_1,int param_2,u32 param_3);
void FUN_00489460(int param_1,u32 *param_2,int *param_3,int param_4,u32 *param_5,u32 param_6);
void func_0048a3f0(u64 param_1,long param_2);
void FUN_0048dd70(int *param_1);
void FUN_0048de50(int *param_1,int *param_2);
void FUN_0048e610(int *param_1);
void FUN_0048efa0(int param_1,int param_2,u32 param_3);
void FUN_0048efc0(int param_1, int param_2, f32 param_3);
void FUN_00491100(int param_1);
void func_00492c30(u64 param_1,u64 param_2,u64 param_3,u64 param_4, u64 param_5);
void FUN_00492c60(u64 param_1,u64 param_2,u64 param_3,u64 param_4, u64 param_5);
void FUN_00492c90(u64 param_1,u64 param_2,u64 param_3,u64 param_4);
void func_00492cc0(u64 param_1,u64 param_2);
void FUN_00492ce0(u64 param_1,u64 param_2);
void func_00492d00(u64 param_1);
void func_00493c50(u64 param_1,u64 param_2,u64 param_3,u64 param_4, u64 param_5);
void FUN_00493c80(u64 param_1,u64 param_2,u64 param_3,u64 param_4);
void FUN_00494520(u64 param_1,u64 param_2,u64 param_3,u64 param_4, u64 param_5);
void FUN_00494550(u64 param_1,u64 param_2,u64 param_3,u64 param_4);
void func_00494db0(u64 param_1,u64 param_2,u64 param_3,u64 param_4, u64 param_5);
void func_00494de0(u64 param_1,u64 param_2,u64 param_3,u64 param_4);
void func_00494e10(u64 param_1,u64 param_2);
void func_00495480(int *param_1,int param_2);
void FUN_004959c0(u64 param_1);
void FUN_00496580(void);
void FUN_00496ad0(u64 param_1,int *param_2,short param_3,short param_4,int param_5, int param_6);
void FUN_00496f60(int param_1,int param_2,long param_3);
void FUN_00498e30(u64 param_1);
void FUN_00499230(void);
void func_00499250(u64 param_1,u64 param_2,u64 param_3,u64 param_4, u64 param_5);
void FUN_00499280(u64 param_1,u64 param_2,u64 param_3,u64 param_4);
void func_004992b0(u64 param_1,u64 param_2);
void FUN_004992d0(u64 param_1,u64 param_2);
void func_00499720(u64 param_1);
void func_00499850(int *param_1);
void FUN_00499e90(u32 param_1,u32 param_2);
void FUN_00499f40(int param_1);
void FUN_0049a920(u64 param_1,u64 param_2,u64 param_3,u64 param_4, u64 param_5);
void FUN_0049a950(u64 param_1,u64 param_2,u64 param_3,u64 param_4);
void FUN_0049afa0(int param_1,u64 param_2);
void func_0049be20(int param_1);
void _rpWorldPipelineClose(void);
void FUN_0049c9b0(void);
void FUN_0049ca50(long param_1);
void FUN_0049cab0(float param_1,u8 *param_2);
void FUN_0049cbd0(int param_1,float *param_2);
void FUN_0049cc30(int param_1);
void FUN_0049e4f0(u64 param_1);
void FUN_0049ff10(u32 param_1,u32 param_2,int param_3,long param_4);
void FUN_004a0480(int param_1,int param_2);
void FUN_004a05d0(int param_1,int param_2);
void FUN_004a06c0(int param_1);
void FUN_004a08f0(int param_1,int *param_2,int param_3,u32 param_4);
void RpMeshPS2AllInstanceCallBack(int param_1);
void FUN_004a24a0(int param_1,int param_2);
void RwIm3DPS2AllResEntryAllocCallBack(u64 param_1,int *param_2);
void FUN_004a3540(int param_1);
void FUN_004a3f70(int param_1,u32 *param_2);
void FUN_004a53b0(void);
void FUN_004a91f0(void);
void FUN_004a97c0(u64 param_1,u64 param_2);
void FUN_004a9a70(int param_1);
void func_004aa550(u64 param_1);
void func_004aa5c0(void);
void FUN_004aa620(void);
void func_004aad50(void);
void FUN_004ab170(u32 *param_1);
void FUN_004ab910(float *param_1,float *param_2,float *param_3);
void FUN_004aba20(u64 param_1,u64 param_2,int param_3);
void FUN_004ac410(int *param_1);
void FUN_004ac7f0(void);
void func_004ac860(u32 param_1,u32 param_2);
void FUN_004adb50(void);
void FUN_004adc70(u64 param_1);
void FUN_004adc90(u64 param_1,u64 param_2);
void FUN_004adca0(void);
void func_004ae060(int param_1);
void FUN_004ae940(u64 param_1);

extern u32 gUnitRadiusTable;
extern u32 gSmapMarkers;
extern f32 gHalfPi;
extern f32 gPI2;
extern char gp0xffffae24[4];
extern u32 gp0xffffb9f7;
extern u32 iGpffffb418;
extern char getCopCondition(int,int);




extern u8 FUN_0016c470(s16 id);





float FUN_004693a0(int param_1);
float FUN_0047cfd0(u32 *param_1,u8 (*param_2) [12],u8 (*param_3) [12], int param_4,int param_5);
float FUN_004a9560(float param_1,int param_2,u8 *param_3);
float FUN_004aa2c0(void);
int * FUN_00496cd0(u32 param_1,u32 *param_2,u64 param_3,u16 *param_4);
int * func_004ac120(int *param_1,u64 param_2);
int * FUN_004ac240(int *param_1);
int FUN_0045edd0(u32 *param_1);
int FUN_0045f540(int param_1,int param_2);
int FUN_00465b40(int param_1);
int FUN_00468350(int param_1);
int FUN_0046ad20(int *param_1,int param_2);
int FUN_0046b060(int param_1,u32 *param_2,int param_3);
int FUN_004753d0(int param_1,u32 param_2);
int FUN_00475540(int param_1,u64 param_2,u64 param_3,u32 param_4);
int FUN_00489320(int *param_1);
int FUN_00489ae0(int param_1);
int FUN_0048a7a0(int param_1);
int FUN_0048d200(int param_1);
int FUN_0048e4f0(long param_1);
int FUN_0048e890(int *param_1,long param_2,u64 param_3,int param_4);
int FUN_0048ed20(int param_1,int param_2);
int func_0048ede0(int param_1);
int func_0048ee30(int param_1,int param_2);
int func_004912b0(int param_1);
int FUN_00492f80(int param_1,int param_2);
int FUN_00493cb0(u64 param_1);
int func_00495340(int *param_1,int param_2);
int func_004964f0(int param_1,char *param_2);
int FUN_00499400(int param_1,u64 param_2,int param_3,int param_4);
int FUN_0049c560(int param_1);
int FUN_0049c5c0(int param_1);
int FUN_0049c620(int param_1);
int FUN_0049d4d0(int param_1,int param_2,int *param_3,int *param_4,int *param_5,int *param_6);
int FUN_0049ecd0(int param_1);
int FUN_0049f340(int param_1);
int FUN_004a0ce0(int param_1,int *param_2,int param_3,u32 param_4);
int FUN_004a26d0(int param_1,int *param_2,int param_3,u32 param_4);
int FUN_004a5200(void);
int FUN_004a5290(void);
int FUN_004a5320(void);
int FUN_004a6630(int param_1,float *param_2,int param_3,int *param_4,int *param_5);
int FUN_004ab0e0(u64 param_1);
int FUN_004ace80(int param_1,float *param_2,u64 param_3,u32 *param_4,int *param_5);
long FUN_0045ec40(u16 param_1,u16 param_2,u32 *param_3,u32 param_4);
long FUN_0045efe0(u64 param_1);
long FUN_0045f140(u64 param_1,u16 param_2,u16 param_3,u64 param_4, u32 *param_5);
long FUN_00464280(u32 param_1);
long func_00464540(u64 param_1);
long FUN_00467c20(long param_1,u64 param_2,int param_3);
long func_0046bab0(long param_1,u64 param_2);
long FUN_0046bd00(long param_1,u64 param_2);
long FUN_0046bfb0(float param_1,long param_2,u8 *param_3,float *param_4,u32 param_5);
long FUN_00474260(u32 param_1,u32 param_2,u64 param_3,u64 param_4);
long FUN_00475d60(u64 param_1,u64 param_2,u64 param_3,u32 param_4, u32 param_5);
long FUN_0047ab70(void);
long FUN_0047b1a0(void);
long FUN_0047bb40(int param_1,int param_2,u32 param_3);
long FUN_0048a9a0(long param_1,u64 param_2);
long FUN_0048af80(u32 param_1);
long FUN_0048dab0(int param_1,long param_2,u64 param_3);
long func_00490050(u64 param_1);
long FUN_00490dc0(u64 param_1,int *param_2,int *param_3);
long func_00491880(void);
long FUN_00491b40(u64 param_1);
long FUN_00491de0(void);
long FUN_004920a0(u64 param_1);
long FUN_00494580(u64 param_1);
long func_004947c0(u8 param_1);
long func_00494be0(void);
long FUN_00494e30(u64 param_1);
long FUN_004954c0(u64 param_1,long param_2);
long FUN_00495b10(long param_1);
long func_00496230(u64 param_1,char *param_2,u32 param_3);
long FUN_00497130(u64 param_1,long param_2,u64 param_3,u64 param_4,long param_5);
long FUN_00498e70(int param_1);
long FUN_00499140(long param_1,u32 param_2);
long FUN_0049a080(long param_1);
long func_0049a400(u32 *param_1);
long FUN_0049c810(void);
long FUN_0049fe40(long param_1,int param_2,long param_3);
long FUN_0049fec0(long param_1,u32 param_2);
long FUN_004a35c0(long param_1,long param_2,u32 param_3);
long FUN_004a38f0(long param_1,long param_2,long param_3,long param_4);
long FUN_004a3a80(long param_1,long param_2,long param_3,long param_4);
long FUN_004a3c10(long param_1,long param_2,long param_3);
long FUN_004a3d70(long param_1,u32 param_2);
long FUN_004a3db0(long param_1,long param_2,long param_3);
long FUN_004a3e30(long param_1,int param_2,long param_3);
long func_004a5470(void);
long FUN_004a6ce0(u32 param_1,long param_2,u8 *param_3,u32 *param_4, u64 param_5);
long FUN_004a6eb0(float param_1,long param_2,u8 *param_3,float *param_4,float *param_5);
long FUN_004a7820(long param_1,u64 param_2,u32 param_3,u32 param_4);
long FUN_004a9490(long param_1);
long FUN_004a98a0(u64 param_1);
long func_004ac570(void);
long func_004ac5f0(long param_1);
long func_004ac710(long param_1);
long FUN_004acb90(u64 param_1);
long FUN_004aeea0(u64 param_1);
long FUN_004af210(int *param_1,int *param_2,u32 param_3,u64 param_4);
short * FUN_00496e80(int param_1,short param_2,short param_3);
u32 * func_0048f580(u64 param_1,int *param_2,int param_3,u32 param_4);
u32 * func_0048fbd0(u64 param_1,u64 param_2,u64 param_3,u32 param_4);
u32 * FUN_004a7e40(u32 *param_1,u32 param_2,u32 param_3,char *param_4);
u32 * FUN_004a8980(u32 *param_1,u64 param_2,u32 param_3,u64 param_4);
u32 * FUN_004a90f0(void);
u32 * FUN_004a9a80(u64 param_1);
u32 * FUN_004ab8c0(void);
u32 FUN_00465590(int param_1,u64 param_2);
u32 RpHAnimFrameGetHierarchy(int param_1);
u32 func_00466720(int param_1);
u32 FUN_00466730(u32 *param_1);
u32 func_00469030(int param_1);
u32 FUN_00469340(int param_1);
u32 FUN_004695f0(int param_1);
u32 FUN_00469650(int param_1);
u32 FUN_004696b0(int param_1);
u32 FUN_00469710(int param_1);
u32 FUN_004698e0(int param_1);
u32 FUN_00469a90(void);
u32 FUN_00469ce0(void);
u32 FUN_00469cf0(void);
u32 FUN_0046a6c0(int param_1,u64 param_2,u64 param_3,u64 param_4);
u32 _rpTeamDictionaryAtomicRights(int param_1,u64 param_2,u64 param_3,u64 param_4);
u32 FUN_0046a720(int param_1,u64 param_2,u64 param_3,u64 param_4);
u32 func_0046a750(u64 param_1);
u32 func_0046a890(u64 param_1);
u32 FUN_0046eb10(int param_1,u32 *param_2);
u32 FUN_00473600(int *param_1,u32 param_2);
u32 FUN_00473b10(int *param_1,u32 param_2);
u32 FUN_00473fb0(u32 param_1);
u32 func_00474640(int param_1,int *param_2,u32 param_3,u32 param_4);
u32 FUN_00474a80(int param_1);
u32 FUN_00478440(int param_1,u32 *param_2);
u32 FUN_00478e80(u64 param_1,u32 param_2);
u32 FUN_00479840(int param_1,u32 *param_2);
u32 FUN_0047a210(u64 param_1,int param_2);
u32 FUN_0047a510(u64 param_1,u64 param_2,u64 param_3,u32 param_4);
u32 FUN_0047abf0(int param_1,u32 *param_2);
u32 FUN_0047bd20(u64 param_1);
u32 FUN_0047de30(u32 *param_1,u64 param_2,u64 param_3,int param_4,int param_5);
u32 FUN_0047e9e0(u32 *param_1,float *param_2,float *param_3,int param_4,int param_5);
u32 FUN_0047fb10(u32 *param_1,u64 param_2,u64 param_3,int param_4,int param_5);
u32 FUN_00480c30(u32 *param_1,u64 param_2,u64 param_3,int param_4,int param_5);
u32 FUN_00481860(u32 *param_1,float *param_2,float *param_3,int param_4,int param_5);
u32 FUN_00482a50(u32 *param_1,u64 param_2,u64 param_3,int param_4,int param_5);
u32 FUN_00483170(u32 *param_1,u64 param_2,u64 param_3,int param_4,int param_5);
u32 FUN_004861b0(u64 param_1,u64 param_2,u32 param_3,u32 param_4);
u32 FUN_00486340(u32 param_1,int param_2,u32 param_3);
u32 FUN_00489020(int param_1);
u32 FUN_00489550(int *param_1,int param_2,long param_3,int param_4,long param_5,long param_6, long param_7,long param_8);
u32 FUN_004899f0(u64 param_1);
u32 FUN_00489a80(u64 param_1,u64 param_2,u64 param_3,u64 param_4);
u32 func_0048a1a0(void);
u32 func_0048a2c0(int param_1);
u32 func_0048a3d0(u32 *param_1);
u32 FUN_0048a3e0(int param_1);
u32 func_0048a480(int param_1);
u32 FUN_0048abf0(void);
u32 FUN_0048ac00(void);
u32 FUN_0048da30(u64 param_1);
u32 func_0048ef30(int param_1);
f32 FUN_0048ef60(int param_1, int param_2);
u32 func_0048ef80(int param_1,int param_2);
int FUN_0048efe0(int param_1);
u32 func_00491a80(u64 param_1);
u32 FUN_00492d50(u64 param_1);
u32 func_00493b60(u64 param_1);
u32 func_00494760(u64 param_1);
u32 func_00494cc0(u64 param_1);
u32 FUN_00495320(int *param_1,int param_2);
u32 FUN_00495c20(u64 param_1);
u32 func_00495c80(int *param_1);
u32 FUN_00497600(int param_1,u32 param_2,int *param_3,int param_4);
u32 FUN_004982b0(int *param_1,long param_2);
u32 FUN_00498e40(long param_1,long param_2);
u32 FUN_00499c20(code *param_1,u64 param_2);
u32 func_0049a170(u32 param_1);
u32 FUN_0049a290(int param_1);
u32 func_0049aeb0(u64 param_1);
u32 func_0049af20(int *param_1);
u32 func_0049c230(int param_1);
u32 FUN_0049c790(void);
u32 FUN_0049c7a0(u64 param_1,u32 *param_2);
u32 FUN_0049c8c0(void);
u32 FUN_0049cc70(int param_1);
u32 FUN_0049e6c0(int param_1);
u32 FUN_0049e780(int param_1);
u32 FUN_0049f5d0(int param_1,u32 *param_2);
u32 FUN_004a09d0(u64 param_1,u32 *param_2);
u32 FUN_004a1430(int param_1);
u32 FUN_004a2bb0(int param_1);
u32 FUN_004a4060(int param_1,int *param_2);
u32 FUN_004a42f0(int param_1);
u32 FUN_004a4f90(int param_1);
u32 FUN_004a5080(int param_1);
u32 FUN_004a5210(void);
u32 FUN_004a52a0(void);
u32 FUN_004a5330(void);
u32 FUN_004a5400(void);
u32 func_004a5540(u64 param_1);
u32 FUN_004a9330(void);
u32 FUN_004a9550(u32 param_1);
u32 FUN_004a96b0(int param_1);
u32 func_004a9bf0(void);
u32 func_004a9d80(float *param_1,float *param_2,float *param_3);
u32 func_004a9f20(float param_1,float param_2,float param_3,float param_4);
u32 func_004aa410(int param_1);
u32 FUN_004aa540(void);
u32 FUN_004aa6c0(void);
u32 FUN_004aada0(u32 param_1,u32 param_2);
u32 func_004aae00(u32 param_1,u32 param_2);
u32 FUN_004ab0c0(void);
u32 FUN_004ac870(void);
u32 FUN_004adb80(void);
u32 FUN_004ae010(int param_1);
u32 FUN_004ae8f0(int param_1);
u32 FUN_004ae900(int param_1);
u32 FUN_004af130(u64 param_1);
u64 FUN_0045ee00(u64 param_1,u64 param_2);
u64 FUN_0045f4e0(u64 param_1,int param_2);
u64 FUN_0045f580(u64 param_1,u64 param_2,int param_3,int param_4);
u64 FUN_0045f600(u64 param_1,u64 param_2,char *param_3,int param_4);
u64 func_00464020(u64 param_1,u64 param_2,u64 param_3,u64 param_4);
u64 func_00464120(u64 param_1,u64 param_2,u64 param_3,u64 param_4);
u64 FUN_004643b0(u64 param_1,int param_2,u32 param_3);
u64 FUN_004654a0(u64 param_1,u64 param_2);
u64 FUN_00465930(u64 param_1,u64 param_2);
u64 func_00465a00(u64 param_1);
u64 HAnimClose(s32 param_1);
u64 func_00465bf0(u64 param_1,int param_2);
u64 func_00465cf0(u64 param_1,u64 param_2,int param_3);
u64 func_00465eb0(u64 param_1,u64 param_2,u32 param_3);
u64 FUN_00466260(u32 param_1,u32 *param_2,u32 *param_3,u32 param_4,u64 param_5);
u64 func_00466480(u32 param_1,int param_2,u32 param_3,u64 param_4);
u64 func_00466640(u64 param_1);
u64 func_00466ef0(u32 *param_1);
u64 FUN_00467590(u64 param_1);
u64 FUN_00467600(u64 param_1);
u64 FUN_004676c0(u64 param_1);
u64 FUN_004677f0(u64 param_1);
u64 FUN_00467860(u64 param_1,u64 param_2);
u64 FUN_00467b40(u64 param_1,int *param_2);
u64 FUN_00467fd0(u64 param_1,u64 param_2,u64 param_3);
u64 FUN_00468560(u64 param_1,u64 param_2,u64 param_3);
u64 FUN_00468690(u64 param_1,u64 param_2,u64 param_3);
u64 FUN_004687e0(long param_1,int *param_2);
u64 func_00468dc0(u64 param_1);
u64 FUN_00468e30(u64 param_1);
u64 func_00468ea0(u64 param_1,int param_2);
u64 FUN_00469060(u64 param_1,long param_2);
u64 FUN_00469280(u64 param_1,u32 param_2);
u64 FUN_004692e0(float param_1,u64 param_2);
u64 FUN_00469400(u64 param_1,int param_2);
u64 FUN_004694b0(u64 param_1,u32 param_2);
u64 func_00469510(u64 param_1,u32 param_2);
u64 FUN_00469590(u32 param_1,u64 param_2);
u64 FUN_00469770(u64 param_1,int param_2);
u64 FUN_00469840(u64 param_1,u32 param_2,u32 param_3);
u64 FUN_00469940(u64 param_1,u32 *param_2,u32 *param_3);
u64 func_004699b0(u64 param_1,u32 param_2,u32 param_3);
u64 FUN_00469a10(u64 param_1,long param_2,long param_3);
u64 _rpMatFXPipelineWorldSectorSetup(u64 param_1);
u64 _rpMatFXPipelineAtomicSetup(u64 param_1);
u64 FUN_00469e30(u64 param_1,int param_2);
u64 FUN_00469fe0(u64 param_1);
u64 FUN_0046a040(u64 param_1,int param_2);
u64 FUN_0046a0f0(u64 param_1,u64 param_2,int param_3);
u64 FUN_0046a230(u64 param_1,u64 param_2,u64 param_3);
u64 FUN_0046a470(u64 param_1,int param_2);
u64 FUN_0046a600(u64 param_1);
u64 FUN_0046a660(u64 param_1);
u64 func_0046a830(u64 param_1);
u64 FUN_0046a970(u64 param_1,int param_2);
u64 FUN_0046aa80(u64 param_1,u32 *param_2);
u64 FUN_0046ac30(u64 param_1);
u64 FUN_0046ad80(u32 *param_1);
u64 FUN_0046afa0(u32 *param_1);
u64 FUN_0046b8e0(int param_1);
u64 FUN_0046c330(u64 param_1,u32 param_2);
u64 FUN_0046c5b0(int param_1);
u64 FUN_0046cd90(int param_1);
u64 FUN_0046d6f0(int param_1);
u64 FUN_0046e170(int param_1);
u64 FUN_0046eb90(int param_1,u32 *param_2);
u64 FUN_0046f400(u32 *param_1,u32 *param_2);
u64 FUN_0046fdd0(int param_1);
u64 FUN_00470200(float *param_1,float *param_2);
u64 FUN_004709e0(int param_1);
u64 FUN_00470e10(u32 *param_1,u32 *param_2);
u64 FUN_00471470(int param_1);
u64 FUN_004718a0(int param_1,u32 *param_2);
u64 FUN_00472270(int param_1);
u64 FUN_00472970(int param_1);
u64 FUN_004733c0(int param_1,int param_2);
u64 FUN_004734d0(u64 param_1);
u64 FUN_00474160(u64 param_1);
u64 func_004747f0(u64 param_1);
u64 FUN_00474820(int param_1,long param_2,u32 param_3);
u64 FUN_004748c0(int param_1,long param_2);
u64 FUN_004749a0(int param_1,long param_2);
u64 func_00474bb0(u64 param_1);
u64 func_00474c60(u64 param_1);
u64 FUN_00478520(int param_1);
u64 FUN_00478a70(void);
u64 FUN_00479900(int param_1);
u64 FUN_00479e50(void);
u64 FUN_0047a710(u64 param_1,int *param_2);
u64 FUN_0047b280(u64 param_1,float *param_2,u32 param_3,u8 *param_4);
u64 FUN_0047b750(u64 param_1,float *param_2,u32 param_3,float *param_4);
u64 FUN_0047be10(int param_1,int param_2,u64 param_3);
u64 FUN_00488cd0(u64 param_1);
u64 FUN_00488d40(u64 param_1);
u64 FUN_00489080(u64 param_1,int *param_2);
u64 FUN_00489160(u64 param_1,long param_2);
u64 FUN_00489730(u64 param_1);
u64 FUN_00489840(u64 param_1);
u64 FUN_004898e0(u64 param_1);
u64 FUN_00489960(u64 param_1);
u64 FUN_00489b70(u64 param_1,u64 param_2,u64 param_3);
u64 FUN_00489cd0(u64 param_1,u64 param_2,u64 param_3);
u64 FUN_00489f20(u64 param_1,u64 param_2,int param_3,u64 param_4,u64 param_5);
u64 FUN_0048a2a0(u64 param_1,u32 param_2);
u64 FUN_0048a2e0(u64 param_1,int param_2);
u64 FUN_0048a370(u64 param_1);
u64 FUN_0048a4b0(u64 param_1);
u64 FUN_0048a790(u64 param_1);
u64 FUN_0048a800(u64 param_1,int param_2);
u64 FUN_0048ac10(u64 param_1,long param_2);
u64 FUN_0048b910(u64 param_1,float *param_2);
u64 FUN_0048cf00(u64 param_1);
u64 FUN_0048cfa0(u64 param_1);
u64 FUN_0048d0e0(u64 param_1);
u64 FUN_0048d270(int param_1,int param_2,u64 param_3);
u64 FUN_0048d370(u64 param_1,int param_2,u32 *param_3);
u64 FUN_0048d480(float param_1,int param_2,long param_3,u64 param_4,long param_5);
u64 func_0048d960(u64 param_1);
u64 FUN_0048e020(int *param_1,u64 param_2);
u64 FUN_0048e2d0(int *param_1,u64 param_2);
u64 FUN_0048e750(long param_1,u64 param_2);
u64 FUN_0048eab0(u64 param_1,int param_2);
u64 FUN_0048eb50(u64 param_1,int param_2,int param_3);
u64 FUN_0048ec20(u64 param_1,u64 param_2,int param_3,int param_4);
u64 UserDataObjectStreamWrite(u64 param_1,u64 param_2,int param_3,int param_4);
u64 func_0048f340(u64 param_1,int param_2);
u64 FUN_0048f3c0(u64 param_1,u64 param_2,int param_3);
u64 func_0048f460(u64 param_1,int param_2);
u64 FUN_0048f4e0(u64 param_1,u64 param_2,int param_3);
u64 FUN_00490770(u64 param_1,u64 param_2,int param_3);
u64 func_00490810(u64 param_1);
u64 FUN_00490860(u64 param_1);
u64 FUN_004908d0(u64 param_1,int param_2);
u64 FUN_00490980(u64 param_1,u64 param_2);
u64 FUN_00490d00(u64 param_1);
u64 FUN_00490d40(u64 param_1);
u64 FUN_00490d90(u64 param_1);
u64 FUN_00491410(u64 param_1);
u64 FUN_004914d0(u64 param_1,int param_2);
u64 func_00491630(u64 param_1);
u64 RpClumpForAllAtomics(u64 param_1,code *param_2,u64 param_3);
u64 FUN_00491760(u64 param_1,code *param_2,u64 param_3);
u64 FUN_004917f0(u64 param_1,code *param_2,u64 param_3);
u64 func_004919b0(u64 param_1,int param_2,u32 param_3);
u64 func_00491ff0(u64 param_1,int param_2);
u64 FUN_00492020(u64 param_1,int param_2);
u64 FUN_00492060(u64 param_1,int param_2);
u64 RpAtomicSetFrame(u64 param_1);
u64 func_00492e20(u64 param_1,float *param_2);
u64 func_00493210(u64 param_1,u16 *param_2,u16 param_3,u16 param_4, u16 param_5);
u64 func_00493230(u64 param_1,int param_2,long param_3);
u64 FUN_004932c0(u64 param_1,code *param_2,u64 param_3);
u64 func_00493b40(u64 param_1);
u64 FUN_004948b0(u64 param_1);
u64 FUN_00494930(u64 param_1,int param_2);
u64 func_004949c0(u64 param_1,int param_2);
u64 FUN_00494a40(u64 param_1,u64 param_2,int param_3);
u64 FUN_00494ae0(u64 param_1,int param_2);
u64 FUN_00494b70(u64 param_1);
u64 FUN_00495260(u64 param_1);
u64 FUN_00495300(u64 param_1);
u64 FUN_00495a30(u64 param_1,int param_2);
u64 FUN_00495cf0(u64 param_1,u32 param_2,u16 param_3,u16 param_4, u16 param_5,u16 param_6,u16 param_7,u16 param_8, u16 param_9);
u64 func_00495f10(u64 param_1,code *param_2,u64 param_3);
u64 func_00495fb0(u32 *param_1,char *param_2,u64 param_3,u64 param_4);
u64 FUN_004967a0(u64 param_1);
u64 FUN_00496be0(u32 param_1,u32 *param_2,int param_3,u32 *param_4);
u64 FUN_00498720(int param_1,u64 param_2,u32 param_3);
u64 FUN_00499320(u64 param_1);
u64 FUN_00499a80(u64 param_1);
u64 FUN_00499af0(u64 param_1,int param_2);
u64 FUN_00499b90(u64 param_1);
u64 func_00499ca0(u64 param_1,code *param_2,u64 param_3);
u64 func_00499d30(u64 param_1);
u64 func_00499fd0(u64 param_1);
u64 FUN_0049a250(u64 param_1);
u64 func_0049a3d0(u64 param_1,code *param_2);
u64 FUN_0049a7c0(u64 param_1,code *param_2,u64 param_3);
u64 FUN_0049a870(u64 param_1,code *param_2,u64 param_3);
u64 FUN_0049aaf0(u64 param_1,int param_2);
u64 FUN_0049abf0(u64 param_1);
u64 FUN_0049ade0(u64 param_1,int param_2);
u64 FUN_0049ae30(u64 param_1);
u64 FUN_0049b180(u64 param_1);
u64 FUN_0049b2e0(u64 param_1);
u64 FUN_0049b3f0(u64 param_1,int param_2);
u64 FUN_0049b440(u64 param_1);
u64 FUN_0049b760(u64 param_1,int param_2);
u64 FUN_0049b7a0(u64 param_1);
u64 FUN_0049b850(u64 param_1,int param_2);
u64 FUN_0049bbc0(u64 param_1,u64 param_2);
u64 FUN_0049bbf0(u64 param_1,u64 param_2);
u64 FUN_0049bc20(u64 param_1,u64 param_2);
u64 func_0049bdc0(u64 param_1,u64 param_2,u64 param_3);
u64 FUN_0049c1e0(u64 param_1,int param_2);
u64 FUN_0049c240(u64 param_1,u64 param_2);
u64 FUN_0049c330(u64 param_1,code *param_2,u64 param_3);
u64 FUN_0049dc70(int param_1);
u64 FUN_0049e5a0(u64 param_1,int param_2);
u64 FUN_0049e830(u64 param_1,u64 param_2);
u64 func_0049e9f0(u64 param_1,u64 param_2);
u64 FUN_0049ee70(u64 param_1,u64 param_2);
u64 func_0049f040(u64 param_1,u64 param_2);
u64 FUN_0049faa0(u64 param_1);
u64 FUN_004a0430(u64 param_1,int param_2);
u64 FUN_004a0e00(int param_1);
u64 FUN_004a30d0(int param_1);
u64 FUN_004a3f20(u64 param_1);
u64 FUN_004a4d60(u64 param_1,int param_2);
u64 FUN_004a4da0(u64 param_1);
u64 FUN_004a4e40(u64 param_1);
u64 FUN_004a4ef0(u64 param_1);
u64 FUN_004a55b0(u64 param_1,float *param_2,float *param_3,float *param_4,float *param_5, float *param_6,float *param_7);
u64 func_004a5dd0(u64 param_1,u8 *param_2,u8 *param_3,u8 *param_4,u64 param_5);
u64 func_004a6200(u64 param_1,float *param_2,float *param_3,float *param_4,float *param_5);
u64 func_004a62e0(u64 param_1,long param_2);
u64 FUN_004a6360(u64 param_1,int param_2,u64 param_3);
u64 FUN_004a6530(u64 param_1,u64 param_2);
u64 func_004a6600(u64 param_1);
u64 FUN_004a7620(u64 param_1);
u64 func_004ab1b0(u64 param_1);
u64 func_004ab200(u32 param_1,u32 param_2,u64 param_3);
u64 func_004ab2c0(float param_1,float param_2,u64 param_3);
u64 func_004ab410(float param_1,float param_2,float param_3,float param_4,float param_5,float param_6, u64 param_7);
u64 func_004ab6a0(u64 param_1);
u64 FUN_004abd50(u64 param_1,u32 *param_2);
u64 FUN_004ac020(int *param_1,u64 param_2);
u64 FUN_004ac920(u64 param_1,int param_2,u64 param_3);
u64 FUN_004acb10(u64 param_1,u64 param_2);
u64 FUN_004ad480(u64 param_1,char *param_2);
u64 FUN_004ad5b0(u64 param_1,long param_2,u64 param_3);
u64 FUN_004ad6a0(int param_1);
u64 FUN_004ad700(u64 param_1,u64 param_2);
u64 FUN_004ad750(u64 param_1);
u64 FUN_004ad940(u64 param_1,u64 param_2);
u64 FUN_004adbd0(int *param_1);
u64 FUN_004adcc0(u64 param_1,u32 param_2);
u64 FUN_004addb0(u64 param_1,u64 param_2);
u64 FUN_004ade90(u64 param_1);
u64 FUN_004adf30(u64 param_1);
u64 FUN_004adfd0(u64 param_1,int param_2);
u64 FUN_004ae020(u64 param_1,u32 *param_2);
u64 func_004ae070(u32 param_1,u32 param_2,u64 param_3);
u64 func_004ae0c0(u32 param_1,u32 param_2,u64 param_3);
u64 func_004ae110(u64 param_1,u64 param_2);
u64 FUN_004ae150(u64 param_1,u64 param_2);
u32 FUN_004ae1d0(u32 param_1,u32 param_2);
u64 FUN_004ae1f0(int param_1,u32 *param_2);
u64 FUN_004ae270(u64 param_1,u64 param_2);
u64 FUN_004ae2f0(u64 param_1);
u64 FUN_004ae3b0(u64 param_1,u64 param_2);
u64 FUN_004ae690(u64 param_1);
u64 FUN_004ae790(u64 param_1);
u64 FUN_004ae960(u64 param_1,float *param_2,float *param_3);
u64 FUN_004aeb60(u64 param_1,code *param_2,u64 param_3);
u64 FUN_004aebf0(u64 param_1,u64 param_2,long param_3);
u32 FUN_004aef50(u32 param_1);
u64 func_004aef60(u64 param_1);
u64 FUN_004af340(u32 *param_1);
u64 FUN_004af760(u64 param_1);
u64 FUN_004af9d0(u64 param_1,float *param_2,float *param_3);
u64 FUN_004affe0(u64 param_1,u64 param_2,long param_3);
u8 * func_00493710(int param_1,int param_2,u32 param_3);
u8 * FUN_004aae60(void);
u8 ** FUN_0049ff00(void);
u8 ** FUN_004a3f10(void);
u8 FUN_0045ec20(void);
u8 func_0045f7d0(void);
u8 func_004661b0(void);
u8 func_00468c50(void);
u8 func_0046a530(void);
u8 func_00473590(void);
u8 FUN_00477050(int param_1);
u8 FUN_00479030(int param_1);
u8 FUN_0047a3d0(int param_1);
u8 func_00488fe0(void);
u8 FUN_0048ad20(void);
u8 func_0048dcf0(void);
u8 func_0048f030(void);
u8 FUN_004915c0(void);
u8 func_0049a980(void);
u8 FUN_0049be50(void);
u8 FUN_0049c6c0(void);
u8 func_004a5100(void);
u8 FUN_004a9bd0(int param_1);
u8 func_004aa390(float param_1);
u8 func_004aa3d0(float param_1);
u8 func_004aaa60(void);
u8 FUN_004aab40(long param_1);
u8 FUN_004aac70(u32 *param_1);
u8 func_004ac390(long param_1);
u8 func_004accc0(float *param_1,int *param_2);
u8 FUN_004ae1e0(int param_1);
u8 FUN_004ae4e0(int param_1);
u8 FUN_004ae5a0(long param_1);
void smapCellToWorld(void *param_1,u32 param_2,u32 param_3);
void func_00434f60(u8 param_1);
void FUN_00456410(char param_1);
void func_0045edc0(void);
void FUN_0045f930(int param_1,float *param_2,code *param_3,u32 param_4);
void FUN_004606b0(int param_1,u64 param_2,code *param_3,u32 param_4);
void FUN_00460ec0(int param_1,u64 param_2,u32 param_3,code *param_4,u32 param_5);
void FUN_00461900(int param_1,float *param_2,u64 param_3,code *param_4,u32 param_5);
void FUN_00461d00(int param_1,u64 param_2,u32 param_3,code *param_4,u32 param_5);
void FUN_00461ea0(int param_1,float *param_2,u32 param_3,code *param_4,u32 param_5);
void FUN_00462bb0(int param_1,u64 param_2,u32 param_3,code *param_4,u32 param_5);
void FUN_00463490(int param_1,int param_2,float *param_3,u32 param_4,code *param_5, u32 param_6);
void FUN_00463b20(int param_1,int param_2,int param_3,u32 param_4,code *param_5, u32 param_6);
void FUN_00463f20(int param_1,u64 param_2,u64 param_3,u64 param_4, u64 param_5);
void FUN_00464850(float param_1,int param_2,int param_3,int param_4);
void FUN_00464e80(float param_1,int param_2,int param_3,int param_4);
void FUN_00465670(int param_1,int param_2);
void FUN_00468530(u64 param_1,u64 param_2,int param_3);
void FUN_00468660(u64 param_1,u64 param_2,int param_3);
void FUN_00468720(char *param_1,long param_2,int param_3);
void FUN_00469aa0(int param_1);
void FUN_00469b50(int param_1);
void FUN_00469bc0(int param_1);
void FUN_0046a8d0(int *param_1,int *param_2);
void FUN_0046a9e0(int *param_1);
void FUN_0046b1b0(u32 *param_1,int param_2,u32 *param_3);
void FUN_0046ea80(u64 param_1);
void FUN_00472130(u64 param_1);
void FUN_00472170(u64 param_1);
void FUN_004721b0(u64 param_1);
void FUN_004721f0(u64 param_1);
void FUN_00472230(u64 param_1);
void FUN_00473340(u64 param_1);
void FUN_00473380(u64 param_1);
void FUN_00474d30(int param_1,int param_2);
void FUN_00474f20(int param_1,u32 param_2);
void FUN_00475c20(int param_1);
void FUN_00475cb0(int param_1);
void FUN_00476140(u32 *param_1,long param_2,u32 param_3);
void FUN_00476490(u64 *param_1,long param_2,u64 *param_3);
void FUN_00476720(int param_1,long param_2,u64 *param_3);
void FUN_00476980(int param_1,long param_2,u64 *param_3);
void FUN_00476c20(int param_1,int param_2,long param_3);
void FUN_00477150(int *param_1,int param_2,u64 param_3,u64 param_4,u32 param_5);
void FUN_00477470(int *param_1,u64 param_2,u64 param_3,u64 param_4, u32 param_5);
void FUN_00477610(int *param_1,u64 param_2,u64 param_3,int param_4,int param_5);
void FUN_00477810(u32 *param_1,int param_2,int param_3);
void FUN_00477a20(u32 *param_1,int param_2,int param_3);
void FUN_00477c90(int *param_1,int param_2,int param_3);
void FUN_00477eb0(int *param_1,int param_2,int param_3);
void FUN_00478100(int *param_1,int param_2,int param_3);
void FUN_00478280(int *param_1,int param_2,int param_3);
void FUN_00478cc0(int param_1,u32 *param_2);
void FUN_00479170(int *param_1,int param_2,u64 param_3,u64 param_4,u32 param_5);
void FUN_00479590(int *param_1,u64 param_2,u64 param_3,u64 param_4, u32 param_5);
void FUN_0047a050(int param_1,u32 *param_2);
void FUN_0047bf80(int param_1);
void FUN_0047c240(u32 *param_1,float *param_2,float *param_3,int param_4,int param_5);
void FUN_0047c8c0(u32 *param_1,float *param_2,float *param_3,int param_4,int param_5);
void FUN_004838e0(u32 *param_1,int param_2,int param_3);
void FUN_00485070(u32 *param_1,int param_2,int param_3);
void FUN_00485110(u32 *param_1,int param_2,int param_3);
void FUN_00485440(u32 *param_1,int param_2,int param_3);
void FUN_00485750(int *param_1,int param_2,int param_3);
void FUN_00485e20(int *param_1,int param_2,int param_3);
void FUN_00485ef0(int *param_1,int param_2,int param_3);
void FUN_00485ff0(int *param_1,int param_2,int param_3);
void FUN_004866c0(int param_1);
void FUN_00486c80(int *param_1,float *param_2,float *param_3,int param_4,int param_5);
void FUN_00487030(int *param_1,float *param_2,float *param_3,int param_4,int param_5);
void FUN_00487280(int *param_1,float *param_2,float *param_3,int param_4,int param_5);
void FUN_004876f0(int *param_1,float *param_2,float *param_3,long param_4,int param_5);
void FUN_00487bf0(u32 *param_1,int param_2,int param_3);
void FUN_00488550(int *param_1,int param_2,int param_3,int param_4,u32 param_5);
void FUN_00489350(u64 param_1,long param_2);
void FUN_004893e0(int param_1,int param_2,u32 param_3);
void FUN_00489460(int param_1,u32 *param_2,int *param_3,int param_4,u32 *param_5,u32 param_6);
void func_0048a3f0(u64 param_1,long param_2);
void FUN_0048dd70(int *param_1);
void FUN_0048de50(int *param_1,int *param_2);
void FUN_0048e610(int *param_1);
void FUN_0048efa0(int param_1,int param_2,u32 param_3);
void FUN_0048efc0(int param_1, int param_2, f32 param_3);
void FUN_00491100(int param_1);
void func_00492c30(u64 param_1,u64 param_2,u64 param_3,u64 param_4, u64 param_5);
void FUN_00492c60(u64 param_1,u64 param_2,u64 param_3,u64 param_4, u64 param_5);
void FUN_00492c90(u64 param_1,u64 param_2,u64 param_3,u64 param_4);
void func_00492cc0(u64 param_1,u64 param_2);
void FUN_00492ce0(u64 param_1,u64 param_2);
void func_00492d00(u64 param_1);
void func_00493c50(u64 param_1,u64 param_2,u64 param_3,u64 param_4, u64 param_5);
void FUN_00493c80(u64 param_1,u64 param_2,u64 param_3,u64 param_4);
void FUN_00494520(u64 param_1,u64 param_2,u64 param_3,u64 param_4, u64 param_5);
void FUN_00494550(u64 param_1,u64 param_2,u64 param_3,u64 param_4);
void func_00494db0(u64 param_1,u64 param_2,u64 param_3,u64 param_4, u64 param_5);
void func_00494de0(u64 param_1,u64 param_2,u64 param_3,u64 param_4);
void func_00494e10(u64 param_1,u64 param_2);
void func_00495480(int *param_1,int param_2);
void FUN_004959c0(u64 param_1);
void FUN_00496580(void);
void FUN_00496ad0(u64 param_1,int *param_2,short param_3,short param_4,int param_5, int param_6);
void FUN_00496f60(int param_1,int param_2,long param_3);
void FUN_00498e30(u64 param_1);
void FUN_00499230(void);
void func_00499250(u64 param_1,u64 param_2,u64 param_3,u64 param_4, u64 param_5);
void FUN_00499280(u64 param_1,u64 param_2,u64 param_3,u64 param_4);
void func_004992b0(u64 param_1,u64 param_2);
void FUN_004992d0(u64 param_1,u64 param_2);
void func_00499720(u64 param_1);
void func_00499850(int *param_1);
void FUN_00499e90(u32 param_1,u32 param_2);
void FUN_00499f40(int param_1);
void FUN_0049a920(u64 param_1,u64 param_2,u64 param_3,u64 param_4, u64 param_5);
void FUN_0049a950(u64 param_1,u64 param_2,u64 param_3,u64 param_4);
void FUN_0049afa0(int param_1,u64 param_2);
void func_0049be20(int param_1);
void _rpWorldPipelineClose(void);
void FUN_0049c9b0(void);
void FUN_0049ca50(long param_1);
void FUN_0049cab0(float param_1,u8 *param_2);
void FUN_0049cbd0(int param_1,float *param_2);
void FUN_0049cc30(int param_1);
void FUN_0049e4f0(u64 param_1);
void FUN_0049ff10(u32 param_1,u32 param_2,int param_3,long param_4);
void FUN_004a0480(int param_1,int param_2);
void FUN_004a05d0(int param_1,int param_2);
void FUN_004a06c0(int param_1);
void FUN_004a08f0(int param_1,int *param_2,int param_3,u32 param_4);
void RpMeshPS2AllInstanceCallBack(int param_1);
void FUN_004a24a0(int param_1,int param_2);
void RwIm3DPS2AllResEntryAllocCallBack(u64 param_1,int *param_2);
void FUN_004a3540(int param_1);
void FUN_004a3f70(int param_1,u32 *param_2);
void FUN_004a53b0(void);
void FUN_004a91f0(void);
void FUN_004a97c0(u64 param_1,u64 param_2);
void FUN_004a9a70(int param_1);
void func_004aa550(u64 param_1);
void func_004aa5c0(void);
void FUN_004aa620(void);
void func_004aad50(void);
void FUN_004ab170(u32 *param_1);
void FUN_004ab910(float *param_1,float *param_2,float *param_3);
void FUN_004aba20(u64 param_1,u64 param_2,int param_3);
void FUN_004ac410(int *param_1);
void FUN_004ac7f0(void);
void func_004ac860(u32 param_1,u32 param_2);
void FUN_004adb50(void);
void FUN_004adc70(u64 param_1);
void FUN_004adc90(u64 param_1,u64 param_2);
void FUN_004adca0(void);
void func_004ae060(int param_1);
void FUN_004ae940(u64 param_1);









/* W212: first divergence is offset 216 after an exact prefix; the residual begins with
 * retail retaining the divided float in $f2 while this build puts it in $f0.  The
 * FUN_0045b620 template shares calls but not this straight-line float lifetime shape. */




















typedef struct {
  s16 x;
  s16 y;
  s16 previousX;
  s16 previousY;
} YRuntimePathNode;

typedef struct {
  u8 state;
  u8 pad_001[0xf7];
  u8 x;
  u8 y;
  u8 pad_0fa[9];
  u8 targetX;
  u8 targetY;
  u8 pad_105[0x107];
  s32 openCount;
  YRuntimePathNode nodes[256];
  u32 openNodes[256];
} YRuntimePathWork;





#pragma opt_common_subs reset







#pragma opt_loop_invariants reset







#undef fStack_220
#undef fStack_210
#undef fStack_200
#undef fStack_1f0
#undef fStack_1e0
#undef fStack_1d0
#undef fStack_1c0
#undef fStack_1b0
#undef fStack_1a0
#undef fStack_190
#undef fStack_180
#undef fStack_170
#undef fStack_160
#undef fStack_150
#undef fStack_140
#undef fStack_130
#undef fStack_120
#undef fStack_110
#undef fStack_100
#undef fStack_f0
#undef fStack_e0
#undef fStack_d0
#undef fStack_c0
#undef fStack_b0
#undef fStack_a0
#undef fStack_90
#undef fStack_80
#undef uStack_70
#undef uStack_60
#undef fStack_50
#undef fStack_40
#undef auStack_30
#undef auStack_20
#undef afStack_10






#pragma opt_dead_assignments reset






#pragma opt_loop_invariants reset


// The duration values selected by cases 0xc0 through 0xc5 are one contiguous
// six-element vector: the later selector indexes every case, including c4/c5.
// Keeping the last two values as separate scalar locals changes the generated
// stack layout and can eliminate their writes under MWCC alias analysis.
// The signed result from FUN_0017b5b0 also preserves the retail sign path.





#pragma opt_propagation reset
#pragma opt_dead_assignments reset










#pragma opt_propagation reset

#pragma opt_common_subs reset



#pragma opt_propagation reset



#pragma opt_dead_assignments reset

















#pragma opt_lifetimes reset
#pragma opt_propagation reset












#pragma opt_common_subs reset




#pragma opt_propagation reset
#pragma opt_dead_assignments reset

#pragma opt_propagation reset
#pragma opt_dead_assignments reset


/* measured opt_loop_invariants on: 880/864 nd650; off: 864/864 nd109; + opt_lifetimes on: 864/864 nd77; retained */

#pragma opt_loop_invariants reset
#pragma opt_lifetimes reset






/* W212: first divergence is offset 40 (global-base setup and saved work pointer);
 * the 260-byte object deficit confirms a full four-direction path reconstruction,
 * not the matched FUN_00431aa0 dispatch idiom. */









#pragma opt_propagation reset
#undef fStack_20
#undef fStack_1c
#undef fStack_18
#undef fStack_10
#undef fStack_c
#undef fStack_8
#undef fStack_90
#undef fStack_8c
#undef fStack_88


#pragma opt_common_subs reset
#pragma opt_propagation reset

#pragma opt_dead_assignments reset

/* W212: hoisting the first-loop invariants and preserving its distinct one/five
 * values improved nd287 -> nd283 (340 -> 332 bytes).  The remaining offset-0
 * divergence is the combined retail preheader; no window growth was introduced. */
#pragma opt_propagation reset


#pragma opt_lifetimes reset
#pragma opt_propagation reset


// MWCC b210 floor: the mixed-ABI prologue preserves $f14 before $a1/$a2; retail preserves
// $a1, then $a2, then $f14. The remaining body is instruction-identical after relocations.






















// W295: retail reloads row+0x54/row+0x168 for the func_001adc20 call (no CSE from the
// previous call) - three volatile-ordered loads reproduce it; not a scheduling floor.

#pragma opt_dead_assignments reset














#pragma opt_dead_assignments reset



#pragma opt_loop_invariants off
#pragma opt_loop_invariants reset










enum
{
    /* State 6 makes Y_StParts_UpdateTimeLimitDrawTask finish the time-limit task immediately. */
    Y_TIME_LIMIT_STATE_FINISHED = 6,
};

extern void FUN_00108f70(void);

u32 FUN_004af940(int param_1);
u32 FUN_004af940(int param_1);












// FUN_0045a400
void Y_TimeLimit_Stop(void)
{
    YTimerWork* timeLimit;

    if (gYTimerTask != NULL)
    {
        timeLimit = gYTimerTask->workData;
        timeLimit->transitionFrame = 0;
        timeLimit->state = Y_TIME_LIMIT_STATE_FINISHED;
    }
}


// FUN_0045A430
void FUN_0045a430(char enabled)
{
    YTimerWork *work;

    if (gYTimerTask != NULL) {
        work = gYTimerTask->workData;
        work->enabled = enabled;
        if (enabled == '\0') {
            work->stopTime = iGpffffb418 - work->unk_5c;
        } else {
            work->unk_5c = iGpffffb418 - work->stopTime;
        }
    }
}

#pragma push
#pragma opt_propagation off
/* Retail emits six records (base, 0x14, and offsets 0x54 through 0x57);
 * each record reloads rate for its x/y positions and both 4096.0f conversions.
 * The final 0x57 record now uses those independent reads: object 1784/2128
 * (83.8%); the retail-only tail still begins at byte offset 0x6e4. */
#pragma opt_pulloutconstants off
// FUN_0045A490
void FUN_0045a490(void)
{
  YTimerWork* timeLimit;
  MaestroRenderNode* sprite;
  float size;
  float half;
  float baseX;
  float baseY;

  timeLimit = gYTimerTask->workData;
  if (gYTimerTask != NULL) {
    sprite = campD8MakeSprite(NULL, timeLimit->handle, 0);
    sprite->alphaCutoff = (char)timeLimit->spriteVariant;
    size = func_001126b0(sprite);
    half = size / 2.0f;
    baseX = 16.0f - timeLimit->scale * half;
    baseX += func_001126b0(sprite) / 2.0f;
    size = func_00112740(sprite);
    half = size / 2.0f;
    baseY = 140.0f - timeLimit->scale * half;
    baseY += func_00112740(sprite) / 2.0f;
    sprite->x = baseX;
    sprite->y = baseY;
    size = 4096.0f * timeLimit->scale;
    sprite->xScale = (u8)size;
    size = 4096.0f * timeLimit->scale;
    sprite->yScale = (u8)size;
    sprite->depth = 5.0f;
    campD8SetSprite(sprite, 1);
    campD8SubmitSprite(sprite);
    sprite = campD8MakeSprite(NULL, timeLimit->handle, 0x14);
    sprite->alphaCutoff = (char)timeLimit->spriteVariant;
    sprite->x = timeLimit->scale * 67.0f + baseX + 0.0f;
    sprite->y = timeLimit->scale * 20.0f + baseY + 0.0f;
    size = 4096.0f * timeLimit->scale;
    sprite->xScale = (u8)size;
    size = 4096.0f * timeLimit->scale;
    sprite->yScale = (u8)size;
    sprite->depth = 4.0f;
    campD8SetSprite(sprite, 1);
    campD8SubmitSprite(sprite);
    sprite = campD8MakeSprite(NULL, timeLimit->handle, timeLimit->digit[0] + 10);
    sprite->alphaCutoff = (char)timeLimit->spriteVariant;
    sprite->x = timeLimit->scale * 8.0f + baseX + 0.0f;
    sprite->y = timeLimit->scale * 20.0f + baseY + 0.0f;
    size = 4096.0f * timeLimit->scale;
    sprite->xScale = (u8)size;
    size = 4096.0f * timeLimit->scale;
    sprite->yScale = (u8)size;
    sprite->depth = 4.0f;
    campD8SetSprite(sprite, 1);
    campD8SubmitSprite(sprite);
    sprite = campD8MakeSprite(NULL, timeLimit->handle, timeLimit->digit[1] + 10);
    sprite->alphaCutoff = (char)timeLimit->spriteVariant;
    sprite->x = timeLimit->scale * 38.0f + baseX + 0.0f;
    sprite->y = timeLimit->scale * 20.0f + baseY + 0.0f;
    size = 4096.0f * timeLimit->scale;
    sprite->xScale = (u8)size;
    size = 4096.0f * timeLimit->scale;
    sprite->yScale = (u8)size;
    sprite->depth = 4.0f;
    campD8SetSprite(sprite, 1);
    campD8SubmitSprite(sprite);
    sprite = campD8MakeSprite(NULL, timeLimit->handle, timeLimit->digit[2] + 10);
    sprite->alphaCutoff = (char)timeLimit->spriteVariant;
    sprite->x = timeLimit->scale * 76.0f + baseX + 0.0f;
    sprite->y = timeLimit->scale * 20.0f + baseY + 0.0f;
    size = 4096.0f * timeLimit->scale;
    sprite->xScale = (u8)size;
    size = 4096.0f * timeLimit->scale;
    sprite->yScale = (u8)size;
    sprite->depth = 4.0f;
    campD8SetSprite(sprite, 1);
    campD8SubmitSprite(sprite);
    sprite = campD8MakeSprite(NULL, timeLimit->handle, timeLimit->digit[3] + 10);
    sprite->alphaCutoff = (char)timeLimit->spriteVariant;
    sprite->x = timeLimit->scale * 106.0f + baseX + 0.0f;
    sprite->y = timeLimit->scale * 20.0f + baseY + 0.0f;
    size = 4096.0f * timeLimit->scale;
    sprite->xScale = (u8)size;
    size = 4096.0f * timeLimit->scale;
    sprite->yScale = (u8)size;
    sprite->depth = 4.0f;
    campD8SetSprite(sprite, 1);
    campD8SubmitSprite(sprite);
  }
}

#pragma opt_pulloutconstants reset
#pragma pop
#pragma opt_propagation reset
// FUN_0045ACE0
void FUN_0045ace0(void)
{
    YTimerWork* work;
    YTimerPulseCell* cell;
    MaestroRenderNode* sprite;
    s32 i;
    u32 seconds;
    s8 minutes;
    s8 remainder;

    if (gYTimerTask != NULL) {
        work = gYTimerTask->workData;
        if (gYTimerTask != NULL) {
            if (work->enabled == 0 && work->seconds != 0) {
                work->pulsePhase = iGpffffb418 - work->stopTime;
            }
            for (i = 0; i < 9; i++) {
                if (work->pulseIndex == i) {
                    cell = &gYTimerPulseCells[i];
                    sprite = campD8MakeSprite(NULL, work->handle, cell->frame);
                    sprite->alphaCutoff = (u8)(255.0f + -255.0f * sinf(0.10471976f * (f32)work->pulsePhase));
                    sprite->x = (f32)cell->x;
                    sprite->y = (f32)cell->y;
                    sprite->depth = 3.0f;
                    campD8SetSprite(sprite, 1);
                    campD8SubmitSprite(sprite);
                }
            }
            if (work->enabled == 0 && work->seconds != 0 && work->pulsePhase >= 30) {
                work->stopTime = iGpffffb418;
                work->pulseIndex++;
                if (work->pulseIndex >= 9) {
                    work->pulseIndex = 0;
                }
                work->seconds--;
                seconds = work->seconds;
                minutes = seconds / 60;
                remainder = seconds % 60;
                work->digit[0] = minutes / 10;
                work->digit[1] = minutes % 10;
                work->digit[2] = remainder / 10;
                work->digit[3] = remainder % 10;
            }
        }
    }
}

#pragma opt_loop_invariants reset

// FUN_0045AF40
u32 FUN_0045af40(void)
{
    if (gYTimerTask == NULL) {
        return 0xffffffff;
    }
    return ((YTimerWork *)gYTimerTask->workData)->seconds;
}

// FUN_0045AF70
void FUN_0045af70(u8 value)
{
    if (gYTimerTask != NULL) {
        ((YTimerWork *)gYTimerTask->workData)->paused = value;
    }
}

// FUN_0045AF90
u8 yTimeTrackClear(NameTweenState* track)

{
  if (track == NULL) {
    return 1;
  }
  track->current = 0;
  track->count = 0;
  track->frame = 0;
  track->flags = 0;
  track->timer = 0;
  track->total = 0;
  return 0;
}

/* Append a two-dimensional key, clamping duration to one frame and queueing linear (zero rate),
 * decaying (positive rate) or sine (negative rate) motion. */
// FUN_0045AFD0
u32 yTimeTrackAppendKey(NameTweenState* track, s32 startX, s32 startY, s32 endX, s32 endY, f32 rate,
                        u8 delay, u8 hold, s16 durationFrames)
{
    NameTweenState *state;
    NameTweenEntry *entry;
    f32 duration;

    if (track == NULL) {
        return 1;
    }
    state = track;
    if (state->count >= 4) {
        return 2;
    }
    entry = &state->entries[state->count];
    entry->duration = durationFrames;
    if (entry->duration < 1) {
        entry->duration = 1;
    }
    duration = (f32)entry->duration;
    entry->startX = (f32)startX;
    entry->startY = (f32)startY;
    entry->endX = (f32)endX;
    entry->endY = (f32)endY;
    entry->rate = rate;
    if (rate > 0.0f) {
        entry->stepX = rate * (entry->endX - entry->startX);
        entry->stepY = entry->rate * (entry->endY - entry->startY);
    } else if (rate < 0.0f) {
        entry->stepX = entry->startX;
        entry->stepY = entry->startY;
    } else {
        entry->stepX = (entry->endX - entry->startX) / duration;
        entry->stepY = (entry->endY - entry->startY) / duration;
    }
    entry->delay = delay;
    entry->hold = hold;
    if (entry->delay < 0) {
        entry->delay = 0;
    }
    if (entry->hold < 0) {
        entry->hold = 0;
    }
    state->current = 0;
    state->count = state->count + 1;
    state->frame = 0;
    state->timer = 0;
    state->total += entry->duration + entry->delay + entry->hold;
    state->flags |= 1;
    state->flags &= 0xfffffffd;
    return 0;
}

/* Advance one frame through delay, interpolation and hold: 2 when finished, 1 while advancing,
 * 0 when inactive, -1 for a null track. */
// FUN_0045B190
u32 yTimeTrackAdvance(NameTweenState* track)
{
    s8 delay;
    s32 endFrame;
    s32 frame;
    NameTweenEntry *entry;
    NameTweenState *state;
    f32 angle;
    f32 start;

    if (track == NULL) {
        return 0xffffffff;
    }
    state = track;
    if ((state->flags & 2) != 0) {
        return 2;
    }
    if ((state->flags & 1) == 0) {
        return 0;
    }
    if ((state->current == 0) && (state->frame == 0)) {
        state->timer = 0;
    }
    entry = &state->entries[state->current];
    delay = entry->delay;
    frame = state->frame;
    if (!(frame < delay)) {
        endFrame = (s32)delay + (s32)entry->duration;
        if (frame < endFrame) {
            if (frame == endFrame + -1) {
                entry->startX = entry->endX;
                entry->startY = entry->endY;
            } else if (entry->rate < 0.0f) {
                angle = (gHalfPi * (f32)(state->frame - (s32)delay)) / (f32)(s32)entry->duration;
                /* Retail adds the 0.0f endpoint first (adda.s 0.0, start) before the madd. */
                start = entry->stepX;
                entry->startX = start + (entry->endX - start) * sinf(angle) + 0.0f;
                start = entry->stepY;
                entry->startY = start + (entry->endY - start) * sinf(angle) + 0.0f;
            } else {
                entry->startX = entry->startX + entry->stepX;
                entry->startY = entry->startY + entry->stepY;
                if (entry->rate > 0.0f) {
                    entry->stepX = entry->rate * (entry->endX - entry->startX);
                    entry->stepY = entry->rate * (entry->endY - entry->startY);
                }
            }
        } else if (!(frame < (entry->hold + endFrame + -1))) {
            endFrame = state->current + 1;
            state->current = endFrame;
            if (!(endFrame < state->count)) {
                state->frame = 0;
                state->timer = 0;
                state->current = state->current + -1;
                state->flags = state->flags | 2;
                return 2;
            }
            state->frame = 0;
            return 1;
        }
    }
    state->frame = state->frame + 1;
    state->timer = state->timer + 1;
    return 1;
}

// FUN_0045B420
u32 yTimeTrackCurrentKey(NameTweenState* track,f32 *output)
{
  struct Pair2 { f32 x; f32 y; };
  struct Pair2 *key;
  struct Pair2 *pair;

  if ((track == NULL) || (output == (f32 *)0)) {
    return 1;
  }
  if (track->count < 1) {
    return 2;
  }
  key = (struct Pair2 *)&track->entries[track->current];
  pair = (struct Pair2 *)output;
  *pair = *key;
  return 0;
}

// FUN_0045B480
s32 yTimeTrackIsNotDone(NameTweenState* track)

{
  s32 notDone;

  if (track == NULL) {
    notDone = 0;
  }
  else {
    notDone = !((track->flags & 2) > 0);
  }
  return notDone;
}

// FUN_0045B4B0
s32 yTimeTrackIsIdle(NameTweenState* track)

{
  s32 idle;

  if (track == NULL) {
    idle = 1;
  }
  else {
    idle = !((track->flags & 1) > 0);
  }
  return idle;
}

// FUN_0045B4E0
f32 yTimeTrackProgress(NameTweenState* track)
{
  s32 flags;
  s32 total;
  s32 start;
  s32 endOffset;
  s32 current;
  s32 numerator;
  s32 denominator;
  f32 progress;

  if (track == NULL) {
    return 0.0f;
  }
  flags = track->flags;
  if ((flags & 2) != 0) {
    return 1.0f;
  }
  if ((flags & 1) == 0) {
    return 0.0f;
  }
  total = track->total;
  if (total < 1) {
    return 0.0f;
  }
  start = track->entries[0].delay;
  endOffset = track->entries[track->count - 1].hold;
  current = track->timer;
  if (current < start) {
    return 0.0f;
  }
  if (current >= total - endOffset) {
    return 1.0f;
  }
  numerator = current - start;
  denominator = total - start - endOffset;
  if ((numerator < 1) || (denominator < 1)) {
    return 0.0f;
  }
  progress = (f32)numerator / (f32)denominator;
  if (progress < 0.0f) {
    progress = 0.0f;
  }
  else if (progress > 1.0f) {
    progress = 1.0f;
  }
  return progress;
}

// FUN_0045B620
void FUN_0045b620(u32 frame, f32 x, f32 y, f32 scaleX, f32 scaleY, u8 alpha, s32 centered)
{
    MaestroRenderNode *sprite;
    f32 width;
    f32 height;
    f32 newWidth;
    f32 newHeight;

    sprite = campD8MakeSprite(NULL, sTimeLimitMaestro, frame);
    sprite->depth = 0.0f;
    sprite->x = x;
    sprite->y = y;
    width = func_001126b0(sprite);
    height = func_00112740(sprite);
    sprite->alphaCutoff = 0xff - alpha;
    sprite->xScale = (u16)(4096.0f * scaleX);
    sprite->yScale = (u16)(4096.0f * scaleY);
    if (centered == 1) {
        newWidth = func_001126b0(sprite);
        newHeight = func_00112740(sprite);
        sprite->x = x - ((newWidth - width) + 0.5f) / 2.0f;
        sprite->y = y - ((newHeight - height) + 0.5f) / 2.0f;
    }
    campD8SetSprite(sprite, 1);
    campD8SubmitSprite(sprite);
}

/* Queue the mode transition key of the name-entry grid: mode 0 holds still, 1 and 2 move the
 * column between the two row positions. */
#pragma push
#pragma opt_propagation off
// FUN_0045B830
void yTimeLimitStartRowTransition(int task, s32 mode)
{
    YNameEntryWork *work;
    s32 x;
    s32 startY;
    s32 endY;

    work = ((KwlnTask *)task)->workData;
    if (mode == 0) {
        x = 0xed;
        endY = 0x31;
        startY = endY;
    } else if (mode == 1) {
        x = 0xed;
        startY = 0x31;
        endY = 0x1d;
    } else {
        x = 0xed;
        endY = 0x31;
        startY = 0x1d;
    }
    yTimeTrackClear(&work->modeTransition);
    yTimeTrackAppendKey(&work->modeTransition, x, startY, x, endY, -0.4f, 0, 0, 10);
}
#pragma pop

/* Held-direction test of the name grid: the repeat events of the raw and virtual pad, as a 0/1 value. */
static inline s32 nameEntryRepeat(u16 buttons)
{
    s32 pressed = (gPads[HPAD_PORT_1].btn[0].justReleased & buttons) != 0;
    if (pressed == 0) {
        pressed = (gPads[HPAD_PORT_1].btn[1].justReleased & buttons) != 0;
    }
    return pressed;
}

/* First-press test: the just-pressed edge of the raw pad or the released edge of the virtual pad. */
static inline s32 nameEntryFirstPress(u16 buttons)
{
    s32 pressed = (gPads[HPAD_PORT_1].btn[0].justPressed & buttons) != 0;
    if (pressed == 0) {
        pressed = (gPads[HPAD_PORT_1].btn[1].released & buttons) != 0;
    }
    return pressed;
}

/* measured: FUN_0045b8f0 nd 394 -> 0 with opt_loop_invariants (retail hoists the pad and grid bases out of the four scan loops) */
#pragma push
#pragma opt_loop_invariants on
// FUN_0045B8F0
void FUN_0045b8f0(KwlnTask *task)
{
    YNameEntryWork *work;

    work = task->workData;
    work->previousColumn = work->cursorColumn;
    work->previousRow = work->cursorRow;
    work->previousCellIndex = work->cellIndex;
    if (nameEntryRepeat(HPAD_BTN_DOWN)) {
        do {
            work->cursorRow++;
            if (work->cursorRow >= 6) {
                if (nameEntryFirstPress(HPAD_BTN_DOWN)) {
                    work->cursorRow = 0;
                } else {
                    work->cursorRow = work->previousRow;
                }
            }
        } while (gNameEntryGrid[work->cursorRow][work->cursorColumn] < 0);
    }
    if (nameEntryRepeat(HPAD_BTN_UP)) {
        do {
            work->cursorRow--;
            if (work->cursorRow < 0) {
                if (nameEntryFirstPress(HPAD_BTN_UP)) {
                    work->cursorRow = 5;
                } else {
                    work->cursorRow = work->previousRow;
                }
            }
        } while (gNameEntryGrid[work->cursorRow][work->cursorColumn] < 0);
    }
    if (nameEntryRepeat(HPAD_BTN_RIGHT)) {
        do {
            work->cursorColumn++;
            if (work->cursorColumn >= 20) {
                if (nameEntryFirstPress(HPAD_BTN_RIGHT)) {
                    work->cursorColumn = 0;
                } else {
                    work->cursorColumn = work->previousColumn;
                }
            }
        } while (gNameEntryGrid[work->cursorRow][work->cursorColumn] < 0);
    }
    if (nameEntryRepeat(HPAD_BTN_LEFT)) {
        do {
            work->cursorColumn--;
            if (work->cursorColumn < 0) {
                if (nameEntryFirstPress(HPAD_BTN_LEFT)) {
                    work->cursorColumn = 19;
                } else {
                    work->cursorColumn = work->previousColumn;
                }
            }
        } while (gNameEntryGrid[work->cursorRow][work->cursorColumn] < 0);
    }
    work->cellIndex = work->cursorColumn % 5 + work->cursorRow * 5;
    work->cellIndex = work->cellIndex + work->cursorColumn / 5 * 0x1e;
    if (work->cellIndex != work->previousCellIndex) {
        work->changedColumn = work->previousColumn;
        work->changedRow = work->previousRow;
        work->changedCellIndex = work->previousCellIndex;
        sdkSndStartStream(0, 0, 0, 0);
    }
}
#pragma pop

// FUN_0045BCB0
void FUN_0045bcb0(KwlnTask *task, u16 *glyph)
{
    YNameEntryWork *work;

    work = task->workData;
    if (sNameEntryCursor < 0x10) {
        if (sNameEntryCursor < 8) {
            FUN_00524828(&sNameEntryRow0[sNameEntryCursor * 2], glyph, 2);
        } else {
            FUN_00524828(&sNameEntryRow1[(sNameEntryCursor - 8) * 2], glyph, 2);
        }
        sNameEntryCursor++;
        if (sNameEntryCursor >= 0x10) {
            sNameEntryCursor = 0xf;
        } else if (sNameEntryCursor == 8) {
            work->unk_1c34 = 1;
            yTimeLimitStartRowTransition((int)task, 1);
        }
    }
}

// FUN_0045BD90
void FUN_0045bd90(KwlnTask* task)
{
    u16 character[2];
    s32 secondPosition;
    s32 firstPosition;
    s32 position;
    s32 previousPosition;
    s32 nextPosition;
    YNameEntrySlot* slot;
    s32 canInsert;
    s32 canMoveBack;
    s32 canMoveForward;
    s32 operation;
    s32 firstIndex;
    s32 secondIndex;
    s32 hasFirstSuffix;
    s32 secondSuffixIndex;
    s32 firstBlanks;
    s32 secondBlanks;
    s32 firstSuffixIndex;
    s32 hasSecondSuffix;
    s32 buttonIndex;
    s32 firstShiftIndex;
    s32 secondShiftIndex;
    YNameEntryWork* work;
    char* text;
    s32* flash;

    work = task->workData;
    buttonIndex = 0;
    while (buttonIndex < 6) {
        flash = &work->selectionFlash[buttonIndex];
        *flash = 0;
        buttonIndex += 1;
    }
    slot = &work->slot[5];
    slot->status = 0;
    operation = 0;
    if (sNameEntryPage == 0) {
        firstBlanks = 0;
        firstIndex = 0;
        while (firstIndex < 8) {
            if (strncmp(gp0xffffae24, sNameEntryRow0 + firstIndex * 2, 2) == 0) {
                firstBlanks += 1;
            }
            firstIndex += 1;
        }
        if (firstBlanks < 8) {
            secondBlanks = 0;
            secondIndex = 0;
            while (secondIndex < 8) {
                if (strncmp(gp0xffffae24, sNameEntryRow1 + secondIndex * 2, 2) == 0) {
                    secondBlanks += 1;
                }
                secondIndex += 1;
            }
            if (secondBlanks < 8) {
                operation = 1;
                slot->status = 1;
            }
        }
    }
    if (((gPads[HPAD_PORT_1].btn[0].justPressed & HPAD_BTN_START) || (gPads[HPAD_PORT_1].btn[1].released & HPAD_BTN_START)) &&
        operation > 0) {
        work->state = 3;
        work->selectionFlash[5] = 1;
        sdkSndStartStream(0, 0, 0, 1);
        return;
    }
    work->slot[3].status = 0;
    slot = &work->slot[0];
    slot->status = 0;
    operation = 0;
    if (sNameEntryPage > 0) {
        operation = 0xa;
    } else if (sNameEntryCursor < 8) {
        if ((strlen(sNameEntryRow0) >> 1) != 0) {
            firstPosition = sNameEntryCursor;
            if (strncmp(gp0xffffae24, sNameEntryRow0 + firstPosition * 2, 2) == 0) {
                hasFirstSuffix = 0;
                firstSuffixIndex = firstPosition + 1;
                while (firstSuffixIndex < 8) {
                    if (strncmp(gp0xffffae24, sNameEntryRow0 + firstSuffixIndex * 2, 2) != 0) {
                        hasFirstSuffix = 1;
                        break;
                    }
                    firstSuffixIndex += 1;
                }
                if (hasFirstSuffix != 0) {
                    operation = 0x14;
                }
            } else {
                operation = 0x15;
            }
        }
    } else if ((strlen(sNameEntryRow1) >> 1) != 0) {
        secondPosition = sNameEntryCursor - 8;
        if (strncmp(gp0xffffae24, sNameEntryRow1 + secondPosition * 2, 2) == 0) {
            hasSecondSuffix = 0;
            secondSuffixIndex = secondPosition + 1;
            while (secondSuffixIndex < 8) {
                if (strncmp(gp0xffffae24, sNameEntryRow1 + secondSuffixIndex * 2, 2) != 0) {
                    hasSecondSuffix = 1;
                    break;
                }
                secondSuffixIndex += 1;
            }
            if (hasSecondSuffix != 0) {
                operation = 0x1e;
            }
        } else {
            operation = 0x1f;
        }
    }
    if (operation > 0) {
        slot->status = 1;
    }
    if ((gPads[HPAD_PORT_1].btn[0].justPressed & HPAD_BTN_CIRCLE) || (gPads[HPAD_PORT_1].btn[1].released & HPAD_BTN_CIRCLE)) {
        switch (operation) {
        case 10:
            position = sNameEntryCursor;
            if (position < 8) {
                FUN_00524828(sNameEntryRow0 + position * 2, gp0xffffae24, 2);
            } else {
                FUN_00524828(sNameEntryRow1 + (position - 8) * 2, gp0xffffae24, 2);
            }
            break;
        case 20:
            firstShiftIndex = sNameEntryCursor;
            firstShiftIndex += 1;
            text = sNameEntryRow0;
            while (firstShiftIndex < 8) {
                text[firstShiftIndex * 2 - 2] = text[firstShiftIndex * 2];
                text[firstShiftIndex * 2 - 1] = text[firstShiftIndex * 2 + 1];
                firstShiftIndex += 1;
            }
            FUN_00524828(&sNameEntryRow0[14], gp0xffffae24, 2);
            break;
        case 21:
            FUN_00524828(sNameEntryRow0 + sNameEntryCursor * 2, gp0xffffae24, 2);
            break;
        case 30:
            secondShiftIndex = sNameEntryCursor - 8;
            secondShiftIndex += 1;
            text = sNameEntryRow1;
            while (secondShiftIndex < 8) {
                text[secondShiftIndex * 2 - 2] = text[secondShiftIndex * 2];
                text[secondShiftIndex * 2 - 1] = text[secondShiftIndex * 2 + 1];
                secondShiftIndex += 1;
            }
            FUN_00524828(&sNameEntryRow1[14], gp0xffffae24, 2);
            break;
        case 31:
            FUN_00524828(sNameEntryRow1 + (sNameEntryCursor - 8) * 2, gp0xffffae24, 2);
            break;
        default:
            operation = 0;
            break;
        }
        if (operation > 0) {
            work->selectionFlash[0] = 1;
            sdkSndStartStream(0, 0, 0, 2);
            return;
        }
    }
    slot = &work->slot[1];
    slot->status = 0;
    canInsert = 0;
    if (sNameEntryPage < 6) {
        canInsert = 1;
        slot->status = 1;
    }
    if (nameEntryFirstPress(HPAD_BTN_CROSS) && canInsert > 0) {
        memcpy(character, gNameEntryRowText[work->cursorRow] + work->cursorColumn * 2, 2);
        FUN_0045bcb0(task, character);
        sdkSndStartStream(0, 0, 0, 1);
        return;
    }
    slot = &work->slot[2];
    slot->status = 0;
    canMoveBack = 0;
    if (sNameEntryCursor > 0) {
        canMoveBack = 1;
        slot->status = 1;
    }
    if (nameEntryFirstPress(HPAD_BTN_L1) && canMoveBack > 0) {
        previousPosition = sNameEntryCursor - 1;
        sNameEntryCursor = previousPosition;
        if (previousPosition == 7) {
            work->unk_1c34 = 2;
            yTimeLimitStartRowTransition((s32)task, 2);
        }
        work->selectionFlash[2] = 1;
        sdkSndStartStream(0, 0, 0, 0);
    }
    slot = &work->slot[4];
    slot->status = 0;
    canMoveForward = 0;
    if (sNameEntryCursor < 0xf) {
        canMoveForward = 1;
        slot->status = 1;
    }
    if (nameEntryFirstPress(HPAD_BTN_R1) && canMoveForward > 0) {
        nextPosition = sNameEntryCursor + 1;
        sNameEntryCursor = nextPosition;
        if (nextPosition == 8) {
            work->unk_1c34 = 1;
            yTimeLimitStartRowTransition((s32)task, 1);
        }
        work->selectionFlash[4] = 1;
        sdkSndStartStream(0, 0, 0, 0);
    }
    FUN_0045b8f0(task);
}
/* Screen position of a name grid column / row: five columns per block, the block origins are 0x1e, 0xb2, 0x146 and 0x1da. */
static inline s32 nameEntryCellX(s32 column)
{
    s32 x;

    x = column % 5 * 27;
    switch (column / 5) {
    case 0:
        x += 0x1e;
        break;
    case 1:
        x += 0xb2;
        break;
    case 2:
        x += 0x146;
        break;
    case 3:
        x += 0x1da;
        break;
    }
    return x;
}

static inline s32 nameEntryCellY(s32 row)
{
    return row * 25 + 0xe5;
}

/* FUN_0045c530: the pulse of the name grid cursor (a 60-frame tween started after 90 idle frames on one cell).  No
   pragma: with the track passed as a pointer b210 re-forms `&work->cursorPulse` at each call as retail does; the earlier
   body cast the address to an int, which is kept in a saved register, and compensated with opt_common_subs off. */
// FUN_0045C530
void FUN_0045c530(KwlnTask *task)
{
    YNameEntryWork *work;
    s32 row;
    s32 column;
    s32 x;
    s32 y;
    f32 progress;
    f32 scale;
    u8 alpha;

    work = task->workData;
    if (work->state != 1) {
        if (yTimeTrackIsIdle(&work->cursorPulse) == 0) {
            yTimeTrackClear(&work->cursorPulse);
        }
        return;
    }
    if (work->cellIndex == work->previousCellIndex) {
        work->unk_1c30++;
        if (work->unk_1c30 >= 0x5a) {
            work->unk_1c30 = 0;
            row = work->cursorRow;
            column = work->cursorColumn;
            x = nameEntryCellX(column);
            y = nameEntryCellY(row);
            yTimeTrackClear(&work->cursorPulse);
            yTimeTrackAppendKey(&work->cursorPulse, x, y, x, y, -0.4f, 0, 0, 0x3c);
        }
    } else {
        work->unk_1c30 = 0;
    }
    if (yTimeTrackIsIdle(&work->cursorPulse) == 0 && yTimeTrackIsNotDone(&work->cursorPulse) != 0) {
        yTimeTrackAdvance(&work->cursorPulse);
        row = work->cursorRow;
        column = work->cursorColumn;
        x = nameEntryCellX(column);
        y = nameEntryCellY(row);
        progress = yTimeTrackProgress(&work->cursorPulse);
        if (progress < 0.5f) {
            alpha = (u8)(255.0f * progress);
            scale = 1.0f + progress;
        } else {
            alpha = (u8)(255.0f * (1.0f - progress));
            scale = 1.0f + (1.0f - progress);
        }
        FUN_0045b620(0xf, (f32)(x - 12), (f32)(y - 12), scale, scale, alpha, 1);
    }
}

/* Sprite draws of the name-entry screen: a frame of the screen's sprite sheet at (x, y) with the given opacity.
   Retail passes a never-set register or stack word as the first argument of func_001159f0 / func_00115bc0, and a
   different one from call site to call site: $s6 and $s7 in FUN_0045c8c0 (0x0045ca7c, 0x0045cd40); the incoming $a0,
   $s7 and the words at 0xB4, 0xB0, 0xAC, 0xA8, 0xA4 and 0xA0($sp) in FUN_0045ce90 (0x0045cedc, 0x0045d010, 0x0045d3a0,
   0x0045d478, 0x0045d548, 0x0045d644, 0x0045d78c, 0x0045d7e8); $s3 and 0xA4($sp) in FUN_0045d990 (0x0045da5c,
   0x0045de8c).  Each draw therefore has its own uninitialised local, which is what an inline wrapper with a local of
   its own expands to; one function-scope local passed by every call is a single saved register (measured on
   FUN_0045d990: 53 edit instructions that way, 0 with the wrapper).  The callees ignore the argument and allocate the
   node themselves. */
static inline void nameEntryDrawSprite(s32 frame, f32 x, f32 y, u8 alpha)
{
    MaestroRenderNode *sprite;

    func_001159f0(sprite, sTimeLimitMaestro, frame, x, y, 0xff - alpha, 0.0f);
}

static inline void nameEntryDrawSpriteColor(s32 frame, f32 x, f32 y, u8 alpha, u8 red, u8 green, u8 blue)
{
    MaestroRenderNode *sprite;

    func_00115bc0(sprite, sTimeLimitMaestro, frame, x, y, 0xff - alpha, red, green, blue, 0.0f);
}

/* One selection button of the name-entry screen (retail initialiser at 0x006b4e00). */
typedef struct NameEntryButton {
    s32 litFrame;               /* 0x00 sprite of the lit button, also the frame of its press flash */
    s32 frame;                  /* 0x04 sprite of the plain button */
    s32 x;                      /* 0x08 */
    s32 y;                      /* 0x0c */
} NameEntryButton;

/* FUN_0045c8c0 draws one selection button: sliding in while its status is 3, otherwise the plain button with the lit
   one over it (half strength while the button is unavailable) and the flash of a press. */
#pragma push
/* measured: FUN_0045c8c0 35 edit instructions -> 0 with opt_lifetimes (x and y are $s2/$s5 around the slide tween and
   $s5/$s6 around the flash tween: one pair of locals whose live ranges are coloured separately). */
#pragma opt_lifetimes on
// FUN_0045C8C0
void FUN_0045c8c0(KwlnTask *task, s32 index)
{
    YNameEntryWork *work = task->workData;
    NameEntryButton buttons[6] = {
        { 2, 8, 0x1b, 0x18c },
        { 3, 9, 0x65, 0x18c },
        { 5, 0xb, 0xd7, 0x18c },
        { 4, 0xa, 0xff, 0x18c },
        { 6, 0xc, 0x165, 0x18c },
        { 7, 0xd, 0x221, 0x18c },
    };
    f32 position[2];
    NameTweenState *slide;
    NameTweenState *flash;
    s16 *status;
    s16 *shown;
    s32 *pressed;
    s32 x;
    s32 y;
    f32 progress;
    f32 scale;
    u8 alpha;

    slide = &work->selection[index].slide;
    flash = &work->selection[index].pulse;
    status = &work->slot[index].status;
    shown = &work->slot[index].shown;
    if (*status == 3) {
        if (*status != *shown) {
            x = buttons[index].x;
            y = buttons[index].y;
            yTimeTrackClear(slide);
            yTimeTrackAppendKey(slide, x, y + 0x1e, x, y, -0.4f, 0, 0, 10);
            *shown = *status;
        }
        yTimeTrackAdvance(slide);
        alpha = (u8)(255.0f * yTimeTrackProgress(slide));
        yTimeTrackCurrentKey(slide, position);
        x = (s32)position[0];
        y = (s32)position[1];
        nameEntryDrawSprite(buttons[index].frame, (f32)x, (f32)y, alpha);
        return;
    }
    pressed = &work->selectionFlash[index];
    if (*pressed != 0) {
        *pressed = 0;
        x = buttons[index].x;
        y = buttons[index].y;
        yTimeTrackClear(flash);
        yTimeTrackAppendKey(flash, x, y, x, y, -0.4f, 0, 0, 10);
    }
    if (yTimeTrackIsIdle(flash) == 0 && yTimeTrackIsNotDone(flash) != 0) {
        yTimeTrackAdvance(flash);
        progress = yTimeTrackProgress(flash);
        alpha = (u8)(128.0f * (1.0f - progress));
        yTimeTrackCurrentKey(flash, position);
        x = (s32)position[0];
        y = (s32)position[1];
        scale = 1.0f + progress / 3.0f;
        FUN_0045b620(buttons[index].litFrame, (f32)x, (f32)y, scale, scale, alpha, 1);
    }
    if (*status != *shown) {
        if (*status == 0) {
            x = buttons[index].x;
            y = buttons[index].y;
            yTimeTrackClear(slide);
            yTimeTrackAppendKey(slide, x, y, x, y, -0.4f, 0, 0, 10);
        }
        *shown = *status;
    }
    yTimeTrackAdvance(slide);
    progress = yTimeTrackProgress(slide);
    /* Retail halves the 32-bit conversion and narrows it inside the arm (srl; andi at 0x0045ccec), then narrows the
       joined value again for `alpha` (0x0045cd00). */
    alpha = *shown == 0 ? (u8)((u32)(255.0f * (1.0f - progress)) / 2) : 0xff;
    yTimeTrackCurrentKey(slide, position);
    x = (s32)position[0];
    y = (s32)position[1];
    nameEntryDrawSprite(buttons[index].frame, (f32)x, (f32)y, 0xff);
    nameEntryDrawSprite(buttons[index].litFrame, (f32)x, (f32)y, alpha);
}
#pragma opt_lifetimes reset
#pragma pop

// FUN_0045CDD0
void FUN_0045cdd0(KwlnTask *task, s32 mode)
{
    YNameEntryWork *work;
    YNameEntrySlot *slot;
    s32 i;

    work = task->workData;
    if (mode == 0 && work->state != 1) {
        for (i = 0; i < 6; i++) {
            slot = &work->slot[i];
            slot->status = 0;
        }
    }
    FUN_0045c8c0(task, 0);
    FUN_0045c8c0(task, 1);
    FUN_0045c8c0(task, 2);
    FUN_0045c8c0(task, 4);
    FUN_0045c8c0(task, 5);
}

/* FUN_0045ce90 draws the name-entry screen while it is in use: the backdrop, the two mode labels, the selection
   buttons, the name fields with their cursor, the 24 cell plates with the highlight of the cursor's block, the cursor,
   the glyph rows and the two names typed so far (Persona 4's yTimeNameDrawKeyboard).  `x` is in turn the screen x of
   the name cursor, of a plate and of the grid cursor, and the grid column in the glyph loop. */
#pragma push
/* measured: FUN_0045ce90 40 edit instructions without opt_loop_invariants (the glyph row and its y are formed in the
   column loop's preheader, 0x0045d66c), 36 without opt_lifetimes (the grid column, a later live range of `x`, takes
   $s3 ahead of the row counter), 63 with neither, 0 with both. */
#pragma opt_loop_invariants on
#pragma opt_lifetimes on
// FUN_0045CE90
void FUN_0045ce90(KwlnTask *task)
{
    YNameEntryWork *work;
    YNameEntryWork *fieldWork;
    f32 position[2];
    NameTweenState *cell;
    s32 originX;
    s32 originY;
    s32 selectedBlock;
    s32 previousBlock;
    s32 changedBlock;
    s32 cellIndex;
    s32 rowIndex;
    s32 x;
    s32 glyphX;
    s32 y;
    s32 row;
    s32 column;
    s32 frame;
    u32 firstIndex;
    s32 firstX;
    u32 lastIndex;
    s32 lastX;
    s32 total;
    u32 length;
    s16 character;
    f32 progress;
    u8 alpha;
    u8 inactiveAlpha;
    u8 activeAlpha;
    u8 red;
    u8 green;
    u8 blue;

    work = task->workData;
    nameEntryDrawSprite(0xa4, 0.0f, 0.0f, 0xff);
    yTimeTrackAdvance(&work->modeTransition);
    alpha = (u8)(255.0f * yTimeTrackProgress(&work->modeTransition));
    yTimeTrackCurrentKey(&work->modeTransition, position);
    originX = (s32)position[0];
    originY = (s32)position[1];
    /* No arm for any other value: retail's last test (bne at 0x0045cfc8) goes on to the draws with $s3/$s2 as they
       were on entry. */
    if (work->unk_1c34 == 0) {
        inactiveAlpha = alpha;
        activeAlpha = 0;
    } else if (work->unk_1c34 == 1) {
        inactiveAlpha = (0xff - alpha) >> 2;
        activeAlpha = alpha;
    } else if (work->unk_1c34 == 2) {
        inactiveAlpha = alpha;
        activeAlpha = (0xff - alpha) >> 2;
    }
    nameEntryDrawSprite(0x13, (f32)originX, (f32)originY, inactiveAlpha);
    nameEntryDrawSprite(0x11, (f32)(originX + 0x69), (f32)originY, inactiveAlpha);
    nameEntryDrawSprite(0x13, (f32)originX, (f32)(originY + 0x14), activeAlpha);
    nameEntryDrawSprite(0x12, (f32)(originX + 0x69), (f32)(originY + 0x14), activeAlpha);
    FUN_0045cdd0(task, 0);
    if (work->unk_1c34 != 0) {
        alpha = 0xff;
    }
    /* Retail loads the task's work again for the name fields (0x0045d0fc, tested at 0x0045d19c) and keeps both. */
    fieldWork = task->workData;
    nameEntryDrawSprite(0x17, 229.0f, 150.0f, alpha);
    nameEntryDrawSprite(0x17, 229.0f, 182.0f, alpha);
    nameEntryDrawSpriteColor(0x1d, 412.0f, 179.0f, alpha, 0x33, 0x3a, 0x4a);
    if (fieldWork->state != 3) {
        if (sNameEntryCursor < 8) {
            x = sNameEntryCursor * 0x1c + 0xe3;
            y = 0x97;
        } else {
            x = (sNameEntryCursor - 8) * 0x1c + 0xe3;
            y = 0xb7;
        }
        nameEntryDrawSprite(0x18, (f32)x, (f32)y, alpha);
    }
    alpha = (u8)(255.0f * yTimeTrackProgress(&work->rowOrigin));
    yTimeTrackCurrentKey(&work->rowOrigin, position);
    nameEntryDrawSprite(0, 4.0f, (f32)(s32)position[1], alpha);
    nameEntryDrawSprite(1, (f32)0x141, (f32)(s32)position[1], alpha);
    selectedBlock = work->cellIndex / 5;
    previousBlock = work->previousCellIndex / 5;
    changedBlock = work->changedCellIndex / 5;
    for (cellIndex = 0; cellIndex < 0x18; cellIndex++) {
        x = cellIndex / 6 * 0x94 + 0x1b;
        y = cellIndex % 6 * 25 + 0xe5;
        nameEntryDrawSprite(0x1b, (f32)x, (f32)y, 0xff);
        if (work->state != 3) {
            if (selectedBlock != previousBlock && cellIndex == changedBlock) {
                cell = &work->cells[cellIndex];
                yTimeTrackClear(cell);
                yTimeTrackAppendKey(cell, 0, 0, 0, 0, -0.4f, 0, 0, 0x14);
            }
            cell = &work->cells[cellIndex];
            yTimeTrackAdvance(cell);
            if (cellIndex == selectedBlock) {
                nameEntryDrawSprite(0x1c, (f32)x, (f32)y, 0xff);
            } else if (yTimeTrackIsNotDone(cell) != 0) {
                progress = yTimeTrackProgress(cell);
                alpha = (u8)(255.0f * (1.0f - progress));
                nameEntryDrawSprite(0x1c, (f32)x, (f32)y, alpha);
            }
        }
    }
    FUN_0045c530(task);
    if (work->state != 3) {
        row = work->cursorRow;
        column = work->cursorColumn;
        x = nameEntryCellX(column);
        y = nameEntryCellY(row);
        nameEntryDrawSprite(0xf, (f32)(x - 12), (f32)(y - 12), 0xff);
    }
    for (rowIndex = 0; rowIndex < 6; rowIndex++) {
        for (x = 0; x < 0x14; x++) {
            character = gNameEntryGrid[rowIndex][x];
            if (character >= 0) {
                frame = character + 0x20;
                glyphX = nameEntryCellX(x);
                red = 0x2e;
                green = 0x3c;
                blue = 0x44;
                if (work->state != 3 && x == work->cursorColumn && rowIndex == work->cursorRow) {
                    red = 0xe0;
                    green = 0xe0;
                    blue = 0xe0;
                }
                nameEntryDrawSpriteColor(frame, (f32)glyphX, (f32)nameEntryCellY(rowIndex), 0xe6, red, green, blue);
            }
        }
    }
    if (work->state == 3 && work->transitionStarted == 0) {
        nameEntryDrawSprite(0xac, 0.0f, 102.0f, 0xff);
    }
    /* The widths the font returns are summed and the sum is never read (addu $s1,$s1,$v0 at 0x0045d894 and
       0x0045d93c). */
    if ((strlen(sNameEntryRow0) >> 1) != 0) {
        length = strlen(sNameEntryRow0) >> 1;
        total = 0;
        firstX = 0xe6;
        for (firstIndex = 0; firstIndex < length; firstIndex++) {
            FUN_00524828(gNameEntryGlyphText, sNameEntryRow0 + firstIndex * 2, 2);
            total += FUN_003b2cb0(firstX, 0x79, 0.0f, 0xffffffff, 5, 0, gNameEntryGlyphText, 0, 0);
            firstX += 0x1c;
        }
    }
    if ((strlen(sNameEntryRow1) >> 1) != 0) {
        length = strlen(sNameEntryRow1) >> 1;
        total = 0;
        lastX = 0xe6;
        for (lastIndex = 0; lastIndex < length; lastIndex++) {
            FUN_00524828(gNameEntryGlyphText, sNameEntryRow1 + lastIndex * 2, 2);
            total += FUN_003b2cb0(lastX, 0x99, 0.0f, 0xffffffff, 5, 0, gNameEntryGlyphText, 0, 0);
            lastX += 0x1c;
        }
    }
}
#pragma opt_loop_invariants reset
#pragma opt_lifetimes reset
#pragma pop

/* FUN_0045d990 draws the staged reveal of the name-entry screen: the backdrop, the two frame halves, the 24 cell
   plates and then the glyph rows (Persona 4's yTimeNameDrawReveal).  `x` is the plate's screen x in the plate loop and
   the grid column in the glyph loop; `y` is the screen y in both. */
#pragma push
/* measured: FUN_0045d990 68 edit instructions without opt_loop_invariants (the glyph row base and the row's y are
   formed in the column loop's preheader, 0x0045dd10), 16 without opt_lifetimes (the column counter, a second live range
   of `x`, is coloured ahead of the row's track address: $s1/$s2/$s3), 0 with both. */
#pragma opt_loop_invariants on
#pragma opt_lifetimes on
// FUN_0045D990
void FUN_0045d990(KwlnTask *task, s32 stage)
{
    YNameEntryWork *work;
    f32 position[2];
    NameTweenState *cell;
    s32 cellIndex;
    s32 rowIndex;
    s32 x;
    s32 glyphX;
    s32 y;
    s32 frame;
    s16 character;
    f32 progress;
    u8 alpha;

    work = task->workData;
    if (stage >= 0 && yTimeTrackIsIdle(&work->background) == 0) {
        alpha = (u8)(255.0f * yTimeTrackProgress(&work->background));
        nameEntryDrawSprite(0xa4, 0.0f, 0.0f, alpha);
    }
    if (stage > 0) {
        FUN_0045cdd0(task, 1);
        if (yTimeTrackIsIdle(&work->rowOrigin) == 0) {
            yTimeTrackCurrentKey(&work->rowOrigin, position);
            alpha = (u8)(255.0f * yTimeTrackProgress(&work->rowOrigin));
            nameEntryDrawSprite(0, 4.0f, (f32)(s32)position[1], alpha);
            nameEntryDrawSprite(1, (f32)0x141, (f32)(s32)position[1], alpha);
        }
    }
    if (stage >= 2) {
        for (cellIndex = 0; cellIndex < 0x18; cellIndex++) {
            cell = &work->cells[cellIndex];
            if (yTimeTrackIsIdle(cell) == 0) {
                progress = yTimeTrackProgress(cell);
                x = cellIndex / 6 * 0x94 + 0x1b;
                y = cellIndex % 6 * 25 + 0xe5;
                alpha = (u8)(255.0f * progress);
                nameEntryDrawSprite(0x1b, (f32)x, (f32)y, alpha);
            }
        }
    }
    if (stage >= 2) {
        for (rowIndex = 0; rowIndex < 6; rowIndex++) {
            if (yTimeTrackIsIdle(&work->rows[rowIndex]) == 0) {
                for (x = 0; x < 0x14; x++) {
                    character = gNameEntryGrid[rowIndex][x];
                    if (character >= 0) {
                        frame = character + 0x20;
                        glyphX = nameEntryCellX(x);
                        y = nameEntryCellY(rowIndex);
                        alpha = (u8)(230.0f * yTimeTrackProgress(&work->rows[rowIndex]));
                        yTimeTrackCurrentKey(&work->rows[rowIndex], position);
                        y += (s32)position[1];
                        nameEntryDrawSpriteColor(frame, (f32)glyphX, (f32)y, alpha, 0x2e, 0x3c, 0x44);
                    }
                }
            }
        }
    }
}
#pragma opt_loop_invariants reset
#pragma opt_lifetimes reset
#pragma pop

extern BmdHeader sNameEntryMessageBmd;

// FUN_0045DF00
u32 yTimeNameConfirm(KwlnTask *task)
{
    YNameEntryWork *work;

    work = task->workData;
    switch (work->mode) {
    case 0:
        sMesAnimCache = 0;
        FUN_003c77a0();
        nmMesWindowOpenCurrent(&sNameEntryMessageBmd);
        FUN_003c7430(1);
        FUN_003c74e0(0);
        nmMesWindowSetCurrentFlag(0);
        work->mode = 1;
        break;
    case 1:
        if (nmMesWindowCurrentOpenState()) {
            FUN_003c7b90();
            if (nmMesWindowLatchAnimAux() == 0) {
                sMesAnimCache = nmMesWindowCurrentAnim();
            }
        } else {
            work->mode = 2;
        }
        break;
    case 2:
        FUN_003c77a0();
        work->mode = 0;
        return sMesAnimCache;
    default:
        break;
    }
    return 0xffffffff;
}
/* measured: with common-subexpression elimination on, the track address work + 0x178 is held
 * in a saved register; retail forms it again at every call. */
#pragma push
#pragma opt_common_subs off
/* Start and advance the background fade-in tween; 1 once it has finished. */
// FUN_0045E010
s32 yTimeNameRevealBackground(KwlnTask *task)
{
    YNameEntryWork *work;

    work = task->workData;
    if (work->transitionStarted == 0) {
        yTimeTrackClear(&work->background);
        yTimeTrackAppendKey(&work->background, 0, 0, 0, 0, -0.4f, 0, 10, 20);
        work->transitionStarted = 1;
    }
    yTimeTrackAdvance(&work->background);
    if (yTimeTrackIsNotDone(&work->background) == 0) {
        work->transitionStarted = 0;
        return 1;
    }
    return 0;
}

#pragma opt_propagation off
/* Start and advance the tween that slides the row origin into place; 1 once it has finished. */
// FUN_0045E0C0
s32 yTimeNameRevealOrigin(KwlnTask *task)
{
    YNameEntryWork *work;
    NameTweenState* track;
    s32 x;

    work = task->workData;
    if (work->transitionStarted == 0) {
        yTimeTrackClear(&work->rowOrigin);
        track = &work->rowOrigin;
        x = 4;
        yTimeTrackAppendKey(track, x, 227, x, 197, -0.4f, 0, 0, 10);
        work->transitionStarted = 1;
    }
    yTimeTrackAdvance(&work->rowOrigin);
    if (yTimeTrackIsNotDone(&work->rowOrigin) == 0) {
        work->transitionStarted = 0;
        return 1;
    }
    return 0;
}
#pragma opt_propagation reset
#pragma pop

#pragma push
/* Removing this loses FUN_0045E170 (MATCH nd0 -> MISMATCH nd117) - measured. */
#pragma opt_common_subs off
#pragma opt_propagation off
/* Stagger the reveal of the name grid: every six frames start one row and its four column cells,
 * advance every active cell and row tween, and finish once all six rows have settled. */
// FUN_0045E170
s32 yTimeNameRevealRows(KwlnTask *task)
{
    YNameEntryWork *work;
    s32 columnIndex;
    s32 cellIndex;
    s32 finishedRows;
    s32 rowIndex;
    NameTweenState *newCell;
    NameTweenState *cell;
    NameTweenState *row;

    work = task->workData;
    if (work->transitionStarted == 0) {
        sRowIndex = 0;
        work->transitionStarted = 1;
    }
    if ((sRowIndex < 6) && (work->timer % 6 == 0)) {
        for (columnIndex = 0; columnIndex < 4; columnIndex++) {
            newCell = &work->cells[sRowIndex + columnIndex * 6];
            yTimeTrackClear(newCell);
            yTimeTrackAppendKey(newCell, 0, 0, 0, 0, -0.4f, 0, 0, 6);
        }
        yTimeTrackAppendKey(&work->rows[sRowIndex], 0, -2, 0, 0, -0.4f, 0, 0, 12);
        sRowIndex++;
    }
    for (cellIndex = 0; cellIndex < 24; cellIndex++) {
        cell = &work->cells[cellIndex];
        if (yTimeTrackIsIdle(cell) == 0) {
            yTimeTrackAdvance(cell);
        }
    }
    finishedRows = 0;
    for (rowIndex = 0; rowIndex < 6; rowIndex++) {
        if (yTimeTrackIsIdle(&work->rows[rowIndex]) == 0) {
            row = &work->rows[rowIndex];
            yTimeTrackAdvance(row);
            if (yTimeTrackIsNotDone(row) == 0) {
                finishedRows++;
            }
        }
    }
    if (finishedRows == 6) {
        work->transitionStarted = 0;
        work->timer = 0;
        return 1;
    }
    work->timer = work->timer + 1;
    return 0;
}

#pragma pop
#pragma opt_common_subs reset
typedef s32 (*YNameEntryRevealFunc)(KwlnTask* task);
/* Retail callback table at 0x006b4e60, in reveal order. */
static YNameEntryRevealFunc gNameEntryReveal[3] = {
    yTimeNameRevealBackground, yTimeNameRevealOrigin, yTimeNameRevealRows
};
s32 strncmp(const char* first, const char* second, size_t length);

#pragma push
/* measured: Y_TimeLimit_UpdateMNameKeyProcTask nd 593 -> 0; reuse the phase constant when initializing the six slots. */
#pragma opt_loop_invariants on
// FUN_0045E3E0
void* Y_TimeLimit_UpdateMNameKeyProcTask(KwlnTask* task)
{
    YNameEntryWork* work;
    s32 slot;
    s32 firstOffset;
    s32 lastOffset;
    s32 nextState;
    u32 answer;
    u8 alpha;

    work = task->workData;
    if (sTimeLimitMaestro == NULL) {
        return KWLNTASK_CONTINUE;
    }

    switch (work->phase) {
    case 0:
        for (slot = 0; slot < 6; slot++) {
            YNameEntrySlot* selection = &work->slot[slot];
            selection->status = 3;
            selection->shown = 0;
        }
        work->unk_00 = 0;
        work->state = 0;
        work->phase = 1;
        break;
    case 1:
        if (work->transitionStep < 3 && gNameEntryReveal[work->transitionStep](task) == 1) {
            work->transitionStep++;
        }
        FUN_0045d990(task, work->transitionStep);
        if (work->transitionStep >= 3) {
            work->transitionStep = 0;
            work->transitionStarted = 0;
            work->timer = 0;
            work->state = 1;
            work->phase = 2;
            work->unk_1c34 = 0;
            yTimeLimitStartRowTransition((s32)task, 0);
        }
        break;
    case 2:
        if (work->state == 1) {
            FUN_0045bd90(task);
            nextState = work->state;
            if (nextState != 2 && nextState == 3) {
                work->transitionStarted = 0;
                work->mode = 0;
            }
        } else if (work->state == 3) {
            if (work->transitionStarted == 0) {
                answer = yTimeNameConfirm(task);
                if (answer == 0) {
                    firstOffset = 14;
                    while (strncmp(gp0xffffae24, sNameEntryRow0 + firstOffset, 2) == 0) {
                        char* glyph = sNameEntryRow0 + firstOffset;
                        glyph[0] = '\0';
                        glyph[1] = '\0';
                        firstOffset -= 2;
                        if (firstOffset < 0) {
                            break;
                        }
                    }
                    lastOffset = 14;
                    while (strncmp(gp0xffffae24, sNameEntryRow1 + lastOffset, 2) == 0) {
                        char* glyph = sNameEntryRow1 + lastOffset;
                        glyph[0] = '\0';
                        glyph[1] = '\0';
                        lastOffset -= 2;
                        if (lastOffset < 0) {
                            break;
                        }
                    }
                    datSetHeroNameParts((u8*)sNameEntryRow0, (u8*)sNameEntryRow1);
                    work->timer = 0;
                    work->transitionStarted = 1;
                } else if (answer == 1) {
                    work->state = 1;
                }
            } else {
                if (work->timer == 0) {
                    H_Snd_StopBgmFade(30);
                }
                if (work->timer >= 30) {
                    work->timer = 0;
                    work->phase = 3;
                    break;
                }
                work->timer++;
            }
        }
        FUN_0045ce90(task);
        if (work->state == 3 && work->transitionStarted == 1) {
            alpha = (u8)((255.0f * (f32)work->timer) / 30.0f);
            func_00113a30(0.0f, alpha, 0.0f, 0.0f, 640, 480);
        }
        break;
    case 3:
        return KWLNTASK_STOP;
    }
    return KWLNTASK_CONTINUE;
}
#pragma pop

#pragma opt_lifetimes reset
// FUN_0045E7B0
void Y_TimeLimit_DestroyMNameKeyProcTask(KwlnTask *task)
{
    RwFree(task->workData);
}













// FUN_0045E7E0
void yTimeLimitReset(void)
{
    s32 i;

    DAT_0095c258[0] = 0;
    DAT_0095c25c[0] = 0;
    DAT_0095c260[0] = 0;
    sTimeLimitMaestro = NULL;
    memset(sNameEntryRow0, 0, 0x12);
    memset(sNameEntryRow1, 0, 0x12);
    for (i = 0; i < 8; i = i + 1) {
        strcat(sNameEntryRow0, gp0xffffae24);
    }
    for (i = 0; i < 8; i = i + 1) {
        strcat(sNameEntryRow1, gp0xffffae24);
    }
    sNameEntryPage = 0;
    sNameEntryCursor = 0;
    DAT_007ce70c = 0;
}


// FUN_0045E8C0
void *FUN_0045e8c0(KwlnTask *task)
{
    YNameEntryLauncher *work;
    YNameEntryWork *screen;
    KwlnTask *screenTask;

    work = task->workData;
    switch (work->phase) {
    case 0:
        yTimeLimitReset();
        work->phase = 1;
        hsndQueueSound(HSND_BGM_MISTIC, 0x1e);
        break;
    case 1:
        work->maestro = func_00112370("camp/i_nameent01.spr");
        work->phase = 2;
        break;
    case 2:
        if (H_Maestro_00111f30(work->maestro) == 1) {
            sTimeLimitMaestro = work->maestro;
            screen = RwCalloc(1, sizeof(YNameEntryWork), rwMEMHINTDUR_GLOBAL);
            if (screen == NULL) {
                screenTask = NULL;
            } else {
                memset(screen, 0, sizeof(YNameEntryWork));
                screenTask = kwlnTaskCreateWithAutoPriority(task, 0x106f, "M_Name_KeyProc",
                                                            Y_TimeLimit_UpdateMNameKeyProcTask,
                                                            Y_TimeLimit_DestroyMNameKeyProcTask, screen);
            }
            work->screen = screenTask;
            work->phase = 3;
        }
        break;
    case 3:
        work->unk_0c = 0;
        work->phase = 5;
        break;
    case 5:
        if (kwlnTaskGetState(work->screen) == 3 || kwlnTaskGetState(work->screen) == 0) {
            work->screen = NULL;
            work->phase = 6;
        }
        break;
    case 6:
        sTimeLimitMaestro = NULL;
        return KWLNTASK_STOP;
    }
    return KWLNTASK_CONTINUE;
}

// FUN_0045EA80
void Y_TimeLimit_DestroyMNameEntryTask(KwlnTask *task)
{
    YNameEntryLauncher *work;

    work = task->workData;
    if (work->maestro != NULL) {
        func_001124b0(work->maestro);
        work->maestro = NULL;
    }
    RwFree(work);
    H_Snd_StopBgm();
    datSetFlag(0x1407, 0);
}

// FUN_0045EAF0
u32 Y_TimeLimit_CreateMNameEntryTask(void)
{
    YNameEntryLauncher *work;
    KwlnTask *task;

    work = RwCalloc(1, sizeof(YNameEntryLauncher), rwMEMHINTDUR_GLOBAL);
    if (work == NULL) {
        task = NULL;
    } else {
        memset(work, 0, sizeof(YNameEntryLauncher));
        task = kwlnTaskCreate(NULL, "M_NameEntry", 0x1488, FUN_0045e8c0, Y_TimeLimit_DestroyMNameEntryTask, work);
        datSetFlag(0x1407, 1);
    }
    sTimeLimitTask = task;
    return 1;
}

// FUN_0045EBA0
u32 FUN_0045eba0(void)
{
    if (sTimeLimitTask == NULL) {
        return 1;
    }
    if (kwlnTaskGetState(sTimeLimitTask) == 3) {
        sTimeLimitTask = NULL;
        return 1;
    }
    return 0;
}
