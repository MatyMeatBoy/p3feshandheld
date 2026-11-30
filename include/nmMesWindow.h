#ifndef NMMESWINDOW_H
#define NMMESWINDOW_H

#include "Utils.h"

/* The message window API of nmCmdList.c (the NmMesWindow global), without the NmContext/NmList callback types of
 * nmCmdList.h so units with their own nm declarations (the Fcl unity) can share it.
 *
 * Left in nmCmdList.h on purpose, because Fcl's retail callers need another form (measured):
 *   nmMesWindowCurrentAnimFlag  `s8`: the definition only matches as s8, Fcl declares `s32`;
 *   FUN_003c77a0 / FUN_003c74e0  Fcl declares `void`, the definition returns u32;
 *   FUN_003c7430                 Fcl calls it unprototyped (full-width pass-through; `(u64)` demotes five Fcl functions). */
struct BmdHeader;

/* One 0x10-byte message-window record (the nm message window, and the Fcl sound and message handles that share its layout). */
typedef struct NmMesWindow
{
    s32 handle;       // 0x00. Window handle, negative when none is open
    s8 openState;     // 0x04. 1 once opened, 2 while closing
    s8 paused;        // 0x05
    u8 unk_06[2];     // 0x06
    s32 string;       // 0x08. Message id set with FUN_003c74e0
    s8 flag;          // 0x0c. nmMesWindowSetCurrentFlag
    s8 animFlag;      // 0x0d. Latched result of nmMesWindowCurrentAnim
    u8 unk_0e[2];     // 0x0e
} NmMesWindow;

/* The Fcl sound handle ([0], 0x0095be80) and the nm message window ([1], 0x0095be90): retail indexes them as one array. */
extern NmMesWindow gFclMiscHandles[2];

void nmMesWindowInitRecord(struct NmMesWindow* record);
u8 nmMesWindowOpenCurrent(struct BmdHeader* message);
void nmMesWindowSetCurrentFlag(u8 flag);
u32 nmMesWindowCurrentAnim(void);
u32 nmMesWindowCloseCurrent(s32 release);
/* Retail Fcl consumes the full signed result; 003C78B4 loads it with lb. */
s32 nmMesWindowCurrentOpenState(void);
/* Retail Camp tests the full signed result at 0014e4b0 and 0014ffbc. */
s32 nmMesWindowCurrentAnimFlag(void);
u32 nmMesWindowLatchAnimAux(void);
/* The shop checks the full result (003E711C-003E7124). */
u32 FUN_003c83b0(void);
void nmMesWindowSetCurrentString(s32 slot, const void* text);
void nmMesWindowSetCurrentRunning(s32 running);
void nmMesWindowInstallHandle(s32 index, struct BmdHeader *message);
void nmMesWindowReleaseHandle(int index);
/* Draw the item and effect text described by a category-specific item word. */
void FUN_003c7e20(s32 x, s32 y, f32 scale, u32 color, u32 style, u32 effect, u32 category, u32 item);

#endif
