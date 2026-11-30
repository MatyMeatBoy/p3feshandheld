#ifndef DAT_PAIR_KEY_H
#define DAT_PAIR_KEY_H

#include "type.h"

/* The lower halfword selects the counter's group; the upper halfword is its generation. */
typedef struct DatPairKey
{
    u16 low;
    u16 high;
} DatPairKey;

/* The stored counter key's retail word copy uses the float member. */
typedef union DatPairStoredKey
{
    f32 value;
    DatPairKey parts;
} DatPairStoredKey;

// 8 bytes. Pair counter record in DatGlobal (+0x4534)
typedef struct DatPairCounter
{
    DatPairStoredKey key; // 0x00
    u16 id;         // 0x04
    u16 remaining;  // 0x06
} DatPairCounter;

DatPairCounter *FUN_0017d060(DatPairStoredKey key, u16 id, s16 value);
u32 FUN_0017d250(DatPairKey key, u16 id);
u32 FUN_0017d1a0(DatPairKey key, u16 id, s16 amount);

#endif
