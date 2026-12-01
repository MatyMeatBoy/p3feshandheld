/* EE side of SIF RPC (the EE's calls into IOP modules), at the retail entry points.
 * The IOP does not exist in the port: each server id is answered here. Until a service is
 * implemented (sound driver, CRI ADX IOP, memory card, CD), calls succeed, the receive buffer
 * is cleared and the completion callback runs, which is what the callers wait for. */
#include <stdint.h>
#include <string.h>

#include "p3_runtime.h"

typedef struct SifRpcClientData {
    uint32_t packet, rpc_id;
    int32_t semaphore;
    uint32_t mode;
    int32_t command;
    uint32_t buffer, callback_buffer, end_function, end_parameter, server;
} SifRpcClientData;

/* Fake server records: the callers only test client->server for non-null. */
static uint32_t servers[64][16];

typedef int (*rpc_service)(uint32_t id, int fno, const void *send, int ssize, void *recv, int rsize);
int p3_rpc_dispatch(uint32_t id, int fno, const void *send, int ssize, void *recv, int rsize);

/* sceSifBindRpc (retail 0x00507050) */
int func_00507050(SifRpcClientData *client, uint32_t rpc_id, int mode)
{
    static int count;
    (void)mode;
    client->command = 0;
    client->rpc_id = rpc_id;
    client->server = (uint32_t)(uintptr_t)servers[(count++) & 63];
    p3_log("sif: bind rpc 0x%08x", rpc_id);
    return 0;
}

extern uint64_t p3_mips_call(uint32_t ee, const uint32_t *ints, const float *floats);

static void call_end(uint32_t fn, uint32_t param)
{
    if (!fn)
        return;
    if (fn >= 0x40000000u) {
        ((void (*)(uint32_t))(uintptr_t)fn)(param);
    } else {
        uint32_t ints[8] = {param};
        float floats[8] = {0};
        p3_mips_call(fn, ints, floats);
    }
}

/* sceSifCallRpc (retail 0x00507230) */
int func_00507230(SifRpcClientData *client, int fno, int mode, void *send, int ssize, void *recv, int rsize,
                  uint32_t end_fn, uint32_t end_param)
{
    (void)mode;
    if (recv && rsize > 0)
        memset(recv, 0, (size_t)rsize);
    p3_rpc_dispatch(client->rpc_id, fno, send, ssize, recv, rsize);
    call_end(end_fn, end_param);
    return 0;
}

/* sceSifCheckStatRpc (retail 0x00507430): never busy. */
int func_00507430(SifRpcClientData *client) { (void)client; return 0; }

int p3_rpc_dispatch(uint32_t id, int fno, const void *send, int ssize, void *recv, int rsize)
{
    static struct { uint32_t id; int fno; unsigned n; } seen[64];
    (void)send;
    for (int i = 0; i < 64; ++i) {
        if (seen[i].id == id && seen[i].fno == fno) {
            if (++seen[i].n == 1000)
                p3_log("sif: rpc 0x%08x fn %d called 1000 times", id, fno);
            return 0;
        }
        if (!seen[i].id) {
            seen[i].id = id;
            seen[i].fno = fno;
            seen[i].n = 1;
            p3_log("sif: rpc 0x%08x fn %d send %d recv %d (no service yet)", id, fno, ssize, rsize);
            return 0;
        }
    }
    return 0;
}
