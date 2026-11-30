#ifndef MAIN_DATSKILL_H
#define MAIN_DATSKILL_H

#include "type.h"

/* Skill table queries and skill application on the party (g_data_2.c). A skill id is a u16 everywhere: the definitions widen it
 * (andi) only where they compare or index with it and hand it on unmasked to the next u16 parameter, and callers narrow at the
 * call. The Camp unit (h_camp.c and its parts) still declares these itself and can include this header instead. */
s16 FUN_0017b480(u16 skillId);
s32 dat0017b4e0(u16 skillId);
u16 FUN_0017b500(s16 player, u16 skillId);
u32 FUN_0017b5b0(s16 player, u16 skillId);
s32 FUN_0017b660(s16 player, u16 id);
s32 FUN_0017b860(s16 player, s16 sourcePlayer, u16 skillId, u32 extra);
u16 FUN_0017bb40(u16 id);
u16 FUN_0017bbb0(u16 id);
s32 FUN_0017bc20(s16 player, s16 sourcePlayer, u16 skillId, u32 extra);
void FUN_0017be10(s16 player, s16 sourcePlayer, u16 skillId, int mode, void* outPhys, void* outMagic, void* outSpecial);

#endif
