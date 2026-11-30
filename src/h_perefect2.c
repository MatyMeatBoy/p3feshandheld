#include "h_pad.h"
#include "include_asm.h"
#include "datCalendar.h"
#include "h_maestro.h"
#include "tmx.h"
#include "Kernel/Kwln/kwlnTask.h"
#include "rw/rt2danim.h"
#include "h_cdvd.h"
#include "rw/rwcore.h"
#include "temporary.h"
#include "h_perefect2.h"
#include "uttmx.h"
#include "nmCmdList.h"
#include "Main/g_data.h"
#include "h_cutin.h"
#include "Camp/h_camp.h"
#include "h_sfd_async.h"



extern f32 sinf(f32 value);
extern f32 cosf(f32 angle);
extern void H_Maestro_00111c50(KwlnTask* hmaestroTask);
extern void* func_004aa3d0(f32 param_1);
extern void* func_004aa410(RwCamera* camera);
extern void func_004a9d80(RwV2d* param_1, RwV2d* param_2, RwV2d* param_3);
extern void* func_004a9bf0();
extern void* func_004aef60(Rt2dObject* scene);
extern void* func_004ae060(Rt2dObject* scene);
extern void* func_004ae070(Rt2dObject* scene, f32 param_2, f32 param_3);
extern void* func_004ae0c0(Rt2dObject* scene, f32 param_2, f32 param_3);
extern void* func_004ae110(Rt2dObject* scene, RwRGBAReal* color);
extern void* func_004b45b0(void* param_1, RwStream* stream);
extern void* func_004b4c70(Rt2dMaestro* maestro);
extern void* func_004b3cc0(Rt2dMaestro* maestro);
extern void* func_004b5000(Rt2dMaestro* maestro, f32 time);
extern void* func_004b5330(Rt2dMaestro* maestro);
extern void* func_004b4d60(Rt2dMaestro* maestro);
extern void* func_004c1600(RwStream* stream, u32 param_2, u32 param_3, u32 param_4);
extern void* RwStreamClose(RwStream* stream, void* param_2);
extern RwMatrix* func_004c2fc0(RwReal oneMinusCosine, RwReal sine, RwMatrix* matrix, const RwV3d* axis, RwOpCombineType combineOp);
extern RwV3d* func_004c6c20(RwV3d* pointsOut, const RwV3d* pointsIn, RwUInt32 pointCount, const RwMatrix* matrix);

/* Rt2dMaestro, partial: only the animation pointer is read here. */
struct Rt2dMaestro
{
    u8 unk_00[8];
    void* animation;    /* 0x08 */
};

/* One 0x12-byte frame record of a Maestro effect archive; type -1 ends an effect, -2 ends the table. */
typedef struct MaestroFrameRecord
{
    s8 unk_00;      /* 0x00 */
    s8 type;        /* 0x01 */
    u8 unk_02[0x10];
} MaestroFrameRecord;






extern MaestroRenderNode* DAT_007cdf3c_sda __attribute__((section(".sdata")));
extern void* uttmxUpdateCutInDrawTask(KwlnTask* task);
extern const char* H_Cdvd_ArchiveEntryName(HCdvd* cdvd, s32 entryIndex);
extern void func_00102720(const char* path, const void* archive);
extern u32 func_004a5540(void* resource);
extern void func_004a6200(void* resource, const f32* uv0, const f32* uv1, const f32* uv2, const f32* uv3);
extern void func_004ac120(void* resource, f32* output);
extern u32 func_004ac390(void* resource);
extern void func_004cde90(void* resource);
extern void func_0010ec50(KwlnTask* task);
extern const char D_005D7AE0[];
extern u32 func_0018b700(void* animation);
extern void* func_0018b6d0(s32 size);
extern void FUN_003c7b90(void);
typedef struct MaestroMarkSpriteWork
{
    s32 state;
    s32 mode;
    s32 frame;
    u32 reserved0c;
    GsTransition animation;
    MaestroBlobNode* blob;
} MaestroMarkSpriteWork;
/* 0x2a bytes. Per-effect header at the start of each effect archive file. */
typedef struct MaestroArchiveHeader
{
    u8 unk_00[8];                    /* 0x00 */
    s16 resourceCount;               /* 0x08 */
    s16 coordinate[3][4];            /* 0x0a three coordinate sets */
    u8 unk_22[8];                    /* 0x22 */
} MaestroArchiveHeader;
typedef struct MaestroPerEffectWork
{
    s32 state;                       /* +0x000 */
    s32 effectCount;                 /* +0x004 */
    u32 effectIds[3];                 /* +0x008 */
    KwlnTask* streamTask;            /* +0x014 */
    u32 reserved018;
    KwlnTask* resourceTasks[3];      /* +0x01c */
    void* streams[6];                 /* +0x028 */
    void* loadedResources[6];         /* +0x040 */
    HCdvd* cdvd[9];                  /* +0x058 */
    void* recordPointers[3];         /* +0x07c */
    MaestroArchiveHeader recordData[3]; /* +0x088 */
    u8 reserved104[2];
    s32 completionCounts[3];          /* +0x108 */
    s32 frame;                        /* +0x114 */
    u8 reserved118[0xc];
    HCdvd archive[2];                 /* +0x124 archives handed to the stream tasks */
    MaestroBlobNode* blob;            /* +0x7ec */
    u8 reserved7f0[0x44];             /* +0x7f0, retail sizeof 0x834 */
} MaestroPerEffectWork;
typedef struct MaestroCampSpriteSetupWork
{
    s32 state;                        /* +0x00 */
    void* resources[14];              /* +0x04 */
    HCdvd* archive;                   /* +0x3c */
    u32 initializeMessages;           /* +0x40 */
    struct GsTransition* ownerPool;                  /* +0x44 */
} MaestroCampSpriteSetupWork;
#include "Kernel/Kwln/kwln.h"
#include "Script/scrTraceCode.h"
#include "h_dbprt.h"
#include "h_fade.h"
#include "h_sfdply.h"
#include "rw/rwplcore.h"
/* Declarations the P4 twin bodies below need (tools/twin_cleanup.py). */
extern char sMaestroSourceName[8]; /* "uttmx.c", the file name its asserts report */
extern void func_004b6500(void);
extern void func_004aa5c0(void);
extern s32 func_004c2120(void* value);
extern void func_004b7690(void* value);
extern void func_004faec0(void* stream, s32 a, s32 b);
extern void FUN_004f1780(void* target, s32 mode);
extern void func_00191d70(void* target, void* pixels, s32 width, s32 height);
extern void* func_004fa8f0(s32 mode);
#define HSFD_TABLE(base, index) ((u8*)(base) + ((index) * 0x28))
extern void func_004aa390(f32 nearPlane);
extern void func_004a9f20(f32 x, f32 y, f32 z, f32 w);
extern void* func_004a5470(void);
extern void func_004a5dd0(void* image, const s8* c0, const s8* c1,
                          const s8* c2, const s8* c3);
extern void* func_004cc5c0(const char* path);
extern void* func_00490050(const char* path);
extern void* func_004b7760(const char* message);
extern void* RpClumpStreamRead(const char* path);
extern void* func_004b69b0(const char* path);
extern void* func_00464540(const char* path);
extern void* func_0048d960(const char* path);
extern void* func_004b79d0(u32 size, const void* source);
extern void* RwTexDictionaryStreamRead(const char* path);
extern void PS2RNA_Init(void);
extern void* func_004ac570(void);
extern void func_004ac5f0(void* image);
extern void func_004ab1b0(void* image);
extern void func_004a62e0(void* image, void* data);
extern void func_004ab6a0(void* image);
extern void func_004ac710(void* image);
extern void func_004ace70(void* image, void* quad);
extern void func_004a6600(void* image, void* quad);
extern void func_004aaa60(void);
extern void func_004aae00(f32 x, f32 y);
extern void func_004aad50(void);
extern void func_004ab200(void* image, f32 x, f32 y);
extern void func_004ab2c0(void* image, f32 x, f32 y);
extern void func_004ab410(void* image, f32 x0, f32 y0, f32 x1, f32 y1,
                          f32 x2, f32 y2);
extern void func_00110650(void* view, s32 from, s32 to);
extern void* func_0050b690(s32 arg1, u32 size, s32 arg3);
extern void func_0050b710(void* ptr);
extern void func_0051dbc0(s32 a0, void* a1, void* a2, u32 a3);
extern s32 func_0051dc70(s32 a0, s32 a1, ...);
extern s32 func_0051ddf0(s32 a0, s32 a1, ...);
#define HSFD_ENTRY_COUNT 256
#define HSFD_QUEUE_COUNT 1
#define HSFD_DECODE_SLOTS 6
typedef struct HSfdQueueSlot HSfdQueueSlot;
typedef struct HSfdAsyncEntry HSfdAsyncEntry;
typedef struct HSfdImage
{
    u32 type;
    u32 width;
    u32 height;
    u32 depth;
    u32 stride;
    u8* pixels;
    u8* palette;
} HSfdImage;
typedef struct HSfdDecodeSlot
{
    s16 state;
    s16 padding02;
    HCdvd* request;
    s16 fileIndex;
    s16 index;
    s32 queueHandle;       // 0x0C
    s32 outputHandle;      // 0x10
    s32 decodeHandle;      // 0x14
    s32 status;            // 0x18
    void* input;           // 0x1C
    u32 inputSize;         // 0x20
    void* intermediate;    // 0x24
    u32 intermediateSize;  // 0x28
    void* output;          // 0x2C
    u32 outputSize;        // 0x30
    void* resource;        // 0x34
    void* aux;             // 0x38
    void* sourceData;      // 0x3C
    void* completion;      // 0x40
} HSfdDecodeSlot;
struct HSfdQueueSlot
{
    s16 state;
    s16 padding02;
    HSfdAsyncEntry* entry;
};
struct HSfdAsyncEntry
{
    HSfdAsyncEntry* next;
    HSfdQueueSlot* queue;
    void* source;
    void* resultC;
    void* resultD;
    void* resultE;
    void* resultF;
    void* resultG;
    u8 reserved20[4];
    char name[128];
    char path[128];
    char cacheName[128];
    s32 state;
    s32 requestFlags;
    s32 kind;
    HCdvd* request;
    void* result0;
    void* result1;
    s32 byteCount;
    void* buffer;
    void* result2;
    void* result3;
    void* result4;
    s16 age;
    u16 padding1D2;
    void* result5;
    u32 padding1D8;
};
typedef struct HSfdQueueEntry
{
    HSfdAsyncEntry* next;
    HSfdQueueSlot* queue;
    u8 reserved08[0x1d0];
} HSfdQueueEntry;
static s32 sSfdFrameIndex;
static KwlnTask* sSfdPlayTask;
static HSfdQueueEntry sSfdQueueEntries[HSFD_QUEUE_COUNT];
static s32 sSfdThreadIds[HSFD_QUEUE_COUNT];
static HSfdQueueSlot sSfdQueue[HSFD_QUEUE_COUNT];
static HSfdAsyncEntry sSfdEntries[HSFD_ENTRY_COUNT];
static HSfdDecodeSlot sSfdDecodeSlots[HSFD_DECODE_SLOTS];
typedef struct HSfdCueEntry
{
    s32 active;
    s16 bank;
    s16 reserved6;
    s32 param;
} HSfdCueEntry;
static HSfdCueEntry sSfdCueTable[8];
static u8* sSfdScratch;
static u8* sSfdDecodeBuffer;
static u8* sSfdFrameBuffers[4];
static const char* const sSfdDecodePaths[] =
{
    "sound/BSE.hd", "sound/BSE.bd", "sound/BSE.sq",
    "sound/spu/comse.hd", "sound/spu/comse.bd", "sound/spu/comse.sq",
    "sound/spu/bse.hd", "sound/spu/bse.bd", "sound/spu/bse.sq"
};
typedef struct HSfdDmaDescriptor
{
    const void* src;
    void* dst;
    u32 size;
    u32 mode;
} HSfdDmaDescriptor;
static HSfdDmaDescriptor sSfdDmaDescriptor;
extern void func_0051e028(s32 outputHandle, s32 channel, s32 count, s32 value);
extern s32 func_0051df58(s32 outputHandle, s32 channel, s32 count, s32 value, ...);
extern u32 FUN_00512868(void);
extern u32 FUN_0051d5b0(u32 base, u32 stride, u32 count);
extern u64 FUN_0051da48(u32 value);
extern u64 FUN_0051da50(u64 size);
extern void func_0051db00(u32 a0, u32 a1, u32 a2, ...);
extern u32 FUN_0051d6f8(s32 size);
extern void FUN_0051deb0(u32 channel, void* handle);
extern void FUN_0051dd48(u32 channel, void* handle);
extern s32 func_0050d3f0(void);
extern s32 func_00502f60(void* threadParam);
extern s32 func_005042a0(s32 threadId, void* arg);
extern s32 FUN_0050d3a0(void);
extern void func_005030f0(s32 threadId);
static s32 sSfdResumePending;
static s32 sSfdResumeThreadId;
extern void func_004aa550(void* param1);
extern void func_004b6350(void);
extern void FUN_004b7630(void* param1);
typedef struct EeThreadStatus
{
    s32 status;
    u8 reserved4[0x2C];
} EeThreadStatus;
extern void func_00503060(s32 threadId, EeThreadStatus* status);
extern void func_005030d0(s32 threadId);
extern void* func_0057c680(void* descriptor);
extern void* func_0057d5d8(void* descriptor);
extern void func_0057e378(void* decoder, s32 mode);
extern s32 func_0057e530(void* decoder, s32* status);
extern void func_0057ee50(void* decoder);
extern s32 func_00581840(void* decoder);
extern void func_00584338(void* streamAux);
extern void func_0057db58(void* decoder);
extern void* func_004cdf30(void* raster, s32 palette);
extern void* func_004ce200(void* raster, void* mipData, s32 level);
extern void* func_004cde00(void* raster);
extern void FUN_004d5e90(void);
extern void func_004cde40(void* raster);
extern void* RwStreamOpen(s32 source, s32 mode, void* stream);
extern s32 RwStreamRead(void* stream, void* dst, u32 bytes);
extern HSfdImage* func_004cbe00(u32 width, u32 height, u32 bits);
extern void func_0010c7d0(HSfdQueueSlot* slot);
extern void func_004cbf20(HSfdImage* image);
extern void FlushCache(s32 mode);

extern void func_00117470(KwlnTask* task);



/* W419 scalar-size probe was unchanged at nd1332, object 2032/window2336. */
/* W418 rejected slot-pointer probe: nd214,obj324 -> nd145,obj204; rate 66.05% -> 71.08% (size loophole). */



/* W414: hidden-return scan found no h_maestro candidate; materializing depth in count, then initializing i before the shift, reached nd14 -> 0 (obj 168/176). */

/* Decode a version-2 TMX0 buffer into a newly created image, converting its palette and pixel data.
 * Return NULL if the header or pixel format is unsupported. Indexed TMX palettes have four- or
 * eight-bit image depth. */
/* Removing this worsens func_00111500 (nd2 -> nd4); loses func_00111580 (MATCH nd0 -> MISMATCH nd4) - measured W161. */







 
/* Retail's rotation path at 0x0508-0x0660 evaluates the sine/cosine
 * polynomials inline before the matrix calls.  Its repeated output-record
 * loads in UV, position, and color setup (0x0110-0x04d0) remain un-hoisted.
 * The extension dispatch at 0x0c54-0x1224 keeps each record direction as a
 * distinct render path: top, bottom, left, right, then node extraHeight and
 * extraWidth, each rebuilding the immediate-mode strip before returning.
 * The explicit branches below preserve those state transitions and duplicated
 * draw calls instead of folding them into one common tail.  Current output is
 * 4276/4704 bytes (90.9%); the remaining deficit is in the color path at
 * 0x07ac-0x0c54 and extension store/call layout at 0x0c54-0x1224. */
/* The following helpers are the pre-Camp Maestro immediate-mode renderer.  The
 * retail module keeps these entry points in this translation unit (the same
 * allocator/list globals are shared with the stream code above). */




// Same reconstruction pattern as func_001140d0 below: retail inlines the
// state-set calls and per-vertex doubled-alpha color loop rather than
// delegating to Maestro_SetPrimitiveStates/DrawQuad/NearReciprocal.
/* ------------------------------------------------------------------------- */
/* Pre-Camp sprite/effect task slice (retail 0x117440-0x119F10). */













/* W419 mask-then-shift color extraction probe for both 00113A30/00113D80 worsened nd434,obj808 to nd549,obj816; reverted. */
/* W420 mixed int/float parameter order: nd434,obj808/window848 (rate 0.537129) -> nd424,obj808/window848 (rate 0.524752); retained. */

// Same reconstruction pattern as func_001140d0 below.
/* W420 mixed int/float parameter order: nd434,obj808/window848 (rate 0.537129) -> nd424,obj808/window848 (rate 0.524752); retained. */

/*
 * W414 signature contract: the true EE declaration order for both helpers is
 * (f32 depth, u32 color, f32 x, f32 y, s32 width, s32 height, texture).
 * Corrected declarations/call sites across all touched files:
 *   src/h_maestro.c: func_001140d0 and func_00114af0 definitions.
 *   src/datCalendar.c: func_001140d0 extern plus six calls each in
 *       func_00188c30, func_00189230, func_00189810, func_00189df0, and
 *       func_0018a3f0; func_00114af0 extern plus two calls in h_permixefcUpdatePerEfcMixraidDrawTask.
 *   src/h_fade.c: func_001140d0 extern plus the H_Fade_Day call.
 *   src/Camp/h_camp.c: hCampMainDrawQuad7/6 alias declarations, one
 *       hCampMainDrawQuad7 call in FUN_00137300, and four hCampMainDrawQuad6
 *       calls in FUN_00139FC0.
 *   src/Main/Game/game_support_late.c: func_00114af0 extern (no call site).
 */

/* Removing this worsens FUN_00114450 (nd988 -> nd1385) - measured W161. */
/* W418 rejected color-width probes: s32 nd864,obj1680 -> nd932,obj1624; u32 -> nd948,obj1672; u16/u8 object2320 nd1708/1699; declaration/mask permutations were neutral. */

/*
 * W414 signature contract: func_00114af0 uses the true EE declaration
 * order (f32 depth, u32 color, f32 x, f32 y, s32 width, s32 height,
 * texture), matching func_001140d0 above.
 * Corrected declarations/call sites across all touched files:
 *   src/h_maestro.c: func_001140d0 and func_00114af0 definitions.
 *   src/datCalendar.c: func_001140d0 extern plus six calls each in
 *       func_00188c30, func_00189230, func_00189810, func_00189df0, and
 *       func_0018a3f0; func_00114af0 extern plus two calls in h_permixefcUpdatePerEfcMixraidDrawTask.
 *   src/h_fade.c: func_001140d0 extern plus the H_Fade_Day call.
 *   src/Camp/h_camp.c: hCampMainDrawQuad7/6 alias declarations, one
 *       hCampMainDrawQuad7 call in FUN_00137300, and four hCampMainDrawQuad6
 *       calls in FUN_00139FC0.
 *   src/Main/Game/game_support_late.c: func_00114af0 extern (no call site).
 */
/* W414: interleaving the integer color parameter between the float parameters, plus i = 0 before the absolute z load, reproduces the retail prologue and loop; nd22 -> 0 (obj 884/896). */

// Retail reconstruction: camera/state setup (0x114e70-0x114fec), vertex/color loop (0x115030-0x115164), UV/orientation staging (0x115168-0x115294), and final draw (0x1152a0-0x115300).

/* Retail 0x115350-0x1158a0 builds a four-vertex strip with inline state setup,
 * point staging, doubled-alpha channel conversion, and a final draw.  The
 * corresponding logic is reconstructed below; remaining differences are
 * compiler frame/register layout across the same retail ranges. */
/* W417 signature-order negative: one float argument leaves no float/int class ordering; alpha permutation is semantically unsafe. */
/* W419 adding explicit final 0xff masks to the extracted channels was neutral: nd877, object1232/window1376. */

/* W419 probes: direct pointer-return use, pointer-return alias, and matching sibling local order all stayed nd16,obj280/window288. */
/* W421 row classification: verify nd16, object280/window288, rate0.057143.
 * Offsets 0x34/0x38/0x3c/0x40 are move $s4,$a3 / move $s3,$a3;
 * move $s3,$t0 / move $s2,$t0; move $s2,$t1 / move $s1,$t1; and
 * move $s1,$t2 / move $s0,$t2. Offset 0x58 is move $s0,$v0 / move $s4,$v0.
 * Offsets 0x68/0x6c/0x70 are sb $s3,0x18($v0) / sb $s2,0x18($v0);
 * sb $s2,0x30($v0) / sb $s1,0x30($v0); and sb $s1,0x31($v0) / sb $s0,0x31($v0).
 * Offsets 0x78/0x7c are sh $s4,0x28($v0) / sh $s3,0x28($v0) and
 * sh $s4,0x2a($v0) / sh $s3,0x2a($v0); 0x80 is move $a0,$s0 / move $a0,$s4.
 * Offsets 0x90/0x9c/0xb8/0xc0 are lw $v1,4($s0) / lw $v1,4($s4) and
 * lw $v0,($s0) / lw $v0,($s4) at each offset; 0xd0 is move $a0,$s0 / move $a0,$s4
 * (candidate / retail): saved-register colouring from the extra u16 argument. */


// Deep reconstruction pass restored per-state HSFD_TABLE lookups to use
// work->id directly (matching retail) instead of a cached movieId local,
// removed several dead/duplicate locals (decoder, rasterTarget, redundant
// config declaration, unused state local), and typed the render-state
// function pointer table access explicitly. object_size grew toward the
// retail window as genuine logic was restored; normalized_diff moved
// slightly worse, which is expected for this class of fix.














/* W420 collateral from twin ABI reorder: nd4399,obj6732/window7296 (rate 0.653446) -> nd4404,obj6736/window7296 (rate 0.653800); retained for the twin improvement. */
#pragma push
#pragma opt_loop_invariants on
/* measured: h_perefect2UpdatePerEfect2DrawTask fnalign edit instructions 684 -> 131: opt_loop_invariants hoists the 320/224 constants of the ring-vertex loop into its preheader (opt_propagation off, opt_lifetimes on and opt_pulloutconstants off all measure worse); retained */
// FUN_00117540 NONMATCHING
void* h_perefect2UpdatePerEfect2DrawTask(KwlnTask* task)
{
    // Residual (12 edit instructions, registers only; the opcode stream is retail's): `task` (the first virtual register, live to the end) takes
    // $s3 where retail has $s4, and the short-lived row pointer CSE'd for the resource task setup takes $s4 where retail has $s3; ra_whatif finds no
    // renumbering of the counters or the rows that reaches that order (it is a push-order difference). The record pointer is written through
    // `work->recordPointers[i]` at each use (the `slot` pointer local it replaces cost 5 edits).
    // `n` is one integer reused as the readiness flag and as the ring and teardown counters: retail keeps all of them in $s2 (opt_lifetimes
    // off). Each case has its own counters (function-scope i/j/k: 58 edits; a case-1 block `n` as well: 41).

    MaestroPerEffectWork* work;
    RwRenderStateSetFunc* setState;
    char path[256];
    u32 size;
    u32 effectSize;
    u32 wasReady;
    MaestroStreamDimensions dimensions;
    MaestroArchiveHeader* header;
    MaestroFrameRecord* record;
    MaestroRuntimeResource* resource;
    RwV2d points[4];
    f32 angle0;
    f32 angle1;
    s32 n;
    s32 radius;
    s32 alpha;
    s32 age;

    work = (MaestroPerEffectWork*)task->workData;
    kwlnGetMainCamera();
    setState = &rwGlobals.device.setRenderState;
    (*setState)(rwRENDERSTATEZTESTENABLE, (void*)1);
    (*setState)(rwRENDERSTATESHADEMODE, (void*)rwSHADEMODEGOURAUD);
    (*setState)(rwRENDERSTATEZWRITEENABLE, (void*)1);
    (*setState)(rwRENDERSTATETEXTUREFILTER, (void*)rwFILTERNEAREST);
    (*setState)(rwRENDERSTATEVERTEXALPHAENABLE, (void*)1);
    (*setState)(rwRENDERSTATEDESTBLEND, (void*)rwBLENDINVSRCALPHA);
    (*setState)(rwRENDERSTATESRCBLEND, (void*)rwBLENDSRCALPHA);

    switch (work->state) {
    case 0: {
        s32 effect;
        work->effectCount = 0;
        for (effect = 0; effect < 3; effect++) {
            if (work->effectIds[effect] != 0) {
                work->effectCount++;
            }
        }
        if (work->effectCount != 0) {
            work->effectCount--;
        }
        if (datGetScenarioMode() != 0) {
            switch (work->effectCount) {
            case 0:
                if (work->effectIds[0] == 9) {
                    sprintf(path, "battle/cutin/c71_c80_L_L_1/AGS_a_%03X.tmx", work->effectIds[0]);
                } else {
                    sprintf(path, "battle/cutin/c71_c80_L_L_1/a_%03X.tmx", work->effectIds[0]);
                }
                work->cdvd[1] = H_Cdvd_Request(path, HCDVD_FILENORMAL);
                work->cdvd[0] = H_Cdvd_Request("battle/cutin/AGS_per_efc2_1.bin", HCDVD_FILEARCHIVE);
                break;
            case 1:
                if (work->effectIds[0] == 9) {
                    sprintf(path, "battle/cutin/c71_c80_L_L_1/AGS_a_%03X.tmx", work->effectIds[0]);
                } else {
                    sprintf(path, "battle/cutin/c71_c80_L_L_1/a_%03X.tmx", work->effectIds[0]);
                }
                work->cdvd[1] = H_Cdvd_Request(path, HCDVD_FILENORMAL);
                if (work->effectIds[1] == 9) {
                    sprintf(path, "battle/cutin/c71_c80_L_L_1/AGS_a_%03X.tmx", work->effectIds[1]);
                } else {
                    sprintf(path, "battle/cutin/c71_c80_L_L_1/a_%03X.tmx", work->effectIds[1]);
                }
                work->cdvd[2] = H_Cdvd_Request(path, HCDVD_FILENORMAL);
                work->cdvd[0] = H_Cdvd_Request("battle/cutin/AGS_per_efc2_2.bin", HCDVD_FILEARCHIVE);
                break;
            case 2:
                if (work->effectIds[0] == 9) {
                    sprintf(path, "battle/cutin/c71_c80_L_L_1/AGS_a_%03X.tmx", work->effectIds[0]);
                } else {
                    sprintf(path, "battle/cutin/c71_c80_L_L_1/a_%03X.tmx", work->effectIds[0]);
                }
                work->cdvd[1] = H_Cdvd_Request(path, HCDVD_FILENORMAL);
                if (work->effectIds[1] == 9) {
                    sprintf(path, "battle/cutin/c71_c80_L_L_1/AGS_a_%03X.tmx", work->effectIds[1]);
                } else {
                    sprintf(path, "battle/cutin/c71_c80_L_L_1/a_%03X.tmx", work->effectIds[1]);
                }
                work->cdvd[2] = H_Cdvd_Request(path, HCDVD_FILENORMAL);
                if (work->effectIds[2] == 9) {
                    sprintf(path, "battle/cutin/c71_c80_L_L_1/AGS_a_%03X.tmx", work->effectIds[2]);
                } else {
                    sprintf(path, "battle/cutin/c71_c80_L_L_1/a_%03X.tmx", work->effectIds[2]);
                }
                work->cdvd[3] = H_Cdvd_Request(path, HCDVD_FILENORMAL);
                work->cdvd[0] = H_Cdvd_Request("battle/cutin/AGS_per_efc2_3.bin", HCDVD_FILEARCHIVE);
                break;
            }
        } else {
            switch (work->effectCount) {
            case 0:
                sprintf(path, "battle/cutin/c71_c80_L_L_1/a_%03X.tmx", work->effectIds[0]);
                work->cdvd[1] = H_Cdvd_Request(path, HCDVD_FILENORMAL);
                work->cdvd[0] = H_Cdvd_Request("battle/cutin/per_efc2_1.bin", HCDVD_FILEARCHIVE);
                break;
            case 1:
                sprintf(path, "battle/cutin/c71_c80_L_L_1/a_%03X.tmx", work->effectIds[0]);
                work->cdvd[1] = H_Cdvd_Request(path, HCDVD_FILENORMAL);
                sprintf(path, "battle/cutin/c71_c80_L_L_1/a_%03X.tmx", work->effectIds[1]);
                work->cdvd[2] = H_Cdvd_Request(path, HCDVD_FILENORMAL);
                work->cdvd[0] = H_Cdvd_Request("battle/cutin/per_efc2_2.bin", HCDVD_FILEARCHIVE);
                break;
            case 2:
                sprintf(path, "battle/cutin/c71_c80_L_L_1/a_%03X.tmx", work->effectIds[0]);
                work->cdvd[1] = H_Cdvd_Request(path, HCDVD_FILENORMAL);
                sprintf(path, "battle/cutin/c71_c80_L_L_1/a_%03X.tmx", work->effectIds[1]);
                work->cdvd[2] = H_Cdvd_Request(path, HCDVD_FILENORMAL);
                sprintf(path, "battle/cutin/c71_c80_L_L_1/a_%03X.tmx", work->effectIds[2]);
                work->cdvd[3] = H_Cdvd_Request(path, HCDVD_FILENORMAL);
                work->cdvd[0] = H_Cdvd_Request("battle/cutin/per_efc2_3.bin", HCDVD_FILEARCHIVE);
                break;
            }
        }
        work->state = 1;
        break;
    }
    case 1: {
        s32 i;
        s32 j;
        s32 k;

        n = 1;
        for (i = 0; i < 9; i++) {
            if (work->cdvd[i] != NULL && H_Cdvd_IsFileLoaded(work->cdvd[i]) == 0) {
                n = 0;
            }
        }
        if (n != 0) {
            for (i = 0; i < work->effectCount + 1; i++) {
                memcpy(&work->recordData[i], H_Cdvd_ArchiveGetFile(work->cdvd[0], i + 1, &size), sizeof(MaestroArchiveHeader));
                header = H_Cdvd_ArchiveGetFile(work->cdvd[0], i + 1, &size);
                work->recordPointers[i] = (MaestroFrameRecord*)(header + 1);
                record = work->recordPointers[i];
                work->completionCounts[i] = 0;
                for (j = 0; j < 1000; j++) {
                    s8 type = record[j].type;
                    if (type == -2) {
                        work->completionCounts[i]--;
                        break;
                    } else if (type == -1) {
                        work->completionCounts[i]++;
                    }
                }
                work->resourceTasks[i] = uttmxCreateCutInDrawTask(task, 0x18c0, work->recordPointers[i], work->recordData[i].resourceCount);
                for (k = 0; k < 3; k++) {
                    s16 index;
                    if (k == 2) {
                        index = 1;
                    } else if (k == 0) {
                        index = 3;
                    } else {
                        index = 4;
                    }
                    func_00110620(work->resourceTasks[i], index, work->recordData[i].coordinate[0][k],
                                  work->recordData[i].coordinate[1][k], work->recordData[i].coordinate[2][k]);
                }
            }
            work->blob = func_00112420(H_Cdvd_ArchiveGetFile(work->cdvd[0], 0, &effectSize));
            if (datGetScenarioMode() != 0) {
                switch (work->effectCount) {
                case 0:
                    if (work->effectIds[0] == 9) {
                        sprintf(path, "battle/cutin/c71_c80_L_L_1/AGS_a_%03X.tmx", work->effectIds[0]);
                    } else {
                        sprintf(path, "battle/cutin/c71_c80_L_L_1/a_%03X.tmx", work->effectIds[0]);
                    }
                    work->streams[0] = func_0010c1a0(0, path, NULL, 0, NULL, NULL, 0, NULL, NULL, NULL, "battle/cutin/", 0xf6);
                    work->streams[1] = func_0010c1a0(0, "battle/cutin/c71_c80_L_L_1/back00.tmx", NULL, 0, NULL, NULL, 0, NULL, NULL, NULL, "battle/cutin/", 0xf7);
                    for (i = 0; i <= 0; i++) {
                        work->archive[i].fileMemory = H_Cdvd_ArchiveGetFile(work->cdvd[0], i + 3, &work->archive[i].fileSize);
                        func_00102720("battle/cutin/", work->archive[i].fileMemory);
                    }
                    dimensions.values[0] = 0x28;
                    dimensions.values[1] = 1;
                    dimensions.values[2] = 0xa;
                    dimensions.values[3] = 5;
                    work->streamTask = func_00111380(task, 0x18c0, dimensions, &work->archive[0]);
                    break;
                case 1:
                    if (work->effectIds[0] == 9) {
                        sprintf(path, "battle/cutin/c71_c80_L_L_1/AGS_a_%03X.tmx", work->effectIds[0]);
                    } else {
                        sprintf(path, "battle/cutin/c71_c80_L_L_1/a_%03X.tmx", work->effectIds[0]);
                    }
                    work->streams[0] = func_0010c1a0(0, path, NULL, 0, NULL, NULL, 0, NULL, NULL, NULL, "battle/cutin/", 0x10c);
                    work->streams[1] = func_0010c1a0(0, "battle/cutin/c71_c80_L_L_1/back00.tmx", NULL, 0, NULL, NULL, 0, NULL, NULL, NULL, "battle/cutin/", 0x10d);
                    if (work->effectIds[1] == 9) {
                        sprintf(path, "battle/cutin/c71_c80_L_L_1/AGS_a_%03X.tmx", work->effectIds[1]);
                    } else {
                        sprintf(path, "battle/cutin/c71_c80_L_L_1/a_%03X.tmx", work->effectIds[1]);
                    }
                    work->streams[2] = func_0010c1a0(0, path, NULL, 0, NULL, NULL, 0, NULL, NULL, NULL, "battle/cutin/", 0x113);
                    work->streams[3] = func_0010c1a0(0, "battle/cutin/c71_c80_L_L_1/back00.tmx", NULL, 0, NULL, NULL, 0, NULL, NULL, NULL, "battle/cutin/", 0x115);
                    for (i = 0; i <= 0; i++) {
                        work->archive[i].fileMemory = H_Cdvd_ArchiveGetFile(work->cdvd[0], i + 4, &work->archive[i].fileSize);
                        func_00102720("battle/cutin/", work->archive[i].fileMemory);
                    }
                    dimensions.values[0] = 0x28;
                    dimensions.values[1] = 1;
                    dimensions.values[2] = 0xb;
                    dimensions.values[3] = 5;
                    work->streamTask = func_00111380(task, 0x18c0, dimensions, &work->archive[0]);
                    break;
                case 2:
                    if (work->effectIds[0] == 9) {
                        sprintf(path, "battle/cutin/c71_c80_L_L_1/AGS_a_%03X.tmx", work->effectIds[0]);
                    } else {
                        sprintf(path, "battle/cutin/c71_c80_L_L_1/a_%03X.tmx", work->effectIds[0]);
                    }
                    work->streams[0] = func_0010c1a0(0, path, NULL, 0, NULL, NULL, 0, NULL, NULL, NULL, "battle/cutin/", 0x12b);
                    work->streams[1] = func_0010c1a0(0, "battle/cutin/c71_c80_L_L_1/back00.tmx", NULL, 0, NULL, NULL, 0, NULL, NULL, NULL, "battle/cutin/", 0x12c);
                    if (work->effectIds[1] == 9) {
                        sprintf(path, "battle/cutin/c71_c80_L_L_1/AGS_a_%03X.tmx", work->effectIds[1]);
                    } else {
                        sprintf(path, "battle/cutin/c71_c80_L_L_1/a_%03X.tmx", work->effectIds[1]);
                    }
                    work->streams[2] = func_0010c1a0(0, path, NULL, 0, NULL, NULL, 0, NULL, NULL, NULL, "battle/cutin/", 0x132);
                    work->streams[3] = func_0010c1a0(0, "battle/cutin/c71_c80_L_L_1/back00.tmx", NULL, 0, NULL, NULL, 0, NULL, NULL, NULL, "battle/cutin/", 0x133);
                    if (work->effectIds[2] == 9) {
                        sprintf(path, "battle/cutin/c71_c80_L_L_1/AGS_a_%03X.tmx", work->effectIds[2]);
                    } else {
                        sprintf(path, "battle/cutin/c71_c80_L_L_1/a_%03X.tmx", work->effectIds[2]);
                    }
                    work->streams[4] = func_0010c1a0(0, path, NULL, 0, NULL, NULL, 0, NULL, NULL, NULL, "battle/cutin/", 0x139);
                    work->streams[5] = func_0010c1a0(0, "battle/cutin/c71_c80_L_L_1/back00.tmx", NULL, 0, NULL, NULL, 0, NULL, NULL, NULL, "battle/cutin/", 0x13a);
                    for (i = 0; i <= 0; i++) {
                        work->archive[i].fileMemory = H_Cdvd_ArchiveGetFile(work->cdvd[0], i + 5, &work->archive[i].fileSize);
                        func_00102720("battle/cutin/", work->archive[i].fileMemory);
                    }
                    dimensions.values[0] = 0x28;
                    dimensions.values[1] = 2;
                    dimensions.values[2] = 0xa;
                    dimensions.values[3] = 5;
                    work->streamTask = func_00111380(task, 0x18c0, dimensions, &work->archive[0]);
                    break;
                }
            } else {
                switch (work->effectCount) {
                case 0:
                    sprintf(path, "battle/cutin/c71_c80_L_L_1/a_%03X.tmx", work->effectIds[0]);
                    work->streams[0] = func_0010c1a0(0, path, NULL, 0, NULL, NULL, 0, NULL, NULL, NULL, "battle/cutin/", 0x14d);
                    work->streams[1] = func_0010c1a0(0, "battle/cutin/c71_c80_L_L_1/back00.tmx", NULL, 0, NULL, NULL, 0, NULL, NULL, NULL, "battle/cutin/", 0x14e);
                    for (i = 0; i <= 0; i++) {
                        work->archive[i].fileMemory = H_Cdvd_ArchiveGetFile(work->cdvd[0], i + 3, &work->archive[i].fileSize);
                        func_00102720("battle/cutin/", work->archive[i].fileMemory);
                    }
                    dimensions.values[0] = 0x28;
                    dimensions.values[1] = 1;
                    dimensions.values[2] = 0xa;
                    dimensions.values[3] = 0;
                    work->streamTask = func_00111380(task, 0x18c0, dimensions, &work->archive[0]);
                    break;
                case 1:
                    sprintf(path, "battle/cutin/c71_c80_L_L_1/a_%03X.tmx", work->effectIds[0]);
                    work->streams[0] = func_0010c1a0(0, path, NULL, 0, NULL, NULL, 0, NULL, NULL, NULL, "battle/cutin/", 0x15e);
                    work->streams[1] = func_0010c1a0(0, "battle/cutin/c71_c80_L_L_1/back00.tmx", NULL, 0, NULL, NULL, 0, NULL, NULL, NULL, "battle/cutin/", 0x15f);
                    sprintf(path, "battle/cutin/c71_c80_L_L_1/a_%03X.tmx", work->effectIds[1]);
                    work->streams[2] = func_0010c1a0(0, path, NULL, 0, NULL, NULL, 0, NULL, NULL, NULL, "battle/cutin/", 0x161);
                    work->streams[3] = func_0010c1a0(0, "battle/cutin/c71_c80_L_L_1/back00.tmx", NULL, 0, NULL, NULL, 0, NULL, NULL, NULL, "battle/cutin/", 0x162);
                    for (i = 0; i <= 0; i++) {
                        work->archive[i].fileMemory = H_Cdvd_ArchiveGetFile(work->cdvd[0], i + 4, &work->archive[i].fileSize);
                        func_00102720("battle/cutin/", work->archive[i].fileMemory);
                    }
                    dimensions.values[0] = 0x28;
                    dimensions.values[1] = 1;
                    dimensions.values[2] = 0xb;
                    dimensions.values[3] = 0;
                    work->streamTask = func_00111380(task, 0x18c0, dimensions, &work->archive[0]);
                    break;
                case 2:
                    sprintf(path, "battle/cutin/c71_c80_L_L_1/a_%03X.tmx", work->effectIds[0]);
                    work->streams[0] = func_0010c1a0(0, path, NULL, 0, NULL, NULL, 0, NULL, NULL, NULL, "battle/cutin/", 0x172);
                    work->streams[1] = func_0010c1a0(0, "battle/cutin/c71_c80_L_L_1/back00.tmx", NULL, 0, NULL, NULL, 0, NULL, NULL, NULL, "battle/cutin/", 0x174);
                    sprintf(path, "battle/cutin/c71_c80_L_L_1/a_%03X.tmx", work->effectIds[1]);
                    work->streams[2] = func_0010c1a0(0, path, NULL, 0, NULL, NULL, 0, NULL, NULL, NULL, "battle/cutin/", 0x176);
                    work->streams[3] = func_0010c1a0(0, "battle/cutin/c71_c80_L_L_1/back00.tmx", NULL, 0, NULL, NULL, 0, NULL, NULL, NULL, "battle/cutin/", 0x178);
                    sprintf(path, "battle/cutin/c71_c80_L_L_1/a_%03X.tmx", work->effectIds[2]);
                    work->streams[4] = func_0010c1a0(0, path, NULL, 0, NULL, NULL, 0, NULL, NULL, NULL, "battle/cutin/", 0x17a);
                    work->streams[5] = func_0010c1a0(0, "battle/cutin/c71_c80_L_L_1/back00.tmx", NULL, 0, NULL, NULL, 0, NULL, NULL, NULL, "battle/cutin/", 0x17c);
                    for (i = 0; i <= 0; i++) {
                        work->archive[i].fileMemory = H_Cdvd_ArchiveGetFile(work->cdvd[0], i + 5, &work->archive[i].fileSize);
                        func_00102720("battle/cutin/", work->archive[i].fileMemory);
                    }
                    dimensions.values[0] = 0x28;
                    dimensions.values[1] = 2;
                    dimensions.values[2] = 0xa;
                    dimensions.values[3] = 0;
                    work->streamTask = func_00111380(task, 0x18c0, dimensions, &work->archive[0]);
                    break;
                }
            }
            work->state = 2;
        }
        break;
    }
    case 2: {
        s32 i;

        n = 1;
        if (H_Maestro_00111f30(&work->blob->state) == 0) {
            n = 0;
        }
        for (i = 0; i < 6; i++) {
            if (work->loadedResources[i] == NULL) {
                if (work->streams[i] != NULL) {
                    work->loadedResources[i] = func_0010c3a0(work->streams[i], &wasReady, NULL);
                    if (wasReady == 0) {
                        n = 0;
                    } else {
                        work->streams[i] = NULL;
                    }
                }
            }
        }
        for (i = 0; i < 3; i++) {
            if (work->resourceTasks[i] != NULL && func_001104b0(work->resourceTasks[i]) == 0) {
                n = 0;
            }
        }
        if (n != 0 && func_001114b0(work->streamTask) != 0) {
            switch (work->effectCount) {
            case 0:
                resource = work->loadedResources[0];
                resource->flags = (resource->flags & ~0xff00) | 0x3300;
                resource = work->loadedResources[1];
                resource->flags = (resource->flags & ~0xff00) | 0x3300;
                func_001105d0(work->resourceTasks[0], 0, work->loadedResources[1]);
                func_001105d0(work->resourceTasks[0], 1, work->loadedResources[0]);
                break;
            case 1:
                resource = work->loadedResources[0];
                resource->flags = (resource->flags & ~0xff00) | 0x3300;
                resource = work->loadedResources[1];
                resource->flags = (resource->flags & ~0xff00) | 0x3300;
                func_001105d0(work->resourceTasks[0], 0, work->loadedResources[1]);
                func_001105d0(work->resourceTasks[0], 1, work->loadedResources[0]);
                resource = work->loadedResources[2];
                resource->flags = (resource->flags & ~0xff00) | 0x3300;
                resource = work->loadedResources[3];
                resource->flags = (resource->flags & ~0xff00) | 0x3300;
                func_001105d0(work->resourceTasks[1], 0, work->loadedResources[3]);
                func_001105d0(work->resourceTasks[1], 1, work->loadedResources[2]);
                break;
            case 2:
                resource = work->loadedResources[0];
                resource->flags = (resource->flags & ~0xff00) | 0x3300;
                resource = work->loadedResources[1];
                resource->flags = (resource->flags & ~0xff00) | 0x3300;
                func_001105d0(work->resourceTasks[0], 0, work->loadedResources[1]);
                func_001105d0(work->resourceTasks[0], 1, work->loadedResources[0]);
                resource = work->loadedResources[2];
                resource->flags = (resource->flags & ~0xff00) | 0x3300;
                resource = work->loadedResources[3];
                resource->flags = (resource->flags & ~0xff00) | 0x3300;
                func_001105d0(work->resourceTasks[1], 0, work->loadedResources[3]);
                func_001105d0(work->resourceTasks[1], 1, work->loadedResources[2]);
                resource = work->loadedResources[4];
                resource->flags = (resource->flags & ~0xff00) | 0x3300;
                resource = work->loadedResources[5];
                resource->flags = (resource->flags & ~0xff00) | 0x3300;
                func_001105d0(work->resourceTasks[2], 0, work->loadedResources[5]);
                func_001105d0(work->resourceTasks[2], 1, work->loadedResources[4]);
                break;
            }
            work->state = 3;
        }
        break;
    }
    case 3:
        break;
    case 4:
        switch (work->effectCount) {
        case 0:
            func_001104d0(work->resourceTasks[0]);
            break;
        case 1:
            func_001104d0(work->resourceTasks[0]);
            func_001104d0(work->resourceTasks[1]);
            break;
        case 2:
            func_001104d0(work->resourceTasks[0]);
            func_001104d0(work->resourceTasks[1]);
            func_001104d0(work->resourceTasks[2]);
            break;
        }
        func_00111530(work->streamTask);
        h_perefect2CreateSMark2SprDrawTask(task, work->effectCount, work->blob);
        work->state = 5;
        break;
    case 5: {
        s32 i;
        s32 corner;

        if (work->frame >= 10) {
            age = work->frame - 10;
            if (age < 30) {
                if (age < 5) {
                    alpha = age * 255 / 5;
                } else {
                    alpha = 255;
                }
                func_00113a30(100.0f, alpha | 0x0f395600, 0.0f, 0.0f, 0x280, 0x1c0);
            } else {
                age -= 30;
                if (age > 40) {
                    return KWLNTASK_STOP;
                }
                radius = age * 360 / 10;
                for (n = 0; n < 24; n++) {
                    angle0 = (f32)(n * 400 / 24);
                    angle1 = (f32)((n + 1) * 400 / 24);
                    angle0 = (3.1415927f * angle0) / 180.0f;
                    angle1 = (3.1415927f * angle1) / 180.0f;
                    points[0].x = 1000.0f * cosf(angle0);
                    points[0].y = 1000.0f * sinf(angle0);
                    points[1].x = 1000.0f * cosf(angle1);
                    points[1].y = 1000.0f * sinf(angle1);
                    points[2].x = (f32)radius * cosf(angle0);
                    points[2].y = (f32)radius * sinf(angle0);
                    points[3].x = (f32)radius * cosf(angle1);
                    points[3].y = (f32)radius * sinf(angle1);
                    for (corner = 0; corner < 4; corner++) {
                        points[corner].x += 320.0f;
                        points[corner].y += 224.0f;
                    }
                    func_00115350(100.0f, 0x0f3956ff, points[0], points[1], points[2], points[3], 0xff, 0xff, 0xff, 0xff);
                }
            }
        }
        work->frame++;
        for (i = 0; i < 3; i++) {
            if (work->resourceTasks[i] != NULL) {
                func_00110510(work->resourceTasks[i]);
            }
        }
        if (work->frame >= work->completionCounts[0]) {
            for (n = 0; n < 3; n++) {
                if (work->resourceTasks[n] != NULL) {
                    kwlnTaskDestroyWithHierarchy(work->resourceTasks[n]);
                    work->resourceTasks[n] = NULL;
                }
            }
        }
        break;
    }
    default:
        break;
    }
    return NULL;
}
#pragma pop

// FUN_001191C0
void h_perefect2DestroyPerEfect2DrawTask(KwlnTask* task)
{
    MaestroPerEffectWork* work;
    void** entry;

    work = (MaestroPerEffectWork*)task->workData;
    if (work->archive[0].fileMemory != NULL)
    {
        H_Cdvd_CacheRemove(work->archive[0].fileMemory);
    }
    func_001124b0(work->blob);
    {
        s32 i;

        for (i = 0; i < 9; i++)
        {
            entry = (void**)&work->cdvd[i];
            if (work->cdvd[i] != NULL)
            {
                H_Cdvd_Destroy(work->cdvd[i]);
                *entry = NULL;
            }
        }
    }
    {
        s32 i;

        for (i = 0; i < 6; i++)
        {
            entry = &work->loadedResources[i];
            if (work->loadedResources[i] != NULL)
            {
                RwTextureDestroy(work->loadedResources[i]);
                *entry = NULL;
            }
        }
    }
    RwFree(work);
}
/* W318 measured: opt_loop_invariants on changes dd10 nd67->0; ddc0 nd48->0; de40 nd79->0. */
// FUN_001192B0
KwlnTask* h_perefect2CreatePerEfect2DrawTask(KwlnTask* parent, const u32* config)
{
    MaestroPerEffectWork* work;
    KwlnTask* task;

    work = (MaestroPerEffectWork*)RwCalloc(1, sizeof(MaestroPerEffectWork), 0x40000);
    if (work == NULL)
    {
        return NULL;
    }
    task = kwlnTaskCreate(parent, "H_PerEfect2Draw", 0x18bf,
                          h_perefect2UpdatePerEfect2DrawTask, h_perefect2DestroyPerEfect2DrawTask, work);
    if (task == NULL)
    {
        return NULL;
    }
    work->effectIds[0] = config[0];
    work->effectIds[1] = config[1];
    work->effectIds[2] = config[2];
    return task;
}
// FUN_00119380
u32 func_00119380(KwlnTask* task)
{
    return ((MaestroMarkSpriteWork*)task->workData)->state == 3;
}
// FUN_001193A0
void func_001193a0(KwlnTask* task)
{
    ((MaestroMarkSpriteWork*)task->workData)->state = 4;
}
// FUN_001193C0
u32 func_001193c0(KwlnTask* task)
{
    return 0x28;
}


// FUN_001193D0
void* h_perefect2UpdateSMark2SprDrawTask(KwlnTask* task)
{
    MaestroMarkSpriteWork* work;
    CampPair start;
    CampPair end;


    work = (MaestroMarkSpriteWork*)task->workData;
    switch (work->state)
    {
    case 0:
        switch (work->mode)
        {
        case 0:
            start.x = 168.0f;
            start.y = -76.0f;
            end.x = 264.0f;
            end.y = 141.0f;
            func_0018bc10(&work->animation, 0, 2, 0, start, end, 0, 0, 100.0f, 4, 8);
            break;
        case 1:
            start.x = 84.0f;
            start.y = -158.0f;
            end.x = 227.0f;
            end.y = 76.0f;
            func_0018bc10(&work->animation, 0, 2, 0, start, end, 0, 0, 100.0f, 8, 10);
            break;
        case 2:
            start.x = 168.0f;
            start.y = -76.0f;
            end.x = 264.0f;
            end.y = 141.0f;
            func_0018bc10(&work->animation, 0, 2, 0, start, end, 0, 0, 100.0f, 13, 15);
            break;
        }
        work->state = 1;
        break;

    case 1:
        if (func_0018b700(&work->animation) != 0)
        {
            GsTransition* anim = &work->animation;
            MaestroRenderNode* node = campD8MakeSprite(NULL, work->blob, 0);
            s32 elapsed;
            s32 scale;

            node->depth = anim->depth;
            node->x = anim->position.valueF[0];
            node->y = anim->position.valueF[1];
            elapsed = anim->elapsed - anim->start;
            scale = 0x34cc - (0x24cc * elapsed) / (anim->end - anim->start);
            node->xScale = scale;
            node->yScale = scale;
            node->pivotX = (scale * 0x10) / 4096;
            node->pivotY = (scale * 0x60) / 4096;
            node->angle = (f32)(elapsed * 30 / (anim->end - anim->start) - 50);
            node->alphaCutoff = 0;
            campD8SetSprite(node, true);
            campD8SubmitSprite(node);
            if (anim->end == anim->elapsed)
            {
                work->frame = 0;
                work->state = 2;
            }
        }
        break;

    case 2:
        {
            GsTransition* anim;
            MaestroRenderNode* node;
            s32 frame = ++work->frame;
            anim = &work->animation;
            node = campD8MakeSprite(NULL, work->blob, 0);
            node->depth = anim->depth;
            node->x = anim->position.valueF[0];
            node->y = anim->position.valueF[1];
            node->pivotX = 0x10;
            node->pivotY = 0x60;
            node->angle = (f32)((frame * 0x1e) / 3 - 0x14);
            node->alphaCutoff = 0;
            campD8SetSprite(node, true);
            campD8SubmitSprite(node);
        }
        if (work->frame == 3)
        {
            work->frame = 0;
            work->state = 3;
        }
        break;

    case 3:
        {
            GsTransition* anim;
            MaestroRenderNode* node;
            s32 frame = ++work->frame;
            anim = &work->animation;
            node = campD8MakeSprite(NULL, work->blob, 0);
            node->depth = anim->depth;
            node->x = anim->position.valueF[0];
            node->y = anim->position.valueF[1];
            node->pivotX = 0x10;
            node->pivotY = 0x60;
            node->angle = (f32)(10 - (frame * 10) / 3);
            node->alphaCutoff = 0;
            campD8SetSprite(node, true);
            campD8SubmitSprite(node);
        }
        if (work->frame == 2)
        {
            work->frame = 0;
            work->state = 4;
        }
        break;

    case 4:
        {
            GsTransition* anim;
            MaestroRenderNode* node;
            work->frame++;
            anim = &work->animation;
            node = campD8MakeSprite(NULL, work->blob, 0);
            node->depth = anim->depth;
            node->x = anim->position.valueF[0];
            node->y = anim->position.valueF[1];
            node->pivotX = 0x10;
            node->pivotY = 0x60;
            if (work->frame < 15) {
                node->alphaCutoff = 0;
            } else {
                node->alphaCutoff = ((work->frame - 15) * 255) / 3;
            }
            campD8SetSprite(node, true);
            campD8SubmitSprite(node);
        }
        if (work->frame == 0x12)
        {
            return KWLNTASK_STOP;
        }
        break;
    }
    return KWLNTASK_CONTINUE;
}

// FUN_00119930
void h_perefect2DestroySMark2SprDrawTask(KwlnTask* task)
{
    RwFree(task->workData);
}

/* W318 measured: opt_loop_invariants on changes e0d0 nd689->672; object1064/window1072. */
// FUN_00119960
KwlnTask* h_perefect2CreateSMark2SprDrawTask(KwlnTask* parent, s32 effectType, void* blob)
{
    MaestroMarkSpriteWork* work;
    KwlnTask* task;

    work = (MaestroMarkSpriteWork*)RwCalloc(1, 0x58, 0x40000);
    if (work == NULL)
    {
        return NULL;
    }
    task = kwlnTaskCreate(parent, "H_sMark2SprDraw", 0x18c1,
                          h_perefect2UpdateSMark2SprDrawTask, h_perefect2DestroySMark2SprDrawTask, work);
    if (task == NULL)
    {
        return NULL;
    }
    work->blob = blob;
    work->mode = effectType;
    return task;
}

// FUN_00119A20
void func_00119a20(void)
{
    s32 i = 0;
    MaestroBlobNode** table = gCampResources;

    for (; i < 14; i++)
    {
        table[i] = NULL;
    }
}

// FUN_00119A60
void* func_00119a60(s32 index)
{
    return gCampResources[index];
}

/* W318 measured: opt_loop_invariants on changes e630 nd411->330; object524/window592. */
// FUN_00119A80
void func_00119a80(s32 index, void* resource)
{
    gCampResources[index] = resource;
}


// Retail unrolls the state-0 resource-load loop (14 literal calls, not a
// runtime loop) and dispatches via switch, not if/else-if. Rewritten from
// disasm; nd 261->10. Residual: 1 addu operand-order floor + 1 hoisted
// gCampResources pointer register-bank floor in the state-3-promote loop.
#pragma push
/* Removing this loses h_perefect2UpdateCampSprSetupFileTask (MATCH nd0 -> MISMATCH nd30) - measured W161. */
#pragma opt_loop_invariants on
// FUN_00119AA0
void* h_perefect2UpdateCampSprSetupFileTask(KwlnTask* task)
{
    MaestroCampSpriteSetupWork* work;
    u32 size;
    s32 i;
    u32 ready;

    work = (MaestroCampSpriteSetupWork*)task->workData;
    switch (work->state)
    {
    case 0:
        if (H_Cdvd_IsFileLoaded(work->archive) != 0)
        {
            work->resources[0] = func_00112420(H_Cdvd_ArchiveGetFile(work->archive, 0, &size));
            work->resources[1] = func_00112420(H_Cdvd_ArchiveGetFile(work->archive, 1, &size));
            work->resources[2] = func_00112420(H_Cdvd_ArchiveGetFile(work->archive, 2, &size));
            work->resources[3] = func_00112420(H_Cdvd_ArchiveGetFile(work->archive, 3, &size));
            work->resources[4] = func_00112420(H_Cdvd_ArchiveGetFile(work->archive, 4, &size));
            work->resources[5] = func_00112420(H_Cdvd_ArchiveGetFile(work->archive, 5, &size));
            work->resources[6] = func_00112420(H_Cdvd_ArchiveGetFile(work->archive, 6, &size));
            work->resources[7] = func_00112420(H_Cdvd_ArchiveGetFile(work->archive, 7, &size));
            work->resources[8] = func_00112420(H_Cdvd_ArchiveGetFile(work->archive, 8, &size));
            work->resources[9] = func_00112420(H_Cdvd_ArchiveGetFile(work->archive, 9, &size));
            work->resources[10] = func_00112420(H_Cdvd_ArchiveGetFile(work->archive, 10, &size));
            work->resources[11] = func_00112420(H_Cdvd_ArchiveGetFile(work->archive, 11, &size));
            work->resources[12] = func_00112420(H_Cdvd_ArchiveGetFile(work->archive, 12, &size));
            work->resources[13] = func_00112420(H_Cdvd_ArchiveGetFile(work->archive, 13, &size));
            work->ownerPool = func_0018b6d0(0xc8);
            gCampTransitions = work->ownerPool;
            work->state = 1;
        }
        break;
    case 1:
        ready = true;
        for (i = 0; i < 14; i++)
        {
            if (work->resources[i] != NULL &&
                H_Maestro_00111f30((s16*)work->resources[i]) == 0)
            {
                ready = false;
            }
        }
        if (ready != 0)
        {
            {
                s32 j = 0;

                for (; j < 14; j++)
                {
                    gCampResources[j] = work->resources[j];
                }
            }
            work->state = 3;
        }
        break;
    case 2:
        if (H_Cdvd_IsFileLoaded(work->archive) != 0)
        {
            work->state = 3;
        }
        break;
    case 3:
        break;
    }
    FUN_003c7b90();
    return KWLNTASK_CONTINUE;
}
#pragma pop

// Reconstructed from the retail window. The opening is the same render-state
// prologue the sibling uttmxUpdateCutInDrawTask already carries: two indirect calls
// through the D_00960090 render-state hook, near/far plane setup, a full
// 640x448 viewport, camera bind, then the 0x4e4 flag selecting between two
// RpSkyRenderStateSet pairs. Retail then gates the whole body on work[0] == 3
// (bne $a0, 3 branches to the tail); that body is fully reconstructed here
// as an element-loop over frame commands with color processing.
// FUN_00119E00
void h_perefect2DestroyCampSprSetupFileTask(KwlnTask* task)
{
    MaestroCampSpriteSetupWork* work;
    s32 i;
    void** slot;

    work = (MaestroCampSpriteSetupWork*)task->workData;
    for (i = 0; i < 14; i++)
    {
        slot = &work->resources[i];
        if (*slot != NULL)
        {
            func_001124b0(*slot);
        }
        *slot = NULL;
    }
    if (work->archive != NULL)
    {
        H_Cdvd_Destroy(work->archive);
    }
    if (work->ownerPool != NULL)
    {
        RwFree(work->ownerPool);
        gCampTransitions = NULL;
    }
    {
        s32 j = 0;
        MaestroBlobNode** table = gCampResources;

        for (; j < 14; j++)
        {
            table[j] = NULL;
        }
    }
    RwFree(work);
    if (work->initializeMessages != 0)
    {
        FUN_003c77a0();
    }
    gCampSpriteSetupTask = NULL;
}

// Retail 0x10fbe4-0x110250 re-fetches command pointers and carries the prior
// endpoint into command-2 rectangles; preserve those conversions and spill slots.
/* W375 measured opt_loop_invariants off for uttmxUpdateCutInDrawTask: default nd2034/object3060; off nd2031/object3060; retained. */
// FUN_00119F10
KwlnTask* h_perefect2CreateCampSprSetupFileTask(KwlnTask* parent, u32 initializeMessages)
{
    MaestroCampSpriteSetupWork* work;
    KwlnTask* task;

    if (gCampSpriteSetupTask != NULL)
    {
        return NULL;
    }
    work = (MaestroCampSpriteSetupWork*)RwCalloc(1, 0x48, 0x40000);
    if (work == NULL)
    {
        return NULL;
    }
    task = kwlnTaskCreate(parent, "H_CampSprSetupFile", 0x18bf,
                          h_perefect2UpdateCampSprSetupFileTask, h_perefect2DestroyCampSprSetupFileTask, work);
    if (task == NULL)
    {
        return NULL;
    }
    gCampSpriteSetupTask = task;
    if (datGetScenarioMode() != 0)
    {
        work->archive = H_Cdvd_Request("camp/camp_all2.pak", 1);
    }
    else
    {
        work->archive = H_Cdvd_Request("camp/camp_all.pak", 1);
    }
    work->initializeMessages = initializeMessages;
    if (initializeMessages != 0)
    {
        nmMesWindowOpenCurrent((struct BmdHeader*)D_005D7AE0);
    }
    return task;
}
