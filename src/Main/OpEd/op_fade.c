#include "Main/OpEd/op_fade.h"
#include "Kernel/Kwln/kwln.h"
#include "Kosaka/k_assert.h"
#include "rw/rwplcore.h"
#include "Main/Battle/Panel/bp_tex.h"
#include "Main/Battle/Result/br_item.h"




typedef void (*OpFadeSetRenderState)(u32 state, u32 value);
typedef void (*OpFadeRenderQuad)(void* quad, u32 layer, u32 group, u32 pass, u32 blend);

extern f32 func_00269c80(f32 value);
extern f32 func_00269ca0(f32 value);
extern f32 func_0052ea18(f32 y, f32 x);
extern f32 sqrtf(f32 value);



#include "Kernel/Kwln/kwlnTask.h"
#include "Main/Battle/Data/datPersona.h"
#include "Main/g_data.h"
extern void func_0024b8a0(void);
extern void func_0024a7f0(void);
extern void func_0024abd0(void);
extern void func_0024ab10(s16);
extern void func_0024a870(void);
extern void func_0024ac90(void);
extern void func_0024adf0(void);
extern u32 func_0024b9e0(void);
extern u32 func_0024ac40(void);
extern void func_002796b0(void);
extern u32 func_00279700(void);
extern u32 func_002797a0(void);
extern void func_002797f0(void);
extern void func_00279890(u32 mode, u32 page);
extern u32 func_00276cc0(void);
extern void brLvpnlDisableDrawing(void);
extern void brLvpnlEnableDrawing(void);
extern void func_003c7990(s32);
extern void nmMesWindowCloseCurrent(s32);
extern void FUN_00176100(DatPersonaWork*, u8*);
extern void FUN_00175ce0(DatPersonaWork*, u8*);
extern u16 func_001fb560(s16);
extern u32 FUN_00171110(s16, s32);
extern void func_001828d0(s16, void*);
extern void func_001fb4b0(u8*, s32, s32, u8, u8*, u8*);
extern u8* FUN_00275050(s32);
extern s32 func_00274f00(void);
extern u32 func_002741f0(void);
extern void printf(u32 format, ...);
extern void sprintf(void*, ...);
extern u8* FUN_003d5c90(void);
extern u8 FUN_0016c470(s32);
void brpSeq00273980(void);
void brpSeq00273c00(void);
void brpSeq00273c70(void);
void func_00273800(void);
void func_00273a10(void);
void func_00273b30(void);
void func_00273d50(void);
void func_00273e90(void);
void func_00274030(void);
void func_00274100(void);
u32 func_002741f0(void);
void func_002743a0(void);
void func_002743e0(void*, s32*);
void func_00274590(void);
void func_00274c00(void);
u32 func_00274d40(void);
u32 func_00274d90(void);
u32 func_00274e10(void);
s32 func_00274e90(void);
#include "Main/OpEd/op_fade_mid.h"
#include "Main/Battle/Result/br_res.h"
typedef int (*code)(...);
#define OP_MATCH_ASSERT(condition, line) \
    do {                                 \
        if (!(condition)) {              \
            K_Assert(__FILE__, (line));  \
        }                                \
    } while (0)
extern void func_0010a370(s32 channel, const char *message);
extern u32 func_001fc230(void *persona);
extern f32 sinf(f32 angle);
extern void func_00272330(void *task);
extern void func_003c7e20(s32 mode, s32 x, s32 y, u64 value, s32 a,
                           s32 b, s32 c);
extern u32 fclMisc003c9ab0(u32 resource);
extern void fclMesWindowSetUserData(u32 resource, s32 value);
extern void FUN_003c9d00(u32 resource, s32 value);
extern void func_003c9d80(u32 resource, s32 value);
extern void memcpy(void *destination, const void *source, u32 size);
#define opTexW(resource, frame) \
    ((s32)sflPsel00260900((u32 *)(uintptr_t)(resource), (frame)))
#define opTexH(resource, frame) \
    ((s32)sflPsel00260920((u32 *)(uintptr_t)(resource), (frame)))
#define opTexFrame(resource, frame) \
    (sflPsel00260940((u32 *)(uintptr_t)(resource), (frame)))






// FUN_00271D70
void func_00271d70(void)
{
    K_ASSERT(gOpFadeWork != NULL, 31);
    gOpFadeWork = NULL;
}

// FUN_00271DB0
void func_00271db0(void)
{
    OpFadeWork* work;

    K_ASSERT(gOpFadeWork != NULL, 31);
    work = gOpFadeWork;

    work->timer = 0;
    work->state = OPFADE_STATE_IN;
    work->flags |= 1;
}

// FUN_00271E10
void func_00271e10(void)
{
    OpFadeWork* work;

    K_ASSERT(gOpFadeWork != NULL, 31);
    work = gOpFadeWork;

    work->timer = 0;
    work->state = OPFADE_STATE_OUT;
    work->flags |= 1;
}

// FUN_00271E70
u32 func_00271e70(void)
{
    K_ASSERT(gOpFadeWork != NULL, 31);
    return gOpFadeWork->flags & 1;
}

// FUN_00271EC0
void func_00271ec0(void)
{
    OpFadeWork* work;
    f32 alphaScale;
    f32 ratio;
    u8 color[4];

    K_ASSERT(gOpFadeWork != NULL, 31);
    work = gOpFadeWork;
    if ((s32)work->timer < (s32)work->duration)
    {
        work->timer++;
    }
    else
    {
        work->flags &= ~1u;
    }

    switch (work->state)
    {
        case OPFADE_STATE_START:
            alphaScale = 0.0f;
            break;
        case OPFADE_STATE_IN:
            alphaScale = work->duration
                ? (f32)(s32)work->timer / (f32)(s32)work->duration
                : 1.0f;
            break;
        case OPFADE_STATE_OUT:
            if (work->duration != 0)
            {
                ratio = (f32)(s32)work->timer / (f32)(s32)work->duration;
            }
            else
            {
                ratio = 1.0f;
            }
            alphaScale = 1.0f - ratio;
            break;
    }

    color[0] = work->color.r;
    color[1] = work->color.g;
    color[2] = work->color.b;
    color[3] = (u8)((f32)work->color.a * alphaScale);
    func_0021d950(&work->vertices[0], color);
}

// FUN_002720C0
void func_002720c0(void)
{
    OpFadeWork* work;

    K_ASSERT(gOpFadeWork != NULL, 31);
    work = gOpFadeWork;
    RwRenderStateSet(8, 0);
    RwRenderStateSet(6, 0);
    RwRenderStateSet(9, 2);
    RpSkyRenderStateSet(3, (void*)0x717fb);
    RpSkyRenderStateSet(2, (void*)0x44);
    RwRenderStateSet(1, 0);
    RwIm2DRenderTriangle(&work->vertices[0], 4, 0, 1, 2);
    RwIm2DRenderTriangle(&work->vertices[0], 4, 0, 2, 3);
}

// FUN_002721d0
void opFadeStart(u32 duration)
{
    OpFadeWork* work;

    K_ASSERT(gOpFadeWork != NULL, 31);
    work = gOpFadeWork;

    work->state = OPFADE_STATE_START;
    work->duration = duration;
}

// FUN_00272220
void opFadeSetColor(const RwRGBA* color)
{
    OpFadeWork* work;

    K_ASSERT(gOpFadeWork != NULL, 31);
    work = gOpFadeWork;

    work->color = *color;
}

// FUN_00272290
void opFadeIn()
{
    OpFadeWork* work;

    K_ASSERT(gOpFadeWork != NULL, 31);
    work = gOpFadeWork;

    work->state = OPFADE_STATE_IN;
    work->timer = work->duration;
}

// FUN_002722e0
void opFadeOut()
{
    OpFadeWork* work;

    K_ASSERT(gOpFadeWork != NULL, 31);
    work = gOpFadeWork;

    work->state = OPFADE_STATE_OUT;
    work->timer = work->duration;
}

extern void func_00276a80(void);
extern void func_00276b10(void);
extern void func_002798f0(void);
#define brpSeqBytes() work
#define brpSeqU32(offset) (*(u32*)(work + (offset)))
#define brpSeqS32(offset) (*(s32*)(work + (offset)))
#define brpSeqU16(offset) (*(u16*)(work + (offset)))
#define brpSeqS16(offset) (*(s16*)(work + (offset)))
#define brpSeqU8(offset) (*(u8*)(work + (offset)))
#define brpSeqPutU32(offset, value) (*(u32*)(work + (offset)) = (value))
#define brpSeqPutU16(offset, value) (*(u16*)(work + (offset)) = (value))
#define brpSeqPutU8(offset, value) (*(u8*)(work + (offset)) = (value))
/* SocialBig W419 negatives: named equal=slot==last probe (without scoped slot/last locals) was nd2332/3912B, 93 worse than the retained scoped shape nd2239/3912B; removing last and re-reading brpSeqU32(0x2c) regressed nd2460/3924B. */
#undef brpSeqBytes
#undef brpSeqU32
#undef brpSeqS32
#undef brpSeqU16
#undef brpSeqS16
#undef brpSeqU8
#undef brpSeqPutU32
#undef brpSeqPutU16
#undef brpSeqPutU8
/* Removing this loses FUN_002741f0 (MATCH nd0 -> MISMATCH nd51) - measured W161. */
#pragma opt_loop_invariants reset

/* W418 cast probe: (u32)randomValue reduced nd689/1644B (0.4191) to nd688/1644B (0.4185); declaration move stayed nd689/1644B. */
/* SocialA W417 negative: moving rankMap after skillCount was byte-identical (nd 689, object 1644/1648); retained source order. */
/* Removing this loses func_00274c00 (MATCH nd0 -> MISMATCH nd8) - measured W161. */
#pragma optimization_level 2

/* Retail helpers used by the opening/ending result state. */



