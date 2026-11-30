#ifndef EVT_MT_EVTMOVIE_H
#define EVT_MT_EVTMOVIE_H

#include "type.h"

/* Polygon-movie file: a 0x20-byte header, then 0x10-byte section records. */
typedef struct EvtMovieSection
{
    s32 code;   // 0x00
    s32 unk04;
    s32 count;  // 0x08
    s32 offset; // 0x0c. From the start of the file
} EvtMovieSection;

typedef struct EvtMovieFile
{
    u8 image[0x10];             // 0x00. Section offsets count from the start of the file
    s32 recordCount;            // 0x10
    s32 version;                // 0x14
    u8 pad18[0x08];
    EvtMovieSection records[1]; // 0x20
} EvtMovieFile;

/* Reference table section (code 27): a tag word, then the entries 0x10 bytes in. */
typedef struct EvtMovieRefTable
{
    s32 tag;      // 0x00
    u8* entries;  // 0x04
    u8 pad08[8];
    u8 body[1];   // 0x10
} EvtMovieRefTable;

/* Head block of the secondary file's section 0. */
typedef struct EvtMovieHead
{
    u8 pad00[0x20];
    s8 flags; // 0x20. 2: second command set, 8: keep the message open
} EvtMovieHead;

// 0x130 bytes, allocated by FUN_00394270
typedef struct EvtMovieWork
{
    u8 pad00[0x10];
    EvtMovieFile* primary;           // 0x10
    EvtMovieSection* primaryRecords; // 0x14
    u8* unk18;                       // 0x18
    s32 count1C;                     // 0x1c
    u8* unk20;                       // 0x20
    s32 count24;                     // 0x24
    u8* unk28;                       // 0x28
    u8* unk2C;                       // 0x2c
    u8* unk30;                       // 0x30
    u8* unk34;                       // 0x34
    s32 count38;                     // 0x38
    u8* unk3C;                       // 0x3c
    u8* unk40;                       // 0x40
    s32 count44;                     // 0x44
    u8* unk48;                       // 0x48
    u8* message;                     // 0x4c
    s32 count50;                     // 0x50
    u8* unk54;                       // 0x54
    s32 count58;                     // 0x58
    u8* unk5C;                       // 0x5c
    EvtMovieRefTable* refTable;      // 0x60
    u8* unk64;                       // 0x64
    s32 count68;                     // 0x68
    u8 pad6C[0x18];
    EvtMovieFile* secondary;         // 0x84
    EvtMovieSection* secondaryRecords; // 0x88
    u8* unk8C;                       // 0x8c
    s32 count90;                     // 0x90
    EvtMovieHead* head;              // 0x94
    u8* unk98;                       // 0x98
    u8* unk9C;                       // 0x9c
    EvtMovieFile* overlay;           // 0xa0
    EvtMovieSection* overlayRecords; // 0xa4
    u8* unkA8;                       // 0xa8
    s32 countAC;                     // 0xac
    s32 countB0;                     // 0xb0
    u8* unkB4;                       // 0xb4
    s32 countB8;                     // 0xb8
    u8* unkBC;                       // 0xbc
    s32 countC0;                     // 0xc0
    u8* unkC4;                       // 0xc4
    s32 countC8;                     // 0xc8
    u8* unkCC;                       // 0xcc
    s32 countD0;                     // 0xd0
    u8* unkD4;                       // 0xd4
    s32 countD8;                     // 0xd8
    u8* unkDC;                       // 0xdc
    s32 countE0;                     // 0xe0
    u8* unkE4;                       // 0xe4
    s32 countE8;                     // 0xe8
    u8* unkEC;                       // 0xec
    s32 countF0;                     // 0xf0
    u8* unkF4;                       // 0xf4
    s32 countF8;                     // 0xf8
    u8* unkFC;                       // 0xfc
    s32 count100;                    // 0x100
    u8* unk104;                      // 0x104
    s32 count108;                    // 0x108
    u8* unk10C;                      // 0x10c
    s32 count110;                    // 0x110
    u8 pad114[0x14];
    s32 unk128;                      // 0x128
    s32* slots;                      // 0x12c. 0x7f words, cleared
} EvtMovieWork;

// Binds the section tables of a polygon movie's primary, secondary and overlay files to its work block
// (FUN_00394270 allocates it). Returns NULL when there is no primary file.
EvtMovieWork* FUN_003942f0(s32 messageContext, EvtMovieWork* work, EvtMovieFile* primary, EvtMovieFile* secondary, EvtMovieFile* overlay);

#endif
