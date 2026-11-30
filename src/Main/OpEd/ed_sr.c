#include "rw/rwcore.h"
#include "Kosaka/k_view.h"
#include "Kernel/Kwln/kwln.h"
#include "Utils.h"
#include "Kosaka/k_assert.h"
#include "Main/OpEd/op_fade_mid.h"
#include "Kernel/Kwln/kwlnTask.h"
#include "h_fade.h"
#include "g_flags.h"
#include "Main/g_data.h"
#include "Main/OpEd/ed_scroll.h"
#include "Main/OpEd/ed_res.h"
#include "Main/OpEd/ed_sr.h"

/* GP-owned work records are shared with the adjacent opening/ending TU. */

/* Work area of the ending scroll tail (gEdSrWork). */
typedef struct EdResTailWork
{
    u32 flags;            // 0x0000
    void* parent;         // 0x0004
    u8  unk_0008[0x1244]; // 0x0008
    s32 mode;             // 0x124c
    void* task;           // 0x1250
    u32 unk_1254;         // 0x1254
} EdResTailWork;

extern void func_003b0e54(u32 resource, u32 color);
extern s32 func_003b19d0(u32 resource);
extern void memcpy(void* dst, const void* src, u32 size);
extern s32 func_00524388(const char* text);
extern void strncpy(char* dst, const char* src, s32 size);
extern void printf(const void* text, ...);
#include "h_cdvd.h"
extern void func_003af770(s32 slot, void* data);
extern void* func_0010bce0(void* task, u32 id);
extern void FUN_003c9850(s32 a, s32 b, s32 c, s32 d);
extern void fclMisc003c9b00(u32 resource, const void* data, s32 mode);
extern void fclMesWindowSetUserData(u32 resource, s32 value);
extern void FUN_003c9d00(u32 resource, s32 value);
extern void FUN_003c9e00(u32 resource, s32 value);
extern s32 fclMisc003c9ab0(u32 resource);
extern void memset(void* dst, s32 value, u32 size);

void func_0027b6c0(void);
void func_0027b5b0(OpTailWork* work);
void func_0027b6c0(void);
void func_0027bae0(const OpTailPosition* value);




































// FUN_0027b0b0
void func_0027b0b0(void)
{
    EdResTailWork* work;
    u32 state;

    if (gEdSrWork == NULL) {
        K_Assert("ed_sr.c", 0x3d);
    }
    work = (EdResTailWork*)gEdSrWork;
    if ((~work->flags & 1) != 0) {
        return;
    }
    state = work->mode;
    switch (state) {
    case 0:
        if (func_0027af80() == 0) {
            H_Fade_FadeIn();
            work->mode = 1;
        }
        break;
    case 1:
        if (H_Fade_IsFadeOutDone() != 0) {
            func_0027b200();
        }
        break;
    case 2:
        work->unk_1254++;
        if (func_00279d10() == 0 &&
            kwlnTaskExists((KwlnTask*)work->task) == 0) {
            H_Fade_FadeOut();
            work->mode = 3;
        }
        break;
    case 3:
        if (H_Fade_IsFadeOutDone() != 0) {
            work->flags &= ~1u;
        }
        break;
    }
    func_0027ace0();
    func_00279d60();
}

// FUN_0027b200
void func_0027b200(void)
{
    EdResTailWork* work;
    u32 id;
    void* task;

    if (gEdSrWork == NULL) {
        K_Assert("ed_sr.c", 0x3d);
    }
    work = (EdResTailWork*)gEdSrWork;
    if (datGetScenarioMode() == 0) {
        if (datGetFlag(0xb8e) != 0) {
            id = 0x20;
        } else {
            id = 0x21;
        }
    } else {
        id = 0x2a;
    }
    func_00279c90();
    task = func_0010bce0(work->parent, id);
    work->task = task;
    work->unk_1254 = 0;
    work->mode = 2;
}

// FUN_0027b2b0
u32 edSrUpdateEdsrTask(void)
{
    func_0027b0b0();
    if (gEdSrWork == NULL) {
        K_Assert("ed_sr.c", 0x3d);
    }
    return (gEdSrWork[0] & 1) != 0 ? 0 : (u32)-1;
}

// FUN_0027b310
u32 edSrUpdateEdsrDrawTask(void)
{
    void* saved;

    if (RwCameraBeginUpdate(kwlnGetMainCamera()) != 0) {
        RwRenderStateGet(rwRENDERSTATEFOGENABLE, &saved);
        RwRenderStateSet(rwRENDERSTATEFOGENABLE, NULL);
        if (gEdSrWork == NULL) {
            K_Assert("ed_sr.c", 0x3d);
        }
        if ((~gEdSrWork[0] & 1) == 0) {
            func_0027a3b0();
        }
        RwRenderStateSet(rwRENDERSTATEFOGENABLE, saved);
        RwCameraEndUpdate(kwlnGetMainCamera());
    }
    return 0;
}

// Work passed to the ed-sr destroy callback.
typedef struct EdSrDestroyWork
{
    u8 reserved00[0x3c]; // 0x00
    void* drawTask;      // 0x3c
} EdSrDestroyWork;

// FUN_0027b3f0
void edSrDestroyEdsrTask(void* param)
{
    if (gEdSrWork == NULL) {
        K_Assert("ed_sr.c", 0x3d);
    }
    func_00279bf0();
    func_0027ac80();
    RwFree(((EdSrDestroyWork*)param)->drawTask);
}

// FUN_0027b460
u32 func_0027b460(void)
{
    u32* root;
    void* task;
    void* resource;

    if (gEdSrTask == NULL) {
        root = RwMalloc(0x1258, rwMEMHINTDUR_GLOBAL);
        task = kwlnTaskCreateWithAutoPriority(NULL, 10, "edsr",
                                              (KwlnTaskUpdateFunc)edSrUpdateEdsrTask,
                                              (KwlnTaskDestroyFunc)edSrDestroyEdsrTask, root);
        resource = kwlnTaskInitEx("edsr draw", 0x1cd8, 1, 2,
                                  (KwlnTaskUpdateFunc)edSrUpdateEdsrDrawTask, NULL, NULL);
        root[2] = (u32)resource;
        kwlnTaskAddChild(task, resource);
        root[0] = 0;
        func_0027ac60(root + 3);
        func_00279b30(root + 7);
        root[1] = (u32)task;
        gEdSrWork = root;
        if (root == NULL) {
            K_Assert("ed_sr.c", 0x3d);
        }
        root = gEdSrWork;
        func_0027ae90();
        root[0x493] = 0;
        root[0] |= 1;
        gEdSrTask = (u32*)task;
        return 0;
    }
    if (kwlnTaskExists((KwlnTask*)gEdSrTask) == 0) {
        gEdSrTask = NULL;
        return 1;
    }
    return 0;
}

// FUN_0027B5B0
void func_0027b5b0(OpTailWork* work)
{
    work->flags = 0;
    work->position.x = 100.0f;
    work->position.y = 100.0f;
    gBpSelectWork = work;
}







