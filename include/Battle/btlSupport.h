#ifndef BTLSUPPORT_H
#define BTLSUPPORT_h

#include "Utils.h"
#include "Battle/battle.h"
void btlSound002dcbc0(void);
void btlSoundStopBgmIfEnabled(void);
void btlSound002dcc40(void);
BtlPacket* btlSoundCreateSkillSEPacket(u16 skillId, u16 flags);
u32 FUN_002dc130(BtlAction* action);
u32 func_002ddc80(u16 charId);
void func_002ddbe0(void);
BtlPacket* btlSoundCreateCueQueuePacket(u16 state);
BtlPacket* btlSoundCreateCuePacket(u16 channel, u16 cue, u16 variant);
BtlPacket* func_002dd760(u16 channel, void* streamData, u32 parameter);
BtlPacket* func_002dd830(BtlUnit* unit, u16 a, u16 b, u16 c);
u32 func_002ddc10(u32 unitId);



#endif