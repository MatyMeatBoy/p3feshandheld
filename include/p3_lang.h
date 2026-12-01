#ifndef P3_LANG_H
#define P3_LANG_H

/* Language-dependent values. The Spanish translation (TraduSquare v1.1b) changes layout
 * constants and a few calls in the executable; each site is written P3_ES(retail, spanish).
 * The matching build has no language switch and keeps retail's value, so its bytes are
 * unchanged. The handheld port chooses at run time (--lang es). See port/docs/es-code-diff.md. */
#ifdef P3_PORT
extern int p3_lang_es;
#define P3_ES(retail, spanish) (p3_lang_es ? (spanish) : (retail))
#else
#define P3_ES(retail, spanish) (retail)
#endif

#endif
