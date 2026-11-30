#ifndef MAIN_BATTLE_CMD_BP_LIST_H
#define MAIN_BATTLE_CMD_BP_LIST_H

#include "type.h"

typedef struct BpListSound
{
    u8 bank;
    u8 cue;
    u8 variant;
    u8 pan;
} BpListSound;

/* Cursor state and the sound requests for its eight navigation operations. */
typedef struct BpListWork
{
    u32 flags;           // 0x00
    s32 scroll;          // 0x04
    s32 shown;           // 0x08
    s32 selected;        // 0x0c
    s32 total;           // 0x10
    BpListSound sounds[8]; // 0x14
} BpListWork;

typedef char BpListWorkSizeCheck[(sizeof(BpListWork) == 0x34) ? 1 : -1];

void func_0024a260(BpListWork* state);

#endif
