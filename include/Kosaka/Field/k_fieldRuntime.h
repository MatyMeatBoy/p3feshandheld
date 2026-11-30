#ifndef K_FIELDRUNTIME_H
#define K_FIELDRUNTIME_H

#include "Utils.h"
#include "rw/rwplcore.h"

typedef struct FieldRuntimeResourceNode FieldRuntimeResourceNode;
typedef struct FieldRuntimeTaskNode FieldRuntimeTaskNode;

/* A placed NPC (0x70 bytes): a record of a field's .FBN file (Field/k_fldFBN.c) and a node of the list the field editor
 * keeps (k_vpad.c). */
struct FieldRuntimeResourceNode
{
    void* resource;                     // 0x00
    u16 areaId;                         // 0x04
    u16 roomId;                         // 0x06
    u16 resourceId;                     // 0x08
    u8 type;                            // 0x0a
    u8 flags;                           // 0x0b
    f32 angle;                          // 0x0c
    u32 value;                          // 0x10
    u8 reserved14[0x0c];
    RwMatrix matrix;                    // 0x20
    u8 state;                           // 0x60
    u8 sourceType;                      // 0x61
    u8 reserved62[2];
    f32 scale;                          // 0x64
    FieldRuntimeResourceNode* previous; // 0x68
    FieldRuntimeResourceNode* next;     // 0x6c
};

/* A placed position marker (0x60 bytes): the second record kind of the .FBN file and of the editor's lists. */
struct FieldRuntimeTaskNode
{
    void* task;                     // 0x00
    u8 reserved04[0x0c];
    RwMatrix matrix;                // 0x10
    u16 resourceId;                 // 0x50
    u8 reserved52[2];
    FieldRuntimeTaskNode* previous; // 0x54
    FieldRuntimeTaskNode* next;     // 0x58
    u8 reserved5c[4];
};

/* The two list heads of the field editor's runtime nodes (one object, k_vpad.c's sFieldRuntimeLists). */
typedef struct FieldRuntimeLists
{
    FieldRuntimeResourceNode* resources;  // 0x00
    FieldRuntimeTaskNode* tasks;          // 0x04
} FieldRuntimeLists;

FieldRuntimeLists* func_001e1840(void);

#endif
