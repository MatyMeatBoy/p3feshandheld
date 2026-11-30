#ifndef DAT_EQUIPMENT_H
#define DAT_EQUIPMENT_H

#include "type.h"

// 20 bytes
typedef struct DatEquipment
{
    u16 id;          // 0x00
    u16 unk_02;      // 0x02
    u32 type;        // 0x04
    u8 unk_08;       // 0x08
    u8 effect;       // 0x09
    u16 firstStat;   // 0x0a
    u16 secondStat;  // 0x0c
    u16 unk_0e;      // 0x0e
    u16 unk_10;      // 0x10
    u8 unk_12[2];    // 0x12
} DatEquipment;

u32 func_00182c50(s16 id, DatEquipment* out);
u32 func_001830c0(const DatEquipment* record);
u32 func_001831e0(s16 pcId, s16 slot, const DatEquipment* record);

#endif
