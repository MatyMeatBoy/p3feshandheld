/* Spanish movie subtitles, from the routines the TraduSquare v1.1b translation adds to the
 * executable (0x007c8da4-0x007c909c) and hooks into H_SfdPlay_UpdateTask, the movie-end sync
 * and the MPEG frame output.
 *
 * The translation's own data segment (loaded at 0x009acc80 with the Spanish executable) holds,
 * at 0x009ad988, a table of {descriptor, movie id} pairs ending in a null descriptor. A
 * descriptor is
 *     +0x00  file name on the disc (loaded with H_Cdvd_Request / H_Cdvd_ReadSync)
 *     +0x04  subtitle entries, 0x18 bytes each
 *     +0x08  u16 entry count
 *     +0x0a  u16 frame pitch in bytes
 *     +0x0c  loaded file (set when the movie starts)
 * The file starts with a 16-colour RGBA palette (PS2 alpha, 0x80 = opaque) followed by
 * 4-bit bitmaps. An entry is {bitmap offset, bitmap bytes, row bytes in the frame, offset in
 * the frame, u16 first frame, u16 last frame}; it is drawn while first < frame <= last. */
#include <stdint.h>
#include <string.h>

#include "h_cdvd.h"
#include "p3_lang.h"

#define ES_SUB_TABLE ((const uint32_t*)0x009AD988u)
#define ES_SUB_STATE ((uint32_t*)0x009AD980u)  /* [0] current descriptor, [1] frame counter */
#define ES_SUB_REQUEST ((HCdvd**)0x009B1FFCu)

typedef struct EsSubDesc {
    uint32_t name;
    uint32_t entries;
    uint16_t count;
    uint16_t pitch;
    uint32_t file;
} EsSubDesc;

typedef struct EsSubEntry {
    uint32_t bitmap;
    uint32_t bitmapBytes;
    uint32_t rowBytes;
    uint32_t frameOffset;
    uint16_t first;
    uint16_t last;
    uint32_t pad;
} EsSubEntry;

void esMovieSubtitleOpen(int movieId)
{
    const uint32_t* row = ES_SUB_TABLE;
    EsSubDesc* desc = NULL;
    HCdvd* request;

    ES_SUB_STATE[0] = 0;
    for (; row[0] != 0; row += 2) {
        if ((int32_t)row[1] == movieId) {
            desc = (EsSubDesc*)(uintptr_t)row[0];
            break;
        }
    }
    if (desc == NULL)
        return;
    ES_SUB_STATE[1] = 0;
    ES_SUB_STATE[0] = (uint32_t)(uintptr_t)desc;
    if (*ES_SUB_REQUEST != NULL)
        esMovieSubtitleClose();
    request = H_Cdvd_Request((const char*)(uintptr_t)desc->name, 0);
    *ES_SUB_REQUEST = request;
    H_Cdvd_ReadSync(request);
    desc->file = (uint32_t)(uintptr_t)request->fileMemory;
}

void esMovieSubtitleClose(void)
{
    if (*ES_SUB_REQUEST != NULL) {
        H_Cdvd_Destroy(*ES_SUB_REQUEST);
        *ES_SUB_REQUEST = NULL;
    }
    ES_SUB_STATE[0] = 0;
}

static void draw_entry(const EsSubEntry* e, const uint8_t* file, uint8_t* frame, int pitch)
{
    const uint8_t* src = file + e->bitmap;
    const uint8_t* end = src + e->bitmapBytes;
    const uint8_t* palette = file;
    uint8_t* row = frame + e->frameOffset;

    for (; src < end; row += pitch) {
        for (uint32_t x = 0; x < e->rowBytes; x += 4) {
            uint8_t nib = (x & 4) ? (uint8_t)(*src++ >> 4) : (uint8_t)(*src & 0xF);
            const uint8_t* c = palette + nib * 4;
            uint8_t a = c[3];
            uint8_t* d = row + x;
            if (a == 0)
                continue;
            if (a >= 0x80) {
                memcpy(d, c, 4);
                continue;
            }
            for (int k = 0; k < 3; ++k)
                d[k] = (uint8_t)((c[k] * a + d[k] * (0x80 - a)) >> 7);
            d[3] = 0x80;
        }
    }
}

/* Called once per decoded movie frame (RGBA32, `pitch` bytes per row). */
void esMovieSubtitleDrawFrame(unsigned char* rgba, int pitch)
{
    const EsSubDesc* desc = (const EsSubDesc*)(uintptr_t)ES_SUB_STATE[0];
    uint32_t frame;

    if (!p3_lang_es || desc == NULL || desc->file == 0)
        return;
    frame = ++ES_SUB_STATE[1];
    const EsSubEntry* e = (const EsSubEntry*)(uintptr_t)desc->entries;
    for (uint16_t i = 0; i < desc->count; ++i, ++e) {
        if (e->first < frame && e->last >= frame)
            draw_entry(e, (const uint8_t*)(uintptr_t)desc->file, rgba, pitch ? pitch : desc->pitch);
    }
}
