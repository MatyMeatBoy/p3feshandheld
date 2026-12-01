/* PS2 SDK calls with no host counterpart: IOP boot, SIF, module loading and interrupt setup.
 * They succeed immediately; the services behind them (disc, pad, sound, memory card) are
 * provided directly by the platform layer. */
#include <string.h>

#include "p3_runtime.h"

int sceSifInitRpc(unsigned mode) { (void)mode; return 0; }
int sceSifInitIopHeap(void) { return 0; }
int sceSifRebootIop(const char *img) { p3_log("iop: reboot %s", img); return 1; }
int sceSifSyncIop(void) { return 1; }
int sceSifLoadModule(const char *path, int args_len, const char *args)
{
    (void)args_len; (void)args;
    p3_log("iop: module %s", path);
    return 0;
}

int sceCdInit(int mode) { (void)mode; return 1; }
int sceCdMmode(int media) { (void)media; return 1; }
int sceCdDiskReady(int mode) { (void)mode; return 2; /* SCECdComplete */ }

void p3_hw_add_intc_handler(int cause, int (*fn)(int));
void p3_hw_enable_intc(int cause);
static int next_handler = 1;
int AddIntcHandler(int cause, int (*handler)(int), int next)
{
    (void)next;
    p3_log("intc: handler cause=%d %p", cause, (void *)handler);
    p3_hw_add_intc_handler(cause, handler);
    return next_handler++;
}
int RemoveIntcHandler(int cause, int id) { (void)cause; (void)id; return 0; }
int EnableIntc(int cause) { p3_hw_enable_intc(cause); return 1; }

int sceDbcInit(void) { return 1; }
int sceMc2Init(int mode) { (void)mode; return 0; }
int sceMc2CreateSocket(void *param, void *addr) { (void)param; (void)addr; return 0; }

/* Pads: the libpad state machine reports a stable DualShock with no buttons pressed until
 * the input backend fills the buffer. */
int scePadInit(int mode) { (void)mode; return 1; }
int scePadPortOpen(int port, int slot, void *buf) { (void)slot; (void)buf; return port == 0 ? 1 : 0; }
int scePadGetState(int port, int slot) { (void)slot; return port == 0 ? 6 : 0; /* scePadStateStable */ }
int scePadGetReqState(int port, int slot) { (void)port; (void)slot; return 0; /* scePadReqStateComplete */ }
int scePadInfoAct(int port, int slot, int actno, int term) { (void)port; (void)slot; (void)actno; (void)term; return 0; }
int scePadSetActAlign(int port, int slot, const unsigned char *data) { (void)port; (void)slot; (void)data; return 1; }
int scePadSetActDirect(int port, int slot, const unsigned char *data) { (void)port; (void)slot; (void)data; return 1; }
int scePadSetMainMode(int port, int slot, int offs, int lock) { (void)port; (void)slot; (void)offs; (void)lock; return 1; }

unsigned short p3_pad_buttons = 0xFFFF; /* active-low, as libpad reports */
unsigned char p3_pad_sticks[4] = {0x80, 0x80, 0x80, 0x80};

int scePadRead(int port, int slot, unsigned char *data)
{
    (void)slot;
    memset(data, 0, 32);
    if (port != 0)
        return 0;
    data[0] = 0x00;          /* success */
    data[1] = 0x73;          /* DualShock, analog */
    data[2] = (unsigned char)(p3_pad_buttons >> 8);
    data[3] = (unsigned char)p3_pad_buttons;
    memcpy(data + 4, p3_pad_sticks, 4);
    return 32;
}

/* Kernel thread identity: the game runs on one host thread. */
int GetThreadId(void) { return 1; }
int WakeupThread(int id) { (void)id; return 0; }
