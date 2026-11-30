/* RenderWare 3.7 library code: the retail bytes link as they are. The functions keep their names and signatures here
 * and are to be re-decompiled from the binary. */
#include "include_asm.h"
#include "rw/rwlibtypes.h"

RwMatrix *func_004c2860(RwMatrix *dst, const RwMatrix *src); /* MatrixInvertGeneric */
// FUN_004C2860 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/bamatrix", func_004c2860);

RwReal func_004c2a70(const RwMatrix *matrix); /* _rwMatrixDeterminant */
// FUN_004C2A70 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/bamatrix", func_004c2a70);

RwReal func_004c2ac0(const RwMatrix *matrix); /* _rwMatrixOrthogonalError */
// FUN_004C2AC0 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/bamatrix", func_004c2ac0);

RwReal func_004c2b20(const RwMatrix *matrix); /* _rwMatrixNormalError */
// FUN_004C2B20 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/bamatrix", func_004c2b20);

RwMatrix *RwMatrixCreate(void);
// FUN_004C38C0 NONMATCHING
INCLUDE_ASM("rw/b119/plcore/bamatrix", RwMatrixCreate);
