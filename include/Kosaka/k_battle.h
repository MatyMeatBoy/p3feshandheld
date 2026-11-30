#ifndef KOSAKA_K_BATTLE_H
#define KOSAKA_K_BATTLE_H

#include "Utils.h"
#include "Kosaka/Field/k_encount.h"
void func_001d8c60(u32 paused);
/* Party scans of the periodic field events (K_Support_UpdateSupporterProcTask): each clears the record, lists the active party members
 * (slots 1..3) that qualify and returns 1 when it listed any. */
s32 func_001d9310(EncounterRecord* record);
s32 func_001d94d0(EncounterRecord* record);
s32 func_001d96a0(EncounterRecord* record);

#endif