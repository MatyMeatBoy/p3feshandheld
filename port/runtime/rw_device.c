/* RenderWare device for the port: replaces the PS2 "Sky" driver at the point where the engine
 * fetches its device (_rwDeviceGetHandle, retail FUN_004e2f00, called by RwEngineOpen).
 *
 * The engine copies this RwDevice into rwGlobals and asks it for the 29 standard functions
 * (rwSTANDARD*). Everything above this layer (frames, clumps, worlds, streams, textures,
 * Rt2d) is the game's own RenderWare build, in C or interpreted.
 *
 * Stage 1: every request is answered and logged, the camera clears and shows through the
 * graphics backend (gfx.c); rasters keep CPU pixels. Texture upload and 2D/3D drawing follow. */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#include "p3_runtime.h"
#include "gfx.h"

typedef int32_t RwBool;
typedef RwBool (*RwStandardFunc)(void *out, void *inOut, int32_t nI);

typedef struct RwDevice {
    float gammaCorrection;
    RwBool (*fpSystem)(int32_t, void *, void *, int32_t);
    float zBufferNear, zBufferFar;
    RwBool (*setRenderState)(int32_t, void *);
    RwBool (*getRenderState)(int32_t, void *);
    RwBool (*im2DRenderLine)(void *, int32_t, int32_t, int32_t);
    RwBool (*im2DRenderTriangle)(void *, int32_t, int32_t, int32_t, int32_t);
    RwBool (*im2DRenderPrimitive)(int32_t, void *, int32_t);
    RwBool (*im2DRenderIndexedPrimitive)(int32_t, void *, int32_t, uint16_t *, int32_t);
    uint8_t unk[0x10];
} RwDevice;

typedef struct RwRaster {
    struct RwRaster *parent;
    uint8_t *cpPixels;
    uint8_t *palette;
    int32_t width, height, depth, stride;
    int16_t nOffsetX, nOffsetY;
    uint8_t cType, cFlags, privateFlags, cFormat;
    uint8_t *originalPixels;
    int32_t originalWidth, originalHeight, originalStride;
} RwRaster;

typedef struct RwVideoMode { int32_t width, height, depth, flags, refRate, format; } RwVideoMode;

static unsigned seen_std[32], seen_sys[64];
#define LOG_ONCE(arr, i, ...) do { if ((unsigned)(i) < sizeof arr / sizeof arr[0] && arr[i]++ < 2) p3_log(__VA_ARGS__); } while (0)

/* ---- standards ---- */

static RwBool std_na(void *out, void *inOut, int32_t nI) { (void)out; (void)inOut; (void)nI; return 0; }

static RwBool std_camera_begin(void *out, void *inOut, int32_t nI)
{
    (void)out; (void)nI;
    LOG_ONCE(seen_std, 1, "rw: camera begin update %p", inOut);
    gfx_begin_frame();
    return 1;
}

static RwBool std_camera_end(void *out, void *inOut, int32_t nI) { (void)out; (void)inOut; (void)nI; return 1; }

static RwBool std_camera_clear(void *out, void *inOut, int32_t nI)
{
    const uint8_t *rgba = inOut;
    (void)out;
    gfx_clear(rgba ? rgba[0] : 0, rgba ? rgba[1] : 0, rgba ? rgba[2] : 0, (nI & 1) != 0, (nI & 2) != 0);
    return 1;
}

static RwBool std_raster_show(void *out, void *inOut, int32_t nI)
{
    (void)out; (void)inOut; (void)nI;
    gfx_present();
    return 1;
}

static RwBool std_raster_create(void *out, void *inOut, int32_t flags)
{
    RwRaster *r = inOut;
    (void)out;
    int type = flags & 7, format = flags & 0xFF00;
    r->cType = (uint8_t)type;
    r->cFormat = (uint8_t)(format >> 8);
    r->cFlags = (uint8_t)(flags & 0xF8);
    r->privateFlags = 0;
    if (format & 0x6000)  /* PAL8 / PAL4 */
        r->depth = (format & 0x2000) ? 8 : 4;
    else
        r->depth = 32;
    r->stride = r->width * (r->depth >= 8 ? r->depth / 8 : 1);
    r->cpPixels = r->originalPixels = NULL;
    r->palette = NULL;
    r->originalWidth = r->width;
    r->originalHeight = r->height;
    r->originalStride = r->stride;
    LOG_ONCE(seen_std, 4, "rw: raster create %dx%d type %d format %04x", r->width, r->height, type, format);
    return 1;
}

static RwBool std_raster_destroy(void *out, void *inOut, int32_t nI)
{
    RwRaster *r = inOut;
    (void)out; (void)nI;
    gfx_texture_forget(r);
    return 1;
}

static RwBool std_raster_lock(void *out, void *inOut, int32_t mode)
{
    RwRaster *r = inOut;
    if (!r->originalPixels) {
        size_t size = (size_t)r->stride * (size_t)(r->height ? r->height : 1);
        r->originalPixels = calloc(1, size ? size : 4);
    }
    r->cpPixels = r->originalPixels;
    r->privateFlags |= (uint8_t)((mode & 3) << 1);
    *(uint8_t **)out = r->cpPixels;
    return 1;
}

static RwBool std_raster_unlock(void *out, void *inOut, int32_t nI)
{
    RwRaster *r = inOut;
    (void)out; (void)nI;
    r->privateFlags &= (uint8_t)~6;
    gfx_texture_dirty(r);
    return 1;
}

static RwBool std_texture_set_raster(void *out, void *inOut, int32_t nI)
{
    (void)nI;
    *(void **)out = inOut;  /* RwTexture.raster is its first field */
    return 1;
}

static RwBool std_true(void *out, void *inOut, int32_t nI) { (void)out; (void)inOut; (void)nI; return 1; }

static RwBool std_logged(int index, void *out, void *inOut, int32_t nI)
{
    LOG_ONCE(seen_std, index, "rw: standard %d out=%p inOut=%p n=%d (not implemented)", index, out, inOut, nI);
    return 1;
}

#define LOGGED(n) static RwBool std_##n(void *o, void *io, int32_t ni) { return std_logged(n, o, io, ni); }
LOGGED(2) LOGGED(3) LOGGED(6) LOGGED(7) LOGGED(9) LOGGED(11) LOGGED(12) LOGGED(13) LOGGED(14)
LOGGED(17) LOGGED(18) LOGGED(19) LOGGED(22) LOGGED(23) LOGGED(24) LOGGED(25) LOGGED(26) LOGGED(27) LOGGED(28)

static const RwStandardFunc standards[29] = {
    std_na, std_camera_begin, std_2, std_3, std_raster_create, std_raster_destroy, std_6, std_7,
    std_texture_set_raster, std_9, std_camera_end, std_11, std_12, std_13, std_14, std_raster_lock,
    std_raster_unlock, std_17, std_18, std_19, std_raster_show, std_camera_clear, std_22, std_23, std_24,
    std_25, std_26, std_27, std_28,
};

/* ---- render states and Im2D ---- */

static int32_t render_state[64];

static RwBool set_render_state(int32_t state, void *value)
{
    if ((unsigned)state < 64)
        render_state[state] = (int32_t)(intptr_t)value;
    gfx_render_state(state, (intptr_t)value);
    return 1;
}

static RwBool get_render_state(int32_t state, void *value)
{
    *(int32_t *)value = (unsigned)state < 64 ? render_state[state] : 0;
    return 1;
}

static RwBool im2d_line(void *v, int32_t n, int32_t a, int32_t b) { (void)v; (void)n; (void)a; (void)b; return 1; }

static RwBool im2d_triangle(void *v, int32_t n, int32_t a, int32_t b, int32_t c)
{
    uint16_t idx[3] = {(uint16_t)a, (uint16_t)b, (uint16_t)c};
    gfx_im2d(3 /* trilist */, v, n, idx, 3);
    return 1;
}

static RwBool im2d_primitive(int32_t prim, void *v, int32_t n)
{
    gfx_im2d(prim, v, n, NULL, 0);
    return 1;
}

static RwBool im2d_indexed(int32_t prim, void *v, int32_t n, uint16_t *idx, int32_t ni)
{
    gfx_im2d(prim, v, n, idx, ni);
    return 1;
}

/* ---- system ---- */

static RwBool device_system(int32_t option, void *out, void *inOut, int32_t nIn);

static RwDevice device = {
    1.0f, device_system, 0.0f, 65535.0f, set_render_state, get_render_state,
    im2d_line, im2d_triangle, im2d_primitive, im2d_indexed, {0},
};

static RwBool device_system(int32_t option, void *out, void *inOut, int32_t nIn)
{
    LOG_ONCE(seen_sys, option, "rw: device system %d out=%p inOut=%p n=%d", option, out, inOut, nIn);
    switch (option) {
    case 0: case 1: case 3: case 7: case 8: case 9: case 0x10: return 1;   /* open, close, stop, use mode, focus, pipeline, subsystem */
    case 2: return gfx_open();                                             /* start */
    case 4: memcpy(out, &device, sizeof device); return 1;                 /* register */
    case 5: *(int32_t *)out = 1; return 1;                                 /* number of modes */
    case 6: {                                                              /* mode info */
        RwVideoMode *m = out;
        m->width = 640; m->height = 448; m->depth = 32; m->flags = 0; m->refRate = 60; m->format = 0x500;
        return 1;
    }
    case 0xA: case 0xF: *(int32_t *)out = 0; return 1;                     /* current mode / subsystem */
    case 0xB: {                                                            /* standards */
        RwStandardFunc *table = out;
        for (int32_t i = 0; i < nIn; ++i)
            table[i] = i < 29 ? standards[i] : std_na;
        return 1;
    }
    case 0xC: *(int32_t *)out = 64 << 20; return 1;                        /* texture memory */
    case 0xD: *(int32_t *)out = 1; return 1;                               /* subsystems */
    case 0xE: strcpy((char *)out, "P3FES GLES2"); return 1;
    case 0x11: return 1;                                                   /* finalize start */
    case 0x12: *(int32_t *)out = 1024; return 1;                           /* max texture size */
    }
    return 1;
}

/* _rwDeviceGetHandle */
void *FUN_004e2f00(void) { return &device; }
