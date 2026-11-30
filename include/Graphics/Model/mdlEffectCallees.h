#ifndef MDL_EFFECT_CALLEES_H
#define MDL_EFFECT_CALLEES_H

#include "type.h"

/* True prototypes of engine routines mdlEffect.c calls. Where retail call sites in one address range
 * need a different argument conversion than the rest, docs/mdlEffect_tu_boundary_evidence.md lists them. */



u32 FUN_00316910(u16 type, u16 id, u32 mode);

u32 FUN_00316bd0(u16 type, u16 id, u32 first, u32 second, u32 mode);

u32 FUN_00316e00(u16 type, u16 id, u32 readMode);

u32 func_00491880(void);

u32 FUN_004920a0(u32 handle);

u32 func_00493710(u32 a, u32 b, u32 c);

u32 func_00494be0(void);

RwFrame* func_004caf10(void);

void FUN_004cb7f0(u32 frame, void *matrix, u32 combineOp);


f32 FUN_0052e878(f32 value);




void FUN_003189f0(u32 model, u32 slotIdx, f32 speed);


void RpClumpForAllAtomics(u32 clump, void *callback, void *data);

#endif
