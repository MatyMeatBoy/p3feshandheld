#ifndef MAIN_BATTLE_CMD_BSE_MAIN_H
#define MAIN_BATTLE_CMD_BSE_MAIN_H

#include "Utils.h"
void bseRequestSelection(u32 request);
void bseCancelSelection(void);
void bseCompleteSelection(u32 result);

/* bse_main's work: gc_res.c's init/destroy stores and clears it, bse_main.c's functions work on it */
extern u32* gBseMainWork;                // 007ce300

#endif