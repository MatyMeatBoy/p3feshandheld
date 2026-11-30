#ifndef BTL_CAST_MESSAGE_H
#define BTL_CAST_MESSAGE_H

#include "Battle/btlPacket.h"
#include "Battle/btlUnit.h"

BtlPacket* btlPacketCreateCastMessage(BtlUnit* unit, s32 messageId);

#endif
