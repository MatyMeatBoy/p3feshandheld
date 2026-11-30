/* RenderWare 3.7 library code: the retail bytes link as they are. The functions keep their names and signatures here
 * and are to be re-decompiled from the binary. */
#include "include_asm.h"
#include "rw/rwlibtypes.h"

RwBool func_004cf5c0(RwChar *name, RwChar *maskName, RwUInt8 mipLevel, RwInt32 format); /* TextureDefaultMipmapName */
// FUN_004CF5C0 NONMATCHING
INCLUDE_ASM("rw/b119/core/batextur", func_004cf5c0);

RwBool PalettizeImage(RwImage **image, RwInt32 depth);
// FUN_004CF690 NONMATCHING
INCLUDE_ASM("rw/b119/core/batextur", PalettizeImage);

RwBool PalettizeMipmaps(RwRGBA *MipPalette, RwImage *sourceImage, RwImage **mipArray, RwInt32 totalMipLevels, RwInt32 logpalsize);
// FUN_004CF790 NONMATCHING
INCLUDE_ASM("rw/b119/core/batextur", PalettizeMipmaps);

RwImage *TextureImageReadAndSize(const RwChar *name, const RwChar *maskName, RwInt32 format, RwInt32 *rasterWidth, RwInt32 *rasterHeight, RwInt32 *rasterDepth, RwInt32 *rasterFlags);
// FUN_004CF9B0 NONMATCHING
INCLUDE_ASM("rw/b119/core/batextur", TextureImageReadAndSize);

RwTexture *func_004cfd30(const RwChar *name, const RwChar *maskName); /* TextureDefaultNormalRead */
// FUN_004CFD30 NONMATCHING
INCLUDE_ASM("rw/b119/core/batextur", func_004cfd30);

RwTexture *func_004cffd0(const RwChar *name, const RwChar *maskName); /* TextureDefaultMipmapRead */
// FUN_004CFFD0 NONMATCHING
INCLUDE_ASM("rw/b119/core/batextur", func_004cffd0);

RwRaster *func_004d0640(RwRaster *raster, RwImage *sourceImage); /* TextureRasterDefaultBuildMipmaps */
// FUN_004D0640 NONMATCHING
INCLUDE_ASM("rw/b119/core/batextur", func_004d0640);

RwBool func_004d09d0(const RwChar *cpA, const RwChar *cpB); /* StringCompare */
// FUN_004D09D0 NONMATCHING
INCLUDE_ASM("rw/b119/core/batextur", func_004d09d0);

RwTexture *func_004d0ac0(const RwChar *name); /* TextureDefaultFind */
// FUN_004D0AC0 NONMATCHING
INCLUDE_ASM("rw/b119/core/batextur", func_004d0ac0);

RwTexture *func_004d0be0(RwTexture *texture, RwRaster *raster); /* RwTextureSetRaster */
// FUN_004D0BE0 NONMATCHING
INCLUDE_ASM("rw/b119/core/batextur", func_004d0be0);

RwTexDictionary *func_004d0c30(void); /* RwTexDictionaryCreate */
// FUN_004D0C30 NONMATCHING
INCLUDE_ASM("rw/b119/core/batextur", func_004d0c30);

RwBool RwTexDictionaryDestroy(RwTexDictionary *dict);
// FUN_004D0D10 NONMATCHING
INCLUDE_ASM("rw/b119/core/batextur", RwTexDictionaryDestroy);

const RwTexDictionary *RwTexDictionaryForAllTextures(const RwTexDictionary *dict, RwTextureCallBack fpCallBack, void *pData);
// FUN_004D0DC0 NONMATCHING
INCLUDE_ASM("rw/b119/core/batextur", RwTexDictionaryForAllTextures);

RwBool RwTextureDestroy(RwTexture *texture);
// FUN_004D0F00 NONMATCHING
INCLUDE_ASM("rw/b119/core/batextur", RwTextureDestroy);

RwTexture *func_004d0fd0(RwTexture *texture, const RwChar *name); /* RwTextureSetName */
// FUN_004D0FD0 NONMATCHING
INCLUDE_ASM("rw/b119/core/batextur", func_004d0fd0);

RwTexture *func_004d1070(RwTexture *texture, const RwChar *maskName); /* RwTextureSetMaskName */
// FUN_004D1070 NONMATCHING
INCLUDE_ASM("rw/b119/core/batextur", func_004d1070);

RwTexture *func_004d1110(RwTexDictionary *dict, RwTexture *texture); /* RwTexDictionaryAddTexture */
// FUN_004D1110 NONMATCHING
INCLUDE_ASM("rw/b119/core/batextur", func_004d1110);

RwInt32 func_004ca000(RwInt32 size, RwUInt32 pluginID, RwPluginObjectConstructor constructCB, RwPluginObjectDestructor destructCB, RwPluginObjectCopy copyCB); /* RwTextureRegisterPlugin */
// FUN_004CA000 NONMATCHING
INCLUDE_ASM("rw/b119/core/batextur", func_004ca000);

RwInt32 func_004cdf00(RwInt32 size, RwUInt32 pluginID, RwPluginObjectConstructor constructCB, RwPluginObjectDestructor destructCB, RwPluginObjectCopy copyCB); /* RwTextureRegisterPlugin */
// FUN_004CDF00 NONMATCHING
INCLUDE_ASM("rw/b119/core/batextur", func_004cdf00);

RwInt32 func_004d13b0(RwInt32 size, RwUInt32 pluginID, RwPluginObjectConstructor constructCB, RwPluginObjectDestructor destructCB, RwPluginObjectCopy copyCB); /* RwTextureRegisterPlugin */
// FUN_004D13B0 NONMATCHING
INCLUDE_ASM("rw/b119/core/batextur", func_004d13b0);
