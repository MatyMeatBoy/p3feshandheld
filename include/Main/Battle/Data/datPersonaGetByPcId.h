#ifndef DATPERSONAGETBYPCID_H
#define DATPERSONAGETBYPCID_H

#include "Main/Battle/Data/datPersonaTypes.h"

/* The retail definition narrows its argument itself (`andi $s0, $a0, 0xffff`), and the retail call sites in
 * g_data.c and btlUnit.c narrow it again (the u16 prototype), so this is the prototype for them.
 *
 * It is a header of its own, apart from datPersona.h, because br_friend.c's retail calls pass the caller's
 * register at full width (no andi, some with no argument at all): that unit declares the function old-style
 * and must not see this prototype, while it does use the rest of datPersona.h. See docs/recovery_playbook.md
 * ("Retail callers of one function disagree on the argument width"). */
DatPersonaWork* datPersonaGetByPcId(u16 pcId);

#endif
