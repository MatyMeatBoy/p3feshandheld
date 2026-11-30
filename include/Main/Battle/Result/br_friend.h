#ifndef BR_FRIEND_H
#define BR_FRIEND_H

#include "Utils.h"

// Heads of the three private result work areas read by the flag helpers.
typedef struct BrResultRootHeader
{
    u32 flags; // 0x00
} BrResultRootHeader;

typedef struct BrResultCardHeader
{
    u8 reserved00[4]; // 0x00
    u32 flags;        // 0x04
} BrResultCardHeader;

typedef struct BrResultRewardHeader
{
    u32 flags; // 0x00
} BrResultRewardHeader;
void sflResult001f9e90(s32 pcId, s32 exp);
void func_001fb130(s32 pcId, s32 personaId);
void func_001fa450(void);
void func_001fa0d0(void);
void func_001fa4f0(u32 pcId);
u32 func_001faea0(void);

#endif
