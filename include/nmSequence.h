#ifndef NMSEQUENCE_H
#define NMSEQUENCE_H

#include "Utils.h"
#include "nmMesWindow.h"

typedef struct NmContext NmContext;
typedef struct NmNode NmNode;

// Descriptor the nm sequence manager reads to create a node. Callers copy a constant template and pass it by address.
typedef struct NmNodeDesc
{
    u32 params[4]; // 0x00. Copied into NmObject.params
    u32 workSize;  // 0x10. Size of the work area appended to the node object
    u8 key[0x10];  // 0x14. Hashed into NmObject.hash
} NmNodeDesc;      // 0x24

// Object behind a node
typedef struct NmObject
{
    u32 hash;       // 0x00
    u32 key[4];     // 0x04
    u32 flags;      // 0x14. Bit 2 is set on creation, bit 3 once the node finished
    u32 params[4];  // 0x18
    void* work;     // 0x28. Points at the work area behind the object
    u16 argA;       // 0x2c
    u16 argB;       // 0x2e
} NmObject;

// Node of an NmList. The node object is allocated with its work area behind it (0x18 header bytes, then obj).
struct NmNode
{
    u32 id;          // 0x00. Handle id given at creation (the node's own address when none was given)
    s32 key;         // 0x04
    u32 allocSize;   // 0x08. Size of the whole allocation, header included
    NmNode* prev;    // 0x0c
    NmNode* next;    // 0x10
    NmObject* obj;   // 0x14
};

/* Retail tests a node cursor against NULL as an inlined value (`sltu`, `xori`, then the branch), not as a direct branch on the pointer:
 * FUN_003c5d40 at 0x3c5dc4 (backward walk) and FUN_003c5fa0 at 0x3c603c (forward walk). */
static inline s32 nmNodeIsEnd(const NmNode* node)
{
    return node ? 0 : 1;
}

// Intrusive node list with an iteration cursor
typedef struct NmList
{
    NmNode* head;    // 0x00
    NmNode* tail;    // 0x04
    NmNode* cursor;  // 0x08
    u16 count;       // 0x0c
    s16 flags;       // 0x0e. Bit 1 is set while the cursor walks and cleared by FUN_003c4dc0
} NmList;

// Callbacks are called unprototyped (the callers pass up to four register arguments).
typedef int (*NmCallback)();
// A node step callback returns the next step to run (or NULL once the node is settled).
typedef void* (*NmStepFunc)();
typedef s32 (*NmCompareFunc)(const void *left, const void *right);

// Command-list manager behind an NmContext (nmCmdList.c): flags, a fade state machine and callbacks.
// List item record: the NmObject of a command-list node is used as an item (x, y, label, index, alpha).
typedef struct NmItem
{
    s32 x;            // 0x00
    s32 y;            // 0x04
    char* text;       // 0x08. Label string, NULL when the item has none
    u32 index;        // 0x0c. Position in the list (same slot as NmObject.key[2])
    u32 alpha;        // 0x10
    u8 unk_14[8];     // 0x14
    void* work;       // 0x1c. User work behind the item, 0 for none
} NmItem;

// Scroll bar state of a list, both positions scaled to 0..0xffff
typedef struct NmScroll
{
    s32 cursorPos; // 0x00. Position of the chosen node
    s32 topPos;    // 0x04. Position of the top node
} NmScroll;

typedef struct NmManager
{
    u32 flags;               // 0x00
    s16 frame;               // 0x04: frame the running fade has counted to
    s16 fadeInFrames;        // 0x06
    s16 fadeOutFrames;       // 0x08
    s16 state;               // 0x0a: fade state (0 idle, 1-2 in, 3-4 out, 5 shown)
    s32 itemSpacing;         // 0x0c. Distance between two list items along the scroll axis
    u32 nodeSeq;             // 0x10. Incremented for every created node
    s32 drawX;               // 0x14. First draw argument
    s32 drawY;               // 0x18
    u32 alpha;               // 0x1c. 0-255 fade value
    s32 itemCount;           // 0x20
    NmScroll scroll;         // 0x24
    NmNode* topNode;         // 0x2c. First visible node (its object key[2] is the first index)
    NmCallback itemCallback; // 0x30. Called with (x, y, alpha, context, node) for every item
    NmCallback drawCallback; // 0x34. Called with (drawX, drawY, alpha, context)
    NmCallback updateCallback; // 0x38. Called with (context) every frame
    NmCallback inputCallback; // 0x3c. Called with (context) after the pad input was handled
    NmCallback exitCallback; // 0x40
    void* work;              // 0x44. Object the owning sequence keeps for its screen
} NmManager;

struct NmContext
{
    u32 id;               // 0x00
    NmList list;          // 0x04. list.cursor is the node picked by the player
    NmCallback onCreate;  // 0x14. Called with (context, node) after a node was created
    NmCallback onDestroy; // 0x18. Called with (context, node) before a node is destroyed
    NmCallback onCheck;   // 0x1c. Called with (context, node), a non-zero result destroys the node
    u32 workSize;         // 0x20. Size of the work area behind the context
    NmManager* mgr;       // 0x24. Work area
};

// State of the current message window (global at 0x95be90; nmMesWindow* functions in nmCmdList.c).
// Work area of a sequence created by FUN_003c5180: the context work starts with this 0x30 byte header, the
// caller's extra work (extraSize bytes) follows it.
typedef struct NmSeqWork
{
    u32 flags;           // 0x00. Bit 0: the sequence is finishing
    u32 unk_04;          // 0x04
    NmCallback handler;  // 0x08. Called with the context every update, a non-zero result starts the finish
    void* extra;         // 0x0c
    NmList delayed;      // 0x10. Nodes waiting out NmObject.argA frames before they run
    NmList finished;     // 0x20. Finished nodes that linger for NmObject.argB frames
} NmSeqWork;

typedef char NmManagerSizeCheck[(sizeof(NmManager) == 0x48) ? 1 : -1];

#endif
