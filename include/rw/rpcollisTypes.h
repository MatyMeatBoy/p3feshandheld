#ifndef RPCOLLISTYPES_H
#define RPCOLLISTYPES_H

#include "rw/rwplcore.h"

/* The collision query types of rw/world/rpcollis.h that field code builds (RpIntersection), and the SDK line (rw/plcore/bageomet.h's
 * RwLine) it holds. Kept apart from rw/rpworldTypes.h so that a header that only passes a ray does not pull the geometry prototypes. */

typedef struct RwLine
{
    RwV3d start; // 0x00
    RwV3d end;   // 0x0c
} RwLine;

typedef enum
{
    rpINTERSECTNONE = 0,
    rpINTERSECTLINE = 1,
    rpINTERSECTPOINT = 2,
    rpINTERSECTSPHERE = 3,
    rpINTERSECTBOX = 4,
    rpINTERSECTATOMIC = 5
} RpIntersectType;

/* The SDK's 24-byte payload with four-byte alignment (pack(4)); 'type' selects the live member. */
#pragma push
#pragma pack(4)
typedef struct RpIntersection
{
    union /* tagged: type */
    {
        RwLine line;
        RwV3d point;
        RwSphere sphere;
        struct
        {
            RwV3d sup;
            RwV3d inf;
        } box;
        void* object;
    } t;
    RpIntersectType type;
} RpIntersection;
#pragma pop

#endif
