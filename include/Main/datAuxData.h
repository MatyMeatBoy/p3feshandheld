#ifndef MAIN_DAT_AUX_DATA_H
#define MAIN_DAT_AUX_DATA_H

#include "type.h"

/* Script integer slots; calendar consumers also test the stored words for negatives. */
s32 datGetAuxData(s32 idx);
void datSetAuxData(s32 idx, s32 value);

#endif
