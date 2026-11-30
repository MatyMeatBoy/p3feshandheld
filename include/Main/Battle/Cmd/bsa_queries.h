#ifndef BSA_QUERIES_H
#define BSA_QUERIES_H

#include "type.h"

struct BsaWork;

u32 bsaMainIsActive(struct BsaWork* work);
u32 bsaMainIsTransitioning(struct BsaWork* work);

#endif
