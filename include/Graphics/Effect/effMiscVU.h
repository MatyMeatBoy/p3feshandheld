#ifndef EFFMISCVU_H
#define EFFMISCVU_H

#include "rw/rwcore.h"

/* fixed-register idiom: retail builds the four identity rows of a matrix through $5 (qmfc2.ni of $vf0),
 * $4, $2 and $3 (three pextuw) and stores them with `sq`, as at effMiscRotateXVU (0x00358190) and
 * effMiscRotateYVU (0x003583b0); the measured floor with compiler-allocated scratch registers is nd 16
 * (the quad word in $a3 and the matrix address in $v1 where retail uses $a1/$a2). */
static inline void effMiscStoreIdentityRows(RwMatrix* matrix)
{
    __asm__ volatile (
        ".set noreorder          \n"
        "qmfc2.ni $5, $vf0       \n"
        "pextuw $4, $0, $5       \n"
        "pextuw $2, $0, $4       \n"
        "pextuw $3, $4, $0       \n"
        "sq $2, 0(%0)            \n"
        "sq $3, 16(%0)           \n"
        "sq $4, 32(%0)           \n"
        "sq $5, 48(%0)           \n"
        ".set reorder"
        :
        : "r" (matrix)
        : "$2", "$3", "$4", "$5", "memory"
    );
}

#endif
