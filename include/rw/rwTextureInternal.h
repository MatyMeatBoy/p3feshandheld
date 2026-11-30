#ifndef RW_TEXTURE_INTERNAL_H
#define RW_TEXTURE_INTERNAL_H

#include "rw/rwcore.h"

/* Mirrors rw/core/batextur.h for first-party units using the compact RW headers.
 * The full SDK headers redeclare types already defined in the compact headers. */
struct RwTexture {
    RwRaster *raster;
    void *dict;
    struct { void *next; void *prev; } lInDictionary;
    char name[32];
    char mask[32];
    u32 filterAddressing; /* 0x50: low byte is filtering, next byte addressing */
    s32 refCount;
};

#endif
