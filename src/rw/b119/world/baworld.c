/* RenderWare 3.7 library code: the retail bytes link as they are. The functions keep their names and signatures here
 * and are to be re-decompiled from the binary. */
#include "include_asm.h"
#include "rw/rwlibtypes.h"

void func_00499720(RpSector *sector); /* _rpWorldSectorDeinstanceAll */
// FUN_00499720 NONMATCHING
INCLUDE_ASM("rw/b119/world/baworld", func_00499720);

RpWorldSector *func_00499ca0(RpWorldSector *sector, RpLightCallBack callBack, void *pData); /* _rpWorldSectorForAllLocalLights */
// FUN_00499CA0 NONMATCHING
INCLUDE_ASM("rw/b119/world/baworld", func_00499ca0);

RpWorld *func_00499d30(RpWorld *world); /* _rpWorldSetupSectorBoundingBoxes */
// FUN_00499D30 NONMATCHING
INCLUDE_ASM("rw/b119/world/baworld", func_00499d30);

RpWorld *func_00499fd0(RpWorld *world); /* RpWorldLock */
// FUN_00499FD0 NONMATCHING
INCLUDE_ASM("rw/b119/world/baworld", func_00499fd0);

RpWorld *func_0049a3d0(RpWorld *world, RpWorldSectorCallBackRender fpCallBack); /* RpWorldSetSectorRenderCallBack */
// FUN_0049A3D0 NONMATCHING
INCLUDE_ASM("rw/b119/world/baworld", func_0049a3d0);
