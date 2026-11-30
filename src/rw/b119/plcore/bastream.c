/* RenderWare 3.7 library code: the retail bytes link as they are. The functions keep their names and signatures here
 * and are to be re-decompiled from the binary. */
#include "include_asm.h"
#include "rw/rwlibtypes.h"

RwStream *func_004c4f90(RwStream *stream, RwStreamAccessType accessType, const void *pData); /* StreamFileNameInitialize */
// FUN_004C4F90 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/bastream", func_004c4f90);

RwStream *func_004c5090(RwStream *stream, RwStreamAccessType accessType, const void *pData); /* StreamMemoryInitialize */
// FUN_004C5090 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/bastream", func_004c5090);

RwUInt32 RwStreamRead(RwStream *stream, void *buffer, RwUInt32 length);
// FUN_004C5250 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/bastream", RwStreamRead);

RwStream *func_004c53f0(RwStream *stream, void const *buffer, RwUInt32 length); /* RwStreamWrite */
// FUN_004C53F0 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/bastream", func_004c53f0);

RwStream *RwStreamSkip(RwStream *stream, RwUInt32 offset);
// FUN_004C5620 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/bastream", RwStreamSkip);

RwBool RwStreamClose(RwStream *stream, void *pData);
// FUN_004C5780 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/bastream", RwStreamClose);
