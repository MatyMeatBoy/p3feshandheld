#include "mw_harvest_compat.h"
#include "include_asm.h"
#include "rw/rtquat.h"
#include "temporary.h"

typedef void (*RtQuatMatrixHelper)(RtQuat* quat, const RwMatrix* matrix);

// FUN_004bdcb0 NONMATCHING

#ifdef NON_MATCHING
RwBool RtQuatConvertFromMatrix(RtQuat* quat, const RwMatrix* matrix)
{
    RwReal s;
    RwReal h;
    RwReal trace;
    RwReal zero;
    RwBool result;
    RtQuatMatrixHelper helper;

    result = (quat != NULL) && (matrix != NULL);
    if (result)
    {
        zero = 0.0f;
        trace = matrix->right.x + (matrix->up.y + matrix->at.z);
        if (!(trace <= zero))
        {
            s = sqrtf(1.0f + trace);
            h = 0.5f / s;
            quat->real = 0.5f * s;
            quat->imag.x = h * (matrix->up.z - matrix->at.y);
            quat->imag.y = h * (matrix->at.x - matrix->right.z);
            quat->imag.z = h * (matrix->right.y - matrix->up.x);
        }
        else
        {
            if (!(matrix->right.x <= matrix->up.y))
            {
                if (!(matrix->right.x <= matrix->at.z))
                {
                    helper = (RtQuatMatrixHelper)((u8*)0x004c0000 - 0x24d0);
                }
                else
                {
                    helper = (RtQuatMatrixHelper)((u8*)0x004c0000 - 0x23d0);
                }
            }
            else if (!(matrix->up.y <= matrix->at.z))
            {
                helper = (RtQuatMatrixHelper)((u8*)0x004c0000 - 0x2450);
            }
            else
            {
                helper = (RtQuatMatrixHelper)((u8*)0x004c0000 - 0x23d0);
            }
            helper(quat, matrix);
        }
    }
    return result;
}
#else
RwBool RtQuatConvertFromMatrix(RtQuat* quat, const RwMatrix* matrix);
INCLUDE_ASM("rw/rtquat", RtQuatConvertFromMatrix);
#endif
/* Retail forwards the axis, angle and combine mode to the quaternion/matrix helpers. */
// FUN_004BDDE0 NONMATCHING
INCLUDE_ASM("rw/rtquat", RtQuatRotate);
// FUN_004be1e0 NONMATCHING
#ifdef NON_MATCHING
RwV3d* RtQuatTransformVectors(RwV3d* vectorsOut, const RwV3d* vectorsIn, const RwInt32 numPoints, const RtQuat* quat)
{
    RwV3d* result;
    RwReal w;
    RwReal x;
    RwReal y;
    RwReal z;
    RwReal vectorScale;
    RwReal twoXW;
    RwReal twoYW;
    RwReal twoZW;
    RwReal inX;
    RwReal inY;
    RwReal inZ;
    RwReal twoDot;
    RwReal outX;
    RwReal outY;
    RwReal outZ;
    RwInt32 i;

    result = vectorsOut;
    w = quat->real;
    y = quat->imag.y;
    x = quat->imag.x;
    z = quat->imag.z;
    vectorScale = (w * w) - ((y * y + x * x) + z * z);
    twoXW = (x + x) * w;
    twoYW = (y + y) * w;
    twoZW = (z + z) * w;

    if (numPoints > 0)
    {
        i = 0;
        do
        {
            inY = vectorsIn->y;
            inX = vectorsIn->x;
            inZ = vectorsIn->z;
            twoDot = ((y + y) * inY + (x + x) * inX) + (z + z) * inZ;
            outX = twoYW * inZ - twoZW * inY;
            outY = twoZW * inX - twoXW * inZ;
            outZ = twoXW * inY - twoYW * inX;
            outX = (x * twoDot + outX) + inX * vectorScale;
            outY = (y * twoDot + outY) + inY * vectorScale;
            outZ = (z * twoDot + outZ) + inZ * vectorScale;
            vectorsOut->x = outX;
            vectorsOut->y = outY;
            vectorsOut->z = outZ;
            vectorsIn++;
            vectorsOut++;
            i++;
        } while (i < numPoints);
    }

    return result;
}
#else
RwV3d* RtQuatTransformVectors(RwV3d* vectorsOut, const RwV3d* vectorsIn, const RwInt32 numPoints, const RtQuat* quat);
INCLUDE_ASM("rw/rtquat", RtQuatTransformVectors);
#endif
