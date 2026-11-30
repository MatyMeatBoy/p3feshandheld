#ifndef BTL_FORMATION_ACTIONS_H
#define BTL_FORMATION_ACTIONS_H

#include "Utils.h"

typedef struct BtlAction BtlAction;
typedef s32 (*BtlActionCmd)(BtlAction* action, u32 arg);

typedef struct BtlFormationActionRow
{
    BtlActionCmd callback;
    const char* scriptName;
} BtlFormationActionRow;

extern BtlFormationActionRow gFormationActionTable[];

#endif
