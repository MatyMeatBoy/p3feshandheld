#ifndef EVENT_FCL_FCLNMPREDICATES_H
#define EVENT_FCL_FCLNMPREDICATES_H

#include "nmSequence.h"

/* Subset of nmList.h and nmCmdList.h, pending migration of legacy Fcl declarations. */
void FUN_003c5a20(NmContext* ctx);
NmContext* FUN_003c58f0(u32 flags, u32 extraSize, s32 itemCount, s32 itemSpacing);
u32 FUN_003c6270(NmContext* ctx);
u32 FUN_003c6380(NmContext* ctx);
u32 FUN_003c6ce0(NmContext* ctx);
u32 FUN_003c6d10(NmContext* ctx);
u32 FUN_003c6ca0(NmContext* ctx);
u32 FUN_003c6cc0(NmContext* ctx);

u32 FUN_003c6c80(NmContext* ctx);
u32 FUN_003c6d80(NmContext* ctx);
void FUN_003c6ec0(NmContext* ctx);
void FUN_003c6ee0(NmContext* ctx);
void FUN_003c6f10(NmContext* ctx);
void FUN_003c7000(NmContext* ctx, NmCompareFunc compare, s32 reserved);

u32 FUN_003c5760(NmContext* ctx);

NmNode* FUN_003c4910(NmContext* ctx, u32 id, u32 workSize);
NmNode* comuDataRemoveAndReleaseNode(NmContext* ctx, NmList* list, NmNode* node);
NmNode* FUN_003c4c80(NmContext* ctx, NmList* list);
NmNode* FUN_003c4d20(NmContext* ctx, NmList* list);
void FUN_003c4dc0(NmContext* ctx, NmList* list);
NmNode* FUN_003c4df0(NmContext* ctx, NmList* list, s32 index);
u32 FUN_003c4e70(NmContext* ctx);
NmNode* FUN_003c4bf0(NmContext* ctx, NmList* list, s32 key);
NmContext* FUN_003c44d0(u32 workSize, NmCallback onCreate, NmCallback onDestroy, NmCallback onCheck);

#endif
