#ifndef MAIN_BATTLE_CMD_BPE_MAIN_H
#define MAIN_BATTLE_CMD_BPE_MAIN_H

#include "Utils.h"

// 0x10 bytes. Work area of the battle command effect panel (BpRootWork.extraPanel)
typedef struct BpeWork
{
    u32 flags;       // 0x00
    u8 unk_04[0xc];  // 0x04
} BpeWork;

/* The effect panel: bpe00249240 (bpm_main.c) installs it, bpe_main.c works on it */
extern BpeWork* gBpeWork; // 007ce328
void bpe00249240(BpeWork* work);
void bpe00249250(void);

#endif