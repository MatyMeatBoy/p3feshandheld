#ifndef P3_RUNTIME_H
#define P3_RUNTIME_H

#include <stddef.h>
#include <stdint.h>

struct p3_options {
    const char *iso;   /* disc image (USA retail or Spanish-patched) */
    const char *elf;   /* optional: executable outside the image */
    const char *lang;  /* "en" or "es" */
};

struct p3_fn_entry {
    uint32_t ee;       /* retail entry address */
    void (*fn)(void);  /* ARM implementation */
};

extern struct p3_options p3_opt;

void p3_log(const char *fmt, ...);
void p3_fatal(const char *fmt, ...) __attribute__((noreturn));
void p3_stub_hit(const char *name, unsigned *count);
void p3_map_ee_memory(void);

/* ISO 9660 access on the disc image. */
uint8_t *p3_iso_read_file(const char *iso, const char *name, size_t *size);

#endif
