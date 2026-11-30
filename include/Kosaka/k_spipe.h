#ifndef K_SPIPE_H
#define K_SPIPE_H

#include "Utils.h"

typedef struct KwlnTask KwlnTask;

KwlnTask* K_SPipe_Create3DDrwBeginTask(KwlnTask* draw3DTask);
KwlnTask* K_SPipe_Create3DDrwEndTask(KwlnTask* draw3DTask);

/* The raster display state: k_spipe.c's ShowRaster functions and the Draw3D task, and kwlnRoot.c's root update task. */
extern f32 gShowRasterPercent;              // 007ce150
extern f32 gShowRasterDelta;                // 007ce14c
extern f32 gShowRasterCurrent;              // 007ce148
extern KwlnTask* gDraw3DTask;               // 007ce134
extern u32 gShowRasterEnabled;              // 007ce130
extern u32 gShowRasterRasterB;              // 007ce11c
extern u32 gShowRasterRasterA;              // 007ce118
extern u32 gShowRasterResult;               // 007ce110
extern void* gShowRasterImage;              // 007ce104
extern u32 gShowRasterCurrentCount;         // 007ce100
extern u32 gShowRasterUpdatePending;        // 007ce0f8

#endif