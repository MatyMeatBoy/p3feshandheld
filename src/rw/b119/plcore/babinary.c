/* RenderWare 3.7 library code: the retail bytes link as they are. The functions keep their names and signatures here
 * and are to be re-decompiled from the binary. */
#include "include_asm.h"
#include "rw/rwlibtypes.h"

RwBool ChunkIsComplex(RwChunkHeaderInfo *chunkHeaderInfo);
// FUN_004C12D0 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/babinary", ChunkIsComplex);

RwBool func_004c1600(RwStream *stream, RwUInt32 type, RwUInt32 *lengthOut, RwUInt32 *versionOut); /* RwStreamFindChunk */
// FUN_004C1600 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/babinary", func_004c1600);

RwStream *RwStreamReadChunkHeaderInfo(RwStream *stream, RwChunkHeaderInfo *chunkHeaderInfo);
// FUN_004C1970 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/babinary", RwStreamReadChunkHeaderInfo);
