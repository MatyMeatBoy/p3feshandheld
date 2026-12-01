/* Force-included first in every port build (clang, ARMv7 hard-float). */
#ifndef P3PORT_PRE_H
#define P3PORT_PRE_H
/* MWCC is C89-ish: the decomp uses `typedef u8 bool` and `(...)` prototypes. The port compiles as C23
 * (which accepts `(...)`), so bool is mapped back to the game's one-byte type. */
#define bool u8
#include "ps2_vu0.h"
#endif
