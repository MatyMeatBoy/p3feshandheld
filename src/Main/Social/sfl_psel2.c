#include "Kernel/Kwln/kwlnTask.h"
#include "include_asm.h"
#include "Kosaka/k_assert.h"
#include "Main/Battle/Data/datPersona.h"
#include "Main/Social/sfl_psel.h"
#include "Main/Social/sfl_res.h"
#include "Main/Battle/Panel/bp_tex.h"
#include "Main/Battle/Panel/bp_panelWork.h"
#include "rw/rwcore.h"
#include "sce/eestruct.h"
#include "Main/Social/sfl_psel2.h"




/* Work area of the persona-change panels (gSflPsel2Work). */
typedef struct SflPselPanelWork
{
    u32 flags;              // 0x000
    u32 mode;               // 0x004
    s32 frame;              // 0x008. Frames since the panels opened
    u8  unk_00c[4];         // 0x00c
    BcmPanelSlot slots[8];  // 0x010. Eight 0x100-byte render records
    BcmPanelSlot ninth;     // 0x810. The final triangular overlay.
} SflPselPanelWork;
void sflPselDrawFrame();
extern void func_0021d8e0(void* destination, const f32* rect);
extern void func_0021d950(void* destination, const u8* color);
extern void nmMesWindowCloseCurrent(s32 mode);
extern u32 func_003c78d0(void);
extern void func_003c7990(s32 mode);
extern void sprintf(char* destination, const char* format, ...);
extern s32 func_00524388(const char* text);




static inline void sflPselSetAlpha(void* object, u8 alpha)
{
    u8 color[4];

    color[0] = 0xff;
    color[1] = 0xff;
    color[2] = 0xff;
    color[3] = alpha;
    func_0021d950(object, color);
}

static void sflPselDraw(void* object)
{
    RwIm2DRenderTriangle(object, 4, 0, 1, 2);
    RwIm2DRenderTriangle(object, 4, 0, 2, 3);
}






// FUN_00260a10
void sflPsel00260a10(void)
{
    K_ASSERT(gSflPsel2Work != NULL, 0x57);
    gSflPsel2Work = NULL;
}

// FUN_00260a50
void sflPsel00260a50(void)
{
    SflPselPanelWork* work;
    void* texture;
    void* frame;
    f32 timer;

    K_ASSERT(gSflPsel2Work != NULL, 0x57);
    work = (SflPselPanelWork*)gSflPsel2Work;
    texture = sflResGetPersonaChangeSprite();
    frame = func_0021cca0(texture, 0x34);
    func_0021d3b0(&work->slots[4], frame);
    timer = func_0021ea00(0x1e);
    func_0021eac0(&work->slots[4], timer);
    frame = func_0021cca0(texture, 0x35);
    func_0021d3b0(&work->slots[5], frame);
    timer = func_0021ea00(0x1e);
    func_0021eac0(&work->slots[5], timer);
    frame = func_0021cca0(texture, 0x36);
    func_0021d3b0(&work->slots[6], frame);
    timer = func_0021ea00(0x1e);
    func_0021eac0(&work->slots[6], timer);
    frame = func_0021cca0(texture, 0x3a);
    func_0021d3b0(&work->slots[7], frame);
    timer = func_0021ea00(0x32);
    func_0021eac0(&work->slots[7], timer);
    timer = func_0021ea00(0x32);
    /* Initialize the three overlay vertices to the same depth. */
    work->ninth.vertices[0].u.els.scrVertex.z = timer;
    work->ninth.vertices[1].u.els.scrVertex.z = timer;
    work->ninth.vertices[2].u.els.scrVertex.z = timer;
    sflPsel00260c20();
    sflPselDrawFrame();
    work->flags |= 1;
}


// Reconstructed the complete retail animation path, including all quad states.
// The original source omitted dynamic frame branches and contiguous color writes.
// Restoring these stores increases the instruction window while preserving logic.
// Remaining differences are primarily MWCC register allocation and scheduling.
// This function remains NONMATCHING until those code-generation details converge.
// FUN_00260bd0
void sflPsel00260bd0(void)
{
    K_ASSERT(gSflPsel2Work != NULL, 0x57);
    *gSflPsel2Work &= 0xfffffffe;
}

// FUN_00260c20
void sflPsel00260c20(void)
{
    u32* work;

    K_ASSERT(gSflPsel2Work != NULL, 0x57);
    work = gSflPsel2Work;
    work[2] = 0;
    work[1] = 0;
    *work |= 2;
}

// FUN_00260c70
void sflPsel00260c70(void)
{
    u32* work;

    K_ASSERT(gSflPsel2Work != NULL, 0x57);
    work = gSflPsel2Work;
    work[2] = 0;
    work[1] = 1;
    *work |= 2;
}

// FUN_00260cd0
u32 sflPsel00260cd0(void)
{
    K_ASSERT(gSflPsel2Work != NULL, 0x57);
    return *gSflPsel2Work & 2;
}

// FUN_00260D20
void sflPselAdvanceOpenFrames(void)
{
    u32* work;

    K_ASSERT(gSflPsel2Work != NULL, 0x57);
    work = gSflPsel2Work;
    if (((~*work) & 1) != 0)
        return;

    switch (work[1])
    {
    case 0:
        if ((s32)work[2] < 10)
            work[2] += 1;
        else
            *work &= ~2u;
        break;
    case 1:
        if ((s32)work[2] < 10)
            work[2] += 1;
        else
            *work &= ~2u;
        break;
    }
    sflPselDrawFrame();
}

// FUN_00260E00
void sflPselDrawScreen(void)
{
    SflPselPanelWork* work;
    void* sprites;
    RwRaster* raster;

    K_ASSERT(gSflPsel2Work != NULL, 0x57);
    work = (SflPselPanelWork*)gSflPsel2Work;
    if ((~work->flags & 1) != 0) {
        return;
    }
    sprites = sflResGetPersonaChangeSprite();
    RwRenderStateSet(rwRENDERSTATETEXTUREFILTER, rwFILTERLINEAR);
    RwRenderStateSet(rwRENDERSTATECULLMODE, rwCULLMODECULLBACK);
    RwRenderStateSet(rwRENDERSTATEZWRITEENABLE, TRUE);
    RwRenderStateSet(rwRENDERSTATEZTESTENABLE, NULL);
    RpSkyRenderStateSet(rpSKYRENDERSTATEATEST_1, (void*)SCE_GS_SET_TEST(1, 5, 127, 1, 0, 0, 1, 3));
    RpSkyRenderStateSet(rpSKYRENDERSTATEALPHA_1, (void*)SCE_GS_SET_ALPHA(0, 1, 0, 1, 0));
    RwRenderStateSet(rwRENDERSTATETEXTURERASTER, NULL);
    RwIm2DRenderTriangle(work->slots[3].vertices, 4, 0, 1, 2);
    RwIm2DRenderTriangle(work->slots[3].vertices, 4, 0, 2, 3);
    RwRenderStateSet(rwRENDERSTATECULLMODE, rwCULLMODECULLBACK);
    RwRenderStateSet(rwRENDERSTATEZWRITEENABLE, TRUE);
    RwRenderStateSet(rwRENDERSTATEZTESTENABLE, NULL);
    RpSkyRenderStateSet(rpSKYRENDERSTATEATEST_1, (void*)SCE_GS_SET_TEST(1, 5, 127, 1, 0, 0, 1, 3));
    RpSkyRenderStateSet(rpSKYRENDERSTATEALPHA_1, (void*)SCE_GS_SET_ALPHA(0, 1, 0, 1, 0));
    RwRenderStateSet(rwRENDERSTATETEXTURERASTER, NULL);
    RwIm2DRenderTriangle(work->slots[0].vertices, 4, 0, 1, 2);
    RwIm2DRenderTriangle(work->slots[0].vertices, 4, 0, 2, 3);
    RwRenderStateSet(rwRENDERSTATEZWRITEENABLE, NULL);
    RwRenderStateSet(rwRENDERSTATEZTESTENABLE, TRUE);
    raster = func_0021cce0(func_0021cca0(sprites, 0x3a));
    RwRenderStateSet(rwRENDERSTATETEXTURERASTER, raster);
    RwIm2DRenderTriangle(work->slots[7].vertices, 4, 0, 1, 2);
    RwIm2DRenderTriangle(work->slots[7].vertices, 4, 0, 2, 3);
    RwRenderStateSet(rwRENDERSTATETEXTURERASTER, NULL);
    RwIm2DRenderTriangle(work->ninth.vertices, 4, 0, 1, 2);
    RwRenderStateSet(rwRENDERSTATEZWRITEENABLE, TRUE);
    RwRenderStateSet(rwRENDERSTATEZTESTENABLE, TRUE);
    RpSkyRenderStateSet(rpSKYRENDERSTATEATEST_1, (void*)SCE_GS_SET_TEST(1, 5, 127, 1, 0, 0, 1, 3));
    RpSkyRenderStateSet(rpSKYRENDERSTATEALPHA_1, (void*)SCE_GS_SET_ALPHA(0, 1, 0, 1, 0));
    RwRenderStateSet(rwRENDERSTATEZTESTENABLE, TRUE);
    RwRenderStateSet(rwRENDERSTATEZTESTENABLE, TRUE);
    RwRenderStateSet(rwRENDERSTATEZWRITEENABLE, TRUE);
    RwRenderStateSet(rwRENDERSTATETEXTURERASTER, NULL);
    RwIm2DRenderTriangle(work->slots[2].vertices, 4, 0, 1, 2);
    RwIm2DRenderTriangle(work->slots[2].vertices, 4, 0, 2, 3);
    /* The mode selects whether panel 1 is depth-tested. */
    switch (work->mode) {
    case 0: {
        RwRenderStateSet(rwRENDERSTATEZTESTENABLE, TRUE);
        RwRenderStateSet(rwRENDERSTATEZWRITEENABLE, TRUE);
        RwRenderStateSet(rwRENDERSTATETEXTURERASTER, NULL);
        RwIm2DRenderTriangle(work->slots[1].vertices, 4, 0, 1, 2);
        RwIm2DRenderTriangle(work->slots[1].vertices, 4, 0, 2, 3);
        break;
    }
    case 1: {
        RwRenderStateSet(rwRENDERSTATEZTESTENABLE, NULL);
        RwRenderStateSet(rwRENDERSTATEZWRITEENABLE, TRUE);
        RwRenderStateSet(rwRENDERSTATETEXTURERASTER, NULL);
        RwIm2DRenderTriangle(work->slots[1].vertices, 4, 0, 1, 2);
        RwIm2DRenderTriangle(work->slots[1].vertices, 4, 0, 2, 3);
        break;
    }
    }

    /* Draw the three textured labels over the finished panels. */
    {
        RwRenderStateSet(rwRENDERSTATEZTESTENABLE, TRUE);
        RwRenderStateSet(rwRENDERSTATEZTESTENABLE, TRUE);
        RwRenderStateSet(rwRENDERSTATEZWRITEENABLE, NULL);
        raster = func_0021cce0(func_0021cca0(sprites, 0x34));
        RwRenderStateSet(rwRENDERSTATETEXTURERASTER, raster);
        RwIm2DRenderTriangle(work->slots[4].vertices, 4, 0, 1, 2);
        RwIm2DRenderTriangle(work->slots[4].vertices, 4, 0, 2, 3);
        raster = func_0021cce0(func_0021cca0(sprites, 0x35));
        RwRenderStateSet(rwRENDERSTATETEXTURERASTER, raster);
        RwIm2DRenderTriangle(work->slots[5].vertices, 4, 0, 1, 2);
        RwIm2DRenderTriangle(work->slots[5].vertices, 4, 0, 2, 3);
        raster = func_0021cce0(func_0021cca0(sprites, 0x36));
        RwRenderStateSet(rwRENDERSTATETEXTURERASTER, raster);
        RwIm2DRenderTriangle(work->slots[6].vertices, 4, 0, 1, 2);
        RwIm2DRenderTriangle(work->slots[6].vertices, 4, 0, 2, 3);
    }
}

// FUN_00261480
void sflPselDrawFrame(void)
{
    SflPselPanelWork* work;
    void* sprites;
    const BpTexFrameData* frame;
    f32 slide;
    f32 sqrtTwo; /* uninitialised in retail: the settled arms of the two wedges read $f22 (0x00261C40-0x00261C84, 0x00261D94-0x00261DE4) before any write in this function; the roots are the RenderWare sqrt.s macro (rwSqrt), whose result colours after the quotient `t` as retail does (libm sqrtf gives the reverse, 5 edits) */
    f32 alpha;
    f32 t;
    f32 rect[8];
    u8 color[4];
    s32 width;
    s32 height;
    s32 refHeight;
    f32 fromX;
    f32 fromY;
    f32 shift;
    f32 offset;
    f32 edge;

    K_ASSERT(gSflPsel2Work != NULL, 0x57);
    work = (SflPselPanelWork*)gSflPsel2Work;
    slide = 150.0f;
    sprites = sflResGetPersonaChangeSprite();

    /* item quad */
    frame = func_0021cca0(sprites, 0x34);
    width = frame->width;
    height = frame->height;
    switch (work->mode) {
    case 0:
        alpha = 1.0f;
        if (work->frame < 5) {
            t = (f32)work->frame / 5.0f;
            offset = 6.0f + (f32)height;
            fromX = 6.0f + offset;
            fromY = 6.0f - offset;
            rect[0] = fromX + t * (6.0f - fromX);
            rect[1] = fromY + t * (6.0f - fromY);
        } else {
            rect[0] = 6.0f;
            rect[1] = 6.0f;
        }
        break;
    case 1:
        if (work->frame < 3) {
            t = (f32)work->frame / 3.0f;
            rect[0] = 6.0f + t * slide;
            rect[1] = 6.0f + t * slide;
            alpha = 1.0f - t;
        } else {
            rect[0] = 156.0f;
            rect[1] = 156.0f;
            alpha = 0.0f;
        }
        break;
    }
    rect[2] = (f32)width;
    rect[3] = (f32)height;
    func_0021d8e0(&work->slots[4], rect);
    color[0] = 0xff;
    color[1] = 0xff;
    color[2] = 0xff;
    color[3] = (u8)(255.0f * alpha);
    func_0021d950(&work->slots[4], color);

    /* text quad */
    frame = func_0021cca0(sprites, 0x35);
    width = frame->width;
    height = frame->height;
    switch (work->mode) {
    case 0:
        alpha = 1.0f;
        if (work->frame < 6) {
            t = (f32)work->frame / 6.0f;
            refHeight = ((const BpTexFrameData*)func_0021cca0(sprites, 0x35))->height;
            offset = 109.0f + (f32)refHeight;
            fromX = 23.0f + offset;
            fromY = 109.0f - offset;
            rect[0] = fromX + t * (23.0f - fromX);
            rect[1] = fromY + t * (109.0f - fromY);
        } else {
            rect[0] = 23.0f;
            rect[1] = 109.0f;
        }
        break;
    case 1:
        if (work->frame < 3) {
            t = (f32)work->frame / 3.0f;
            rect[0] = 23.0f + t * slide;
            rect[1] = 109.0f + t * slide;
            alpha = 1.0f - t;
        } else {
            rect[0] = 173.0f;
            rect[1] = 259.0f;
            alpha = 0.0f;
        }
        break;
    }
    rect[2] = (f32)width;
    rect[3] = (f32)height;
    func_0021d8e0(&work->slots[5], rect);
    color[0] = 0xff;
    color[1] = 0xff;
    color[2] = 0xff;
    color[3] = (u8)(255.0f * alpha);
    func_0021d950(&work->slots[5], color);

    /* number quad */
    frame = func_0021cca0(sprites, 0x36);
    width = frame->width;
    height = frame->height;
    switch (work->mode) {
    case 0:
        alpha = 1.0f;
        if (work->frame < 6) {
            t = (f32)work->frame / 6.0f;
            refHeight = ((const BpTexFrameData*)func_0021cca0(sprites, 0x35))->height;
            offset = 109.0f + (f32)refHeight;
            fromX = 116.0f + offset;
            fromY = 22.0f - offset;
            rect[0] = fromX + t * (116.0f - fromX);
            rect[1] = fromY + t * (22.0f - fromY);
        } else {
            rect[0] = 116.0f;
            rect[1] = 22.0f;
        }
        break;
    case 1:
        if (work->frame < 3) {
            t = (f32)work->frame / 3.0f;
            rect[0] = 116.0f + t * slide;
            rect[1] = 22.0f + t * slide;
            alpha = 1.0f - t;
        } else {
            rect[0] = 266.0f;
            rect[1] = 172.0f;
            alpha = 0.0f;
        }
        break;
    }
    rect[2] = (f32)width;
    rect[3] = (f32)height;
    func_0021d8e0(&work->slots[6], rect);
    color[0] = 0xff;
    color[1] = 0xff;
    color[2] = 0xff;
    color[3] = (u8)(255.0f * alpha);
    func_0021d950(&work->slots[6], color);

    /* dark wedge behind the panel */
    switch (work->mode) {
    case 0:
        if (work->frame < 8) {
            rwSqrt(&sqrtTwo, 2.0f);
            rect[0] = 320.0f;
            rect[1] = -(640.0f / sqrtTwo) / sqrtTwo;
            rect[2] = -(448.0f / sqrtTwo) / sqrtTwo;
            rect[3] = 224.0f;
            edge = (1088.0f * ((f32)work->frame / 8.0f)) / sqrtTwo;
            rect[4] = rect[2] + edge;
            rect[5] = rect[3] + edge;
            rect[6] = rect[0] + edge;
            rect[7] = rect[1] + edge;
        } else {
            rect[0] = 320.0f;
            rect[1] = -(640.0f / sqrtTwo) / sqrtTwo;
            rect[2] = -(448.0f / sqrtTwo) / sqrtTwo;
            rect[3] = 224.0f;
            edge = 1088.0f / sqrtTwo;
            rect[4] = rect[2] + edge;
            rect[5] = rect[3] + edge;
            rect[6] = rect[0] + edge;
            rect[7] = rect[1] + edge;
        }
        break;
    case 1:
        if (work->frame < 10) {
            t = (f32)work->frame / 10.0f;
            rwSqrt(&sqrtTwo, 2.0f);
            rect[4] = 864.0f;
            rect[5] = 224.0f;
            rect[6] = 320.0f;
            rect[7] = 768.0f;
            shift = (1.0f - t) * (544.0f - (256.0f - 172.5f * sqrtTwo) / sqrtTwo);
            rect[0] = 320.0f - shift;
            rect[1] = 768.0f - shift;
            rect[2] = 864.0f - shift;
            rect[3] = 224.0f - shift;
        } else {
            edge = (1088.0f / sqrtTwo) / sqrtTwo;
            rect[4] = 320.0f + edge;
            rect[5] = edge + -(640.0f / sqrtTwo) / sqrtTwo;
            rect[6] = edge + -(448.0f / sqrtTwo) / sqrtTwo;
            rect[7] = 224.0f + edge;
            rect[0] = rect[6];
            rect[1] = rect[7];
            rect[2] = rect[4];
            rect[3] = rect[5];
        }
        break;
    }
    func_0021d890(&work->slots[0], rect);
    func_0021eac0(&work->slots[0], func_0021ea00(0x32));
    color[0] = 0;
    color[1] = 0;
    color[2] = 0;
    color[3] = 0;
    func_0021d950(&work->slots[0], color);

    /* two bands */
    switch (work->mode) {
    case 0:
        rwSqrt(&sqrtTwo, 2.0f);
        rect[0] = 320.0f;
        rect[1] = -(640.0f / sqrtTwo) / sqrtTwo;
        rect[2] = -(448.0f / sqrtTwo) / sqrtTwo;
        rect[3] = 224.0f;
        edge = (216.0f / sqrtTwo) / sqrtTwo;
        rect[4] = rect[2] + edge;
        rect[5] = rect[3] + edge;
        rect[6] = rect[0] + edge;
        rect[7] = rect[1] + edge;
        alpha = 1.0f;
        break;
    case 1:
        rwSqrt(&sqrtTwo, 2.0f);
        if (work->frame < 10) {
            t = (f32)work->frame / 10.0f;
            alpha = 1.0f - t;
            shift = t * (544.0f - ((256.0f / sqrtTwo) - 172.5f) / sqrtTwo);
            offset = 40.0f / sqrtTwo;
            rect[0] = (320.0f - offset) + shift;
            rect[1] = (-320.0f - offset) + shift;
            rect[2] = (-224.0f - offset) + shift;
            rect[3] = (224.0f - offset) + shift;
            edge = (40.0f + 216.0f / sqrtTwo) / sqrtTwo;
            rect[4] = rect[2] + edge;
            rect[5] = rect[3] + edge;
            rect[6] = rect[0] + edge;
            rect[7] = rect[1] + edge;
        } else {
            alpha = 0.0f;
            rect[0] = 0.0f;
            rect[1] = 0.0f;
            rect[2] = 0.0f;
            rect[3] = 0.0f;
            rect[4] = 0.0f;
            rect[5] = 0.0f;
            rect[6] = 0.0f;
            rect[7] = 0.0f;
        }
        break;
    }
    func_0021d890(&work->slots[1], rect);
    func_0021eac0(&work->slots[1], func_0021ea00(0x23));
    color[0] = 4;
    color[1] = 0x29;
    color[2] = 0x46;
    color[3] = (u8)(255.0f * alpha);
    func_0021d950(&work->slots[1], color);

    switch (work->mode) {
    case 0:
        rwSqrt(&sqrtTwo, 2.0f);
        rect[0] = 320.0f;
        rect[1] = -320.0f;
        rect[2] = -224.0f;
        rect[3] = 224.0f;
        edge = (256.0f / sqrtTwo) / sqrtTwo;
        rect[4] = rect[2] + edge;
        rect[5] = rect[3] + edge;
        rect[6] = rect[0] + edge;
        rect[7] = rect[1] + edge;
        break;
    case 1:
        t = (f32)work->frame / 10.0f;
        rwSqrt(&sqrtTwo, 2.0f);
        offset = ((256.0f / sqrtTwo) - 172.5f) / sqrtTwo;
        shift = t * (544.0f - offset);
        rect[0] = 320.0f + offset + shift;
        rect[1] = -320.0f + offset + shift;
        rect[2] = -224.0f + offset + shift;
        rect[3] = 224.0f + offset + shift;
        edge = (256.0f / sqrtTwo) / sqrtTwo;
        rect[4] = -224.0f + edge + shift;
        rect[5] = 224.0f + edge + shift;
        rect[6] = 320.0f + edge + shift;
        rect[7] = -320.0f + edge + shift;
        break;
    }
    func_0021d890(&work->slots[2], rect);
    func_0021eac0(&work->slots[2], func_0021ea00(0x23));
    color[0] = 0x4f;
    color[1] = 0xa4;
    color[2] = 0xff;
    color[3] = 0xff;
    func_0021d950(&work->slots[2], color);

    rect[0] = 0.0f;
    rect[1] = 0.0f;
    rect[2] = 640.0f;
    rect[3] = 448.0f;
    func_0021d8e0(&work->slots[7], rect);
    color[0] = 0xff;
    color[1] = 0xff;
    color[2] = 0xff;
    color[3] = 0xff;
    func_0021d950(&work->slots[7], color);

    work->ninth.vertices[0].u.els.scrVertex.x = 517.0f;
    work->ninth.vertices[0].u.els.scrVertex.y = 448.0f;
    work->ninth.vertices[1].u.els.scrVertex.x = 640.0f;
    work->ninth.vertices[1].u.els.scrVertex.y = 325.0f;
    work->ninth.vertices[2].u.els.scrVertex.x = 640.0f;
    work->ninth.vertices[2].u.els.scrVertex.y = 448.0f;
    color[0] = 0x4f;
    color[1] = 0xa4;
    color[2] = 0xff;
    color[3] = 0xff;
    work->ninth.vertices[0].u.els.color.r = (f32)color[0];
    work->ninth.vertices[0].u.els.color.g = (f32)color[1];
    work->ninth.vertices[0].u.els.color.b = (f32)color[2];
    work->ninth.vertices[0].u.els.color.a = (f32)color[3];
    work->ninth.vertices[1].u.els.color.r = (f32)color[0];
    work->ninth.vertices[1].u.els.color.g = (f32)color[1];
    work->ninth.vertices[1].u.els.color.b = (f32)color[2];
    work->ninth.vertices[1].u.els.color.a = (f32)color[3];
    work->ninth.vertices[2].u.els.color.r = (f32)color[0];
    work->ninth.vertices[2].u.els.color.g = (f32)color[1];
    work->ninth.vertices[2].u.els.color.b = (f32)color[2];
    work->ninth.vertices[2].u.els.color.a = (f32)color[3];
}


/* opt_lifetimes on: func_00215b00 nd765 -> nd748, object 1216 -> 1212/1216; measured W328. */



/* opt_lifetimes on: func_002168f0 nd777 -> nd716, object 1992 -> 1992/2000; measured W328. */



















