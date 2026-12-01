#ifndef P3_GFX_H
#define P3_GFX_H

#include <stdint.h>

/* Graphics backend (SDL2 + OpenGL ES 2). The game renders at the PS2's 640x448 and the
 * backend scales to the window. */
int gfx_open(void);
void gfx_begin_frame(void);
void gfx_clear(uint8_t r, uint8_t g, uint8_t b, int color, int depth);
void gfx_present(void);
void gfx_render_state(int32_t state, intptr_t value);
/* RwIm2D: vertices are RwSky2DVertex (64 bytes); prim is an RwPrimitiveType. */
void gfx_im2d(int32_t prim, const void *vertices, int32_t count, const uint16_t *indices, int32_t nindices);
void gfx_texture_dirty(void *raster);
void gfx_texture_forget(void *raster);

#endif
