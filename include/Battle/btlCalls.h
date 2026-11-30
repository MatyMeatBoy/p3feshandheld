#ifndef BTLCALLS_H
#define BTLCALLS_H

#include "Battle/btlCallsCommon.h"
#include "Main/Battle/Data/datCalc.h"

/* The callers' view of seven helpers. A prototype here contradicts the owner's definition ON PURPOSE; each entry names the owner and the retail
 * call site that needs the form (full verify, every includer). Anything that stops needing its entry moves to btlCallsCommon.h or the owner's header.
 *
 * Skill colour records, owner btlMain.c (`u32 index` / `s32 index` parameters, no re-extension in the callee). Retail's callers load the id as a u16 and
 * hand it over untouched: 0x002929FC lhu $4, 0x250($29) before func_0029ec80 (0x002929EC before func_0029ec00; 0x0028ADDC loads the immediate 0x156).
 * With the owner's wide parameters the callers' status moves: btlActionUpdateStateSummon and btlActionUpdateStateRoundUp MATCH -> MISMATCH,
 * btlActionUpdateStateSkill nd 11507 -> 11558. */
void FUN_0029ea60(u16 skillId, u32* ambientColor, u32* fogColor);
u32 FUN_0029ec00(u16 skillId);
void FUN_0029ec80(u16 skillId, u32* ambientColor, u32* fogColor);
u32 FUN_0029ec50(u16 skillId);
/* Owner btlMain.c: `s16 selector`. Retail 0x00292AA8 lhu $5, 0x240($29) before func_002a1b00: the id stays a zero-extended u16; the s16 form re-extends
 * at the call (dsll32/dsra32) and moves btlActionUpdateStateSummon / btlActionUpdateStateRoundUp MATCH -> MISMATCH. */
BtlPacket* btlMainCreateUnitTintPacket(BtlAction* action, u16 skillId, s32 duration);
#endif
