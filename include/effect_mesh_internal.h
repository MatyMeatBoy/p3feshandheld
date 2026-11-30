#ifndef EFFECT_MESH_INTERNAL_H
#define EFFECT_MESH_INTERNAL_H

#include "type.h"
#include "rw/rwplcore.h"
#include "eff_geometry_block_internal.h"
#include "rw/rpworldTypes.h"

/* Wind strips advance four packed colors per row. */
typedef struct MdlEffectWindColorRow {
    u32 colors[4];
} MdlEffectWindColorRow;

#endif
