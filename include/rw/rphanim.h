#ifndef RPHANIM_H
#define RPHANIM_H

#include "rw/rtanim.h"
#include "rw/rtquat.h"

// 16 bytes. Layout as the P4 twin carries it.
typedef struct RpHAnimNodeInfo
{
    RwUInt32 nodeID;    // 0x00
    RwUInt32 nodeIndex; // 0x04
    RwUInt32 flags;     // 0x08. Parent-stack push/pop control for the hierarchy update
    RwFrame* pFrame;    // 0x0c
} RpHAnimNodeInfo;


// Key frame types. The animation scheme's frames are RpHAnimInterpFrame headers followed by scheme data.
typedef struct RpHAnimKeyFrame RpHAnimKeyFrame;
struct RpHAnimKeyFrame
{
    RpHAnimKeyFrame* prevFrame; // 0x00
    RwReal time;                // 0x04
    RtQuat q;                   // 0x08
    RwV3d t;                    // 0x18
};

typedef struct RpHAnimInterpFrame RpHAnimInterpFrame;
struct RpHAnimInterpFrame
{
    RpHAnimKeyFrame* keyFrame1; // 0x00
    RpHAnimKeyFrame* keyFrame2; // 0x04
    RtQuat q;                   // 0x08
    RwV3d t;                    // 0x18
};

/* Flags of RpHAnimNodeInfo.flags: matrix stack control while the hierarchy is walked */
#define rpHANIMPOPPARENTMATRIX  0x01
#define rpHANIMPUSHPARENTMATRIX 0x02

/* RpHAnimHierarchy.flags */
enum RpHAnimHierarchyFlag
{
    rpHANIMHIERARCHYSUBHIERARCHY = 0x01,
    rpHANIMHIERARCHYNOMATRICES = 0x02,
    rpHANIMHIERARCHYUPDATEMODELLINGMATRICES = 0x1000,
    rpHANIMHIERARCHYUPDATELTMS = 0x2000,
    rpHANIMHIERARCHYLOCALSPACEMATRICES = 0x4000
};

typedef struct RpHAnimHierarchy RpHAnimHierarchy;

// 36 bytes
struct RpHAnimHierarchy
{
    RwInt32 flags;                     // 0x00
    RwInt32 numNodes;                  // 0x04
    RwMatrix* pMatrixArray;            // 0x08
    void* pMatrixArrayUnaligned;       // 0x0c
    RpHAnimNodeInfo* pNodeInfo;        // 0x10
    RwFrame* parentFrame;              // 0x14
    RpHAnimHierarchy* parentHierarchy; // 0x18
    RwInt32 rootParentOffset;          // 0x1c
    RtAnimInterpolator* currentAnim;   // 0x20
};

#define RpHAnimKeyFrameToMatrixMacro(mat, voidIFrame)                          \
    do                                                                         \
    {                                                                          \
        RpHAnimInterpFrame* unpackedFrame = (RpHAnimInterpFrame*)(voidIFrame); \
                                                                               \
        RtQuatUnitConvertToMatrix(&unpackedFrame->q, (mat));                   \
                                                                               \
        (mat)->pos.x = unpackedFrame->t.x;                                     \
        (mat)->pos.y = unpackedFrame->t.y;                                     \
        (mat)->pos.z = unpackedFrame->t.z;                                     \
    } while (0)

// RpHAnimKeyFrameToMatrix: the apply callback of the standard key frame scheme
void func_00464760(void* matrix, void* interpFrame);

RwBool func_004663d0(RpHAnimHierarchy* hierarchy);

#endif