#ifndef RTQUAT_H
#define RTQUAT_H

#include "rw/rwplcore.h"

// 16 bytes
typedef struct RtQuat
{
    RwV3d imag;  // 0x00 
    RwReal real; // 0x0c
} RtQuat;

#define RtQuatModulusSquaredMacro(q) ((q)->real * (q)->real + RwV3dDotProductMacro(&(q)->imag, &(q)->imag))

#define RtQuatConvertToMatrix(quat, mat)                                              \
    do                                                                                \
    {                                                                                 \
        RwReal qScale;                                                                \
        RwV3d qImagScaled;                                                            \
        RwV3d qRealScaled;                                                            \
        RwV3d qSquare;                                                                \
        RwV3d qCross;                                                                 \
                                                                                      \
        qScale = (RwReal)2 / RtQuatModulusSquaredMacro(quat);                         \
                                                                                      \
        RwV3dScale(&qImagScaled, &(quat)->imag, qScale);                              \
        RwV3dScale(&qRealScaled, &qImagScaled, (quat)->real);                         \
                                                                                      \
        qSquare.x = (quat)->imag.x * qImagScaled.x;                                   \
        qSquare.y = (quat)->imag.y * qImagScaled.y;                                   \
        qSquare.z = (quat)->imag.z * qImagScaled.z;                                   \
                                                                                      \
        qCross.x = (quat)->imag.y * qImagScaled.z;                                    \
        qCross.y = (quat)->imag.z * qImagScaled.x;                                    \
        qCross.z = (quat)->imag.x * qImagScaled.y;                                    \
                                                                                      \
        (mat)->right.x = (RwReal)1 - (qSquare.y + qSquare.z);                         \
        (mat)->right.y = qCross.z + qRealScaled.z;                                    \
        (mat)->right.z = qCross.y - qRealScaled.y;                                    \
                                                                                      \
        (mat)->up.x = qCross.z - qRealScaled.z;                                       \
        (mat)->up.y = (RwReal)1 - (qSquare.z + qSquare.x);                            \
        (mat)->up.z = qCross.x + qRealScaled.x;                                       \
                                                                                      \
        (mat)->at.x = qCross.y + qRealScaled.y;                                       \
        (mat)->at.y = qCross.x - qRealScaled.x;                                       \
        (mat)->at.z = (RwReal)1 - (qSquare.x + qSquare.y);                            \
                                                                                      \
        (mat)->pos.x = (RwReal)0;                                                     \
        (mat)->pos.y = (RwReal)0;                                                     \
        (mat)->pos.z = (RwReal)0;                                                     \
                                                                                      \
        rwMatrixSetFlags((mat), rwMATRIXTYPEORTHONORMAL & ~rwMATRIXINTERNALIDENTITY); \
    } while (0)

#define RtQuatUnitConvertToMatrix(quat, mat)                                          \
    do                                                                                \
    {                                                                                 \
        const RwReal qx = (quat)->imag.x;                                             \
        const RwReal qy = (quat)->imag.y;                                             \
        const RwReal qz = (quat)->imag.z;                                             \
        const RwReal qw = (quat)->real;                                               \
        RwV3d qSquare;                                                                \
        RwV3d qCross;                                                                 \
        RwV3d qRealImag;                                                              \
                                                                                      \
        qSquare.x = qx * qx;                                                          \
        qSquare.y = qy * qy;                                                          \
        qSquare.z = qz * qz;                                                          \
                                                                                      \
        qCross.x = qy * qz;                                                           \
        qCross.y = qz * qx;                                                           \
        qCross.z = qx * qy;                                                           \
                                                                                      \
        qRealImag.x = qw * qx;                                                        \
        qRealImag.y = qw * qy;                                                        \
        qRealImag.z = qw * qz;                                                        \
                                                                                      \
        (mat)->right.x = 1 - 2 * (qSquare.y + qSquare.z);                             \
        (mat)->right.y = 2 * (qCross.z + qRealImag.z);                                \
        (mat)->right.z = 2 * (qCross.y - qRealImag.y);                                \
                                                                                      \
        (mat)->up.x = 2 * (qCross.z - qRealImag.z);                                   \
        (mat)->up.y = 1 - 2 * (qSquare.x + qSquare.z);                                \
        (mat)->up.z = 2 * (qCross.x + qRealImag.x);                                   \
                                                                                      \
        (mat)->at.x = 2 * (qCross.y + qRealImag.y);                                   \
        (mat)->at.y = 2 * (qCross.x - qRealImag.x);                                   \
        (mat)->at.z = 1 - 2 * (qSquare.x + qSquare.y);                                \
                                                                                      \
        (mat)->pos.x = (RwReal)0;                                                     \
        (mat)->pos.y = (RwReal)0;                                                     \
        (mat)->pos.z = (RwReal)0;                                                     \
                                                                                      \
        rwMatrixSetFlags((mat), rwMATRIXTYPEORTHONORMAL & ~rwMATRIXINTERNALIDENTITY); \
    } while (0)

// 40 bytes. Slerp cache: the two quaternions (the second flipped to the shorter arc), the angle between them,
// and whether that angle is too small for the sine-weight path.
typedef struct RtQuatSlerpCache
{
    RtQuat raw[2];      // 0x00
    RwReal omega;       // 0x20
    RwInt32 nearlyZero; // 0x24
} RtQuatSlerpCache;

void func_004be310(const RtQuat* q1, const RtQuat* q2, RtQuatSlerpCache* cache); // RtQuatSlerpCreateCache

RwBool RtQuatConvertFromMatrix(RtQuat* quat, const RwMatrix* matrix);
RtQuat* RtQuatRotate(RtQuat* quat, const RwV3d* axis, RwReal angle, RwOpCombineType combineOp);
RwV3d* RtQuatTransformVectors(RwV3d* vectorsOut, const RwV3d* vectorsIn, const RwInt32 numPoints, const RtQuat* quat);

#endif