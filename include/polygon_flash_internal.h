#ifndef POLYGON_FLASH_INTERNAL_H
#define POLYGON_FLASH_INTERNAL_H

#include "type.h"
#include "sce/eetypes.h"
#include "Graphics/Model/mdlEffectTypes.h"
#include "effect_vu0_internal.h"
#include "effect_mesh_internal.h"
#include "eff_geometry_block_internal.h"

/* Layouts recovered in the Persona 4 effPolygonFlash.c twin (identical retail bytes). */

/* 4-byte color, copied field-by-field by retail. */
typedef RwRGBA Color4;

/* Common flash instance header: the quad-copy allocator reserves 0x50 bytes
 * before its variable parameter payload; all emitters read these same slots. */
typedef struct FlashEffect {
    f32 position[4], rotation[4];
    f32 scale[4];
    s32 color;
    u32 frame;
    u32 kind;
    u8 *state;
    u8 *parameters;
    u8 pad44[0xC];
} FlashEffect;

/* Allocation header that comes before the variant-sized particle array. */
typedef struct FlashBlock {
    u8 *particles;
    EffGeometryBlock *geometry;
    void *allocation;
    u8 padC[4];
} FlashBlock;

/* Shared parameter prefix. Variant motion fields follow the two colors. */
typedef struct FlashParameters {
    EffectTintKeys tint;
    u32 lastFrame;
    s32 vertexCount;
    u8 pad3C[8];
    f32 fadeIn, fadeOut;
    s32 life, births;
    u8 recycle, burst, geometryFlag;
    u8 pad57;
    u32 innerColor, outerColor;
    /* Motion payloads vary by flash kind. Preserve the observed scalar types;
     * the period/reverse alternatives occupy the same slots in other kinds. */
    f32 unk60, unk64, unk68, unk6C;
    union {
        f32 scalar;
        s32 period; /* only the kind that repeats */
    } unk70;
    f32 unk74, unk78, unk7C, unk80;
    union { f32 scalar; u8 reverse; } unk84;
    f32 unk88, unk8C, unk90;
    union { f32 scalar; u8 reverse; } unk94;
    f32 unk98, unk9C, unkA0, unkA4;
} FlashParameters;

/* Four texture-coordinate pairs are filled per 0x20-byte quad. */
typedef struct FlashUvQuad {
    f32 coordinates[8];
} FlashUvQuad;


typedef struct FlashRotatingParticle {
    s32 age;
    f32 angularVelocity;
    f32 angle;
    f32 radius;
    f32 width;
    f32 length;
} FlashRotatingParticle;

typedef struct FlashRotatingState {
    FlashRotatingParticle *particles;
    EffGeometryBlock *geometryOwner;
    void *allocation;
    u8 reserved[4];
} FlashRotatingState;

typedef struct FlashRotatingConfig {
    u8 prefix[0x34];
    u32 lastFrame;
    s32 count;
    u8 reserved3c[8];
    f32 fadeIn;
    f32 fadeOut;
    s32 life;
    s32 births;
    u8 recycle;
    u8 burst;
    u8 reserved56[2];
    u32 innerColor;
    u32 outerColor;
    f32 width;
    f32 length;
    f32 sizeRandomness;
    f32 radius;
    f32 radiusRandomness;
    f32 angularVelocity;
    f32 angularRandomness;
    f32 angularAcceleration;
} FlashRotatingConfig;

typedef struct FlashVertex {
    f32 x, y, z;
} FlashVertex;

typedef char FlashRotatingParticleSize[(sizeof(FlashRotatingParticle) == 0x18) ? 1 : -1];
typedef char FlashRotatingStateSize[(sizeof(FlashRotatingState) == 0x10) ? 1 : -1];
typedef char FlashRotatingConfigSize[(sizeof(FlashRotatingConfig) == 0x80) ? 1 : -1];
typedef char FlashVertexSize[(sizeof(FlashVertex) == 0x0c) ? 1 : -1];

/* The inclusive colour-fill bound reproduces retail's branch shape; see docs/matching.md. */
typedef struct FlashRadialParticle {
    s32 age;
    f32 velocity;
    f32 angle;
    f32 firstRadius;
    f32 secondRadius;
    f32 baseRadius;
    f32 width;
} FlashRadialParticle;

typedef struct FlashRadialState {
    FlashRadialParticle *particles;
    EffGeometryBlock *geometryOwner;
    void *allocation;
    u8 reserved[4];
} FlashRadialState;

typedef struct FlashRadialConfig {
    u8 prefix[0x34];
    u32 lastFrame;
    s32 count;
    u8 reserved3c[8];
    f32 fadeIn;
    f32 fadeOut;
    s32 life;
    s32 births;
    u8 recycle;
    u8 burst;
    u8 reserved56[2];
    u32 innerColor;
    u32 outerColor;
    f32 width;
    f32 unused64;
    f32 sizeRandomness;
    f32 radius;
    f32 radiusRandomness;
    f32 baseRadius;
    f32 baseRandomness;
    f32 velocity;
    f32 velocityRandomness;
    f32 acceleration;
    u8 reverse;
    u8 reserved89[3];
} FlashRadialConfig;

typedef char FlashRadialStateSize[(sizeof(FlashRadialState) == 0x10) ? 1 : -1];
typedef char FlashRadialParticleSize[(sizeof(FlashRadialParticle) == 0x1c) ? 1 : -1];
typedef char FlashRadialConfigSize[(sizeof(FlashRadialConfig) == 0x8c) ? 1 : -1];

typedef struct FlashEvolvingRadialParticle {
    s32 age;
    f32 angularVelocity, verticalVelocity, angle;
    f32 firstRadius, secondRadius, baseRadius, radiusStep, width;
    u8 reserved24[8];
} FlashEvolvingRadialParticle;
typedef struct FlashEvolvingRadialState {
    FlashEvolvingRadialParticle *particles;
    EffGeometryBlock *geometryOwner;
    void *allocation;
    u8 reserved[4];
} FlashEvolvingRadialState;
typedef struct FlashEvolvingRadialConfig {
    u8 prefix[0x34];
    u32 lastFrame;
    s32 count;
    u8 reserved3c[8];
    f32 fadeIn, fadeOut;
    s32 life, births;
    u8 recycle, burst;
    u8 reserved56[2];
    u32 innerColor, outerColor;
    f32 width, unused64, sizeRandomness;
    f32 radius, radiusRandomness;
    f32 startRadius, startRadiusRandomness, endRadius, endRadiusRandomness;
    f32 verticalVelocity, verticalRandomness, angularAcceleration;
    f32 angularVelocity, angularRandomness, gravity;
} FlashEvolvingRadialConfig;
typedef char FlashEvolvingRadialParticleSize[(sizeof(FlashEvolvingRadialParticle)==0x2c)?1:-1];
typedef char FlashEvolvingRadialConfigSize[(sizeof(FlashEvolvingRadialConfig)==0x9c)?1:-1];

typedef struct FlashTexturedDirectionalParticle {
    s32 age;
    f32 angularVelocity;
    f32 angle;
    f32 length;
    f32 angularOffset;
    f32 width;
} FlashTexturedDirectionalParticle;

typedef struct FlashTexturedDirectionalState {
    FlashTexturedDirectionalParticle *particles;
    EffGeometryBlock *geometry;
    void *allocation;
    u8 reserved[4];
} FlashTexturedDirectionalState;

typedef struct FlashTexturedDirectionalAllocation {
    FlashTexturedDirectionalState state;
    FlashTexturedDirectionalParticle particles[];
} FlashTexturedDirectionalAllocation;

typedef struct FlashCenteredStripParticle {
    s32 age;
    f32 angle;
    f32 angularVelocity;
    f32 length;
    f32 lengthStep;
    f32 radius;
    f32 radiusStep;
    f32 inclination;
    f32 inclinationStep;
    f32 width;
} FlashCenteredStripParticle;

typedef struct FlashCenteredStripState {
    FlashCenteredStripParticle *particles;
    EffGeometryBlock *geometry;
    void *allocation;
    u8 reserved[4];
} FlashCenteredStripState;

typedef struct FlashCenteredStripAllocation {
    FlashCenteredStripState state;
    FlashCenteredStripParticle particles[];
} FlashCenteredStripAllocation;

typedef struct FlashBoxParticle {
    s32 age;
    f32 angle;
    f32 angularVelocity;
    f32 length;
    f32 lengthStep;
    f32 radius;
    f32 radiusStep;
    f32 inclination;
    f32 inclinationStep;
    f32 baseWidth;
    f32 tipWidth;
} FlashBoxParticle;

typedef struct FlashBoxState {
    FlashBoxParticle *particles;
    EffGeometryBlock *geometry;
    void *allocation;
    u8 reserved[4];
} FlashBoxState;

typedef struct FlashBoxAllocation {
    FlashBoxState header;
    FlashBoxParticle particles[];
} FlashBoxAllocation;

typedef struct FlashAgedBoxParticle {
    s32 age;
    f32 angularVelocity;
    f32 angle;
    f32 length;
    f32 radius;
    f32 radiusStep;
    f32 inclination;
    f32 width;
} FlashAgedBoxParticle;

typedef struct FlashAgedBoxState {
    FlashAgedBoxParticle *particles;
    EffGeometryBlock *geometry;
    void *allocation;
    u8 reserved[4];
} FlashAgedBoxState;

typedef struct FlashAgedBoxAllocation {
    FlashAgedBoxState state;
    FlashAgedBoxParticle particles[];
} FlashAgedBoxAllocation;

#endif
