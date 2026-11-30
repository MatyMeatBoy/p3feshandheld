#ifndef MAIN_BATTLE_CMD_BPO_MAIN_H
#define MAIN_BATTLE_CMD_BPO_MAIN_H

#include "Utils.h"
#include "rw/rwplcore.h"

/* Work area of the battle-order voice prompt (gBpoMainWork). */
typedef struct BpoVoiceWork
{
    u32 flags;              // 0x000
    s32 timer;              // 0x004
    s32 mode;               // 0x008
    u32 unk_00c;            // 0x00c
    RwIm2DVertex quads[3][4];  // 0x010
} BpoVoiceWork;
typedef char BpoVoiceWork_size_must_be_0x310[sizeof(BpoVoiceWork) == 0x310 ? 1 : -1];

void bpo00251f20(BpoVoiceWork* work);
void FUN_002520f0(void);
void FUN_00252e80(void);

/* bpo_main's work: bp_tuta.c's init/destroy stores and clears it, bpo_main.c's functions work on it */
extern BpoVoiceWork* gBpoMainWork;                // 007ce34c

#endif