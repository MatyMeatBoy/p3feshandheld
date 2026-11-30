/* RenderWare 3.7 library code: the retail bytes link as they are. The functions keep their names and signatures here
 * and are to be re-decompiled from the binary. */
#include "include_asm.h"
#include "rw/rwlibtypes.h"

RwUInt32 func_004c7410(const RwChar *string); /* _rwStringStreamGetSize */
// FUN_004C7410 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/rwstring", func_004c7410);

RwChar *func_004c7520(RwChar *nativeString, RwStream *stream, RwUInt32 length); /* StringStreamRead */
// FUN_004C7520 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/rwstring", func_004c7520);

RwChar *func_004c76c0(RwChar *nativeString, RwStream *stream, RwUInt32 length); /* UnicodeStringStreamRead */
// FUN_004C76C0 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/rwstring", func_004c76c0);

RwChar *func_004c78a0(RwChar *string, RwStream *stream); /* _rwStringStreamFindAndRead */
// FUN_004C78A0 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/rwstring", func_004c78a0);
