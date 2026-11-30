#include "Kosaka/k_assert.h"
#include "Utils.h"
#include "Main/Battle/Cmd/bse_main.h"
#include "h_snd.h"
#include "Main/Battle/Panel/bp_root.h"
/* Declarations the P4 twin bodies below need (tools/twin_cleanup.py). */
void func_0021b920(u8 *work);






extern int printf(const char* format, ...);



// FUN_0021b670
void bseRequestSelection(u32 request)
{
    u32* work;
    K_ASSERT(gBseMainWork != NULL, 0x1e);
    work = gBseMainWork;
    work[1] = request;
    bpRoot001fe510(request);
    *work |= 1;
    *work &= ~2u;
}

// FUN_0021b6f0
u32 bseIsSelectionPending(void)
{
    K_ASSERT(gBseMainWork != NULL, 0x1e);
    return *gBseMainWork & 1;
}

// FUN_0021b740
u32 bseWasSelectionCancelled(void)
{
    u32* work;

    K_ASSERT(gBseMainWork != NULL, 0x1e);
    work = gBseMainWork;
    K_ASSERT(~*work & 1, 0x47);
    return *work & 2;
}

// FUN_0021b7c0
u32 bseGetSelectionResult(void)
{
    u32* work;

    K_ASSERT(gBseMainWork != NULL, 0x1e);
    work = gBseMainWork;
    K_ASSERT(~*work & 1, 0x4f);
    return work[2];
}

// FUN_0021b830
void bseCancelSelection(void)
{
    u32* work;

    K_ASSERT(gBseMainWork != NULL, 0x1e);
    work = gBseMainWork;
    sdkSndStartStream(0, 0, 0, 2);
    *work |= 2;
    *work &= ~1u;
}

// FUN_0021b8b0
void bseCompleteSelection(u32 result)
{
    u32* work;
    K_ASSERT(gBseMainWork != NULL, 0x1e);
    work = gBseMainWork;
    printf("");
    work[2] = result;
    *work &= ~1u;
}


#include "Kernel/Kwln/kwlnTask.h"
#include "h_cdvd.h"
#include "Main/Battle/Panel/bp_tex.h"
#include "Main/Battle/Panel/bs_root.h"
#include "Main/g_data.h"
#include "rw/rwplcore.h"

void func_0021c7e0(void);
extern void* memcpy(void* dest, const void* src, u32 size);

typedef struct BpResWork
{
    u32 requestFlags;
    u32 destroyFlags;
    HCdvd* bpAllCdvd;
    u8 unkData1[0x20];
    s32 unk_2c[3];
    u8 unkData2[0x0c];
    s32 partyIdx;
    s32 partyIds[3];
} BpResWork;





extern u8 *gBpResWork;

// FUN_0021B920
void func_0021b920(u8 *work)
{
    ((s32 *)work)[0] = 0;
    ((s32 *)work)[1] = 0;
    gBpResWork = work;
}



/* Removing this loses FUN_0021bcb0 (MATCH nd0 -> MISMATCH nd17) - measured W161. */
