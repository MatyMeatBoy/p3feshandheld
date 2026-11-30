#ifndef KWLN_H
#define KWLN_H

#include "Utils.h"
#include "Kosaka/k_assert.h"
#include "rw/rpworld.h"

typedef struct KwlnTask KwlnTask;

#define SCREEN_WIDTH  640
#define SCREEN_HEIGHT 448

#define DEG_TO_RAD(deg) (gPI * (deg) / 180.0f)
#define RAD_TO_DEG(rad) (gRadToDegFactor * (rad))

// Degrees wrap: true while `degrees` has not passed a half turn. The wrap loops in h_cutin.c and datCalendar.c test the negation.
static inline s32 kwlnDegreesWithinHalfTurn(f32 degrees)
{
    return !(degrees > 180.0f);
}

#define KWLN_FLAG_2DDRAW (1 << 0)  // 0x01
#define KWLN_FLAG_3DDRAW (1 << 1)  // 0x02
#define KWLN_FLAG_ERR    (1 << 30) // 0x40000000

extern u32 gT0CountVal;
extern u8 gFogAlpha;
extern u8 gFogGreen;
extern u8 gFogBlue;
extern u8 gFogRed;
extern u32 gFogEnabled;

extern u32 gCurrWorldIdx;

/* Frame counters kwln.c increments once per frame (cleared together); k_support, y_timeLimit and the RenderWare plugins read the first. */
extern u32 gFrameCount;                     // 007ce108
extern u32 gFrameCount2;                    // 007ce10c

extern f32 g18deg;
extern f32 gRadToDegFactor;
extern f32 gPI;
extern f32 gPI2;   /* a second pooled pi, 0x007caf38, read by code retail compiled in other units */
extern f32 gTwoPi; /* 0x007caee8 */
extern f32 gHalfPi; /* 0x007cae00, pi / 2 */
extern f32 gUnk_007cadd0;
extern f32 gRadToDegFactor2;
extern f32 gAspectRatio;

/* Pooled single-precision constants (the float literal pool entries retail code reads through gp; an inlined literal does not
 * reproduce their addresses), named by value. */
extern f32 gPooledFloat_0p8;              // 007cad74
extern f32 gPooledFloat_0p55;             // 007cad80
extern f32 gPooledFloat_0p35;             // 007cad88
extern f32 gOneOver255Alt;                // 007cae4c
extern f32 gTwoPi2;                       // 007cae50
extern f32 gNegPI;                        // 007caeac
extern f32 gNegHalfPi;                    // 007caeec
extern f32 gPooledFloat_0p82;             // 007caef0
extern f32 gFltMax;                       // 007caefc
extern f32 gDegToRad;                     // 007caf14
extern f32 gPooledFloat_1p079;            // 007caf20
extern f32 gPooledFloat_n0p08;            // 007caf28
extern f32 gPooledFloat_1p08;             // 007caf2c
extern f32 gRadToDegFactor3;              // 007cafa0
extern f32 gPooledFloat_0p2;              // 007cafec
extern f32 gPooledFloat_0p05;             // 007cb0b8
extern f32 gPooledFloat_0p787;            // 007cb164

void kwlnMain();
void kwlnInitGameData();
void kwlnInitPS2Systems();
void kwlnInitRenderer(void);
void kwln00198010();
u8 kwlnUpdate();

void kwlnPushCommonRenderStates();
RpWorld* kwlnGetWorld(u32 worldIdx);
RpLight* kwlnGetAmbientLight(void);
RpLight* kwlnGetDirectionalLight(void);
RpLight* func_00198580(void);
RwCamera* kwlnGetMainCamera(void);
RwRGBA* kwlnGetClearColor();
void kwlnSetClearColor(u8 r, u8 g, u8 b, u8 a);
u32 kwlnGetFlags();
void kwlnSetFlags(u32 flag, u32 enabled);

inline RwCamera* kwlnCameraBeginUpdate()
{
    return RwCameraBeginUpdate(kwlnGetMainCamera());
}

inline RwCamera* kwlnCameraEndUpdate()
{
    return RwCameraEndUpdate(kwlnGetMainCamera());
}
void func_001985e0(u8 r, u8 g, u8 b, u8 a);

#endif