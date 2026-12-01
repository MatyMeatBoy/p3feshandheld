/* EE kernel services reached through `syscall` from interpreted SDK code, or called directly.
 *
 * One host thread runs the game. The game's own code creates no threads; RenderWare's PS2
 * driver, CRI and libcdvd do, and the port replaces those layers, so threads here are
 * bookkeeping: semaphores count without blocking and a thread that would sleep returns. */
#include <stdint.h>
#include <string.h>

#include "p3_runtime.h"

#define HEAP_END 0x01F00000u

static uint32_t heap_start = 0x009ACC80u;
static int next_thread = 2, next_sema = 1;
static int32_t sema_count[256];

uint32_t p3_ee_syscall(int number, uint32_t a0, uint32_t a1, uint32_t a2, uint32_t a3, uint32_t pc)
{
    (void)a2; (void)a3;
    if (number < 0)
        number = -number;  /* i-variants (interrupt context) share the semantics */
    switch (number) {
    case 0x02: return 0;                                  /* SetGsCrt */
    case 0x10: case 0x12: return 1;                       /* AddIntcHandler / AddDmacHandler */
    case 0x11: case 0x13: return 0;                       /* Remove... */
    case 0x14: case 0x15: case 0x16: case 0x17: return 1; /* Enable/Disable Intc/Dmac */
    case 0x20: p3_log("ee: CreateThread entry=%08x", a0 ? ((uint32_t *)(uintptr_t)a0)[1] : 0); return (uint32_t)next_thread++;
    case 0x21: case 0x22: case 0x23: case 0x24: return 0; /* Delete/Start/Exit/ExitDelete */
    case 0x29: case 0x2A: case 0x2B: case 0x2C: return 0; /* priority / ready queue */
    case 0x2F: return 1;                                  /* GetThreadId */
    case 0x30: case 0x31: return 0;                       /* ReferThreadStatus */
    case 0x32: case 0x33: case 0x34: case 0x35: case 0x36: case 0x37: return 0; /* Sleep/Wakeup/... */
    case 0x3C: return 0x01F00000u;                        /* SetupThread: stack top */
    case 0x3D: heap_start = a0; return a0;                /* SetupHeap */
    case 0x3E: return HEAP_END;                           /* EndOfHeap */
    case 0x40: {                                          /* CreateSema(param) */
        int id = next_sema++ & 255;
        sema_count[id] = a0 ? ((int32_t *)(uintptr_t)a0)[2] : 0;
        return (uint32_t)id;
    }
    case 0x41: return 0;                                  /* DeleteSema */
    case 0x42: case 0x43: sema_count[a0 & 255]++; return a0; /* SignalSema */
    case 0x44: case 0x45:                                 /* WaitSema / PollSema */
        if (sema_count[a0 & 255] > 0)
            sema_count[a0 & 255]--;
        return a0;
    case 0x47: case 0x48: return 0;                       /* ReferSemaStatus */
    case 0x64: case 0x68: return 0;                       /* FlushCache / iFlushCache */
    case 0x70: return 0;                                  /* GsGetIMR */
    case 0x71: return 0;                                  /* GsPutIMR */
    case 0x73: return 0;                                  /* SetVSyncFlag */
    case 0x76: case 0x77: case 0x78: case 0x79: return 0; /* SIF DMA */
    case 0x7C: return 0;                                  /* Deci2Call */
    }
    static unsigned char seen[256];
    if (!seen[number & 255]++)
        p3_log("ee: syscall 0x%x at %08x not handled (returns 0)", number, pc);
    (void)a1;
    return 0;
}
