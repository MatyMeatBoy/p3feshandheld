#ifndef TMX_H
#define TMX_H

#include "Utils.h"

/* On-disk TMX0 header, followed by palettes and pixel data at +0x40. */
typedef struct TmxHeader
{
    u8 version;
    u8 unk01;
    u8 pad02[2];
    s32 fileSize;
    u8 magic[4];
    u8 pad0C[4];
    u8 paletteCount;
    u8 paletteFormat;
    u16 width;
    u16 height;
    u8 pixelFormat;
    u8 pad17[0x29];
} TmxHeader;

#endif
