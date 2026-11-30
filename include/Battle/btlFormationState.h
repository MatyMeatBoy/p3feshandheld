#ifndef BTL_FORMATION_STATE_H
#define BTL_FORMATION_STATE_H

#include "Utils.h"

/* 0x10 bytes. Timing and kind of one effect entry, handed to the per-kind placement routines. */
struct BtlFormationEffectParams {
    u8 type;                   /* 0x00. Selects the placement routine (0, 1, 6 and 7 follow a unit) */
    u8 pad01[3];
    u16 jointIndex;            /* 0x04. Joint of the unit's model (or weapon) the effect follows */
    u16 unk_06;                /* 0x06. Nonzero: placed every frame */
    u32 startFrame;            /* 0x08. The entry starts once the packet's counter passes it */
    u8 pad0c[4];
};
typedef struct BtlFormationEffectParams BtlFormationEffectParams;

struct BtlFormationResourceEntry {
    u8 kind;                    /* FE absent, FF reference, FD non-owning */
    u8 pad01[3];
    u32 resource;              /* file-relative offset, then an effect pointer */
    BtlFormationEffectParams params; /* 0x08 */
};
typedef struct BtlFormationResourceEntry BtlFormationResourceEntry;

struct BtlFormationResourceBlock {
    u8 pad00[8];
    u32 unk08;
    u32 duration;
    u16 entryCount;
    u8 pad12[2];
    u32 unk14;
    u8 pad18[4];
    BtlFormationResourceEntry entries[31];
    u8 pad304[0x10];
};
typedef struct BtlFormationResourceBlock BtlFormationResourceBlock;

/* The placement work keeps a pointer 8 bytes into a block of BtlFormationState. */
typedef struct BtlFormationList {
  u32 unk_00;                 // 0x00
  u32 duration;               // 0x04
  u16 count;                  // 0x08. Entries in use
  u8 unk_0a[6];
  u8 fadeMode;                // 0x10. Nonzero: effects fade in with the unit's reach; 1 uses the source unit
  u8 unk_11[3];
  BtlFormationResourceEntry entries[31]; // 0x14
  u8 unk_2fc[0x18];
} BtlFormationList;
typedef char BtlFormationListSizeCheck[(sizeof(BtlFormationList) == 0x314) ? 1 : -1];
/* Loaded formation resource (0x638 bytes): two 0x314-byte effect blocks, then the load flags
 * (2: effects instantiated, 8: reload on the first extra reference), the reference count and the
 * address of the file the blocks were copied from. */
typedef struct BtlFormationState {
  union {
    BtlFormationResourceBlock blocks[2];  // 0x00
    struct {
      u8 unk_00[8];
      BtlFormationList lists[2];          // 0x08. The same bytes, seen from their timing words
    };
  };
  u16 flags;                  // 0x630
  u16 counter;                // 0x632
  void* value;                // 0x634. Source formation file
} BtlFormationState;

#endif
