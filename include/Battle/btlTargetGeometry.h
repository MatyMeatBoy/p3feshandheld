#ifndef BTLTARGET_GEOMETRY_H
#define BTLTARGET_GEOMETRY_H

#include "rw/rtquat.h"

/* Canonical target-geometry interfaces, owned by src/Battle/btlTarget.c. */
void btlTargetPositionToCell(s16* outX, s16* outZ, f32* position);
void btlTargetBlendVectors(RtQuat* rotation, const RwV3d* from, const RwV3d* to);
f32 FUN_002d1e70(const RwV3d* from, const RwV3d* to);

#endif
