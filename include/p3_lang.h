#ifndef P3_LANG_H
#define P3_LANG_H

/* Language-dependent values. The Spanish translation (TraduSquare v1.1b) changes layout
 * constants and a few calls in the executable; each site is written P3_ES(retail, spanish).
 * The matching build has no language switch and keeps retail's value, so its bytes are
 * unchanged. The handheld port chooses at run time (--lang es). See port/docs/es-code-diff.md.
 *
 * P3_ES_ONLY(statement) runs code the translation added (its hooks into new routines) only in
 * Spanish; the matching build compiles nothing. */
#ifdef P3_PORT
extern int p3_lang_es;
#define P3_ES(retail, spanish) (p3_lang_es ? (spanish) : (retail))
#define P3_ES_ONLY(statement) do { if (p3_lang_es) { statement; } } while (0)
#else
#define P3_ES(retail, spanish) (retail)
#define P3_ES_ONLY(statement) do { } while (0)
#endif

/* Spanish movie subtitles (port/game/es_movie_subtitle.c). */
void esMovieSubtitleOpen(int movieId);
void esMovieSubtitleClose(void);
void esMovieSubtitleDrawFrame(unsigned char* rgba, int pitch);

#endif
