/* R5900 interpreter for retail functions that have no C yet.
 *
 * It runs retail bytes on the same address space as the C build (the EE image is mapped at its
 * retail addresses), so data pointers mean the same thing on both sides. A `jal`/`jalr` to an
 * address with a C implementation calls the C function (EABI a0-a3,t0-t3 / f12-f19 map onto the
 * ARM hard-float AAPCS r0-r3 + stack / s0-s7); returning to P3_MIPS_RETURN ends the run.
 * Native code enters through p3_mips_call (the generated stubs and asm entry thunks).
 *
 * Coverage grows with use: an instruction not implemented here stops with its address. */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "../include/ps2_vu0.h"
#include "p3_runtime.h"

uint32_t p3_ee_syscall(int number, uint32_t a0, uint32_t a1, uint32_t a2, uint32_t a3, uint32_t pc);

#define P3_MIPS_RETURN 0xFFFFFFF0u
#define STACK_TOP 0x02100000u   /* interpreter stack: 1 MB above EE RAM (mapped by the runtime) */

typedef struct Cpu {
    P3Q r[32];
    uint64_t hi, lo, hi1, lo1;
    float f[32];
    uint32_t fcr31;
    uint32_t pc, npc;
    uint32_t sa;
} Cpu;

static Cpu cpu;
static uint32_t cop0_status = 0x70030C13u;  /* EIE (bit 16) set: interrupts enabled */

/* EE Count register stand-in: a 294.912 MHz clock from the host monotonic time. */
#include <time.h>
static uint64_t p3_cycles(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (uint64_t)ts.tv_sec * 294912000u + (uint64_t)ts.tv_nsec * 294912u / 1000000u;
}
static int cpu_initialised;

extern const struct p3_fn_entry p3_fntable[];
extern const unsigned p3_fntable_count;

static void (*native_at(uint32_t ee))(void)
{
    unsigned lo = 0, hi = p3_fntable_count;
    while (lo < hi) {
        unsigned mid = (lo + hi) / 2;
        if (p3_fntable[mid].ee < ee)
            lo = mid + 1;
        else
            hi = mid;
    }
    if (lo < p3_fntable_count && p3_fntable[lo].ee == ee)
        return p3_fntable[lo].fn;
    return NULL;
}

/* Calls a C function with the EABI argument registers (a0-a3,t0-t3 -> r0-r3 + stack;
 * f12-f19 -> s0-s7) and takes v0/v1 from r0/r1 and f0 from s0 (thunks.S). */
extern uint64_t p3_native_call(void (*fn)(void), const uint32_t ints[8], const float floats[8], float *fret);

static void call_native(void (*fn)(void))
{
    uint32_t a[8] = {cpu.r[4].u[0], cpu.r[5].u[0], cpu.r[6].u[0], cpu.r[7].u[0],
                     cpu.r[8].u[0], cpu.r[9].u[0], cpu.r[10].u[0], cpu.r[11].u[0]};
    float f[8];
    float fr;
    memcpy(f, &cpu.f[12], sizeof f);
    Cpu saved = cpu;  /* native code may re-enter the interpreter */
    uint64_t r = p3_native_call(fn, a, f, &fr);
    cpu = saved;
    cpu.r[2].d[0] = (uint64_t)(int64_t)(int32_t)(uint32_t)r;
    cpu.r[3].d[0] = (uint64_t)(int64_t)(int32_t)(uint32_t)(r >> 32);
    cpu.f[0] = fr;
}

/* Set by a jump: two fetches later (after the delay slot) the new pc is checked for a C
 * implementation, which then runs natively and "returns" to ra. */
static int jump_check;

static inline uint32_t rd32(uint32_t a) { uint32_t v; memcpy(&v, (void *)(uintptr_t)a, 4); return v; }

/* Instructions come from the pristine copy of the retail text (the live text holds trampolines). */
extern const uint8_t *p3_code_copy;
static inline uint32_t fetch(uint32_t pc)
{
    uint32_t v;
    if (pc - 0x00100000u < 0x004A2000u)
        memcpy(&v, p3_code_copy + (pc - 0x00100000u), 4);
    else
        memcpy(&v, (void *)(uintptr_t)pc, 4);
    return v;
}

#define RS (cpu.r[(w >> 21) & 31])
#define RT (cpu.r[(w >> 16) & 31])
#define RD (cpu.r[(w >> 11) & 31])
#define RSn ((w >> 21) & 31)
#define RTn ((w >> 16) & 31)
#define RDn ((w >> 11) & 31)
#define SA ((w >> 6) & 31)
#define IMM ((int32_t)(int16_t)w)
#define UIMM (w & 0xFFFFu)
#define S64(x) ((uint64_t)(int64_t)(int32_t)(x))
#define SET32(reg, v) do { if (&(reg) != &cpu.r[0]) (reg).d[0] = S64((uint32_t)(v)); } while (0)
#define SET64(reg, v) do { if (&(reg) != &cpu.r[0]) (reg).d[0] = (uint64_t)(v); } while (0)
#define FS (cpu.f[(w >> 11) & 31])
#define FT (cpu.f[(w >> 16) & 31])
#define FD (cpu.f[(w >> 6) & 31])

static void unimplemented(uint32_t pc, uint32_t w)
{
    p3_fatal("mips: unimplemented instruction %08x at %08x", w, pc);
}

static void branch(int taken, uint32_t w)
{
    if (taken)
        cpu.npc = cpu.pc + (uint32_t)(IMM << 2);  /* pc already points at the delay slot */
}

/* Branch-likely: when not taken, the delay slot is skipped. */
static void branch_likely(int taken, uint32_t w)
{
    if (taken)
        cpu.npc = cpu.pc + (uint32_t)(IMM << 2);
    else {
        cpu.pc = cpu.npc;
        cpu.npc = cpu.pc + 4;
    }
}

static int step(void);

static void cop2(uint32_t w);
static void mmi(uint32_t w);
static void cop1(uint32_t w);

/* Runs until `ra` returns to P3_MIPS_RETURN. */
static void run(void)
{
    static uint64_t steps;
    extern volatile uint32_t p3_pending_irq;
    extern void p3_hw_service(void);
    while (cpu.pc != P3_MIPS_RETURN) {
        step();
        if (p3_pending_irq && (steps & 255) == 0 && jump_check == 0)
            p3_hw_service();
        if ((++steps & 0x3FFFFFF) == 0)   /* ~67M instructions: report where a long run spins */
            p3_log("mips: pc=%08x ra=%08x", cpu.pc, cpu.r[31].u[0]);
    }
}

static int step(void)
{
    if (jump_check == 2) {
        jump_check = 0;
        /* A target outside EE memory is an ARM function pointer the C code handed over. */
        void (*fn)(void) = cpu.pc >= 0x40000000u ? (void (*)(void))(uintptr_t)cpu.pc : native_at(cpu.pc);
        if (fn) {
            call_native(fn);
            cpu.pc = cpu.r[31].u[0];
            cpu.npc = cpu.pc + 4;
            return 0;
        }
    } else if (jump_check == 1) {
        jump_check = 2;
    }
    uint32_t pc = cpu.pc;
    uint32_t w = fetch(pc);
    cpu.pc = cpu.npc;
    cpu.npc = cpu.pc + 4;
    uint32_t op = w >> 26;

    switch (op) {
    case 0x00: /* SPECIAL */
        switch (w & 63) {
        case 0x00: SET32(RD, RT.u[0] << SA); break;                           /* sll */
        case 0x02: SET32(RD, RT.u[0] >> SA); break;                           /* srl */
        case 0x03: SET32(RD, (uint32_t)(RT.s[0] >> SA)); break;               /* sra */
        case 0x04: SET32(RD, RT.u[0] << (RS.u[0] & 31)); break;               /* sllv */
        case 0x06: SET32(RD, RT.u[0] >> (RS.u[0] & 31)); break;               /* srlv */
        case 0x07: SET32(RD, (uint32_t)(RT.s[0] >> (RS.u[0] & 31))); break;   /* srav */
        case 0x08: cpu.npc = RS.u[0]; break;                                  /* jr */
        case 0x09: {                                                          /* jalr */
            uint32_t t = RS.u[0];
            SET64(RD, S64(pc + 8));
            cpu.npc = t;
            break;
        }
        case 0x0A: if (RT.d[0] == 0) SET64(RD, RS.d[0]); break;               /* movz */
        case 0x0B: if (RT.d[0] != 0) SET64(RD, RS.d[0]); break;               /* movn */
        case 0x0C:                                                                            /* syscall */
            cpu.r[2].d[0] = S64(p3_ee_syscall(cpu.r[3].s[0], cpu.r[4].u[0], cpu.r[5].u[0], cpu.r[6].u[0], cpu.r[7].u[0], pc));
            break;
        case 0x0F: break;                                                     /* sync */
        case 0x10: SET64(RD, cpu.hi); break;                                  /* mfhi */
        case 0x11: cpu.hi = RS.d[0]; break;
        case 0x12: SET64(RD, cpu.lo); break;                                  /* mflo */
        case 0x13: cpu.lo = RS.d[0]; break;
        case 0x14: SET64(RD, RT.d[0] << (RS.u[0] & 63)); break;               /* dsllv */
        case 0x16: SET64(RD, RT.d[0] >> (RS.u[0] & 63)); break;               /* dsrlv */
        case 0x17: SET64(RD, (uint64_t)((int64_t)RT.d[0] >> (RS.u[0] & 63))); break;
        case 0x18: {                                                          /* mult */
            int64_t p = (int64_t)RS.s[0] * RT.s[0];
            cpu.lo = S64((uint32_t)p); cpu.hi = S64((uint32_t)(p >> 32));
            SET64(RD, cpu.lo);
            break;
        }
        case 0x19: {                                                          /* multu */
            uint64_t p = (uint64_t)RS.u[0] * RT.u[0];
            cpu.lo = S64((uint32_t)p); cpu.hi = S64((uint32_t)(p >> 32));
            SET64(RD, cpu.lo);
            break;
        }
        case 0x1A:                                                            /* div */
            if (RT.s[0] != 0 && !(RS.s[0] == INT32_MIN && RT.s[0] == -1)) {
                cpu.lo = S64((uint32_t)(RS.s[0] / RT.s[0]));
                cpu.hi = S64((uint32_t)(RS.s[0] % RT.s[0]));
            }
            break;
        case 0x1B:                                                            /* divu */
            if (RT.u[0] != 0) {
                cpu.lo = S64(RS.u[0] / RT.u[0]);
                cpu.hi = S64(RS.u[0] % RT.u[0]);
            }
            break;
        case 0x20: case 0x21: SET32(RD, RS.u[0] + RT.u[0]); break;            /* add(u) */
        case 0x22: case 0x23: SET32(RD, RS.u[0] - RT.u[0]); break;            /* sub(u) */
        case 0x24: SET64(RD, RS.d[0] & RT.d[0]); break;
        case 0x25: SET64(RD, RS.d[0] | RT.d[0]); break;
        case 0x26: SET64(RD, RS.d[0] ^ RT.d[0]); break;
        case 0x27: SET64(RD, ~(RS.d[0] | RT.d[0])); break;
        case 0x28: SET64(RD, cpu.sa); break;                                  /* mfsa */
        case 0x29: cpu.sa = RS.u[0]; break;                                   /* mtsa */
        case 0x2A: SET64(RD, (int64_t)RS.d[0] < (int64_t)RT.d[0]); break;     /* slt */
        case 0x2B: SET64(RD, RS.d[0] < RT.d[0]); break;                       /* sltu */
        case 0x2C: case 0x2D: SET64(RD, RS.d[0] + RT.d[0]); break;            /* dadd(u) */
        case 0x2E: case 0x2F: SET64(RD, RS.d[0] - RT.d[0]); break;            /* dsub(u) */
        case 0x38: SET64(RD, RT.d[0] << SA); break;                           /* dsll */
        case 0x3A: SET64(RD, RT.d[0] >> SA); break;                           /* dsrl */
        case 0x3B: SET64(RD, (uint64_t)((int64_t)RT.d[0] >> SA)); break;      /* dsra */
        case 0x3C: SET64(RD, RT.d[0] << (SA + 32)); break;                    /* dsll32 */
        case 0x3E: SET64(RD, RT.d[0] >> (SA + 32)); break;                    /* dsrl32 */
        case 0x3F: SET64(RD, (uint64_t)((int64_t)RT.d[0] >> (SA + 32))); break;
        default: unimplemented(pc, w);
        }
        break;
    case 0x01: /* REGIMM */
        switch (RTn) {
        case 0x00: branch((int64_t)RS.d[0] < 0, w); break;                    /* bltz */
        case 0x01: branch((int64_t)RS.d[0] >= 0, w); break;                   /* bgez */
        case 0x02: branch_likely((int64_t)RS.d[0] < 0, w); break;
        case 0x03: branch_likely((int64_t)RS.d[0] >= 0, w); break;
        case 0x10: cpu.r[31].d[0] = S64(pc + 8); branch((int64_t)RS.d[0] < 0, w); break;
        case 0x11: cpu.r[31].d[0] = S64(pc + 8); branch((int64_t)RS.d[0] >= 0, w); break;
        case 0x18: cpu.sa = (RS.u[0] + UIMM) & 15; break;                     /* mtsab */
        case 0x19: cpu.sa = ((RS.u[0] ^ UIMM) & 7) << 1; break;               /* mtsah */
        default: unimplemented(pc, w);
        }
        break;
    case 0x02: cpu.npc = (cpu.pc & 0xF0000000u) | ((w & 0x03FFFFFFu) << 2); break;            /* j */
    case 0x03: cpu.r[31].d[0] = S64(pc + 8); cpu.npc = (cpu.pc & 0xF0000000u) | ((w & 0x03FFFFFFu) << 2); break;
    case 0x04: branch(RS.d[0] == RT.d[0], w); break;
    case 0x05: branch(RS.d[0] != RT.d[0], w); break;
    case 0x06: branch((int64_t)RS.d[0] <= 0, w); break;
    case 0x07: branch((int64_t)RS.d[0] > 0, w); break;
    case 0x08: case 0x09: SET32(RT, RS.u[0] + (uint32_t)IMM); break;                          /* addi(u) */
    case 0x0A: SET64(RT, (int64_t)RS.d[0] < (int64_t)IMM); break;
    case 0x0B: SET64(RT, RS.d[0] < (uint64_t)(int64_t)IMM); break;
    case 0x0C: SET64(RT, RS.d[0] & UIMM); break;
    case 0x0D: SET64(RT, RS.d[0] | UIMM); break;
    case 0x0E: SET64(RT, RS.d[0] ^ UIMM); break;
    case 0x0F: SET32(RT, UIMM << 16); break;                                                  /* lui */
    case 0x10:                                                                                /* cop0 */
        /* Kernel-mode state the SDK touches: interrupt enable (Status), counters. One host
         * thread, no interrupts: reads give "interrupts enabled", writes and ei/di do nothing. */
        if (RSn == 0x00)                                                                      /* mfc0 */
            SET32(RT, RDn == 12 ? cop0_status : RDn == 9 ? (uint32_t)(p3_cycles()) : 0u);
        else if (RSn == 0x04) {                                                               /* mtc0 */
            if (RDn == 12)
                cop0_status = RT.u[0];
        } else if (w == 0x42000038u)                                                          /* ei */
            cop0_status |= 0x10000u;
        else if (w == 0x42000039u)                                                            /* di */
            cop0_status &= ~0x10000u;
        else if (w == 0x4200000Fu || (w & 0xFFFF07FFu) == 0x0000040Fu)                        /* sync.p */
            ;
        else
            unimplemented(pc, w);
        break;
    case 0x11: cop1(w); break;
    case 0x12: cop2(w); break;
    case 0x14: branch_likely(RS.d[0] == RT.d[0], w); break;
    case 0x15: branch_likely(RS.d[0] != RT.d[0], w); break;
    case 0x16: branch_likely((int64_t)RS.d[0] <= 0, w); break;
    case 0x17: branch_likely((int64_t)RS.d[0] > 0, w); break;
    case 0x18: case 0x19: SET64(RT, RS.d[0] + (uint64_t)(int64_t)IMM); break;                 /* daddi(u) */
    case 0x1A: case 0x1B: {                                                                   /* ldl / ldr */
        uint32_t a = RS.u[0] + IMM, sh = a & 7;
        uint64_t m;
        memcpy(&m, (void *)(uintptr_t)(a & ~7u), 8);
        uint64_t v = RT.d[0];
        if (op == 0x1A)
            v = (m << ((7 - sh) * 8)) | (sh == 7 ? 0 : (v & ((1ULL << ((7 - sh) * 8)) - 1)));
        else
            v = (m >> (sh * 8)) | (sh == 0 ? 0 : (v & ~(~0ULL >> (sh * 8))));
        SET64(RT, v);
        break;
    }
    case 0x2C: case 0x2D: {                                                                   /* sdl / sdr */
        uint32_t a = RS.u[0] + IMM, sh = a & 7;
        uint64_t m, v = RT.d[0];
        memcpy(&m, (void *)(uintptr_t)(a & ~7u), 8);
        if (op == 0x2C)
            m = (sh == 7 ? 0 : (m & ~(~0ULL >> ((7 - sh) * 8)))) | (v >> ((7 - sh) * 8));
        else
            m = (sh == 0 ? 0 : (m & ((1ULL << (sh * 8)) - 1))) | (v << (sh * 8));
        memcpy((void *)(uintptr_t)(a & ~7u), &m, 8);
        break;
    }
    case 0x1C: mmi(w); break;
    case 0x1E: { uint32_t a = RS.u[0] + IMM; memcpy(&RT, (void *)(uintptr_t)(a & ~15u), 16); break; } /* lq */
    case 0x1F: { uint32_t a = RS.u[0] + IMM; memcpy((void *)(uintptr_t)(a & ~15u), &RT, 16); break; } /* sq */
    case 0x20: { int8_t v; memcpy(&v, (void *)(uintptr_t)(RS.u[0] + IMM), 1); SET64(RT, (int64_t)v); break; }
    case 0x21: { int16_t v; memcpy(&v, (void *)(uintptr_t)(RS.u[0] + IMM), 2); SET64(RT, (int64_t)v); break; }
    case 0x22: case 0x26: {                                                                   /* lwl / lwr */
        uint32_t a = RS.u[0] + IMM, al = a & ~3u, sh = (a & 3) * 8, m = rd32(al), v = RT.u[0];
        v = op == 0x22 ? (v & (0x00FFFFFFu >> sh)) | (m << (24 - sh)) : (v & ~(0xFFFFFFFFu >> sh)) | (m >> sh);
        SET32(RT, v);
        break;
    }
    case 0x23: { int32_t v; memcpy(&v, (void *)(uintptr_t)(RS.u[0] + IMM), 4); SET64(RT, (int64_t)v); break; }
    case 0x24: { uint8_t v; memcpy(&v, (void *)(uintptr_t)(RS.u[0] + IMM), 1); SET64(RT, v); break; }
    case 0x25: { uint16_t v; memcpy(&v, (void *)(uintptr_t)(RS.u[0] + IMM), 2); SET64(RT, v); break; }
    case 0x27: { uint32_t v; memcpy(&v, (void *)(uintptr_t)(RS.u[0] + IMM), 4); SET64(RT, v); break; }
    case 0x28: memcpy((void *)(uintptr_t)(RS.u[0] + IMM), &RT, 1); break;
    case 0x29: memcpy((void *)(uintptr_t)(RS.u[0] + IMM), &RT, 2); break;
    case 0x2B: memcpy((void *)(uintptr_t)(RS.u[0] + IMM), &RT, 4); break;
    case 0x2A: case 0x2E: {                                                                   /* swl / swr */
        uint32_t a = RS.u[0] + IMM, al = a & ~3u, sh = (a & 3) * 8, m = rd32(al), v = RT.u[0];
        m = op == 0x2A ? (m & ~(0xFFFFFFFFu >> (24 - sh))) | (v >> (24 - sh)) : (m & ~(0xFFFFFFFFu << sh)) | (v << sh);
        memcpy((void *)(uintptr_t)al, &m, 4);
        break;
    }
    case 0x2F: break;                                                                         /* cache */
    case 0x31: memcpy(&FT, (void *)(uintptr_t)(RS.u[0] + IMM), 4); break;                     /* lwc1 */
    case 0x33: break;                                                                         /* pref */
    case 0x36: { uint32_t a = RS.u[0] + IMM; memcpy(&p3_vf[RTn], (void *)(uintptr_t)a, 16); p3_vf[0] = (P3Q){{0, 0, 0, 1}}; break; } /* lqc2 */
    case 0x37: memcpy(&RT.d[0], (void *)(uintptr_t)(RS.u[0] + IMM), 8); if (RTn == 0) cpu.r[0].d[0] = 0; break; /* ld */
    case 0x39: memcpy((void *)(uintptr_t)(RS.u[0] + IMM), &FT, 4); break;                     /* swc1 */
    case 0x3E: memcpy((void *)(uintptr_t)(RS.u[0] + IMM), &p3_vf[RTn], 16); break;             /* sqc2 */
    case 0x3F: memcpy((void *)(uintptr_t)(RS.u[0] + IMM), &RT.d[0], 8); break;                /* sd */
    default: unimplemented(pc, w);
    }
    cpu.r[0].d[0] = cpu.r[0].d[1] = 0;
    if (op == 0x02 || op == 0x03 || (op == 0 && ((w & 63) == 0x08 || (w & 63) == 0x09)))
        jump_check = 1;
    return 0;
}

static float fround(double v) { return (float)v; }

static void cop1(uint32_t w)
{
    uint32_t fmt = (w >> 21) & 31;
    if (fmt == 0x00) { SET32(RT, *(uint32_t *)&FS); return; }                  /* mfc1 */
    if (fmt == 0x02) { SET32(RT, cpu.fcr31); return; }                         /* cfc1 */
    if (fmt == 0x04) { uint32_t v = RT.u[0]; memcpy(&FS, &v, 4); return; }     /* mtc1 */
    if (fmt == 0x06) { cpu.fcr31 = RT.u[0]; return; }                          /* ctc1 */
    if (fmt == 0x08) {                                                         /* bc1f/t(l) */
        int c = (cpu.fcr31 >> 23) & 1, t = (w >> 16) & 1, likely = (w >> 17) & 1;
        if (likely) branch_likely(c == t, w); else branch(c == t, w);
        return;
    }
    if (fmt == 0x10) {                                                         /* S */
        switch (w & 63) {
        case 0x00: FD = FS + FT; return;
        case 0x01: FD = FS - FT; return;
        case 0x02: FD = FS * FT; return;
        case 0x03: FD = FT != 0.0f ? FS / FT : (FS >= 0 ? 3.4028235e38f : -3.4028235e38f); return;
        case 0x04: FD = sqrtf(fabsf(FT)); return;
        case 0x05: FD = fabsf(FS); return;
        case 0x06: FD = FS; return;
        case 0x07: FD = -FS; return;
        case 0x16: FD = FS / sqrtf(fabsf(FT)); return;                         /* rsqrt */
        case 0x18: cpu.f[32 - 1] = cpu.f[31]; p3_acc.f[0] = FS + FT; return;   /* adda */
        case 0x19: p3_acc.f[0] = FS - FT; return;                              /* suba */
        case 0x1A: p3_acc.f[0] = FS * FT; return;                              /* mula */
        case 0x1C: FD = p3_acc.f[0] + FS * FT; return;                         /* madd */
        case 0x1D: FD = p3_acc.f[0] - FS * FT; return;                         /* msub */
        case 0x1E: p3_acc.f[0] += FS * FT; return;                             /* madda */
        case 0x1F: p3_acc.f[0] -= FS * FT; return;                             /* msuba */
        case 0x24: { float v = FS; int32_t i = v >= 2147483520.0f ? INT32_MAX : v <= -2147483648.0f ? INT32_MIN : (int32_t)v; memcpy(&FD, &i, 4); return; } /* cvt.w */
        case 0x28: FD = fmaxf(FS, FT); return;
        case 0x29: FD = fminf(FS, FT); return;
        case 0x30: cpu.fcr31 &= ~(1u << 23); return;                           /* c.f */
        case 0x32: cpu.fcr31 = (cpu.fcr31 & ~(1u << 23)) | ((uint32_t)(FS == FT) << 23); return;
        case 0x34: cpu.fcr31 = (cpu.fcr31 & ~(1u << 23)) | ((uint32_t)(FS < FT) << 23); return;
        case 0x36: cpu.fcr31 = (cpu.fcr31 & ~(1u << 23)) | ((uint32_t)(FS <= FT) << 23); return;
        }
    }
    if (fmt == 0x14 && (w & 63) == 0x20) { int32_t i; memcpy(&i, &FS, 4); FD = fround((double)i); return; } /* cvt.s.w */
    unimplemented(cpu.pc - 4, w);
}

static void cop2(uint32_t w)
{
    uint32_t fmt = (w >> 21) & 31;
    if (fmt == 0x01) { if (RTn) memcpy(&cpu.r[RTn], &p3_vf[RDn], 16); return; }     /* qmfc2 */
    if (fmt == 0x02) {                                                               /* cfc2 */
        if (RDn == 22) SET32(RT, *(uint32_t *)&p3_q);
        else SET32(RT, 0);
        return;
    }
    if (fmt == 0x05) { if (RDn) memcpy(&p3_vf[RDn], &RT, 16); return; }              /* qmtc2 */
    if (fmt == 0x06) { if (RDn == 22) memcpy(&p3_q, &RT, 4); return; }                /* ctc2 */
    if (fmt >= 0x10) {
        uint32_t mask = (w >> 21) & 15, ft = (w >> 16) & 31, fs = (w >> 11) & 31, fd = (w >> 6) & 31;
        uint32_t funct = w & 63, bc = w & 3;
        /* field mask: bit 24=x .. bit 21=w */
        int m = ((mask >> 3) & 1) | ((mask >> 1) & 2) | ((mask << 1) & 4) | ((mask << 3) & 8);
        P3Q *d = &p3_vf[fd], *s = &p3_vf[fs], *t = &p3_vf[ft];
        switch (funct) {
        case 0x00: case 0x01: case 0x02: case 0x03: p3_vbin(d, s, t, m, (int)bc, 0); return;  /* vaddbc */
        case 0x04: case 0x05: case 0x06: case 0x07: p3_vbin(d, s, t, m, (int)bc, 1); return;  /* vsubbc */
        case 0x08: case 0x09: case 0x0A: case 0x0B: p3_vmac(d, s, t, m, (int)bc, 1); return;  /* vmaddbc */
        case 0x0C: case 0x0D: case 0x0E: case 0x0F: p3_vmac(d, s, t, m, (int)bc, 2); return;  /* vmsubbc */
        case 0x18: case 0x19: case 0x1A: case 0x1B: p3_vbin(d, s, t, m, (int)bc, 2); return;  /* vmulbc */
        case 0x1C: p3_vmulq(d, s, m, 2); return;                                              /* vmulq */
        case 0x28: p3_vbin(d, s, t, m, -1, 0); return;                                        /* vadd */
        case 0x29: p3_vmac(d, s, t, m, -1, 1); return;                                        /* vmadd */
        case 0x2A: p3_vbin(d, s, t, m, -1, 2); return;                                        /* vmul */
        case 0x2C: p3_vbin(d, s, t, m, -1, 1); return;                                        /* vsub */
        case 0x2D: p3_vmac(d, s, t, m, -1, 2); return;                                        /* vmsub */
        case 0x2E: p3_vopmsub(d, s, t, m); return;                                            /* vopmsub */
        }
        if (funct >= 0x3C) {
            uint32_t op11 = ((w >> 6) & 31) << 2 | (funct & 3);
            switch (op11) {
            case 0x00: case 0x01: case 0x02: case 0x03: p3_vbin(&p3_acc, s, t, m, (int)bc, 0); return; /* vaddabc */
            case 0x08: case 0x09: case 0x0A: case 0x0B: p3_vmac(&p3_acc, s, t, m, (int)bc, 1); return; /* vmaddabc */
            case 0x0C: case 0x0D: case 0x0E: case 0x0F: p3_vmac(&p3_acc, s, t, m, (int)bc, 2); return; /* vmsubabc */
            case 0x10: p3_vitof(t, s, m, 0); return;
            case 0x11: p3_vitof(t, s, m, 4); return;
            case 0x12: p3_vitof(t, s, m, 12); return;
            case 0x13: p3_vitof(t, s, m, 15); return;
            case 0x14: p3_vftoi(t, s, m, 0); return;
            case 0x15: p3_vftoi(t, s, m, 4); return;
            case 0x16: p3_vftoi(t, s, m, 12); return;
            case 0x17: p3_vftoi(t, s, m, 15); return;
            case 0x18: case 0x19: case 0x1A: case 0x1B: p3_vmac(&p3_acc, s, t, m, (int)bc, 0); return; /* vmulabc */
            case 0x2A: p3_vmac(&p3_acc, s, t, m, -1, 0); return;                                       /* vmula */
            case 0x2E: p3_vopmula(s, t); return;                                                       /* vopmula */
            case 0x2F: return;                                                                         /* vnop */
            case 0x30: p3_vmove(t, s, m); return;                                                      /* vmove */
            case 0x38: p3_vdiv(s->f[(w >> 21) & 3], t->f[(w >> 23) & 3]); return;                      /* vdiv */
            case 0x39: p3_vsqrt(t->f[(w >> 23) & 3]); return;                                          /* vsqrt */
            case 0x3A: p3_vrsqrt(s->f[(w >> 21) & 3], t->f[(w >> 23) & 3]); return;                    /* vrsqrt */
            case 0x3B: return;                                                                         /* vwaitq */
            }
        }
    }
    unimplemented(cpu.pc - 4, w);
}

static void mmi(uint32_t w)
{
    P3Q r;
    switch (w & 63) {
    case 0x08: /* MMI0 */
        switch (SA) {
        case 0x12: for (int i = 0; i < 8; ++i) { r.b[i] = RT.b[i]; } /* fallthrough to pextlb */
            for (int i = 0; i < 8; ++i) { r.b[i * 2] = RT.b[i]; r.b[i * 2 + 1] = RS.b[i]; }
            break;
        case 0x16: for (int i = 0; i < 4; ++i) { r.h[i * 2] = RT.h[i]; r.h[i * 2 + 1] = RS.h[i]; } break; /* pextlh */
        case 0x17: for (int i = 0; i < 4; ++i) r.h[i] = RT.h[i * 2], r.h[i + 4] = RS.h[i * 2]; break;      /* ppach */
        case 0x1A: r.u[0] = RT.u[0]; r.u[1] = RS.u[0]; r.u[2] = RT.u[1]; r.u[3] = RS.u[1]; break;         /* pextlw */
        case 0x1B: for (int i = 0; i < 8; ++i) r.b[i] = RT.b[i * 2], r.b[i + 8] = RS.b[i * 2]; break;      /* ppacb */
        case 0x1E: for (int i = 0; i < 4; ++i) r.s[i] = RT.s[i] >> 16; break;                             /* pext5? approx */
        case 0x00: for (int i = 0; i < 4; ++i) r.u[i] = RS.u[i] + RT.u[i]; break;                         /* paddw */
        case 0x01: for (int i = 0; i < 4; ++i) r.u[i] = RS.u[i] - RT.u[i]; break;                         /* psubw */
        case 0x04: for (int i = 0; i < 8; ++i) r.h[i] = RS.h[i] + RT.h[i]; break;                         /* paddh */
        case 0x05: for (int i = 0; i < 8; ++i) r.h[i] = RS.h[i] - RT.h[i]; break;                         /* psubh */
        case 0x08: for (int i = 0; i < 16; ++i) r.b[i] = RS.b[i] + RT.b[i]; break;                        /* paddb */
        case 0x09: for (int i = 0; i < 16; ++i) r.b[i] = RS.b[i] - RT.b[i]; break;                        /* psubb */
        default: unimplemented(cpu.pc - 4, w);
        }
        break;
    case 0x09: /* MMI2 */
        switch (SA) {
        case 0x0E: r.d[0] = RT.d[0]; r.d[1] = RS.d[0]; break;                                             /* pcpyld */
        case 0x12: r.d[0] = RS.d[0] & RT.d[0]; r.d[1] = RS.d[1] & RT.d[1]; break;                         /* pand */
        case 0x13: r.d[0] = RS.d[0] ^ RT.d[0]; r.d[1] = RS.d[1] ^ RT.d[1]; break;                         /* pxor */
        case 0x1E: r.s[0] = RT.s[1]; r.s[1] = RT.s[2]; r.s[2] = RT.s[0]; r.s[3] = RT.s[3];                /* prot3w */
            break;
        case 0x1A: r.d[0] = (uint64_t)(int64_t)RT.s[0]; r.d[1] = (uint64_t)(int64_t)RT.s[2]; break;       /* pexeh/pexew approx */
        default: unimplemented(cpu.pc - 4, w);
        }
        break;
    case 0x28: /* MMI1 */
        switch (SA) {
        case 0x12: for (int i = 0; i < 8; ++i) { r.b[i * 2] = RT.b[i + 8]; r.b[i * 2 + 1] = RS.b[i + 8]; } break; /* pextub */
        case 0x1A: r.u[0] = RT.u[2]; r.u[1] = RS.u[2]; r.u[2] = RT.u[3]; r.u[3] = RS.u[3]; break;         /* pextuw */
        default: unimplemented(cpu.pc - 4, w);
        }
        break;
    case 0x29: /* MMI3 */
        switch (SA) {
        case 0x0E: r.d[0] = RS.d[1]; r.d[1] = RT.d[1]; break;                                             /* pcpyud */
        case 0x12: r.d[0] = RS.d[0] | RT.d[0]; r.d[1] = RS.d[1] | RT.d[1]; break;                         /* por */
        case 0x13: r.d[0] = ~(RS.d[0] | RT.d[0]); r.d[1] = ~(RS.d[1] | RT.d[1]); break;                   /* pnor */
        case 0x1B: for (int i = 0; i < 8; ++i) r.h[i] = RT.h[i == 0 ? 0 : i]; r.h[1] = r.h[2] = r.h[3] = RT.h[0];
            r.h[5] = r.h[6] = r.h[7] = RT.h[4]; r.h[4] = RT.h[4]; break;                                   /* pcpyh */
        default: unimplemented(cpu.pc - 4, w);
        }
        break;
    case 0x04: { /* plzcw */
        for (int i = 0; i < 2; ++i) {
            uint32_t v = RS.u[i];
            if (v & 0x80000000u) v = ~v;
            r.u[i] = v ? (uint32_t)__builtin_clz(v) - 1 : 31;
        }
        SET64(RD, (uint64_t)r.u[1] << 32 | r.u[0]);
        return;
    }
    case 0x10: SET64(RD, cpu.hi1); return;                                    /* mfhi1 */
    case 0x12: SET64(RD, cpu.lo1); return;                                    /* mflo1 */
    case 0x11: cpu.hi1 = RS.d[0]; return;
    case 0x13: cpu.lo1 = RS.d[0]; return;
    case 0x18: {                                                              /* mult1 */
        int64_t p = (int64_t)RS.s[0] * RT.s[0];
        cpu.lo1 = S64((uint32_t)p); cpu.hi1 = S64((uint32_t)(p >> 32)); SET64(RD, cpu.lo1); return;
    }
    case 0x19: {
        uint64_t p = (uint64_t)RS.u[0] * RT.u[0];
        cpu.lo1 = S64((uint32_t)p); cpu.hi1 = S64((uint32_t)(p >> 32)); SET64(RD, cpu.lo1); return;
    }
    case 0x1A: if (RT.s[0]) { cpu.lo1 = S64((uint32_t)(RS.s[0] / RT.s[0])); cpu.hi1 = S64((uint32_t)(RS.s[0] % RT.s[0])); } return;
    case 0x1B: if (RT.u[0]) { cpu.lo1 = S64(RS.u[0] / RT.u[0]); cpu.hi1 = S64(RS.u[0] % RT.u[0]); } return;
    case 0x00: {                                                              /* madd */
        int64_t acc = (int64_t)((cpu.hi << 32) | (uint32_t)cpu.lo) + (int64_t)RS.s[0] * RT.s[0];
        cpu.lo = S64((uint32_t)acc); cpu.hi = S64((uint32_t)(acc >> 32)); SET64(RD, cpu.lo); return;
    }
    default: unimplemented(cpu.pc - 4, w);
    }
    if (RDn)
        cpu.r[RDn] = r;
}

/* Entry from native code: run retail function `ee` with up to 8 integer and 8 float arguments.
 * Returns v0 (low) / v1 (high); the float result is left in p3_mips_f0. */
float p3_mips_f0;

uint64_t p3_mips_call(uint32_t ee, const uint32_t *ints, const float *floats)
{
    Cpu saved;
    int nested = cpu_initialised;
    int saved_jump = jump_check;
    jump_check = 0;
    if (nested)
        saved = cpu;
    else {
        memset(&cpu, 0, sizeof cpu);
        cpu.r[29].d[0] = STACK_TOP - 64;
        cpu.r[28].d[0] = 0x007D2CF0u;  /* _gp */
        cpu_initialised = 1;
    }
    uint32_t sp = cpu.r[29].u[0];
    for (int i = 0; i < 8; ++i)
        cpu.r[4 + i].d[0] = S64(ints[i]);
    for (int i = 0; i < 8; ++i)
        cpu.f[12 + i] = floats[i];
    cpu.r[29].d[0] = S64((sp - 0x100) & ~15u);
    cpu.r[31].d[0] = S64(P3_MIPS_RETURN);
    cpu.pc = ee;
    cpu.npc = ee + 4;
    run();
    uint64_t ret = (uint64_t)cpu.r[3].u[0] << 32 | cpu.r[2].u[0];
    p3_mips_f0 = cpu.f[0];
    if (nested) {
        float f0 = cpu.f[0];
        P3Q v0 = cpu.r[2], v1 = cpu.r[3];
        cpu = saved;
        cpu.r[2] = v0; cpu.r[3] = v1; cpu.f[0] = f0;
    } else {
        cpu.r[29].d[0] = S64(sp);
    }
    jump_check = saved_jump;
    return ret;
}

void p3_mips_init(void)
{
    cpu_initialised = 0;
}

uint32_t p3_mips_pc(void) { return cpu.pc; }
uint32_t p3_mips_ra(void) { return cpu.r[31].u[0]; }
