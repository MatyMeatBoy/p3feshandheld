#ifndef MAIN_BATTLE_RESULT_BRP_RES_H
#define MAIN_BATTLE_RESULT_BRP_RES_H

#include "h_cdvd.h"

struct BmdHeader;

/* Resource work embedded in the battle-result birth scene. */
typedef struct BrpResWork
{
    u32 flags;                     // 0x00: archive and message requests
    u32 loaded;                    // 0x04: archive entries, message and effect
    HCdvd* archive;                // 0x08: brp_birth.bin request
    HCdvd* message;                // 0x0c: msg_combine.bmd request
    void* archiveData[4];          // 0x10: archive entries 2..5
    struct BmdHeader* messageData; // 0x20
    void* unk_24;                  // 0x24: owned when the effect is loaded
} BrpResWork;

typedef char BrpResWork_size_must_be_0x28[sizeof(BrpResWork) == 0x28 ? 1 : -1];

/* The birth scene's resource work: brp_res.c's functions work on it, brpRes0024ba30 (brp_birth.c) stores it. */
extern BrpResWork* gBrpResWork;             // 007ce334

void brpRes0024ba30(BrpResWork* work);
u32 brpRes0024bed0(void);
void* brpRes0024bf20(s32 index);
u32 brpRes0024c040(void);
struct BmdHeader* brpRes0024c090(void);

#endif
