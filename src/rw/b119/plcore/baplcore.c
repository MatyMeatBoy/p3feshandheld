/* RenderWare 3.7 library code: the retail bytes link as they are. The functions keep their names and signatures here
 * and are to be re-decompiled from the binary. */
#include "include_asm.h"
#include "rw/rwlibtypes.h"

RwBool _rwDeviceSystemRequest(RwDevice *device, RwInt32 requestID, void *pOut, void *pInOut, RwInt32 numIn);
// FUN_004CA3E0 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/baplcore", _rwDeviceSystemRequest);

RwInt32 func_00492d00(RwUInt32 pluginID); /* RwEngineGetPluginOffset */
// FUN_00492D00 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/baplcore", func_00492d00);

RwInt32 func_005024f0(RwUInt32 pluginID); /* RwEngineGetPluginOffset */
// FUN_005024F0 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/baplcore", func_005024f0);

RwVideoMode *func_004ca560(RwVideoMode *modeinfo, RwInt32 modeIndex); /* RwEngineGetVideoModeInfo */
// FUN_004CA560 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/baplcore", func_004ca560);

RwInt32 func_004ca5b0(void); /* RwEngineGetCurrentVideoMode */
// FUN_004CA5B0 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/baplcore", func_004ca5b0);
