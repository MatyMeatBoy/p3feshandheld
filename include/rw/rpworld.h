#ifndef RPWORLD_H
#define RPWORLD_H

#include "rw/rwcore.h"

typedef struct RpWorld RpWorld; // TODO

#define rpCLUMP 2

typedef struct RpClump RpClump;

typedef RpClump* (*RpClumpCallBack)(RpClump* clump, void* data);

// 44 bytes
struct RpClump
{
    RwObject object;          // 0x00
    RwLinkList atomicList;    // 0x08
    RwLinkList lightList;     // 0x10
    RwLinkList cameraList;    // 0x18
    RwLLLink inWorldLink;     // 0x20
    RpClumpCallBack callback; // 0x28
};

RpClump* RpClumpClone(RpClump* clump);
RwBool RpClumpDestroy(RpClump* clump);

typedef struct RpMaterial RpMaterial;
RpMaterial* RpMaterialSetTexture(RpMaterial* material, RwTexture* texture);

// 60 bytes
typedef struct RpLight
{
    RwObjectHasFrame object;  // 0x00
    RwReal radius;            // 0x14
    RwRGBAReal color;         // 0x18
    RwLinkList minusCosAngle; // 0x28
    RwLLLink inWorld;         // 0x30
    RwUInt16 lightFrame;      // 0x38
    RwUInt16 pad;             // 0x3a
} RpLight;

RpLight* RpLightSetColor(RpLight* light, const RwRGBAReal* color);

/* The RenderWare light flag macros (world/balight.h): setting returns the light, so the light expression is
 * evaluated twice, like in the SDK. */
#define RpLightSetFlags(_light, _flags) ((((_light)->object.object.flags) = (RwUInt8)(_flags)), (_light))
#define RpLightGetFlags(_light) ((_light)->object.object.flags)

RpWorld* RpWorldAddCamera(RpWorld* world, RwCamera* camera);
RpWorld* RpWorldRemoveCamera(RpWorld* world, RwCamera* camera);
RpWorld* RpWorldAddLight(RpWorld* world, RpLight* light);
RpWorld* RpWorldRemoveLight(RpWorld* world, RpLight* light);
/* Renders the world through the render-callback driver (func_0049c330 with func_00499320); returns the world. */
RpWorld* func_0049a250(RpWorld* world);

#endif