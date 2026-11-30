#ifndef MAIN_DAT_SHOP_STOCK_RESULT_H
#define MAIN_DAT_SHOP_STOCK_RESULT_H

#include "type.h"

// 0x08 bytes. Result of a stock-list query, also kept in the shop history.
typedef struct FclShopStockResult
{
    u8 count;   // 0x00. Number of rows before the level cutoff
    u8 kind;    // 0x01
    u16 value;  // 0x02
    u32 result; // 0x04. Query result handle
} FclShopStockResult;

typedef char FclShopStockResult_size_must_be_0x08[
    sizeof(FclShopStockResult) == 0x08 ? 1 : -1];

#endif
