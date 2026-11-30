#ifndef UTTMX_H
#define UTTMX_H

#include "Utils.h"
#include "rw/rwplcore.h"
#include "h_maestro.h"
void func_0010e630(void* destination, const void* source, u32 size);
u32 H_Maestro_00111f30(s16* state);
void func_001120c0(void);
void* func_00112420(void* source);
f32 func_001126b0(MaestroRenderNode* sprite);
f32 func_00112740(MaestroRenderNode* sprite);
void func_00113a30(f32 depth, u32 color, f32 x, f32 y, s32 width, s32 height);
void func_00115350(f32 depth, u32 color, RwV2d point0, RwV2d point1, RwV2d point2, RwV2d point3, s32 alpha0, s32 alpha1, s32 alpha2, s32 alpha3);

#endif