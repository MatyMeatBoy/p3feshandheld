#ifndef EVENT_FCL_FCLCOMBINELIST_H
#define EVENT_FCL_FCLCOMBINELIST_H

#include "Event/Fcl/fclCombineTypes.h"

/* The bank passes zero in a2 at 003D3E60 and 003D3E9C. */
FclList *fclCombineList003da0c0(FclCombineSlot *input, s32 kind, s32 reserved);
FclList *fclCombineList003de290(FclCombineSlot *input, s32 state, s32 reserved);
FclResultStream *FUN_003dfeb0(void *work);
u32 FUN_003dff30(FclResultStream *stream);
FclAnimationNode *FUN_003e0330(FclResultStream* stream, s32 row, s32 column, s32 duration);
FclAnimationNode *FUN_003dff80(FclResultStream *stream, s32 value);
FclAnimationNode *FUN_003e04e0(FclResultStream *stream, s32 row, s32 column, u16 flags);
u32 FUN_003e0650(FclResultStream *stream);
void FUN_003dff00(FclResultStream *stream);
FclAnimationNode *FUN_003e0260(FclResultStream *stream, s32 row, s32 column, s32 flags);

FclNodeListContext *fclCombineList003decd0(NmContext *owner);
FclAnimationNode *fclCombineList003dee80(FclNodeListContext *context, s32 value, s32 preset,
                                       s32 sourceValue, s32 direction, s32 duration);
void fclCombineList003ded40(FclNodeListContext* context);
void fclCombineList003ded70(FclNodeListContext* context);
s32 fclCombineList003df010(FclNodeListContext *context);

#endif
