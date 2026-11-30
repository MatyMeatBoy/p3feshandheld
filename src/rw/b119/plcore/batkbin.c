/* RenderWare 3.7 library code: the retail bytes link as they are. The functions keep their names and signatures here
 * and are to be re-decompiled from the binary. */
#include "include_asm.h"
#include "rw/rwlibtypes.h"

RwInt32 _rwPluginRegistryAddPluginStream(RwPluginRegistry *reg, RwUInt32 pluginID, RwPluginDataChunkReadCallBack readCB, RwPluginDataChunkWriteCallBack writeCB, RwPluginDataChunkGetSizeCallBack getSizeCB);
// FUN_004C5960 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/batkbin", _rwPluginRegistryAddPluginStream);

RwInt32 func_004c59b0(RwPluginRegistry *reg, RwUInt32 pluginID, RwPluginDataChunkAlwaysCallBack alwaysCB); /* _rwPluginRegistryAddPlgnStrmlwysCB */
// FUN_004C59B0 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/batkbin", func_004c59b0);

RwInt32 _rwPluginRegistryAddPlgnStrmRightsCB(RwPluginRegistry *reg, RwUInt32 pluginID, RwPluginDataChunkRightsCallBack rightsCB);
// FUN_004C5A00 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/batkbin", _rwPluginRegistryAddPlgnStrmRightsCB);

const RwPluginRegistry *_rwPluginRegistryReadDataChunks(const RwPluginRegistry *reg, RwStream *stream, void *object);
// FUN_004C5A50 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/batkbin", _rwPluginRegistryReadDataChunks);

const RwPluginRegistry *func_004c5c30(const RwPluginRegistry *reg, RwUInt32 id, void *obj, RwUInt32 extraData); /* _rwPluginRegistryInvokeRights */
// FUN_004C5C30 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/batkbin", func_004c5c30);

RwInt32 func_004c5cb0(const RwPluginRegistry *reg, const void *object); /* _rwPluginRegistryGetSize */
// FUN_004C5CB0 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/batkbin", func_004c5cb0);

const RwPluginRegistry *func_004c5ea0(const RwPluginRegistry *reg, RwStream *stream); /* _rwPluginRegistrySkipDataChunks */
// FUN_004C5EA0 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/batkbin", func_004c5ea0);
