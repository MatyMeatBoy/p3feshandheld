#ifndef MAIN_BATTLE_CMD_BP_TUT_H
#define MAIN_BATTLE_CMD_BP_TUT_H

#include "Utils.h"
void FUN_00251060(void);

/* bp_tut's work: gc_pose.c's init stores it, bp_tut.c's functions work on it */
extern u32* gBpTutWork;                  // 007ce344

#endif