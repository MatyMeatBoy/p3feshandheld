/* RenderWare 3.7 library code: the retail bytes link as they are. The functions keep their names and signatures here
 * and are to be re-decompiled from the binary. */
#include "include_asm.h"
#include "rw/rwlibtypes.h"

void *func_004cbc70(void *instance, RwInt32 offset, RwInt32 size); /* _rwImageClose */
// FUN_004CBC70 NONMATCHING
INCLUDE_ASM("rw/b119/core/baimage", func_004cbc70);

RwBool RwImageDestroy(RwImage *image);
// FUN_004CBEB0 NONMATCHING
INCLUDE_ASM("rw/b119/core/baimage", RwImageDestroy);

RwImage *func_004cbf20(RwImage *image); /* RwImageAllocatePixels */
// FUN_004CBF20 NONMATCHING
INCLUDE_ASM("rw/b119/core/baimage", func_004cbf20);

RwImage *RwImageFreePixels(RwImage *image);
// FUN_004CC050 NONMATCHING
INCLUDE_ASM("rw/b119/core/baimage", RwImageFreePixels);

RwImage *func_004cc0a0(RwImage *image); /* RwImageMakeMask */
// FUN_004CC0A0 NONMATCHING
INCLUDE_ASM("rw/b119/core/baimage", func_004cc0a0);

const RwChar *func_004cc5c0(const RwChar *path); /* RwImageSetPath */
// FUN_004CC5C0 NONMATCHING
INCLUDE_ASM("rw/b119/core/baimage", func_004cc5c0);

RwChar *func_004ccc30(RwChar *pathname, void *data); /* ImageDetermineExtender */
// FUN_004CCC30 NONMATCHING
INCLUDE_ASM("rw/b119/core/baimage", func_004ccc30);

RwBool func_004ccd50(const RwChar *extension, RwImageCallBackRead imageRead, RwImageCallBackWrite imageWrite); /* RwImageRegisterImageFormat */
// FUN_004CCD50 NONMATCHING
INCLUDE_ASM("rw/b119/core/baimage", func_004ccd50);

RwImage *func_004cd620(RwImage *destImage, const RwImage *sourceImage); /* RwImageCopy */
// FUN_004CD620 NONMATCHING
INCLUDE_ASM("rw/b119/core/baimage", func_004cd620);

RwImage *func_004cd940(RwImage *image); /* RwImageGammaCorrect */
// FUN_004CD940 NONMATCHING
INCLUDE_ASM("rw/b119/core/baimage", func_004cd940);
