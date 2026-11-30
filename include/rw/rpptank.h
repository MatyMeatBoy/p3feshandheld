#ifndef RPPTANK_H
#define RPPTANK_H

#include "rw/rwplcore.h"

struct RpAtomic;
struct RpAtomic *RpPTankAtomicCreate(RwInt32 maxParticleNum, RwUInt32 dataFlags, RwUInt32 platFlags);

#endif /* RPPTANK_H */
