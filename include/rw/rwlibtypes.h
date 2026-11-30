#ifndef RWLIBTYPES_H
#define RWLIBTYPES_H

#include "rw/rwcore.h"
#include "rw/rpworld.h"

/* Names the signatures of the RenderWare library functions that link from retail (src/rw/b119) use and the other
 * headers do not declare. Those units are declarations only, so no layout is needed: every structure below is
 * passed by pointer. */

typedef struct RwChunkHeaderInfo RwChunkHeaderInfo;
typedef struct RwSList RwSList;
typedef struct RpAtomic RpAtomic;
typedef struct RpGeometry RpGeometry;
typedef struct RpTriangle RpTriangle;
typedef struct RpMaterialList RpMaterialList;
typedef struct RwBBox RwBBox;
typedef struct RwError RwError;
typedef struct RwFreeList RwFreeList;
typedef struct RwPluginRegistry RwPluginRegistry;
typedef struct RwResEntry RwResEntry;
typedef struct RwTexDictionary RwTexDictionary;
typedef struct rwFrameList rwFrameList;
typedef struct rwResources rwResources;
typedef struct RxPipeline RxPipeline;
typedef struct RxPipelineNode RxPipelineNode;
typedef struct RpMesh RpMesh;
typedef struct RpMeshHeader RpMeshHeader;
typedef struct RpPlaneSector RpPlaneSector;
typedef struct RpSector RpSector;
typedef struct RpWorldSector RpWorldSector;

typedef enum RwStreamAccessType
{
    rwNASTREAMACCESS = 0,
    rwSTREAMREAD = 1,
    rwSTREAMWRITE = 2,
    rwSTREAMAPPEND = 3
} RwStreamAccessType;

typedef RwImage *(*RwImageCallBackRead)(const RwChar *);
typedef RwImage *(*RwImageCallBackWrite)(RwImage *, const RwChar *);
typedef RwTexture *(*RwTextureCallBack)(RwTexture *, void *);
typedef RwBool (*RwPluginDataChunkAlwaysCallBack)(void *, RwInt32, RwInt32);
typedef RwInt32 (*RwPluginDataChunkGetSizeCallBack)(const void *, RwInt32, RwInt32);
typedef RwStream *(*RwPluginDataChunkReadCallBack)(RwStream *, RwInt32, void *, RwInt32, RwInt32);
typedef RwBool (*RwPluginDataChunkRightsCallBack)(void *, RwInt32, RwInt32, RwUInt32);
typedef RwStream *(*RwPluginDataChunkWriteCallBack)(RwStream *, RwInt32, const void *, RwInt32, RwInt32);
typedef void *(*RwPluginObjectConstructor)(void *, RwInt32, RwInt32);
typedef void *(*RwPluginObjectCopy)(void *, const void *, RwInt32, RwInt32);
typedef void *(*RwPluginObjectDestructor)(void *, RwInt32, RwInt32);
typedef RpLight *(*RpLightCallBack)(RpLight *, void *);
typedef RpMesh *(*RpMeshCallBack)(RpMesh *, RpMeshHeader *, void *);
typedef RpWorldSector *(*RpWorldSectorCallBackRender)(RpWorldSector *);

#endif
