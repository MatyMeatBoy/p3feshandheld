#include "Kosaka/Field/k_enemy.h"
#include "Main/g_data.h"
#include "h_cdvd.h"
#include "temporary.h"




// FUN_001d4360
HCdvd* K_FldEnemy_RequestTable(void)
{
    char buffer[128];

    if (datGetScenarioMode() == SCENARIO_MODE_JOURNEY)
    {
        sprintf(buffer, "field/table/enemy.bin");
    }
    else
    {
        sprintf(buffer, "field/table/enemy_aegis.bin");
    }

    if (H_Cdvd_FileExists(buffer))
    {
        return H_Cdvd_Request(buffer, HCDVD_FILENORMAL);
    }
    // Retail falls through with H_Cdvd_FileExists' false (zero) result in the return register.
}

#include "Kosaka/Field/k_unit.h"
#include "Kosaka/k_misc.h"
#include "Kosaka/Field/k_sceneDraw.h"
#include "Kosaka/Field/k_encount.h"
#include "Kernel/Kwln/kwlnTask.h"
#include "Graphics/Model/mdlManager.h"
#include "Scene/resrcManager.h"
#include "Scene/mt_scene.h"
#include "Battle/battle.h"
#include "Main/Battle/Data/datUnit.h"
 
 

extern u16* puGpffffa850;
extern s32* piGpffffa850;
extern s32 iGpffffb598;
extern f32 gPI2;
extern u8 gp0xffff95d0[8];


FldUnitMdl gFldUnitsPcMdl[FLDUNIT_PC_MAX]; // 00871ea0


static void FldUnit_ClearPcMdlSlot(s32 index)
{
    if (gFldUnitsPcMdl[index].mdl != NULL)
    {
        mdlDestroy(gFldUnitsPcMdl[index].mdl);
        gFldUnitsPcMdl[index].mdl = NULL;
        gFldUnitsPcMdl[index].type = 0;
        gFldUnitsPcMdl[index].id = 0;
    }
}


/* Removing this loses FUN_001cd8e0 (MATCH nd0 -> MISMATCH nd82) - measured W161. */



// Retail offsets 0x21c-0x464 expand the scenario dispatch; offsets 0x684-0xedc re-fetch each PC model cache field per case.
// The remaining register coloring/layout differences are intentionally NONMATCHING.
// Measured opt_loop_invariants on: nd2603 -> 2599, object 3784/3808; retained (under window).
// Measured opt_propagation off: nd2599 -> 2592, object 3800/3808; stacked opt_loop_invariants on + opt_propagation off: nd2599 -> 2592, object 3800/3808; retained (under window).
#pragma opt_propagation on
#pragma opt_loop_invariants off

static inline void FldUnit_SetPcFormationPosition(s32 index,
                                                    FldUnit* unit,
                                                    RwMatrix* reference,
                                                    const RwV3d* fieldPosition)
{
    RwV3d offset;
    RwV3d position;
    KwlnTask* collisCtlTask;

    collisCtlTask = ((ResrcModelChar*)unit->resrc)->collisCtlTask;
    switch (index)
    {
    case 0:
        func_001adc20(collisCtlTask, fieldPosition);
        break;
    case 1:
        position = reference->pos;
        offset = reference->right;
        RwV3dNormalize(&offset, &offset);
        position.x += offset.x * 120.0f;
        position.y += offset.y * 120.0f;
        position.z += offset.z * 120.0f;
        func_001adc20(collisCtlTask, &position);
        break;
    case 2:
        position = reference->pos;
        offset = reference->right;
        RwV3dNormalize(&offset, &offset);
        offset.x = -offset.x;
        offset.y = -offset.y;
        offset.z = -offset.z;
        position.x += offset.x * 120.0f;
        position.y += offset.y * 120.0f;
        position.z += offset.z * 120.0f;
        func_001adc20(collisCtlTask, &position);
        break;
    case 3:
        position = reference->pos;
        offset = reference->at;
        RwV3dNormalize(&offset, &offset);
        offset.x = -offset.x;
        offset.y = -offset.y;
        offset.z = -offset.z;
        position.x += offset.x * 150.0f;
        position.y += offset.y * 150.0f;
        position.z += offset.z * 150.0f;
        func_001adc20(collisCtlTask, &position);
        break;
    }
}

static inline void FldUnit_SetPcDungeonPosition(s32 index,
                                                 FldUnit* unit,
                                                 RwMatrix* reference,
                                                 RwV3d* axis)
{
    RwV3d position;
    RwV3d offset;
    KwlnTask* task;
    f32 angle;

    task = ((ResrcModelChar*)unit->resrc)->collisCtlTask;
    angle = ((ResrcVecParam*)unit->unk_168)->value10c;
    switch (index)
    {
    case 0:
        K_FldFrame_CtlRotate(task, axis, angle);
        func_001adc20(task, &((ResrcVecParam*)unit->unk_168)->vec100);
        break;
    case 1:
        position = reference->pos;
        offset = reference->right;
        RwV3dNormalize(&offset, &offset);
        position.x += offset.x * 90.0f;
        position.y += offset.y * 90.0f;
        position.z += offset.z * 90.0f;
        offset = reference->at;
        RwV3dNormalize(&offset, &offset);
        offset.x = -offset.x;
        offset.y = -offset.y;
        offset.z = -offset.z;
        position.x += offset.x * 70.0f;
        position.y += offset.y * 70.0f;
        position.z += offset.z * 70.0f;
        K_FldFrame_CtlRotate(task, axis, angle);
        func_001adc20(task, &position);
        break;
    case 2:
        position = reference->pos;
        offset = reference->right;
        RwV3dNormalize(&offset, &offset);
        offset.x = -offset.x;
        offset.y = -offset.y;
        offset.z = -offset.z;
        position.x += offset.x * 90.0f;
        position.y += offset.y * 90.0f;
        position.z += offset.z * 90.0f;
        offset = reference->at;
        RwV3dNormalize(&offset, &offset);
        offset.x = -offset.x;
        offset.y = -offset.y;
        offset.z = -offset.z;
        position.x += offset.x * 70.0f;
        position.y += offset.y * 70.0f;
        position.z += offset.z * 70.0f;
        K_FldFrame_CtlRotate(task, axis, angle);
        func_001adc20(task, &position);
        break;
    case 3:
        position = reference->pos;
        offset = reference->at;
        RwV3dNormalize(&offset, &offset);
        offset.x = -offset.x;
        offset.y = -offset.y;
        offset.z = -offset.z;
        position.x += offset.x * 150.0f;
        position.y += offset.y * 150.0f;
        position.z += offset.z * 150.0f;
        K_FldFrame_CtlRotate(task, axis, angle);
        func_001adc20(task, &position);
        break;
    }
}


/* Removing this worsens func_001ce960 (nd2894 -> nd3129) - measured W161. */








/* Marker resources (RESRC_TYPE_14) as the field code walks them: the marker id
 * at 0x00 and a list link retail reads at +0x1f0, past the 0x110-byte
 * ResrcVecParam allocation. */
typedef struct FldMarkerListNode
{
    ResrcVecParam res;                // 0x00
    u8 unk_110[0xe0];                 // 0x110..0x1f0
    struct FldMarkerListNode* next;   // 0x1f0
} FldMarkerListNode;

static u8* FldUnit_FindModelNode(u16 id)
{
    u8* node;

    node = (u8*)MT_Scene_GetResListHead(RESRC_TYPE_14);
    while (node != NULL && ((*(u16*)node & 0x3ff) != id))
    {
        node = (u8*)((FldMarkerListNode*)node)->next;
    }
    return node;
}

static void FldUnit_InitPcUnit(FldUnit* unit, u16 charId, u8* modelNode)
{
    unit->genusBase = (DatUnitGenusBase*)datUnitCreatePc(charId);
    unit->mdl = (Model*)func_001cd9a0(charId);
    unit->charId = charId;
    unit->unk_44 = 0;
    unit->unk_184 = datPersonaGetLevelByPcId(charId) & 0xff;
    unit->unk_168 = modelNode;
    if (charId == 1)
    {
        unit->unk_188 = datGetLevel(1) & 0xff;
        unit->unk_174 = (KwlnTask*)K_Support_CreateFieldIconDrawTask(0, 0, 0x106f);
    }
    else
    {
        unit->scrCdvd = (HCdvd*)H_Cdvd_Request(
            s__field_script_reserve_xxx_006837af + charId * 0x20 + 1, 0);
    }
}

// Measured opt_common_subs off: nd506 -> 418, object 812/816; retained (under window).
#pragma opt_common_subs reset





/* Removing this worsens func_001d0880 (nd485 -> nd512) - measured W161. */


// Measured opt_loop_invariants on: nd491 -> 418, object 804/864; retained (under window).


/* Removing this worsens func_001d1360 (nd448 -> nd516) - measured W161. */













/* Removing this worsens func_001d2300 (nd502 -> nd511) - measured W161. */


// Measured opt_dead_assignments off: nd1517 -> 1499, object 2116/2192; retained (under window).

// Measured opt_lifetimes on: nd425 -> 424, object 1024/1056; stacked opt_loop_invariants on + opt_lifetimes on: nd425 -> 424, object 1024/1056; retained (under window).
/* Removing this worsens func_001d32a0 (nd588 -> nd637) - measured W161. */
















// Address-expression probe floor: retained nd7 form; typed byte/base-local and postTask shapes measured worse (nd23, nd62-64, nd171). Residuals are offsets 164/168 (task load/branch register) and 196/200 (clear-address addu/reload versus retail base addu/addiu).

// Measured opt_propagation off: plain (non-qualified) cdvd loads materialize the
// size argument before the source pointer, as retail does (baseline nd4).
#pragma opt_propagation off

// FUN_001d43e0
u32 func_001d43e0(void* object)
{
    HCdvd* cdvd;
    u32 fileSize;

    if (func_001016b0() == 0)
    {
        return 0;
    }
    cdvd = (HCdvd*)object;
    gUnitRadiusTable = gFldEnemyTableBuffer;
    fileSize = cdvd->fileSize;
    memcpy(gFldEnemyTableBuffer, cdvd->fileMemory, fileSize);
    DAT_007ce294 = &gUnitRadiusTable[6];
    H_Cdvd_Destroy(cdvd);
    return 1;
}
#pragma opt_propagation reset
#pragma opt_loop_invariants reset
