#ifndef MAIN_BATTLE_CMD_BSE_MAIN_H
#define MAIN_BATTLE_CMD_BSE_MAIN_H

#include "Utils.h"

// 0xc bytes. State of the selection prompt of the battle command panel
typedef struct BseSelectionWork
{
    u32 flags;   // 0x0. 1 a selection is pending, 2 it was cancelled
    u32 request; // 0x4. What bseRequestSelection asked for
    u32 result;  // 0x8. What bseCompleteSelection answered
} BseSelectionWork;
void bseInit(BseSelectionWork* work);
void bseRequestSelection(u32 request);
void bseCancelSelection(void);
void bseCompleteSelection(u32 result);

/* bse_main's work: gc_res.c's init/destroy stores and clears it, bse_main.c's functions work on it */
extern BseSelectionWork* gBseMainWork;                // 007ce300

#endif