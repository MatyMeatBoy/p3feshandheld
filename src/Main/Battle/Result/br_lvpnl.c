#include "Kernel/Kwln/kwlnTask.h"
#include "include_asm.h"
#include "rw/rwplcore.h"
#include "Kosaka/k_assert.h"

#include "Main/OpEd/op_fade_mid.h"
#include "Main/Battle/Result/br_res.h"
#include "Main/Battle/Panel/bp_tex.h"
#include "rw/rwcore.h"
#include "Main/Battle/Result/br_lvpnl.h"
#include "Main/Battle/Result/br_item.h"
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
extern f32 func_00269c80(f32 value);
extern f32 func_00269ca0(f32 value);
extern void func_00272330(void *task);
extern void func_00272380(void);
extern void func_003c7e20(s32 mode, s32 x, s32 y, u64 value, s32 a,
                           s32 b, s32 c);
extern u32 fclMisc003c9ab0(u32 resource);
extern void fclMesWindowSetUserData(u32 resource, s32 value);
extern void FUN_003c9d00(u32 resource, s32 value);
extern void func_003c9d80(u32 resource, s32 value);
extern void memcpy(void *destination, const void *source, u32 size);
extern void printf(const void *message, ...);
#define opTexW(resource, frame) \
    ((s32)sflPsel00260900((u32 *)(uintptr_t)(resource), (frame)))
typedef struct OpFadeEntry
{
    u32 drawHandle;
    u8 pad_004[0x0c];
    u8 draw[0x210];
    u8 panel18[0x100];
    u8 panel1b[0x100];
    u8 panel14[0x100];
    u8 panel14Alt[0x100];
    u8 panel15[0x100];
} OpFadeEntry;
typedef struct OpFadeWork
{
    u32 flags;
    u8 pad_004[0x0c];
    u8 list12[8][0x110];
    OpFadeEntry entries[5];
    u8 panel13[0x100];
    u8 panel15[0x100];
    u8 panel15Alt[0x100];
    u8 panel17[0x100];
    u8 list14[7][0x100];
    u32 pad_3730;
    u32 drawHandle;
    u32 pad_3738;
    u32 state;
    u32 frame;
    u8 pad_3744[0x0c];
    u8 draw[0x210];
    u8 texture1[0x100];
    u8 texture0[0x110];
    u8 texture0Alt[0x100];
} OpFadeWork;




typedef struct
{
    u32 flags;                // 0x000
    u8 pad_004[0x0c];         // 0x004
    RwIm2DVertex vertices[6][4]; // 0x010: one 4-vertex quad per entry
    s32 animationFrame;       // 0x610
    u32 animationMode;        // 0x614
} BrLvpnlWork;

enum
{
    BR_LVPNL_FLAG_ACTIVE = 1 << 0,
    BR_LVPNL_FLAG_ANIMATING = 1 << 1,
    BR_LVPNL_FLAG_VISIBLE = 1 << 2,
    BR_LVPNL_FLAG_DRAW_DISABLED = 1 << 3,
};

static BrLvpnlWork* sBrLvpnl; // gBrLvpnlWork
/* Retail helpers used by the opening/ending result state. */

#define opTexH(resource, frame) \
    ((s32)sflPsel00260920((u32 *)(uintptr_t)(resource), (frame)))
#define opTexFrame(resource, frame) \
    (sflPsel00260940((u32 *)(uintptr_t)(resource), (frame)))

#define OP_U8(base, offset) (*(u8 *)((u8 *)(base) + (offset)))
#define OP_S8(base, offset) (*(s8 *)((u8 *)(base) + (offset)))
#define OP_U16(base, offset) (*(u16 *)((u8 *)(base) + (offset)))
#define OP_S16(base, offset) (*(s16 *)((u8 *)(base) + (offset)))
#define OP_PTR(base, offset) (*(void **)((u8 *)(base) + (offset)))
#define OP_WORD(base, index) (((u32 *)(base))[index])
#define OP_ALLOC(size, flags) RwMalloc((size), (flags))
#define OP_WORK0 ((u8 *)gBrpSeqWork)
#define OP_WORK4 ((u8 *)gBrpRootWork)
#define OP_WORKC ((u8 *)gBrpPersonaWork)
#define OP_WORKD ((u8 *)gBrpParamWork)



// FUN_00275a90
void func_00275a90(void)
{
    BrLvpnlWork *work;
    void *resource;
    OP_MATCH_ASSERT(gBrLvpnlWork != NULL, 0x3b);
    work = (BrLvpnlWork *)gBrLvpnlWork;
    resource = brRes00234630(0);
    func_0021d3b0(work->vertices[0], func_0021cca0(resource, 0));
    func_0021d3b0(work->vertices[1], func_0021cca0(resource, 2));
    func_0021d3b0(work->vertices[2], func_0021cca0(resource, 1));
    func_0021d3b0(work->vertices[3], func_0021cca0(resource, 3));
    resource = func_0021cca0(resource, 0xb);
    func_0021d3b0(work->vertices[4], resource);
    func_0021e380(work->vertices[5], resource, 1);
    func_002760f0();
    work->flags |= 1;
}

// FUN_00275bc0
void func_00275bc0(void)
{
    BrLvpnlWork *work;
    u32 flags;
    OP_MATCH_ASSERT(gBrLvpnlWork != NULL, 0x3b);
    work = (BrLvpnlWork *)gBrLvpnlWork;
    flags = work->flags;
    if ((~flags & 1) != 0)
        return;
    if ((flags & 2) != 0)
    {
        switch (work->animationMode)
        {
        case 0:
            if (work->animationFrame < 0x24)
                work->animationFrame++;
            else
                work->flags &= ~2u;
            break;
        case 1:
            if (work->animationFrame < 0x21)
                work->animationFrame++;
            else
                work->flags &= ~2u;
            break;
        }
    }
    func_002760f0();
}

// FUN_00275cb0
void func_00275cb0(void)
{
    BrLvpnlWork *work;
    void *resource;
    OP_MATCH_ASSERT(gBrLvpnlWork != NULL, 0x3b);
    work = (BrLvpnlWork *)gBrLvpnlWork;
    resource = brRes00234630(0);
    if ((~work->flags & 1) != 0)
        return;
    if ((work->flags & 8) != 0)
        return;
    RwRenderStateSet(rwRENDERSTATEZWRITEENABLE, NULL);
    RwRenderStateSet(rwRENDERSTATEZTESTENABLE, NULL);
    RwRenderStateSet(rwRENDERSTATETEXTUREFILTER, rwFILTERLINEAR);
    RwRenderStateSet(rwRENDERSTATETEXTUREFILTER, rwFILTERNEAREST);
    RpSkyRenderStateSet(3, (void*)0x717fb);
    RpSkyRenderStateSet(2, (void*)0x44);
    RwRenderStateSet(rwRENDERSTATETEXTURERASTER, func_0021cce0(func_0021cca0(resource, 0xb)));
    RwIm2DRenderTriangle(work->vertices[4], 4, 0, 1, 2);
    RwIm2DRenderTriangle(work->vertices[4], 4, 0, 2, 3);
    RwIm2DRenderTriangle(work->vertices[5], 4, 0, 1, 2);
    RwIm2DRenderTriangle(work->vertices[5], 4, 0, 2, 3);
    RwRenderStateSet(rwRENDERSTATETEXTUREFILTER, rwFILTERLINEAR);
    RpSkyRenderStateSet(3, (void*)0x717fb);
    RpSkyRenderStateSet(2, (void*)0x44);
    RwRenderStateSet(rwRENDERSTATETEXTURERASTER, func_0021cce0(func_0021cca0(resource, 0)));
    RwIm2DRenderTriangle(work->vertices[0], 4, 0, 1, 2);
    RwIm2DRenderTriangle(work->vertices[0], 4, 0, 2, 3);
    RpSkyRenderStateSet(3, (void*)0x71801);
    RpSkyRenderStateSet(2, (void*)0x48);
    RwRenderStateSet(rwRENDERSTATETEXTURERASTER, func_0021cce0(func_0021cca0(resource, 2)));
    RwIm2DRenderTriangle(work->vertices[1], 4, 0, 1, 2);
    RwIm2DRenderTriangle(work->vertices[1], 4, 0, 2, 3);
    RwRenderStateSet(rwRENDERSTATETEXTUREFILTER, rwFILTERLINEAR);
    RpSkyRenderStateSet(3, (void*)0x717fb);
    RpSkyRenderStateSet(2, (void*)0x44);
    RwRenderStateSet(rwRENDERSTATETEXTURERASTER, func_0021cce0(func_0021cca0(resource, 1)));
    RwIm2DRenderTriangle(work->vertices[2], 4, 0, 1, 2);
    RwIm2DRenderTriangle(work->vertices[2], 4, 0, 2, 3);
    RpSkyRenderStateSet(3, (void*)0x71801);
    RpSkyRenderStateSet(2, (void*)0x48);
    RwRenderStateSet(rwRENDERSTATETEXTURERASTER, func_0021cce0(func_0021cca0(resource, 3)));
    RwIm2DRenderTriangle(work->vertices[3], 4, 0, 1, 2);
    RwIm2DRenderTriangle(work->vertices[3], 4, 0, 2, 3);
}




















/* The level-up panel layout: the four sliding frames, the title strip and its mirrored half, with the fade ladders of the two animation modes. */
// FUN_002760F0
void func_002760f0(void)
{
    BrLvpnlWork* work;
    void* resource;
    BpTexFrameData* frame;
    BpTexGeometry rect;
    u8 color[4];
    f32 alpha;
    f32 slide;
    s32 timer;

    /* Retail reads the caller's $f21 for `slide` where no arm assigns it (the second animation mode, the visible and idle states). */
    OP_MATCH_ASSERT(sBrLvpnl != NULL, 0x3b);
    work = sBrLvpnl;
    resource = brRes00234630(0);
    if ((work->flags & BR_LVPNL_FLAG_ANIMATING) != 0) {
        switch (work->animationMode) {
        case 0:
            timer = work->animationFrame;
            if (timer < 0) {
                alpha = 0.0f;
                slide = 0.0f;
            } else if (timer < 6) {
                alpha = (f32)timer / 6.0f;
                slide = 100.0f * (1.0f - alpha);
            } else {
                alpha = 1.0f;
                slide = 0.0f;
            }
            break;
        case 1:
            alpha = 1.0f;
            break;
        }
    } else if ((work->flags & BR_LVPNL_FLAG_VISIBLE) != 0) {
        alpha = 1.0f;
    } else {
        alpha = 0.0f;
    }
    frame = func_0021cca0(resource, 0);
    rect[0] = 128.0f + slide;
    rect[1] = 0.0f;
    rect[2] = (f32)frame->width;
    rect[3] = (f32)frame->height;
    func_0021d8e0(work->vertices[0], rect);
    color[0] = 0xff;
    color[1] = 0xff;
    color[2] = 0xff;
    color[3] = (u8)(255.0f * alpha);
    func_0021d950(work->vertices[0], color);

    frame = func_0021cca0(resource, 1);
    rect[0] = (f32)0x167 + slide;
    rect[1] = 0.0f;
    rect[2] = (f32)frame->width;
    rect[3] = (f32)frame->height;
    func_0021d8e0(work->vertices[2], rect);
    color[0] = 0xff;
    color[1] = 0xff;
    color[2] = 0xff;
    color[3] = (u8)(255.0f * alpha);
    func_0021d950(work->vertices[2], color);

    if ((work->flags & BR_LVPNL_FLAG_ANIMATING) != 0) {
        switch (work->animationMode) {
        case 0:
            timer = work->animationFrame;
            if (timer < 3) {
                alpha = 0.0f;
            } else if (timer < 6) {
                alpha = (f32)(timer - 3) / 3.0f;
            } else if (timer < 6) {
                alpha = 1.0f;
            } else if (timer < 0x24) {
                alpha = 1.0f - (f32)(timer - 6) / 30.0f;
            } else {
                alpha = 0.0f;
            }
            break;
        case 1:
            timer = work->animationFrame;
            if (timer < 0) {
                alpha = 0.0f;
            } else if (timer < 3) {
                alpha = (f32)timer / 3.0f;
            } else if (timer < 3) {
                alpha = 1.0f;
            } else if (timer < 0x21) {
                alpha = 1.0f - (f32)(timer - 3) / 30.0f;
            } else {
                alpha = 0.0f;
            }
            break;
        }
    } else {
        alpha = 0.0f;
    }
    frame = func_0021cca0(resource, 2);
    rect[0] = 128.0f;
    rect[1] = 0.0f;
    rect[2] = (f32)frame->width;
    rect[3] = (f32)frame->height;
    func_0021d8e0(work->vertices[1], rect);
    color[0] = 0xff;
    color[1] = 0xff;
    color[2] = 0xff;
    color[3] = (u8)(255.0f * alpha);
    func_0021d950(work->vertices[1], color);

    frame = func_0021cca0(resource, 3);
    rect[0] = (f32)0x167;
    rect[1] = 0.0f;
    rect[2] = (f32)frame->width;
    rect[3] = (f32)frame->height;
    func_0021d8e0(work->vertices[3], rect);
    color[0] = 0xff;
    color[1] = 0xff;
    color[2] = 0xff;
    color[3] = (u8)(255.0f * alpha);
    func_0021d950(work->vertices[3], color);

    frame = func_0021cca0(resource, 0xb);
    rect[0] = 0.0f;
    rect[1] = 0.0f;
    rect[2] = (f32)frame->width;
    rect[3] = (f32)frame->height;
    func_0021d8e0(work->vertices[4], rect);
    rect[0] = (f32)frame->width;
    rect[1] = 0.0f;
    rect[2] = (f32)0x28a;
    rect[3] = (f32)frame->height;
    func_0021d8e0(work->vertices[5], rect);
    color[0] = 0xff;
    color[1] = 0xff;
    color[2] = 0xff;
    color[3] = 0xff;
    func_0021d950(work->vertices[4], color);
    color[0] = 0xff;
    color[1] = 0xff;
    color[2] = 0xff;
    color[3] = 0xff;
    func_0021d950(work->vertices[5], color);
}

// FUN_002767e0
void brLvpnlStartEntranceAnimation(void)
{
    BrLvpnlWork* work;

    K_ASSERT(sBrLvpnl != NULL, 0x3b);
    work = sBrLvpnl;
    if (work->flags & BR_LVPNL_FLAG_VISIBLE) {
        work->animationMode = 1;
        work->animationFrame = 0;
        work->flags |= BR_LVPNL_FLAG_ANIMATING;
    } else {
        work->animationMode = 0;
        work->animationFrame = 0;
        work->flags |= BR_LVPNL_FLAG_ANIMATING;
        work->flags |= BR_LVPNL_FLAG_VISIBLE;
    }
}

// FUN_00276870
void brLvpnlDisableDrawing(void)
{
    K_ASSERT(sBrLvpnl != NULL, 0x3b);
    sBrLvpnl->flags |= BR_LVPNL_FLAG_DRAW_DISABLED;
}

// FUN_002768c0
void brLvpnlEnableDrawing(void)
{
    K_ASSERT(sBrLvpnl != NULL, 0x3b);
    sBrLvpnl->flags &= ~BR_LVPNL_FLAG_DRAW_DISABLED;
}

// FUN_00276910
void func_00276910(u32 *work)
{
    *work = 0;
    gBrpPersonaWork = work;
}

// FUN_00276920
void func_00276920(void)
{
    gBrpPersonaWork = NULL;
}













