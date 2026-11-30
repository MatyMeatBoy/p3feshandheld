#ifndef RPWORLDTYPES_H
#define RPWORLDTYPES_H

#include "rw/rwcore.h"
#include "rw/rpgeometry.h"
#include "rw/rpcollisTypes.h"

/* The RenderWare world-plugin structs the shadow code reads and writes: RpAtomic (rw/world/baclump.h), RpGeometry, RpMorphTarget
 * and RpTriangle (rw/world/bageomet.h), RpMaterial (rw/world/bamateri.h) with the SDK's member names and offsets. The SDK headers
 * themselves (include/rw/world/*.h) cannot be included in this tree (angle-bracket includes, RWFORCEENUMSIZEINT), so this is the
 * one shared declaration; spans no code here touches are named opaque members. RpIntersection (rw/world/rpcollis.h) is not among
 * the SDK headers in include/. */

typedef struct RpAtomic RpAtomic;
typedef struct RpMorphTarget RpMorphTarget;
typedef struct RpMaterial RpMaterial;
typedef struct RpTriangle RpTriangle;
typedef struct RpClump RpClump;

typedef RpAtomic* (*RpAtomicCallBackRender)(RpAtomic* atomic);

// 0x14 bytes. Morph-target blend state of an atomic
typedef struct RpInterpolator
{
    RwInt32 flags;            // 0x00
    RwInt16 startMorphTarget; // 0x04
    RwInt16 endMorphTarget;   // 0x06
    RwReal time;              // 0x08
    RwReal recipTime;         // 0x0c
    RwReal position;          // 0x10
} RpInterpolator;

// 0x70 bytes
struct RpAtomic
{
    RwObjectHasFrame object;            // 0x00
    void* repEntry;                     // 0x14. RwResEntry*
    RpGeometry* geometry;               // 0x18
    RwSphere boundingSphere;            // 0x1c
    RwSphere worldBoundingSphere;       // 0x2c
    RpClump* clump;                     // 0x3c
    RwLLLink inClumpLink;               // 0x40
    RpAtomicCallBackRender renderCallBack; // 0x48
    RpInterpolator interpolator;        // 0x4c
    RwUInt16 renderFrame;               // 0x60
    RwUInt16 pad;                       // 0x62
    RwLLLink llWorldSectorsInAtomic;    // 0x64. RwLinkList
    void* pipeline;                     // 0x6c. RxPipeline*
};

struct RpTriangle
{
    RwUInt16 vertIndex[3]; // 0x00
    RwUInt16 matIndex;     // 0x06
};

struct RpMorphTarget
{
    RpGeometry* parentGeom;  // 0x00
    RwSphere boundingSphere; // 0x04
    RwV3d* verts;            // 0x14
    RwV3d* normals;          // 0x18
};

/* Native three-real material coefficients (rw/plcore/batypes.h). */
typedef struct RwSurfaceProperties
{
    RwReal ambient;  // 0x00
    RwReal specular; // 0x04
    RwReal diffuse;  // 0x08
} RwSurfaceProperties;

// 0x1c bytes
struct RpMaterial
{
    RwTexture* texture;               // 0x00
    RwRGBA color;                     // 0x04
    void* pipeline;                   // 0x08. RxPipeline*
    RwSurfaceProperties surfaceProps; // 0x0c
    RwInt16 referenceCount;           // 0x18. The SDK's refCount
    RwInt16 pad1A;                    // 0x1a
};

typedef struct RpMaterialList
{
    RpMaterial** materials; // 0x00
    RwInt32 numMaterials;   // 0x04
    RwInt32 space;          // 0x08
} RpMaterialList;

#define rwMAXTEXTURECOORDS 8

/* RpWorld (rw/world/baworld.h): the prefix this tree reads. */
typedef struct RpWorld
{
    RwObject object;        // 0x00
    RwUInt32 flags;         // 0x08
    RwInt32 renderOrder;    // 0x0c
    RpMaterialList matList; // 0x10
} RpWorld;

// 0x60 bytes
struct RpGeometry
{
    RwObject object;                 // 0x00
    RwUInt32 flags;                  // 0x08
    RwUInt16 lockedSinceLastInst;    // 0x0c
    RwInt16 refCount;                // 0x0e
    RwInt32 numTriangles;            // 0x10
    RwInt32 numVertices;             // 0x14
    RwInt32 numMorphTargets;         // 0x18
    RwInt32 numTexCoordSets;         // 0x1c
    RpMaterialList matList;          // 0x20
    RpTriangle* triangles;           // 0x2c
    RwRGBA* preLitLum;               // 0x30
    RwV2d* texCoords[rwMAXTEXTURECOORDS]; // 0x34
    void* mesh;                      // 0x54. RpMeshHeader*
    void* repEntry;                  // 0x58. RwResEntry*
    RpMorphTarget* morphTarget;      // 0x5c
};

#endif
