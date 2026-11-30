#ifndef MAIN_SOCIAL_SFL_PERSONA_H
#define MAIN_SOCIAL_SFL_PERSONA_H

#include "Utils.h"
void sflPersonaDestroy(void);
void sflPersonaInit(u32* work);
void sflPersonaUpdate(void);
void sflPersonaLoad(u32 id);
void sflPersonaSetPersona(u32 id);
u32 sflPersonaIsLoading(void);
void sflPersonaStartExitTransition(void);
u32 sflPersonaIsTransitioning(void);

#endif