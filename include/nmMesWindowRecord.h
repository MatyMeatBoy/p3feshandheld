#ifndef NMMESWINDOWRECORD_H
#define NMMESWINDOWRECORD_H

#include "type.h"

/* FUN_003c7430 (nmCmdList.c): the narrow header so units that cannot include nmCmdList.h (they declare their own nm callback
 * types) can call it with the real prototype. The Fcl unity keeps its unprototyped form (fclRetailCalls.h): it needs the
 * full-width pass-through. */
u32 FUN_003c7430(s32 recordIndex);
u32 FUN_003c74e0(s32 string);

#endif
