/* P3FES Handheld runtime: loads the retail executable image at its EE addresses, installs
 * entry trampolines so EE function pointers in retail data call the ARM build, and starts the
 * game's own main.
 *
 * Memory model (32-bit ARM, like the EE): the game's data lives at the retail addresses
 * 0x00100000-0x02000000 with the retail bytes of the chosen language's executable; the ARM
 * program itself is linked above 0x10000000. */
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>

#include "p3_runtime.h"

#define EE_RAM_BASE 0x00100000u
#define EE_RAM_END 0x02000000u
#define EE_TEXT_END 0x005A2000u
#define EE_BSS_START 0x007CDE80u
#define EE_BSS_END 0x009ACC80u

struct p3_options p3_opt = {.lang = "en"};
int p3_lang_es;

extern const struct p3_fn_entry p3_fntable[];
extern const unsigned p3_fntable_count;
extern int p3_game_main(int argc, char **argv);

void p3_log(const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    vfprintf(stderr, fmt, ap);
    va_end(ap);
    fputc('\n', stderr);
}

void p3_fatal(const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    fputs("P3FES fatal: ", stderr);
    vfprintf(stderr, fmt, ap);
    va_end(ap);
    fputc('\n', stderr);
    exit(1);
}

void p3_stub_hit(const char *name, unsigned *count)
{
    if ((*count)++ < 3)
        p3_log("stub: %s", name);
}

/* ELF32 little-endian program headers of the retail executable. */
static void load_elf(const uint8_t *elf, size_t size)
{
    uint32_t phoff, entry;
    uint16_t phentsize, phnum;
    memcpy(&entry, elf + 0x18, 4);
    memcpy(&phoff, elf + 0x1C, 4);
    memcpy(&phentsize, elf + 0x2A, 2);
    memcpy(&phnum, elf + 0x2C, 2);
    if (memcmp(elf, "\177ELF", 4) != 0 || entry != 0x00100008u)
        p3_fatal("not the P3FES executable");
    for (unsigned i = 0; i < phnum; ++i) {
        uint32_t ph[8];
        memcpy(ph, elf + phoff + i * phentsize, sizeof ph);
        uint32_t type = ph[0], off = ph[1], vaddr = ph[2], filesz = ph[4], memsz = ph[5];
        if (type != 1 || memsz == 0)
            continue;
        if (vaddr < EE_RAM_BASE || vaddr + memsz > EE_RAM_END || off + filesz > size)
            p3_fatal("segment %u out of range", i);
        memcpy((void *)(uintptr_t)vaddr, elf + off, filesz);
        memset((void *)(uintptr_t)(vaddr + filesz), 0, memsz - filesz);
        p3_log("segment 0x%08x bytes=%u", vaddr, memsz);
    }
}

/* Pristine copy of the retail code: the interpreter fetches from it, so the live EE text can
 * hold ARM trampolines. */
const uint8_t *p3_code_copy;

#define GATE 0x000F0000u  /* ARM gate within branch range of the EE text */
extern void p3_interp_entry(void);

/* Every EE function entry gets an 8-byte A32 trampoline:
 *   C implementation:  ldr pc, [pc, #-4] ; .word fn
 *   retail only:       mov ip, pc        ; b GATE       (GATE: ip -= 8, enter the interpreter)
 * so a function pointer holding a retail address works from C and from retail data alike.
 * Entries: every C function with an address, and every jal target in the retail code. */
static void install_trampolines(void)
{
    unsigned native = 0, interp = 0;
    uint8_t *copy = malloc(EE_TEXT_END - EE_RAM_BASE);
    memcpy(copy, (void *)(uintptr_t)EE_RAM_BASE, EE_TEXT_END - EE_RAM_BASE);
    p3_code_copy = copy;

    void *gate = mmap((void *)(uintptr_t)GATE, 0x1000, PROT_READ | PROT_WRITE | PROT_EXEC,
                      MAP_PRIVATE | MAP_ANONYMOUS | MAP_FIXED_NOREPLACE, -1, 0);
    if (gate != (void *)(uintptr_t)GATE)
        p3_fatal("cannot map the interpreter gate");
    uint32_t *g = gate;
    g[0] = 0xE24CC008u;              /* sub ip, ip, #8 */
    g[1] = 0xE51FF004u;              /* ldr pc, [pc, #-4] */
    g[2] = (uint32_t)(uintptr_t)p3_interp_entry;

    /* jal targets -> interpreter trampolines (C entries overwrite them below). */
    for (uint32_t a = EE_RAM_BASE; a < EE_TEXT_END; a += 4) {
        uint32_t w;
        memcpy(&w, copy + (a - EE_RAM_BASE), 4);
        if ((w >> 26) != 3)
            continue;
        uint32_t t = (a & 0xF0000000u) | ((w & 0x03FFFFFFu) << 2);
        if (t < EE_RAM_BASE || t + 8 > EE_TEXT_END)
            continue;
        uint32_t *slot = (uint32_t *)(uintptr_t)t;
        if (slot[0] == 0xE1A0C00Fu)
            continue;
        slot[0] = 0xE1A0C00Fu;                                        /* mov ip, pc */
        slot[1] = 0xEA000000u | (((GATE - (t + 4 + 8)) >> 2) & 0x00FFFFFFu); /* b GATE */
        ++interp;
    }
    for (unsigned i = 0; i < p3_fntable_count; ++i) {
        uint32_t ee = p3_fntable[i].ee;
        if (ee < EE_RAM_BASE || ee + 8 > EE_TEXT_END)
            continue;
        uint32_t *slot = (uint32_t *)(uintptr_t)ee;
        slot[0] = 0xE51FF004u;
        slot[1] = (uint32_t)(uintptr_t)p3_fntable[i].fn;
        ++native;
    }
    __builtin___clear_cache((char *)EE_RAM_BASE, (char *)EE_TEXT_END);
    __builtin___clear_cache((char *)gate, (char *)gate + 16);
    p3_log("trampolines: %u to C, %u to the interpreter", native, interp);
}

static void map_fixed(uintptr_t addr, size_t size, int fd, const char *what)
{
    void *p = mmap((void *)addr, size, PROT_READ | PROT_WRITE | PROT_EXEC,
                   (fd >= 0 ? MAP_SHARED : MAP_PRIVATE | MAP_ANONYMOUS) | MAP_FIXED_NOREPLACE, fd, 0);
    if (p != (void *)addr)
        p3_fatal("cannot map %s at 0x%08x: %s", what, (unsigned)addr, strerror(errno));
}

/* EE address space as the game sees it. Main RAM is one 32 MB object mapped three times:
 * cached (0x00000000), uncached (0x20000000) and uncached-accelerated (0x30000000), so DMA
 * buffers written through an alias stay coherent. The first 1 MB of the cached view is left
 * unmapped (kernel area on the EE; catches null-pointer bugs). Hardware registers, VU memory,
 * GS privileged registers and the scratchpad are plain memory the platform layer interprets. */
void p3_map_ee_memory(void)
{
    int fd = memfd_create("ee-ram", 0);
    if (fd < 0 || ftruncate(fd, EE_RAM_END) != 0)
        p3_fatal("memfd: %s", strerror(errno));
    void *p = mmap((void *)(uintptr_t)EE_RAM_BASE, EE_RAM_END - EE_RAM_BASE, PROT_READ | PROT_WRITE | PROT_EXEC,
                   MAP_SHARED | MAP_FIXED_NOREPLACE, fd, EE_RAM_BASE);
    if (p != (void *)(uintptr_t)EE_RAM_BASE)
        p3_fatal("cannot map EE RAM: %s", strerror(errno));
    map_fixed(0x20000000u, EE_RAM_END, fd, "uncached RAM");
    map_fixed(0x30000000u, EE_RAM_END, fd, "accelerated RAM");
    map_fixed(0x10000000u, 0x00010000u, -1, "EE registers");
    map_fixed(0x11000000u, 0x00010000u, -1, "VU memory");
    map_fixed(0x12000000u, 0x00002000u, -1, "GS registers");
    map_fixed(0x70000000u, 0x00004000u, -1, "scratchpad");
    map_fixed(0x02000000u, 0x00100000u, -1, "interpreter stack");
}

static uint8_t *read_file(const char *path, size_t *size)
{
    FILE *f = fopen(path, "rb");
    if (!f)
        return NULL;
    fseek(f, 0, SEEK_END);
    long n = ftell(f);
    fseek(f, 0, SEEK_SET);
    uint8_t *buf = malloc((size_t)n);
    if (!buf || fread(buf, 1, (size_t)n, f) != (size_t)n)
        p3_fatal("reading %s", path);
    fclose(f);
    *size = (size_t)n;
    return buf;
}

#include <signal.h>
#include <ucontext.h>

extern uint32_t p3_mips_pc(void);
extern uint32_t p3_mips_ra(void);

static void on_crash(int sig, siginfo_t *si, void *ctx)
{
    ucontext_t *uc = ctx;
    char buf[200];
    int n = snprintf(buf, sizeof buf, "P3FES crash: signal %d addr=%p arm pc=%08lx lr=%08lx | mips pc=%08x ra=%08x\n", sig,
                     si->si_addr, (unsigned long)uc->uc_mcontext.arm_pc, (unsigned long)uc->uc_mcontext.arm_lr,
                     p3_mips_pc(), p3_mips_ra());
    if (write(2, buf, (size_t)n) < 0) { }
    _exit(128 + sig);
}

int main(int argc, char **argv)
{
    struct sigaction sa = {.sa_sigaction = on_crash, .sa_flags = SA_SIGINFO};
    sigaction(SIGSEGV, &sa, NULL);
    sigaction(SIGBUS, &sa, NULL);
    sigaction(SIGILL, &sa, NULL);
    for (int i = 1; i < argc; ++i) {
        if (!strcmp(argv[i], "--iso") && i + 1 < argc)
            p3_opt.iso = argv[++i];
        else if (!strcmp(argv[i], "--lang") && i + 1 < argc)
            p3_opt.lang = argv[++i];
        else if (!strcmp(argv[i], "--elf") && i + 1 < argc)
            p3_opt.elf = argv[++i];
    }
    if (!p3_opt.iso && !p3_opt.elf)
        p3_fatal("usage: p3fes --iso disc.iso [--lang en|es] [--elf SLUS_216.21]");

    p3_map_ee_memory();

    size_t elf_size = 0;
    uint8_t *elf = NULL;
    if (p3_opt.elf)
        elf = read_file(p3_opt.elf, &elf_size);
    else
        elf = p3_iso_read_file(p3_opt.iso, "SLUS_216.21", &elf_size);
    if (!elf)
        p3_fatal("cannot read the executable");
    /* The Spanish executable (TraduSquare v1.1b) is 9,097,020 bytes; retail USA is 9,096,860.
     * Its data (text, tables) comes with the image; its code changes are the P3_ES sites. */
    int elf_es = elf_size == 9097020u;
    if (!strcmp(p3_opt.lang, "es") && !elf_es)
        p3_fatal("--lang es needs the Spanish-patched disc (P3FES-ES v1.1b)");
    p3_lang_es = elf_es;
    p3_opt.lang = elf_es ? "es" : "en";
    load_elf(elf, elf_size);
    free(elf);
    install_trampolines();
    extern void p3_hw_start(void);
    p3_hw_start();

    static char *game_argv[] = {"cdrom0:\\SLUS_216.21;1", NULL};
    p3_log("starting game main (lang=%s)", p3_opt.lang);
    return p3_game_main(1, game_argv);
}
