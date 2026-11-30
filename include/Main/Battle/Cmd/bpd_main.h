#ifndef MAIN_BATTLE_CMD_BPD_MAIN_H
#define MAIN_BATTLE_CMD_BPD_MAIN_H

#include "Utils.h"
void FUN_002534d0(void* memory);
void bpd00252e90(void);
void bpd00252ee0(void);
void FUN_00252f30(void);
void FUN_002532b0(void);

/* bpd_main's work: bpo_main.c's init stores it, bpd_main.c's functions work on it */
extern u32* gBpdMainWork;                // 007ce350

#endif