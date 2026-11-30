/* RenderWare 3.7 library code: the retail bytes link as they are. The functions keep their names and signatures here
 * and are to be re-decompiled from the binary. */
#include "include_asm.h"
#include "rw/rwlibtypes.h"

RwRaster *func_004cde00(RwRaster *raster); /* RwRasterUnlock */
// FUN_004CDE00 NONMATCHING
INCLUDE_ASM("rw/b119/core/baraster", func_004cde00);

RwRaster *func_004cde40(RwRaster *raster); /* RwRasterUnlockPalette */
// FUN_004CDE40 NONMATCHING
INCLUDE_ASM("rw/b119/core/baraster", func_004cde40);

RwBool func_004cde90(RwRaster *raster); /* RwRasterDestroy */
// FUN_004CDE90 NONMATCHING
INCLUDE_ASM("rw/b119/core/baraster", func_004cde90);

RwUInt8 *func_004cdf30(RwRaster *raster, RwInt32 lockMode); /* RwRasterLockPalette */
// FUN_004CDF30 NONMATCHING
INCLUDE_ASM("rw/b119/core/baraster", func_004cdf30);

RwRaster *func_004cdfe0(RwRaster *raster, void *dev, RwUInt32 flags); /* RwRasterShowRaster */
// FUN_004CDFE0 NONMATCHING
INCLUDE_ASM("rw/b119/core/baraster", func_004cdfe0);

RwRaster *RwRasterCreate(RwInt32 width, RwInt32 height, RwInt32 depth, RwInt32 flags);
// FUN_004CE0F0 NONMATCHING
INCLUDE_ASM("rw/b119/core/baraster", RwRasterCreate);

RwUInt8 *func_004ce200(RwRaster *raster, RwUInt8 level, RwInt32 lockMode); /* RwRasterLock */
// FUN_004CE200 NONMATCHING
INCLUDE_ASM("rw/b119/core/baraster", func_004ce200);

void *func_004ce250(void *instance, RwInt32 offset, RwInt32 size); /* _rwRasterClose */
// FUN_004CE250 NONMATCHING
INCLUDE_ASM("rw/b119/core/baraster", func_004ce250);

void *func_004ce2c0(void *instance, RwInt32 offset, RwInt32 size); /* _rwRasterOpen */
// FUN_004CE2C0 NONMATCHING
INCLUDE_ASM("rw/b119/core/baraster", func_004ce2c0);
