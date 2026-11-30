/* RenderWare 3.7 library code: the retail bytes link as they are. The functions keep their names and signatures here
 * and are to be re-decompiled from the binary. */
#include "include_asm.h"
#include "rw/rwlibtypes.h"

void func_004caac0(RwFrame *frame, RwFrame *root); /* rwSetHierarchyRoot */
// FUN_004CAAC0 NONMATCHING
INCLUDE_ASM("rw/b119/core/baframe", func_004caac0);

RwFrame *rwFrameCloneRecurse(RwFrame *oldFrame, RwFrame *newRoot);
// FUN_004CAB70 NONMATCHING
INCLUDE_ASM("rw/b119/core/baframe", rwFrameCloneRecurse);

RwFrame *func_004cace0(RwFrame *root); /* _rwFrameCloneAndLinkClones */
// FUN_004CACE0 NONMATCHING
INCLUDE_ASM("rw/b119/core/baframe", func_004cace0);

RwFrame *func_004caf10(void); /* RwFrameCreate */
// FUN_004CAF10 NONMATCHING
INCLUDE_ASM("rw/b119/core/baframe", func_004caf10);

void func_004cb050(RwFrame *frame); /* rwFrameDestroyRecurse */
// FUN_004CB050 NONMATCHING
INCLUDE_ASM("rw/b119/core/baframe", func_004cb050);

RwBool func_004cb1b0(RwFrame *frame); /* RwFrameDestroyHierarchy */
// FUN_004CB1B0 NONMATCHING
INCLUDE_ASM("rw/b119/core/baframe", func_004cb1b0);

RwMatrix *RwFrameGetLTM(RwFrame *frame);
// FUN_004CB2F0 NONMATCHING
INCLUDE_ASM("rw/b119/core/baframe", RwFrameGetLTM);
