#ifndef RT2DANIM_H
#define RT2DANIM_H

#include "rw/rwplcore.h"

typedef struct Rt2dMaestro Rt2dMaestro;
typedef struct Rt2dAnim Rt2dAnim;
typedef struct Rt2dAnimProps Rt2dAnimProps;
typedef struct RwSList RwSList;

void* _rwSListGetArray(RwSList* list);
RwReal Rt2dAnimGetCurrentTime(Rt2dAnim* anim);
RwReal Rt2dAnimGetFinalKeyFrameListTime(Rt2dAnim* anim);
Rt2dAnim* Rt2dAnimGotoKeyFrameListByIndex(Rt2dAnim* anim, Rt2dAnimProps* props, RwInt32 frameIndex);


RwBool Rt2dMaestroDestroy(Rt2dMaestro* maestro);

#endif