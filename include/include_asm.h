#ifndef P3FES_INCLUDE_ASM_H
#define P3FES_INCLUDE_ASM_H

/* INCLUDE_ASM("unit/path", name) is a source marker; tools/build.py inserts
 * the retail window using the address on the preceding NONMATCHING marker.
 * The macro is empty because MWCC has no GNU file-scope `__asm__`.
 *
 * When a function has no useful C draft, put the macro directly after its
 * marker. An earlier declaration is needed only if the unit calls it.
 * Keep a cleaned draft behind #ifdef NON_MATCHING, with INCLUDE_ASM in the
 * #else branch; both the verifier and the initial link compile define
 * NON_MATCHING. The link step always replaces the tagged code with retail.
 * See docs/linking.md. */
#define INCLUDE_ASM(FOLDER, NAME)
#define INCLUDE_RODATA(FOLDER, NAME)

#endif /* P3FES_INCLUDE_ASM_H */
