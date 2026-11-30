#ifndef BR_RES_H
#define BR_RES_H
#include "Utils.h"

typedef struct HCdvd HCdvd;
typedef struct RwRaster RwRaster;

/* Resource block of the battle result screen (0x50 bytes). */
typedef struct BrRes {
    u32 loadMask;       // 0x00. Bit n: request n has been issued
    u32 readyMask;      // 0x04. 1/2 textures, 4 buffers, 0x10 panel set, 0x20 data, 0x40 icons
    u32 unk_08;         // 0x08
    HCdvd* request[3];     // 0x0c. cdvd requests
    u32 unk_18;         // 0x18
    void* texture[2];   // 0x1c. bp_tex handles (bpTex0021c9f0)
    void* buffer[2];    // 0x24
    void* data;         // 0x2c
    void* icon[2];      // 0x30. bp_tex handles
    void* panel[4];     // 0x38. bp_tex handles
    RwRaster* raster[2]; // 0x48
} BrRes;

void brRes00233970(BrRes* work);
void brRes002339d0(void);
u32 brRes00233ad0(void);
void brRes00233b20(void);
u32 brRes00233bb0(void);
void brRes00233c00(void);
u32 brRes00233d20(void);
void* brRes00233d70(s32 index);
RwRaster* brRes00233df0(s32 index);
void brRes00233e70(void);
void brRes00234070(void);
void* brRes00234570(s32 index);
void* brRes002345d0(s32 index);
void* brRes00234630(s32 index);
void brRes00234690(s32 index, void* data);
void brRes00234710(void* data, u32 size);
u32 brRes002347e0(void);

#endif