#ifndef COMUEVENTTYPES_H
#define COMUEVENTTYPES_H

#include "Utils.h"
#include "comuSasoiData.h"

/* One step of a community event record (FUN_003c33c0): advances the record's state machine and, when the next step asks the player to choose,
 * stores the 1-based choice index in *answerCount (the choice is record->prompts[*answerCount - 1]). Returns 0 once the record is done. */
u32 FUN_003c33c0(ComuSasoiCandidate* record, s32* answerCount, s32 allowAnswers);

#endif
