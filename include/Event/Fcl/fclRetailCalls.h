#ifndef EVENT_FCL_FCLRETAILCALLS_H
#define EVENT_FCL_FCLRETAILCALLS_H

#include "Utils.h"
#include "nmMesWindow.h"

void sdkSndStartStream(s32 bank, s32 cue, s32 variant, s32 pan);
/* At 003F17CC the shop passes a word item ID; at 00403FD4 it passes a
 * signed halfword ID and a byte count. The callee narrows the ID itself
 * at 00170C28-00170C2C (and again on the alternate path at 00170C50). */
u32 func_00170c00();
u32 FUN_00175410(void);
/* 003F9C38 calls 0016F630, and 003F9C40 tests its full v0 without andi.
 * The callee returns lhu at 0016F65C, 0016F68C, 0016F6D4 and 0016F710.
 * Keep this caller ABI local: the shared u16 declaration is needed elsewhere. */
s32 datGetEquipmentId();
/* Some retail Fcl callers forward a word return value without a width conversion. */
u32 FUN_003c7430();

#endif
