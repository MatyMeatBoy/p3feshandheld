#include "rw/rwcore.h"
#include "rw/rpgeometry.h"
#include "Utils.h"
#include "include_asm.h"
#include "h_cdvd.h"
#include "Kosaka/Field/k_fieldRuntime.h"
#include "Graphics/Effect/effAfpackRenderTypes.h"
#include "Kosaka/k_vpad.h"
#include "Kosaka/k_assert.h"
#include "Kernel/Kwln/kwln.h"
#include "Kernel/Kwln/kwlnTask.h"
#include "temporary.h"
#include "Main/Battle/Panel/bp_tex.h"
#include "Graphics/Effect/eff_afpack.h"
#include "Main/Battle/Result/br_res.h"
#include "Main/Battle/Result/br_root.h"
#include "Main/Battle/Result/sfl_root.h"
#include "Graphics/Model/mdlManager.h"
typedef struct Model Model;
#define MDL_READASYNC 0
#define MODEL_TYPE_FLD 4
extern Model* mdlCreateFromPath(u16 type, u16 id, const char* path, u32 readMode);
extern Model* mdlCreateAndResolvePath(u16 type, u16 id, u32 readMode);

typedef struct RuntimeWork RuntimeWork;
typedef struct RuntimeListNode RuntimeListNode;

typedef struct RuntimeVec3
{
    f32 x;
    f32 y;
    f32 z;
} RuntimeVec3;
    typedef struct RuntimeRenderCollection
    {
        u32 flags;
        u8* input;
        u8* entries;
        void** renderObjects;
        u8* commands;
        RuntimeVec3* worldPositions;
    } RuntimeRenderCollection;

/* The 0xa7a0-byte field runtime block: the task handles and flags up front, then
 * the sub-systems it hosts (each initialised by its own routine). */
typedef struct FieldRuntimeWork
{
    u32 flags;                      /* 0x0000 */
    u32 requestFlags;               /* 0x0004 */
    u32 completedFlags;             /* 0x0008 */
    u32 state;                      /* 0x000c */
    u8 pad_0010[8];
    KwlnTask* task[4];           /* 0x0018 */
    u8 pad_0028[0x14];
    u32 unk_003c;                   /* 0x003c */
    u8 pad_0040[0x54];
    void* editor;                   /* 0x0094 */
    u8 pad_0098[0x70];
    u32 unk_0108;                   /* 0x0108 */
    u8 pad_010c[0x14];
    u8 editorWork[0x60];            /* 0x0120 */
    u8 block0180[0x210];            /* 0x0180 */
    u8 block0390[0x50];             /* 0x0390 */
    u8 block03e0[0x267c];           /* 0x03e0 */
    u32 unk_2a5c;                   /* 0x2a5c */
    u8 block2a60[0x3970];           /* 0x2a60 */
    u8 block63d0[0x10];             /* 0x63d0 */
    u8 block63e0[0x620];            /* 0x63e0 */
    u8 block6a00[0x10];             /* 0x6a00 */
    u8 block6a10[0x3c80];           /* 0x6a10 */
    u8 overlay[0x100];              /* 0xa690 */
    u8 pad_a790[0x10];
} FieldRuntimeWork;

struct RuntimeWork
{
    u32 flags;
    u32 requestFlags;
    u32 completedFlags;
    u32 state;
    u32 phase;
    u32 selection;
    u32 currentIndex;
    u32 count;
    void* owner;
    void* resource;
    void* renderData;
    void* childTask;
    RuntimeListNode* previous;
    RuntimeListNode* next;
    RuntimeVec3* positions;
    RuntimeVec3* normals;
    u32 slots[1024];
};

typedef struct RuntimeTransitionWork
{
    u32 state;
    void* windowTask;
    u32 flags;
    u32 reserved0c;
    u16 resourceId;
    u8 reserved12[2];
    void* positionTask;
} RuntimeTransitionWork;

typedef struct RuntimeFieldEditorWork
{
    u32 state;
    void* controllerTask;
    void* noticeTask;
    void* menuTask;
    void* choiceTask;
    s32 selection;
} RuntimeFieldEditorWork;

extern void sdkLboxAddDescriptors(void* task, const void* descriptors, u32 count);
extern s32 func_001a4510(void* task);
extern void* func_001a4010(void* task, u32 index);
extern void FUN_00524270(void* destination, const char* source);
extern void* sdkLboxGetValuePtr(void* task, u32 id);
extern void* K_Draw_GetPositionMatrix(void* task);
extern void K_Draw_SetPositionPos(void* task, const RuntimeVec3* position);
extern void K_Draw_MovePositionInDir(f32 distance, void* task,
                                     const RuntimeVec3* direction);
extern void K_Draw_RotatePosition(void* task, const RuntimeVec3* axis,
                                  f32 angle);
extern void* func_001a5000(void* task);
extern void* func_001a4cd0(s32 parent);
extern u32 func_001a3f20(void* task, const char* name);
extern void* FUN_00316e00(u16 majorId, u16 minorId, s32 mode);
extern void* func_00316b40(s32 majorId, s32 minorId, const char* path,
                           s32 mode);
extern u16 func_003b6270(u16 resourceId, u8 type, void* model);
extern void func_001ad8c0(f32 value, void* controller);
extern void func_001ad890(void* controller, u32 flags);
extern void func_001addf0(f32 amount, void* controller,
                          const RuntimeVec3* direction);
extern void func_0019c320(f32 value, void* controller);
typedef struct RuntimeControllerWork RuntimeControllerWork;
struct RuntimeControllerWork
{
    u32 state;
    void* windowTask;
    void* secondaryTask;
    u32 count;
    u16 majorId;
    u16 minorId;
    u16 resourceId;
    u8 type;
    u8 flags;
    f32 angle;
    u32 value;
    u8 sourceType;
    u8 sourceFlags;
    u8 reserved22[2];
    f32 scale;
    void* model;
    void* controller;
};
struct RuntimeListNode
{
    u32 flags;
    RuntimePack* work;
    RuntimeRenderEntry* vertices;          /* 0x08 */
    RuntimeRenderObjectSlot* renderObjects; /* 0x0c */
    RuntimeResetEntry* entries;            /* 0x10 */
    u8 reserved[4];
    RuntimeListNode* previous;
    RuntimeListNode* next;
};
typedef struct RuntimeMatrix
{
    f32 values[16];
} RuntimeMatrix;
typedef struct RuntimeTransitionAngles
{
    u8 reserved[0x24];
    RuntimeVec3 value;
} RuntimeTransitionAngles;

typedef struct RuntimeResetWork
{
    u32 flags;
    u32 value;
    u32 completedFlags;
    u32 reserved;
    void* work;
} RuntimeResetWork;

typedef struct RuntimePathWork
{
    u32 flags;
    RuntimeVec3* firstVectors;
    RuntimeVec3* secondVectors;
    RuntimeVec3* thirdVectors;
    RuntimeMatrix* matrix;
    u32 rowCount;
    u32 columnCount;
    u32 reserved;
    u8 color[4];
} RuntimePathWork;

typedef struct RuntimeDistanceWork
{
    void** config;
    u8 reserved04[4];
    s32 count;
    u8 reserved0c[4];
    RuntimeVec3* firstVectors;
    RuntimeVec3* secondVectors;
} RuntimeDistanceWork;

typedef struct RuntimeCommandWork
{
    u32 flags;
    u16* cursor;
    u8 reserved08[8];
    RuntimeWork* target;
    u32 elapsed;
    u16 delay;
    u16 reserved1a;
    u32 duration;
} RuntimeCommandWork;




extern s32* gMtScene;
extern RuntimeWork* func_001eeb90();
extern void func_001eee40(RuntimeWork* work);
void AfPackListAppend(void* node);
extern void func_004c6c20(RuntimeVec3* destination,
                          const RuntimeVec3* source, s32 count,
                          RuntimeMatrix* matrix);
extern void func_00492d10(void* manager, void* frame);
extern void func_00491a80(void* manager);
s32 AfPackIsActive(RuntimeListNode* node);
void func_001e7f90(const RuntimeDistanceWork* data, f32 distance,
                   u32* section, f32* fraction);
extern void func_00493230();
void func_001ef340(void* owner);
extern u8* FUN_001b9120(void);
extern u32 func_001b0910(void);
extern FieldRuntimeTaskNode* func_001e29e0(u32 resourceId);


FieldRuntimeResourceNode* func_001e2850(void);
FieldRuntimeTaskNode* func_001e2a20(void);


extern HCdvd* K_Fldrc_GetFldPacCdvd(void);
extern void func_004c6be0(RuntimeVec3* destination,
                          const RuntimeVec3* source, void* matrix);
extern u8* K_Field_Get(void);
extern void* func_004bad50(void* file, const char* path);
extern void func_00195770(s32 enabled);
extern void func_004bf540();
extern void* func_00493710(s32 vertexCount, s32 triangleCount, void* data);
extern void func_00493210(void* geometry, void* triangle, u16 a, u16 b, u16 c);
extern void* func_00491880(void);
extern void func_004919b0(void* manager, void* geometry, s32 index);
extern void func_00493b60(void* geometry);
extern void* func_004ca5b0(void);
extern void func_004ca560(void* dimensions, void* context);
extern void FUN_004caf80(void* object);
extern void func_00494cc0(void* object);
extern void* func_00494be0(void);
extern void func_00494d50(void* material, void* texture);
extern void* func_004caf10(void);
extern void func_004cb930(void* geometry);
extern void* FUN_00318b60(void* owner);
#define FIELD_RUNTIME_ALLOCATOR RwCalloc
#define FIELD_RUNTIME_PRIMARY_ALLOCATOR RwMalloc
extern RuntimeListNode* gAfPackNodeTail;
extern RuntimeListNode* gAfPackNodeHead;
extern void* D_007CE2D0;
extern RwTexture* D_007CE2D4;
extern void func_003b78b0(u16 resourceId, void* position, void* angles);
extern f32 KDraw_MatrixYawDeg(void* matrix);
extern void* K_Support_CreateSetFreeCameraProcTask(void* task, void* camera);
extern void FUN_003b7090(u16 resourceId);
extern void func_001a4dc0(void* task, const void* color);
extern void func_001e2a70(FieldRuntimeTaskNode* node, s32 releaseResource);
extern s32 func_001e2bd0();
extern void func_001edbe0(RuntimeRenderCollection* work);
extern void func_001edf10(void* work);
extern void effAfterResetCommand(RuntimeResetWork* work);
extern void effAfterRunCommands(RuntimeCommandWork* work, u32* result);
extern void func_001ebd80(RuntimeWork* work, s32 param2);
extern s32 func_00236340(void);
extern void nmMesWindowCloseCurrent(s32 mode);
extern void func_003c7990();
extern void func_003c7c20(s32 group, s32 id, s32 kind);
extern void H_Snd_PlayBgm(s32 id, s32 restart);
extern void func_0010a370(s32 mode, const char* name);
extern void func_00275bc0(void);
extern void func_00276930(void);
extern void func_002770f0(void);
extern s32 func_00233ad0(void);
extern s32 func_00233bb0(void);
extern s32 func_00233d20(void);
extern s32 func_001fb1b0(s32 type, u16 id);
extern void func_00275a90(void);
extern void* func_00264ff0(void);
extern void func_002769c0(struct KwlnTask *arg0, u16 arg1);
extern s32 func_00275370(void);
extern void func_00276ba0(void);
extern void func_00276d90(void);
extern void func_002753c0(void);
extern void func_00277070(void);
extern void* gBtl;

extern void func_001f0ad0(void* task, void* parent);
extern void func_00233970(void* work);
extern void func_00234820(void* work);
extern void func_002626e0(void* work);
extern void brPersonaInit(void* work);
extern void func_00272330(void* work);
extern void func_00275a70(void* work);
extern void func_00276910(void* work);
extern void func_00276d10(void* work);
extern void* func_001f2080(void* work);
extern RuntimeWork* gAfPackFieldWork;
extern u32 D_007CDF0C;
static void Runtime_Clear(RuntimeWork* work, u32 first, u32 count)
{
    u32 i;

    for (i = 0; i < count; i++)
    {
        work->slots[first + i] = 0;
    }
}

static void Runtime_Unlink(RuntimeListNode** head, RuntimeListNode** tail, RuntimeListNode* node)
{
    if (node->next != NULL)
    {
        node->next->previous = node->previous;
    }
    if (node->previous != NULL)
    {
        node->previous->next = node->next;
    }
    if (*head == node)
    {
        *head = node->next;
    }
    if (*tail == node)
    {
        *tail = node->previous;
    }
}

static u32 Runtime_RingIndex(const RuntimeWork* work, u32 index)
{
    s32 remaining;

    remaining = (s32)work->count - 1 - (s32)index;
    if (remaining < 0)
    {
        remaining += (s32)work->slots[0];
    }
    return (u32)remaining;
}

/* Retail field-editor controller: menu dispatch, modal prompts, cursor updates,
 * and editor task lifetime management are reconstructed for states 0 through 8. */














/* Retail field archive loader: both asynchronous and cached-file paths now
 * build model arrays, resolve both supplemental descriptor tables, and place
 * every field record. */





































/* Declarations the P4 twin bodies below need (tools/twin_cleanup.py). */




























/* Packed afterimage resource: a header, then the parameter, material, section and command records in file order. */
typedef struct AfPackHeader
{
    s32 kind;             // 0x00. 0x64: 0x18-byte section records, 0x65: 0x20-byte section records
    u32 flags;            // 0x04
    u16 sectionCount;     // 0x08
    u16 parameterCount;   // 0x0a
    u16 materialCount;    // 0x0c
    u8 reserved0e[2];
} AfPackHeader;
// 0x38 bytes. A parameter id and the parameter values
typedef struct AfPackParameterRecord
{
    u16 id;               // 0x00
    u8 reserved02[2];
    f32 values[13];       // 0x04
} AfPackParameterRecord;
// 8 bytes. Material record; a texture word (kind 0: 4 bytes) and a colour block (kind 0: 0x10 bytes) follow it
typedef struct AfPackMaterialRecord
{
    u16 id;               // 0x00
    u16 flags;            // 0x02. Bit 0: textured
    u16 textureKind;      // 0x04
    u16 colorKind;        // 0x06
} AfPackMaterialRecord;
// 0x14 bytes. Prefix shared by both section record kinds
typedef struct AfPackSectionRecord
{
    u16 id;               // 0x00
    u16 parameter;        // 0x02
    u16 material;         // 0x04
    u8 reserved06[2];
    s32 start;            // 0x08
    s32 end;              // 0x0c
    u16 capacity;         // 0x10
    u16 sectionCount;     // 0x12
} AfPackSectionRecord;
// 0x18 bytes
typedef struct AfPackSectionRecord64
{
    AfPackSectionRecord base;
    u32 commandBytes;     // 0x14
} AfPackSectionRecord64;
// 0x20 bytes
typedef struct AfPackSectionRecord65
{
    AfPackSectionRecord base;
    u16 mode;             // 0x14
    u8 reserved16[2];
    f32 width;            // 0x18
    u32 commandBytes;     // 0x1c
} AfPackSectionRecord65;
typedef struct AfPackTiming
{
    s32 start;
    s32 end;
} AfPackTiming;

/* Binds the sections of a packed afterimage resource: records each table's pointer, then copies them into a relocated node.
 * The colour kind is read through `materialRecords[recordIndex]` at its use, not through the `record` cached for the texture kind: the block then holds two
 * occurrences of `recordIndex * 4` and forms its own temporary (retail's second `sll $v0,$s3,2` after the assert call); with the cached `record` the singleton
 * shared the first block's temporary, which stayed in $s3 across the call (16 edits; matching-levers F.16). */
#pragma push
/* measured: func_001ee2e0 needs opt_loop_invariants and opt_lifetimes (P4 twin AfPackBindResource). */
#pragma opt_loop_invariants on
#pragma opt_lifetimes on
// FUN_001EE2E0
RuntimeWork* func_001ee2e0(const void* data)
{
    AfPackParameterRecord* parameterRecords[16];
    s32 n;
    u8* base;
    AfPackMaterialRecord* record;
    RuntimePack* node;
    AfPackHeader* header;
    s32 size;
    s32 copyParameterIndex;
    s32 sectionIndex;
    s32 commandIndex;
    u8* p;
    s32 materialIndex;
    AfPackMaterialRecord* materialRecords[16];
    s32 parameterIndex;
    RwRGBA* materialColors[16];
    u32 id;
    s32 j;
    s32 recordIndex;
    AfPackSectionRecord* sectionRecords[16];
    s32 sizeIndex;
    u8* commandStreams[16];

    p = (u8*)data;
    header = (AfPackHeader*)p;
    p += 0x10;
    for (parameterIndex = 0; parameterIndex < header->parameterCount; parameterIndex++)
    {
        parameterRecords[parameterIndex] = (AfPackParameterRecord*)p;
        p += 0x38;
    }
    for (recordIndex = 0; recordIndex < header->materialCount; recordIndex++)
    {
        materialRecords[recordIndex] = (AfPackMaterialRecord*)p;
        p += 8;
        record = materialRecords[recordIndex];
        switch (record->textureKind)
        {
        case 0:
            p += 4;
            break;
        default:
            K_Assert("eff_afpack.c", 0x1b1);
            break;
        }
        materialColors[recordIndex] = (RwRGBA*)p;
        switch (materialRecords[recordIndex]->colorKind)
        {
        case 0:
            p += 0x10;
            break;
        default:
            K_Assert("eff_afpack.c", 0x1bd);
            break;
        }
    }
    for (recordIndex = 0; recordIndex < header->sectionCount; recordIndex++)
    {
        sectionRecords[recordIndex] = (AfPackSectionRecord*)p;
        switch (header->kind)
        {
        case 0x64:
            p += 0x18;
            break;
        case 0x65:
            p += 0x20;
            break;
        default:
            K_Assert("eff_afpack.c", 0x1cb);
            break;
        }
        commandStreams[recordIndex] = p;
        switch (header->kind)
        {
        case 0x64:
            p += ((AfPackSectionRecord64*)sectionRecords[recordIndex])->commandBytes;
            break;
        case 0x65:
            p += ((AfPackSectionRecord65*)sectionRecords[recordIndex])->commandBytes;
            break;
        }
    }
    size = 0;
    size = size + 0x24;
    size = size + header->sectionCount * 0x18;
    size = size + header->parameterCount * 0x34;
    size = size + header->materialCount * 0x18;
    size = size + header->sectionCount * 4;
    for (sizeIndex = 0; sizeIndex < header->sectionCount; sizeIndex++)
    {
        switch (header->kind)
        {
        case 0x64:
            size += ((AfPackSectionRecord64*)sectionRecords[sizeIndex])->commandBytes;
            break;
        case 0x65:
            size += ((AfPackSectionRecord65*)sectionRecords[sizeIndex])->commandBytes;
            break;
        }
    }
    size += header->sectionCount * 8;
    base = RwMalloc(size, rwMEMHINTDUR_GLOBAL);
    node = (RuntimePack*)base;
    base = base + 0x24;
    node->sections = (RuntimeRibbonConfig*)base;
    base += header->sectionCount * 0x18;
    node->parameters = (RuntimeRibbonParam*)base;
    base += header->parameterCount * 0x34;
    node->materials = (RuntimeRibbonMaterial*)base;
    base += header->materialCount * 0x18;
    node->commands = (u8**)base;
    base += header->sectionCount * 4;
    for (commandIndex = 0; commandIndex < header->sectionCount; commandIndex++)
    {
        node->commands[commandIndex] = base;
        switch (header->kind)
        {
        case 0x64:
            base += ((AfPackSectionRecord64*)sectionRecords[commandIndex])->commandBytes;
            break;
        case 0x65:
            base += ((AfPackSectionRecord65*)sectionRecords[commandIndex])->commandBytes;
            break;
        }
    }
    node->timing = base;
    node->flags = header->flags;
    node->sectionCount = header->sectionCount;
    node->parameterCount = header->parameterCount;
    node->materialCount = header->materialCount;
    for (copyParameterIndex = 0; copyParameterIndex < header->parameterCount; copyParameterIndex++)
    {
        RuntimeRibbonParam* dst = &node->parameters[copyParameterIndex];
        AfPackParameterRecord* src = parameterRecords[copyParameterIndex];

        dst->mid[0] = src->values[0];
        dst->mid[1] = src->values[1];
        dst->mid[2] = src->values[2];
        dst->headMid = src->values[3];
        dst->headNext = src->values[4];
        dst->tailMid = src->values[5];
        dst->tailPrev = src->values[6];
        dst->width[0] = src->values[7];
        dst->alpha[0] = src->values[8];
        dst->width[1] = src->values[9];
        dst->alpha[1] = src->values[10];
        dst->lengthScale = src->values[11];
        dst->unk_30 = src->values[12];
    }
    for (materialIndex = 0; materialIndex < header->materialCount; materialIndex++)
    {
        RuntimeRibbonMaterial* dst = &node->materials[materialIndex];
        AfPackMaterialRecord* src = materialRecords[materialIndex];
        RwRGBA* colors = materialColors[materialIndex];
        u16 flags = src->flags;

        dst->flags = flags;
        if ((flags & 1) != 0)
        {
            dst->texture = D_007CE2D4;
        }
        else
        {
            dst->texture = NULL;
        }
        switch (src->colorKind)
        {
        case 0:
            for (j = 0; j < 4; j++)
            {
                RwRGBA* color = &colors[j];
                u8* d = dst->pairs[j >> 1].color[j & 1];

                d[0] = color->r;
                d[1] = color->g;
                d[2] = color->b;
                d[3] = color->a;
            }
            break;
        default:
            K_Assert("eff_afpack.c", 0x231);
            break;
        }
    }
    for (sectionIndex = 0; sectionIndex < header->sectionCount; sectionIndex++)
    {
        RuntimeRibbonConfig* dst = &node->sections[sectionIndex];
        AfPackSectionRecord* src = sectionRecords[sectionIndex];

        switch (header->kind)
        {
        case 0x64:
            id = src->parameter;
            break;
        case 0x65:
            id = src->parameter;
            break;
        }
        j = 0;
        n = header->parameterCount;
        for (; j < n; j++)
        {
            if (id == parameterRecords[j]->id)
            {
                break;
            }
        }
        dst->param = &node->parameters[j];
        switch (header->kind)
        {
        case 0x64:
            id = src->material;
            break;
        case 0x65:
            id = src->material;
            break;
        }
        j = 0;
        n = header->materialCount;
        for (; j < n; j++)
        {
            if (id == materialRecords[j]->id)
            {
                break;
            }
        }
        dst->material = &node->materials[j];
        switch (header->kind)
        {
        case 0x64:
            dst->capacity = src->capacity;
            break;
        case 0x65:
            dst->capacity = src->capacity;
            break;
        }
        switch (header->kind)
        {
        case 0x64:
            dst->sectionCount = src->sectionCount;
            break;
        case 0x65:
            dst->sectionCount = src->sectionCount;
            break;
        }
        switch (header->kind)
        {
        case 0x64:
            dst->mode = 0;
            break;
        case 0x65:
            dst->mode = ((AfPackSectionRecord65*)src)->mode;
            break;
        }
        switch (header->kind)
        {
        case 0x64:
            dst->width = 10.0f;
            break;
        case 0x65:
            dst->width = ((AfPackSectionRecord65*)src)->width;
            break;
        }
        switch (header->kind)
        {
        case 0x64:
            ((AfPackTiming*)node->timing)[sectionIndex].start = src->start;
            ((AfPackTiming*)node->timing)[sectionIndex].end = src->end;
            break;
        case 0x65:
            ((AfPackTiming*)node->timing)[sectionIndex].start = src->start;
            ((AfPackTiming*)node->timing)[sectionIndex].end = src->end;
            break;
        }
        switch (header->kind)
        {
        case 0x64:
            memcpy(node->commands[sectionIndex], commandStreams[sectionIndex], ((AfPackSectionRecord64*)src)->commandBytes);
            break;
        case 0x65:
            memcpy(node->commands[sectionIndex], commandStreams[sectionIndex], ((AfPackSectionRecord65*)src)->commandBytes);
            break;
        }
    }
    return (RuntimeWork*)node;
}
#pragma pop

#pragma push
/* measured: func_001eeb90 nd 4 -> 0 with opt_loop_invariants on. */
#pragma opt_loop_invariants on
// FUN_001EEB90. Build the render node for a field pack: allocate the record arrays, then per entry create its vector buffers, material, ribbon geometry and atomic.
RuntimeWork* func_001eeb90(RuntimeWork* input)
{
    RuntimePack* pack;
    RuntimeRenderNode* node;
    RuntimeRibbonMaterial* material;
    RpGeometry* geometry;
    RwRGBA color;
    s32 size;
    s32 i;

    pack = (RuntimePack*)input;
    size = 0;
    size += sizeof(RuntimeRenderNode);
    size += pack->sectionCount * sizeof(RuntimeRenderEntry);
    size += pack->sectionCount * sizeof(RuntimeRenderObjectSlot);
    size += pack->sectionCount * sizeof(RuntimeResetEntry);
    size += pack->sectionCount * sizeof(RuntimeRenderVectors);
    node = RwMalloc(size, rwMEMHINTDUR_GLOBAL);
    node->entries = (RuntimeRenderEntry*)(node + 1);
    node->renderObjects = (RuntimeRenderObjectSlot*)(node->entries + pack->sectionCount);
    node->resets = (RuntimeResetEntry*)(node->renderObjects + pack->sectionCount);
    node->vectors = (RuntimeRenderVectors*)(node->resets + pack->sectionCount);
    node->flags = 0;
    node->input = input;
    node->color.r = 0xFF;
    node->color.g = 0xFF;
    node->color.b = 0xFF;
    node->color.a = 0xFE;

    i = 0;
    if (pack->sectionCount > 0)
    {
        color.r = 0xFF;
        color.g = 0xFF;
        color.b = 0xFF;
        color.a = 0xFE;
        while (i < pack->sectionCount)
        {
            func_001e9920(&node->entries[i], &pack->sections[i]);
            node->renderObjects[i].material = func_00494be0();
            material = node->entries[i].config->material;
            if ((material->flags & 1) != 0)
            {
                func_00494d50(node->renderObjects[i].material, material->texture);
            }
            node->renderObjects[i].material->color = color;
            geometry = func_001e8e80((RuntimeWork*)&node->entries[i], node->renderObjects[i].material);
            node->renderObjects[i].atomic = func_00491880();
            func_004919b0(node->renderObjects[i].atomic, geometry, 0);
            func_00492d10(node->renderObjects[i].atomic, func_004caf10());
            func_00493b60(geometry);
            func_001ed8a0(&node->entries[i], geometry);
            RpGeometryUnlock(geometry);
            i++;
        }
    }
    return (RuntimeWork*)node;
}
#pragma pop

// FUN_001EEE40. Bind render entries and initialize their runtime state.
void func_001eee40(RuntimeWork* rawWork)
{
    RuntimeRenderBinding* work;
    RuntimeResetEntry* entry;
    s32 i;
    u32 status;

    work = (RuntimeRenderBinding*)rawWork;
    for (i = 0; i < work->config->sectionCount; i++)
    {
        entry = &((RuntimeResetEntry*)work->entries)[i];
        entry->commands = work->config->commands[i];
        entry->work = &((RuntimeRenderEntry*)work->renderObjects)[i];
        effAfterResetCommand((RuntimeResetWork*)entry);
    }
    work->flags |= 1;
    for (i = 0; i < work->config->sectionCount; i++)
    {
        entry = &((RuntimeResetEntry*)work->entries)[i];
        effAfterRunCommands((RuntimeCommandWork*)entry, &status);
    }
}

// FUN_001EEF20. Initialize the active field-runtime service.
void AfPackCreateAfterEffectRenderTask(void)
{
    void* resource;

    resource = H_Cdvd_Request("effect/z0.tmx", 0);
    H_Cdvd_ReadSync(resource);
    D_007CE2D4 = RwTextureRead("effect/z0.tmx", 0);
    H_Cdvd_Destroy(resource);
    gAfPackNodeHead = NULL;
    gAfPackNodeTail = NULL;
    D_007CE2D0 = kwlnTaskInitEx(
        "after effect render", 0x104a, 1, 2, AfPackUpdateAfterEffectRenderTask, NULL, 0);
}

// FUN_001EEFC0
void AfPackListAppend(void* node)
{
    if (gAfPackNodeTail == NULL)
    {
        ((RuntimeListNode *)node)->previous = NULL;
        ((RuntimeListNode *)node)->next = NULL;
        gAfPackNodeHead = node;
        gAfPackNodeTail = node;
        return;
    }
    else
    {
        ((RuntimeListNode *)node)->previous = gAfPackNodeTail;
        ((RuntimeListNode *)node)->next = NULL;
        gAfPackNodeTail->next = node;
    }
    gAfPackNodeTail = node;
}

// FUN_001EF000
s32 AfPackIsActive(RuntimeListNode* node)
{
    RuntimeListNode* current;

    current = gAfPackNodeHead;
    while (current != NULL)
    {
        if (current == node)
        {
            break;
        }
        current = current->next;
    }
    if (current == NULL)
    {
        return 0;
    }
    return !(node->flags & 8);
}

// Update, retire, and render every active field runtime node.
// FUN_001EF060
void* AfPackUpdateAfterEffectRenderTask(KwlnTask* task)
{
    u32 active;
    RuntimeListNode* node;
    RuntimePack* work;
    void* context;
    s32 index;
    RuntimeListNode* current;

    for (node = gAfPackNodeHead; node != NULL; node = node->next)
    {
        if ((node->flags & 8) != 0)
        {
            func_001edbe0((RuntimeRenderCollection*)node);
        }
        else if ((node->flags & 2) != 0)
        {
            func_001edbe0((RuntimeRenderCollection*)node);
            node->flags &= ~2;
        }
    }

    current = gAfPackNodeHead;
    while (current != NULL)
    {
        node = current;
        current = current->next;
        active = 0;
        for (index = 0; index < node->work->sectionCount; index++)
        {
            active |= Vpad_HasEntries(&node->entries[index]);
        }

        if (active == 0)
        {
            if (gAfPackNodeHead == NULL)
            {
                K_Assert("eff_afpack.c", 0x322);
            }
            if (gAfPackNodeTail == NULL)
            {
                K_Assert("eff_afpack.c", 0x323);
            }

            if (node->next != NULL)
            {
                node->next->previous = node->previous;
            }
            if (node->previous != NULL)
            {
                node->previous->next = node->next;
            }
            if (node == gAfPackNodeTail)
            {
                gAfPackNodeTail = node->previous;
            }
            if (node == gAfPackNodeHead)
            {
                gAfPackNodeHead = node->next;
            }

            work = node->work;
            for (index = 0; index < node->work->sectionCount; index++)
            {
                func_001e9a90(&node->vertices[index]);
                FUN_004caf80(node->renderObjects[index].atomic->parent);
                func_00491a80(node->renderObjects[index].atomic);
                {
                    RuntimeRenderObjectSlot* slot = &node->renderObjects[index];
                    func_00494cc0(slot->material);
                }
            }
            RwFree(node);
            RwFree(work);
        }
    }

    context = kwlnGetMainCamera();
    RwCameraBeginUpdate(context);
    for (node = gAfPackNodeHead; node != NULL; node = node->next)
    {
        if ((node->flags & 8) != 0)
        {
            func_001edf10(node);
        }
        else if ((node->flags & 4) != 0)
        {
            func_001edf10(node);
            node->flags &= ~4;
        }
    }
    RwCameraEndUpdate(context);
    return KWLNTASK_CONTINUE;
}

// Remove and destroy every field entry owned by an object.
// FUN_001EF340
void func_001ef340(void* owner)
{
    RuntimeListNode* current;
    RuntimeListNode* node;
    RuntimePack* work;
    s32 index;

    current = gAfPackNodeHead;
    while (current != NULL)
    {
        node = current;
        current = current->next;
        if (node->work->owner == owner)
        {
            if (gAfPackNodeHead == NULL)
            {
                K_Assert("eff_afpack.c", 0x322);
            }
            if (gAfPackNodeTail == NULL)
            {
                K_Assert("eff_afpack.c", 0x323);
            }

            if (node->next != NULL)
            {
                node->next->previous = node->previous;
            }
            if (node->previous != NULL)
            {
                node->previous->next = node->next;
            }
            if (node == gAfPackNodeTail)
            {
                gAfPackNodeTail = node->previous;
            }
            if (node == gAfPackNodeHead)
            {
                gAfPackNodeHead = node->next;
            }

            work = node->work;
            for (index = 0; index < node->work->sectionCount; index++)
            {
                func_001e9a90(&node->vertices[index]);
                FUN_004caf80(node->renderObjects[index].atomic->parent);
                func_00491a80(node->renderObjects[index].atomic);
                {
                    RuntimeRenderObjectSlot* slot = &node->renderObjects[index];
                    func_00494cc0(slot->material);
                }
            }
            RwFree(node);
            RwFree(work);
        }
    }
}


/* Retail request completion and all thirteen top-level runtime states are
 * reconstructed, including the nested result and persona resource flows. */


// FUN_001EF500. Allocate and initialize the field runtime and its task hierarchy.
KwlnTask* func_001ef500(KwlnTask* parent)
{
    KwlnTask* task;
    FieldRuntimeWork* work;
    KwlnTask* child;
    struct
    {
        f32 rectangle[4];
        u8 reserved[28];
        u8 color[4];
    } layout;

    work = FIELD_RUNTIME_PRIMARY_ALLOCATOR(0xa7a0, 0x40000);
    gAfPackFieldWork = (RuntimeWork*)work;
    work->flags = 0;
    work->requestFlags = 0;
    work->completedFlags = 0;
    work->unk_003c = 0;
    work->unk_0108 = 0;
    work->unk_2a5c = 100;
    task = kwlnTaskCreateWithAutoPriority(NULL, 10, "battle result", brRootUpdateBattleResultTask,
                        brRootDestroyBattleResultTask, work);
    child = kwlnTaskInitEx("battle result draw", 0x106f, 1, 2,
                          func_001f07a0, NULL, work);
    work->task[0] = child;
    kwlnTaskAddChild(task, child);
    child = kwlnTaskInitEx("battle result draw", 0x1488, 1, 2,
                          func_001f08c0, NULL, work);
    work->task[1] = child;
    kwlnTaskAddChild(task, child);
    child = kwlnTaskInitEx("battle result draw", 0x18bf, 1, 2,
                          func_001f0900, NULL, work);
    work->task[2] = child;
    kwlnTaskAddChild(task, child);
    child = kwlnTaskInitEx("battle result draw", 0x18ab, 1, 2,
                          func_001f0940, NULL, work);
    work->task[3] = child;
    kwlnTaskAddChild(task, child);
    work->editor = NULL;
    func_001f0ad0(task, parent);
    func_00233970(work->block0390);
    func_00234820(work->block03e0);
    func_002626e0(work->block2a60);
    brPersonaInit(work->block63d0);
    func_00272330(work->block0180);
    func_00275a70(work->block63e0);
    func_00276910(work->block6a00);
    func_00276d10(work->block6a10);
    func_0021eac0(work->overlay, 0.0f);
    layout.rectangle[0] = 0.0f;
    layout.rectangle[1] = 0.0f;
    layout.rectangle[2] = 640.0f;
    layout.rectangle[3] = 448.0f;
    func_0021d8e0(work->overlay, layout.rectangle);
    layout.color[0] = 0;
    layout.color[1] = 120;
    layout.color[2] = 180;
    layout.color[3] = 255;
    func_0021d950(work->overlay, layout.color);
    if ((work->flags & 2) != 0)
    {
        work->editor = func_001f2080(work->editorWork);
        func_001f48d0(work->editor);
        work->requestFlags |= 1;
    }
    else
    {
        brRes002339d0();
        work->requestFlags |= 2;
    }
    work->state = 0;
    D_007CDF0C = 0;
    return task;
}

/* Retail request completion and all thirteen top-level runtime states are
 * reconstructed, including the nested result and persona resource flows. */
