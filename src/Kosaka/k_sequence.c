#include "Kosaka/k_sequence.h"
#include "Kosaka/k_vpad.h"
#include "Kosaka/k_data.h"
#include "Kosaka/Field/k_dungeon.h"
#include "Kosaka/Field/k_field.h"
#include "Kosaka/k_assert.h"
#include "Kernel/Kwln/kwlnTask.h"

#include "Kosaka/Field/k_fldrc.h"
#include "Kosaka/Field/k_fldFilter.h"
#include "Kosaka/Field/k_sceneDraw.h"
#include "Kosaka/Field/k_fldCamera.h"
#include "Scene/mt_scene.h"
#include "Scene/resrcManager.h"
#include "Graphics/Model/mdlManager.h"
#include "Main/g_data.h"
#include "h_cdvd.h"
#include "temporary.h"
extern void* K_Field_Get_A(void);
extern void* K_Field_Get_B(void);
extern void* K_Field_Get_C(void);
extern void* K_Field_Get_D(void);
extern void* K_Field_Get_E(void);
extern void* K_Field_Get_Z(void);
typedef u8 undefined1;
typedef u16 undefined2;
typedef u32 undefined4;
typedef u64 undefined8;
typedef struct FldrcColor
{
    f32 value[3];
} __attribute__((packed)) FldrcColor;
extern FldrcColor DAT_00678f68_color;
extern u32 FUN_0017e480();
typedef u32 (*KFldTaskUpdateFunc)(u32 task);
typedef void (*KFldTaskDestroyFunc)(u32 task);
extern u32 FUN_00198540();
extern u32 func_0019fdd0();
extern u32 func_0019fe20();
extern u32 func_0019fe70();
extern u32 func_0019fec0();
extern u32 func_001a6350();
extern u32 FUN_001a6400();
extern u32 FUN_001a64f0();
extern u32 FUN_001a66f0();
extern u32 FUN_001a6740();
extern u32 func_001a7570();
extern u32 func_001a7710();
extern u32 func_001a7b50();
extern u32 FUN_001d4610();
extern void fldFilterBeginTransition(s32 index, u32 type, s32 duration);
extern void FUN_001d5130(u32 alpha);
extern u32 func_00316b40();
extern u32 FUN_00316bd0();
extern u32 FUN_003182d0();
extern u32 FUN_00318a70();
extern u32 FUN_00319230();
extern u64 FUN_0048d0e0(u64 param_1);
extern u32 FUN_0048da30(u64 param_1);
extern u32 FUN_0048ee70();
extern u32 FUN_0048eed0();
extern f32 FUN_0048ef60(int param_1, int param_2);
extern void FUN_0048efa0(int param_1, int param_2, u32 param_3);
extern void FUN_0048efc0(int param_1, int param_2, f32 param_3);
extern u64 RpClumpForAllAtomics(u64 param_1, void* param_2, u64 param_3);
extern u64 FUN_004932c0(u64 param_1, void* param_2, u64 param_3);
extern u64 FUN_0049a250(u64 param_1);
extern u32 FUN_0049a290(int param_1);
extern u64 FUN_0049a7c0(u64 param_1, void* param_2, u64 param_3);
extern void func_004bcbf0(int param_1, int param_2);
extern u32 FUN_004bda10(u64 param_1);
extern u32 FUN_004c1970(u32 param_1, u32 param_2);
extern u64 FUN_004c5620(u64 param_1, u32 param_2);
extern u8 FUN_004c5780(u64 param_1, long param_2);
extern u32 FUN_004c58a0(u32 param_1, u32 param_2, u32 param_3);
extern u64 FUN_004c6be0(u64 param_1);
extern long FUN_004c8680(u64 param_1);
extern undefined8 FUN_004cb7f0(undefined8 param_1);
extern undefined4 FUN_004d0d10(int param_1);
extern undefined8 FUN_004d0dc0(undefined8 param_1, void* param_2, undefined8 param_3);
extern u64 atoi(u64 param_1);
extern u32 FUN_00523e68();
extern u32 FUN_00524270();
extern u32 FUN_001b9120();
extern u32 FUN_001ba5f0(u32 parentTask, u16 majorId, u16 minorId,
                        u16 param4, s16 param5, s16 param6, u32 flags,
                        u8 param8, u8 param9, s16 param10,
                        s32 param11, s32 param12, s32 param13, s32 param14);
extern u32 gp0xffff9538;
extern u32 gp0xffff9540;
extern u32 gp0xffff9548;
extern u32 gp0xffff9550;
extern MtScene* gMtScene;
extern char sFieldEnvFEnvPathFmt[];
extern char sEverydayScriptTaskName[];
extern char sFieldScriptEverydayBfPath[];
extern const char sKSequenceSourceFile[];
extern u32 func_001a02c0(void);
extern u16 func_003b78b0(u16 resourceId, void* position, void* angles);
extern void FUN_003b7090(u16 resTypeId);
extern f32 KDraw_MatrixYawDeg(void* matrix);
extern u32 func_001d6bc0(HCdvd* request, RwMatrix* matrix, f32* fov,
                         u32* type, RwV3d* posOffset, f32* xzDeadZone,
                         f32* yDeadZone);
u32 func_001b09b0(void);
void* FUN_001b2860(char* path);
void* FldRc_CreateResource(s16 majorId, s16 minorId);
void FUN_001b5e30(u32 color, const void* scale);
void FUN_001b5e60(u32 color, const void* scale);
void FUN_001b60a0(u32 value, const void* scale);
void FUN_001b60d0(u32 value, const void* scale);
typedef struct FldrcCloneRecord
{
    u32 words[6];
} FldrcCloneRecord;




// This field-root task creator has no recovered canonical name; see k_field.c.
KwlnTask* func_001ba5f0(KwlnTask* parentTask, u16 majorId, u16 minorId,
                        u16 fieldParam4, u16 fieldParam5, u16 fieldParam6, u32 flags,
                        u8 fieldParam8, u8 fieldParam9, s16 fieldParam10,
                        s32 eventParam0, s32 eventParam1, s32 eventParam2, s32 eventParam3);

// 28-byte ADMINI_SEQ_FIELD2 payload.  The first 12 bytes are not read by this callback.
typedef struct
{
    u8 unused[0x0c];
    s32 eventParam0; // 0x0c
    s32 eventParam1; // 0x10
    s32 eventParam2; // 0x14
} SeqField2;

// FUN_001b77b0
void FUN_001b77b0(u8 isRestored, void* seqData)
{
    const s16* params;
    u32* field;
    u32 task;

    params = (const s16*)seqData;
    if (((const u16*)params)[0] == 0)
    {
        K_Assert(sKSequenceSourceFile, 0x58);
    }
    task = FUN_001ba5f0(0, ((const u16*)params)[0],
                        ((const u16*)params)[1], ((const u16*)params)[2],
                        params[3], params[4], 0, 6, 0x80, 0,
                        -1, -1, -1, -1);
    field = (u32*)FUN_001b9120();
    *field = task;
}

// FUN_001b7850
s32 K_Seq_ExitField(void)
{
    if (K_Field_Get()->rootTask != NULL)
    {
        kwlnTaskDestroyWithHierarchy(K_Field_Get()->rootTask);

        K_Field_Get()->rootTask = NULL;
    }

    return 0;
}

// FUN_001b78a0
u8 K_Seq_CheckField(void)
{
    if (kwlnTaskExists(K_Field_Get()->rootTask) == true)
    {
        return false;
    }

    K_Field_Get()->rootTask = NULL;

    return true;
}

// FUN_001b7900
void K_Seq_CallField2(u8 isRestored, void* seqData)
{
    SeqField2* fieldData;

    fieldData = (SeqField2*)seqData;
    K_ASSERT(fieldData->eventParam0 != 0, 0x91);

    K_Field_Get()->rootTask = func_001ba5f0(NULL,
                                            0, 0, 0, 0, 0,
                                            0, 0, 0, 0,
                                            fieldData->eventParam0,
                                            fieldData->eventParam1,
                                            fieldData->eventParam2,
                                            0);
}

// FUN_001b79a0
s32 K_Seq_ExitField2(void)
{
    if (K_Field_Get()->rootTask != NULL)
    {
        kwlnTaskDestroyWithHierarchy(K_Field_Get()->rootTask);
        K_Field_Get()->rootTask = NULL;
    }

    return 0;
}

// FUN_001b79f0
u8 K_Seq_CheckField2(void)
{
    if (kwlnTaskExists(K_Field_Get()->rootTask) == true)
    {
        return false;
    }

    K_Field_Get()->rootTask = NULL;
    return true;
}

// FUN_001b7a50
void K_Seq_CallDungeon(u8 isRestored, void* seqData)
{
    SeqDungeon* seq = (SeqDungeon*)seqData;

    gDungeonTask = K_FldDungeon_CreateTask(NULL, seq->floor, seq->unk_04);
}

// FUN_001b7a90
s32 K_Seq_ExitDungeon(void)
{
    if (gDungeonTask != NULL)
    {
        kwlnTaskDestroyWithHierarchy(gDungeonTask);
    }

    return 0;
}

/* K_Field_Get aliases to prevent CSE/write-sinking from folding repeated calls. */

/* Retail field-resource callbacks use fixed-width aliases in the original EE build. */

/* Unrecovered engine entry points are kept typed at the ABI boundary. */













/*
 * Reconstructed field resource selection and FPC registration paths from
 * the retail call/store sequence; duplicated K_Field_Get accesses and the
 * secondary pack path are intentional. Branch/register layout still differs
 * from retail in the large dispatch prologue.
 */
#pragma opt_loop_invariants off
/*
 * Retail keeps the field resource table as direct archive pointers.
 * The initialization phases therefore store and pass those pointers directly,
 * rather than treating each table entry as a wrapper with an a44 member.
 * Archive readiness and destruction are inlined to preserve the retail calls.
 */





// FUN_001b7ac0
u8 K_Seq_CheckDungeon(void)
{
    if (kwlnTaskExists(gDungeonTask) == true)
    {
        return false;
    }

    gDungeonTask = NULL;

    return true;
}





#pragma opt_loop_invariants reset
