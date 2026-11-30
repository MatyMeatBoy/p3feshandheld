#include "Kernel/Kwln/kwlnTask.h"
#include "include_asm.h"
#include "Kosaka/k_assert.h"
#include "Main/Battle/Cmd/bp_rush.h"
#include "Main/Battle/Panel/bp_tex.h"
#include "Main/Battle/Panel/bs_root.h"
#include "rw/rwcore.h"

typedef int (*code)(...);
void func_0025c220(void);
void FUN_0025cd30(void);
void FUN_0025cdb0(float param_1,float param_2,int param_3);
void FUN_0025ce30(float param_1,float param_2,int param_3);
int FUN_0025ceb0(int param_1);
s32 func_0021c3f0();
void FUN_0025cf00(u32 *param_1);
void FUN_0025cf20(void);
static u32* sBpDialog678;
static u32* sBpDialog36c;
extern int gBtl;






/* Recovered battle-misc support prelude */
typedef int (*code)(...);
extern BpRushWork* DAT_007ce36c;
extern const char sBpRushSourceFile[];
extern f32 FUN_0052e6d8(f32 angle);
extern f32 FUN_0052e878(f32 angle);

/* 0x14 bytes. Frame info of an atlas entry. */
typedef struct BpRushFrame
{
    u32 unk_00; // 0x00
    u32 unk_04; // 0x04
    u32 unk_08; // 0x08
    s32 width;  // 0x0c
    s32 height; // 0x10
} BpRushFrame;


static BpRushWork* sBpRush; // DAT_007ce36c


// FUN_0025CF20


void FUN_0025cf20(void)
{
    u32 flags;
    u32* dialog;
    int i;
    void* resource;
    void* image;

    if (sBpDialog36c == NULL)
    {
        K_Assert(sBpRushSourceFile, 0x32);
    }
    dialog = sBpDialog36c;
    resource = bsRootGetRushRaster();
    image = func_0021cca0(resource, 0);
    func_0021d3b0(dialog + 4, image);
    resource = func_0021cca0(resource, 1);
    for (i = 0; i < 7; i++)
    {
        func_0021d3b0(dialog + i * 0x40 + 0x44, resource);
    }
    dialog[0x204] = 0;
    dialog[0x205] = 0;
    dialog[0x206] = 0;
    flags = *dialog;
    *dialog = flags & 0xfffffffd;
    *dialog = flags & 0xfffffffd | 4;
    FUN_0025d130();
    *dialog |= 1;
}

// FUN_0025d020
void bpRushUpdate(void)
{
    BpRushWork* work;
    u32 v;

    K_ASSERT(sBpRush != NULL, 0x32);
    work = sBpRush;
    if ((~sBpRush->flags & 1) == 0) {
        v = work->spinFrame;
        work->spinFrame = v + 1;
        work->spinFrame = (int)(v + 1) % 10;
        if ((work->flags & 0x10) != 0 || (work->flags & 0x20) != 0) {
            if (0 < work->mainVisibility) {
                work->mainVisibility =
                    work->mainVisibility - 1;
            }
        } else if (work->mainVisibility < 0x10) {
            work->mainVisibility =
                work->mainVisibility + 1;
        }
        if ((work->flags & 0x40) != 0) {
            if (work->spinnerVisibility < 10) {
                work->spinnerVisibility =
                    work->spinnerVisibility + 1;
            }
        } else if (0 < work->spinnerVisibility) {
            work->spinnerVisibility =
                work->spinnerVisibility - 1;
        }
        bpRushUpdateGeometry();
    }
}

// FUN_0025D130
void bpRushUpdateGeometry(void)
{
    BpRushWork* work;
    void* texture;
    BpRushFrame* frame;
    s32 i;
    RwIm2DVertex* quad;
    f32 scaleX;
    f32 scaleY;
    f32 angleBase;
    f32 spin;
    f32 alpha;
    f32 width;
    f32 cosine;
    f32 angle;
    f32 sine;
    f32 colorValue;
    BpTexGeometry rect;
    struct {
        u8 r;
        u8 g;
        u8 b;
        u8 a;
    } color;
    if (DAT_007ce36c == (BpRushWork*)0x0) {
        K_Assert(sBpRushSourceFile, 0x32);
    }
    work = DAT_007ce36c;
    texture = bsRootGetRushRaster();
    scaleX = (f32)work->mainVisibility / 16.0f;
    scaleY = (f32)work->spinnerVisibility / 10.0f;

    frame = func_0021cca0(texture, 0);
    rect[0] = 41.0f;
    rect[1] = 379.0f;
    rect[2] = (f32)frame->width;
    rect[3] = (f32)frame->height;
    func_0021d8e0(work->mainQuad.vertices, rect);

    color.r = 0xff;
    color.g = 0xff;
    color.b = 0xff;
    colorValue = scaleX * 255.0f;
    color.a = (u8)colorValue;
    func_0021d950(work->mainQuad.vertices, &color.r);
    spin = (f32)work->spinFrame / 10.0f;
    frame = func_0021cca0(texture, 1);
    i = 0;
    angleBase = 6.2831855f * spin;
    width = scaleX * scaleY * 20.0f;
    alpha = colorValue * scaleY;
    while (i < 7) {
        quad = work->spinnerQuads[i].vertices;
        angle = angleBase + (6.2831855f * (f32)i) / 7.0f;
        cosine = width * FUN_0052e6d8(angle);
        sine = width * FUN_0052e878(angle);
        rect[0] = ((35.0f + cosine) + 6.0f) + 4.0f;
        rect[1] = ((366.0f + sine) + 13.0f) + 4.0f;
        rect[2] = (f32)frame->width;
        rect[3] = (f32)frame->height;
        func_0021d8e0(quad, rect);

        color.r = 0xff;
        color.g = 0xff;
        color.b = 0xff;
        color.a = (u8)alpha;
        func_0021d950(quad, &color.r);
        i = i + 1;
    }
}

/* measured: bpRushDraw nd 377 -> 0 with opt_propagation off (the callback table addresses stay in saved registers). */
#pragma push
#pragma opt_propagation off
// FUN_0025D470
void bpRushDraw(void)
{
    BpRushWork* rush;
    void* context;
    RwRaster* raster;
    s32 i;
    RwIm2DVertex* quadVertices;

    if (DAT_007ce36c == (BpRushWork*)0x0) {
        K_Assert(sBpRushSourceFile, 0x32);
    }
    rush = DAT_007ce36c;
    context = bsRootGetRushRaster();
    if ((~rush->flags & 1) == 0) {
        RwRenderStateSet(rwRENDERSTATETEXTUREFILTER, rwFILTERLINEAR);
        RwRenderStateSet(rwRENDERSTATECULLMODE, rwCULLMODECULLBACK);
        RwRenderStateSet(rwRENDERSTATEZWRITEENABLE, NULL);
        RwRenderStateSet(rwRENDERSTATEZTESTENABLE, NULL);
        raster = func_0021cce0(func_0021cca0(context, 1));
        RwRenderStateSet(rwRENDERSTATETEXTURERASTER, raster);
        RpSkyRenderStateSet(3, (void*)0x71801);
        RpSkyRenderStateSet(2, (void*)0x48);
        for (i = 0; i < 7; i = i + 1) {
            quadVertices = rush->spinnerQuads[i].vertices;
            RwIm2DRenderTriangle(quadVertices, 4, 0, 1, 2);
            RwIm2DRenderTriangle(quadVertices, 4, 0, 2, 3);
        }
        raster = func_0021cce0(func_0021cca0(context, 0));
        RwRenderStateSet(rwRENDERSTATETEXTURERASTER, raster);
        RpSkyRenderStateSet(3, (void*)0x717fb);
        RpSkyRenderStateSet(2, (void*)0x44);
        RwIm2DRenderTriangle(rush->mainQuad.vertices, 4, 0, 1, 2);
        RwIm2DRenderTriangle(rush->mainQuad.vertices, 4, 0, 2, 3);
    }
}
#pragma pop

// FUN_0025d6c0
void bpRushRequestHide(void)
{
    K_ASSERT(sBpRush != NULL, 0x32);
    sBpRush->flags |= 0x10;
}

// FUN_0025d710
void bpRushClearHideRequest(void)
{
    K_ASSERT(sBpRush != NULL, 0x32);
    sBpRush->flags &= 0xffffffef;
}

// FUN_0025d760
void bpRushRequestSecondaryHide(void)
{
    K_ASSERT(sBpRush != NULL, 0x32);
    sBpRush->flags |= 0x20;
}

/* Recovered battle-misc harvest: 0x0025D470-0x0025D470 */
// FUN_0025d7b0
void bpRushClearSecondaryHideRequest(void)
{
    K_ASSERT(sBpRush != NULL, 0x32);
    sBpRush->flags &= 0xffffffdf;
}

/* Recovered battle-misc harvest: 0x0025D130-0x0025D130 */
// FUN_0025d800
void bpRushShowSpinner(void)
{
    K_ASSERT(sBpRush != NULL, 0x32);
    sBpRush->flags |= 0x40;
}




/* Recovered battle-misc support prelude */








/* Recovered from the battle-misc range 0x0025BE60-0x0025CF20.
 *
 * The remaining difference is the operand order of a commutative multiply:
 * this emits `mul.s $f20, $f20, $f0` where retail has
 * `mul.s $f20, $f0, $f20`. MWCCPS2 b210 canonicalizes the source form, so no
 * arrangement of the C expression reproduces retail's order.
 */








// FUN_0025d850
void bpRushHideSpinner(void)
{
    K_ASSERT(sBpRush != NULL, 0x32);
    sBpRush->flags &= 0xffffffbf;
}
