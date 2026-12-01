/* Minimal behaviour of the EE hardware registers the game and its libraries poll.
 *
 * The register pages (0x10000000, 0x12000000) are plain memory, so nothing would ever finish.
 * A host thread makes them look like idle hardware: DMA channels complete at once, the GS
 * reports FINISH and vertical blank (toggling FIELD every 1/60 s), timer 0 counts at
 * BUSCLK/256. It also calls the C-side INTC handlers for VBLANK and timer overflow.
 * The DMA data itself is taken by the renderer before it is "completed". */
#include <pthread.h>
#include <stdint.h>
#include <time.h>
#include <unistd.h>

#include "p3_runtime.h"

#define REG32(a) (*(volatile uint32_t *)(uintptr_t)(a))
#define REG64(a) (*(volatile uint64_t *)(uintptr_t)(a))

static const uint32_t dma_chcr[] = {0x10008000u, 0x10009000u, 0x1000A000u, 0x1000B000u, 0x1000B400u,
                                    0x1000C000u, 0x1000C400u, 0x1000C800u, 0x1000D000u, 0x1000D400u};

typedef int (*intc_handler)(int);
#define MAX_HANDLERS 16
static struct { int cause; intc_handler fn; } handlers[MAX_HANDLERS];
static int handler_count;
static volatile int enabled_intc;

void p3_hw_add_intc_handler(int cause, intc_handler fn)
{
    if (handler_count < MAX_HANDLERS) {
        handlers[handler_count].cause = cause;
        handlers[handler_count].fn = fn;
        handler_count++;
    }
}

void p3_hw_enable_intc(int cause) { enabled_intc |= 1 << cause; }

volatile uint32_t p3_pending_irq;

/* C handlers run on the shim thread (they only bump counters). Handlers that are retail code
 * (EE addresses, registered by interpreted SDK code) are interpreted on the game thread: the
 * shim marks them pending and p3_hw_service() runs them, like an interrupt between instructions. */
static void raise_intc(int cause)
{
    if (!(enabled_intc & (1 << cause)))
        return;
    for (int i = 0; i < handler_count; ++i)
        if (handlers[i].cause == cause) {
            if ((uintptr_t)handlers[i].fn >= 0x40000000u)
                handlers[i].fn(cause);
            else
                __atomic_or_fetch(&p3_pending_irq, 1u << cause, __ATOMIC_SEQ_CST);
        }
}

extern uint64_t p3_mips_call(uint32_t ee, const uint32_t *ints, const float *floats);

void p3_hw_service(void)
{
    static int in_service;
    uint32_t pending;
    if (in_service || !(pending = __atomic_exchange_n(&p3_pending_irq, 0, __ATOMIC_SEQ_CST)))
        return;
    in_service = 1;
    for (int cause = 0; cause < 32; ++cause) {
        if (!(pending & (1u << cause)))
            continue;
        for (int i = 0; i < handler_count; ++i)
            if (handlers[i].cause == cause && (uintptr_t)handlers[i].fn < 0x40000000u) {
                uint32_t ints[8] = {(uint32_t)cause};
                float floats[8] = {0};
                p3_mips_call((uint32_t)(uintptr_t)handlers[i].fn, ints, floats);
            }
    }
    in_service = 0;
}

static uint64_t now_ns(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (uint64_t)ts.tv_sec * 1000000000u + (uint64_t)ts.tv_nsec;
}

volatile uint32_t p3_vblank_count;

static void *shim(void *arg)
{
    (void)arg;
    uint64_t start = now_ns(), next_vblank = start;
    uint32_t t0_last = 0;
    for (;;) {
        for (unsigned i = 0; i < sizeof dma_chcr / sizeof dma_chcr[0]; ++i)
            REG32(dma_chcr[i]) &= ~0x100u;            /* STR: transfer done */
        REG32(0x1000E010u) |= 0x3FFu;                 /* D_STAT: channel interrupt status */
        REG32(0x10003020u) = 0;                       /* GIF_STAT: idle */
        REG32(0x10003C00u) &= ~0x1F000003u;           /* VIF1_STAT: idle, FIFO empty */
        REG32(0x10003800u) &= ~0x1F000003u;           /* VIF0_STAT */

        /* Timer 0: BUSCLK (147.456 MHz) / 256, 16-bit with overflow interrupt. */
        uint64_t t = now_ns();
        uint32_t ticks = (uint32_t)((t - start) * 576 / 1000000);   /* 576 kHz */
        REG32(0x10000000u) = ticks & 0xFFFFu;
        if ((ticks >> 16) != (t0_last >> 16)) {
            REG32(0x10000010u) |= 1u << 11;           /* T0_MODE.OVFF */
            raise_intc(9);
        }
        t0_last = ticks;

        if (t >= next_vblank) {
            next_vblank += 1000000000u / 60u;
            ++p3_vblank_count;
            uint64_t csr = REG64(0x12001000u);
            csr ^= 1ull << 13;                        /* FIELD */
            csr |= (1ull << 3) | (1ull << 1);         /* VSINT, FINISH */
            REG64(0x12001000u) = csr;
            raise_intc(2);                            /* VBLANK start */
            raise_intc(3);                            /* VBLANK end */
        }
        usleep(200);
    }
    return NULL;
}

void p3_hw_start(void)
{
    pthread_t th;
    REG64(0x12001000u) = (1ull << 3) | (1ull << 1);
    pthread_create(&th, NULL, shim, NULL);
}
