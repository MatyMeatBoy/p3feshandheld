#ifndef MAIN_BATTLE_CMD_BPO_MAIN_H
#define MAIN_BATTLE_CMD_BPO_MAIN_H

#include "Utils.h"
void FUN_002520f0(void);
void FUN_00252e80(void);

/* bpo_main's work: bp_tuta.c's init/destroy stores and clears it, bpo_main.c's functions work on it */
extern u32* gBpoMainWork;                // 007ce34c

#endif