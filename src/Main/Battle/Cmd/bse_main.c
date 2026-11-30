#include "Kosaka/k_assert.h"
#include "Main/Battle/Cmd/bp_res.h"
#include "Utils.h"
#include "Main/Battle/Cmd/bse_main.h"
#include "h_snd.h"
#include "Main/Battle/Panel/bp_root.h"
/* Declarations the P4 twin bodies below need (tools/twin_cleanup.py). */
void func_0021b920(void* work);






extern int printf(const char* format, ...);



// FUN_0021b670
void bseRequestSelection(u32 request)
{
    BseSelectionWork* work;
    K_ASSERT(gBseMainWork != NULL, 0x1e);
    work = gBseMainWork;
    work->request = request;
    bpRoot001fe510(request);
    work->flags |= 1;
    work->flags &= ~2u;
}

// FUN_0021b6f0
u32 bseIsSelectionPending(void)
{
    K_ASSERT(gBseMainWork != NULL, 0x1e);
    return gBseMainWork->flags & 1;
}

// FUN_0021b740
u32 bseWasSelectionCancelled(void)
{
    BseSelectionWork* work;

    K_ASSERT(gBseMainWork != NULL, 0x1e);
    work = gBseMainWork;
    K_ASSERT(~work->flags & 1, 0x47);
    return work->flags & 2;
}

// FUN_0021b7c0
u32 bseGetSelectionResult(void)
{
    BseSelectionWork* work;

    K_ASSERT(gBseMainWork != NULL, 0x1e);
    work = gBseMainWork;
    K_ASSERT(~work->flags & 1, 0x4f);
    return work->result;
}

// FUN_0021b830
void bseCancelSelection(void)
{
    BseSelectionWork* work;

    K_ASSERT(gBseMainWork != NULL, 0x1e);
    work = gBseMainWork;
    sdkSndStartStream(0, 0, 0, 2);
    work->flags |= 2;
    work->flags &= ~1u;
}

// FUN_0021b8b0
void bseCompleteSelection(u32 result)
{
    BseSelectionWork* work;
    K_ASSERT(gBseMainWork != NULL, 0x1e);
    work = gBseMainWork;
    printf("");
    work->result = result;
    work->flags &= ~1u;
}


#include "Kernel/Kwln/kwlnTask.h"
#include "h_cdvd.h"
#include "Main/Battle/Panel/bp_tex.h"
#include "Main/Battle/Panel/bs_root.h"
#include "Main/g_data.h"
#include "rw/rwplcore.h"

void func_0021c7e0(void);
extern void* memcpy(void* dest, const void* src, u32 size);







// FUN_0021B920
void func_0021b920(void* work)
{
    u32* words = work;

    words[0] = 0;
    words[1] = 0;
    gBpResWork = words;
}



/* Removing this loses FUN_0021bcb0 (MATCH nd0 -> MISMATCH nd17) - measured W161. */
