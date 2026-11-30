/* RenderWare 3.7 library code: the retail bytes link as they are. The functions keep their names and signatures here
 * and are to be re-decompiled from the binary. */
#include "include_asm.h"
#include "rw/rwlibtypes.h"

RwCamera *CameraUpdateZShiftScale(RwCamera *camera);
// FUN_004C89A0 NONMATCHING
INCLUDE_ASM("rw/b119/core/bacamera", CameraUpdateZShiftScale);

RwCamera *func_004c9270(RwCamera *camera); /* CameraBuildPerspViewMatrix */
// FUN_004C9270 NONMATCHING
INCLUDE_ASM("rw/b119/core/bacamera", func_004c9270);

RwCamera *func_004c9940(RwCamera *camera); /* CameraBuildParallelViewMatrix */
// FUN_004C9940 NONMATCHING
INCLUDE_ASM("rw/b119/core/bacamera", func_004c9940);

RwCamera *CameraEndUpdate(RwCamera *camera);
// FUN_004C9B40 NONMATCHING
INCLUDE_ASM("rw/b119/core/bacamera", CameraEndUpdate);

RwCamera *RwCameraSetViewOffset(RwCamera *camera, const RwV2d *offset);
// FUN_004C9D20 NONMATCHING
INCLUDE_ASM("rw/b119/core/bacamera", RwCameraSetViewOffset);

RwCamera *RwCameraSetNearClipPlane(RwCamera *camera, RwReal nearClip);
// FUN_004C9D70 NONMATCHING
INCLUDE_ASM("rw/b119/core/bacamera", RwCameraSetNearClipPlane);

RwCamera *RwCameraSetFarClipPlane(RwCamera *camera, RwReal farClip);
// FUN_004C9DB0 NONMATCHING
INCLUDE_ASM("rw/b119/core/bacamera", RwCameraSetFarClipPlane);

RwFrustumTestResult RwCameraFrustumTestSphere(const RwCamera *camera, const RwSphere *sphere);
// FUN_004C9DF0 NONMATCHING
INCLUDE_ASM("rw/b119/core/bacamera", RwCameraFrustumTestSphere);

RwCamera *func_004c9ed0(RwCamera *camera, void *dev, RwUInt32 flags); /* RwCameraShowRaster */
// FUN_004C9ED0 NONMATCHING
INCLUDE_ASM("rw/b119/core/bacamera", func_004c9ed0);

RwCamera *RwCameraSetProjectionType(RwCamera *camera, RwCameraProjection projection); /* RwCameraSetProjection */
// FUN_004C9F00 NONMATCHING
INCLUDE_ASM("rw/b119/core/bacamera", RwCameraSetProjectionType);

RwCamera *RwCameraSetViewWindow(RwCamera *camera, const RwV2d *viewWindow);
// FUN_004C9F90 NONMATCHING
INCLUDE_ASM("rw/b119/core/bacamera", RwCameraSetViewWindow);

RwBool func_00494760(RwCamera *camera); /* RwCameraDestroy */
// FUN_00494760 NONMATCHING
INCLUDE_ASM("rw/b119/core/bacamera", func_00494760);

RwBool func_004ca030(RwCamera *camera); /* RwCameraDestroy */
// FUN_004CA030 NONMATCHING
INCLUDE_ASM("rw/b119/core/bacamera", func_004ca030);
