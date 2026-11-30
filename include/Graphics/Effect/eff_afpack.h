#ifndef GRAPHICS_EFFECT_EFF_AFPACK_H
#define GRAPHICS_EFFECT_EFF_AFPACK_H

#include "Utils.h"
#include "Kernel/Kwln/kwlnTask.h"

void* AfPackUpdateAfterEffectRenderTask(KwlnTask* task);
struct BrRootSetupParams;
KwlnTask* func_001ef500(const struct BrRootSetupParams* params);

#endif