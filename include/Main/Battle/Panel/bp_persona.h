#ifndef MAIN_BATTLE_PANEL_BP_PERSONA_H
#define MAIN_BATTLE_PANEL_BP_PERSONA_H

#include "Utils.h"
void bpPersonaShutdown(void);
void bpPersonaDestroy(void);
void bpPersonaLoad(u32 persona);
void bpPersonaSetPersona(u32 persona);
u32 bpPersonaIsLoading(void);

#endif