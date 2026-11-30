#ifndef MAIN_CAMP_DATA_BRIDGE_H
#define MAIN_CAMP_DATA_BRIDGE_H

#include "type.h"

/* Camp data bridge (gCampDataBridge, g_data.c): the table is read by group and record index, both 16-bit. */
void FUN_0016bee0(u16 groupIdx, u16 recordIdx, void* out); /* a record's 16-byte help entry */
void FUN_0016bf80(u16 groupIdx, u16 recordIdx, void* out); /* a record's 0x20 bytes */

#endif
