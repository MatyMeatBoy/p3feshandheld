#ifndef MAIN_BATTLE_CMD_BAS_MAIN_H
#define MAIN_BATTLE_CMD_BAS_MAIN_H

#include "Utils.h"

// "bas" (original file name: bas_main.c) is the thin request interface for the
// battle "analyze" command: the battle command menu (bcm_main.c) requests an
// enemy analyze page here, bp_root.c opens it (bpRootRequestAnalyze) and
// acknowledges completion through basClearAnalyzePending.

// BasWork.flags
#define BAS_PENDING 1 // an analyze request is in flight

// 8 bytes. Lives inside bp_root's panel work data
typedef struct BasWork
{
    u32 flags;  // 0x00. See 'BAS_*'
    u32 unitId; // 0x04. Unit whose analyze page was requested
} BasWork;

/* bas' work: bp_list.c's basInit/basShutdown store and clear it, bas_main.c's functions work on it. */
extern BasWork* gBasMainWork;               // 007ce32c

#endif
