#include "Kernel/Kwln/kwlnTask.h"
#include "Main/Battle/Result/brp_birth.h"
#include "Main/Battle/Cmd/bas_main.h"
#include "Kosaka/k_assert.h"
#include "Graphics/Model/mdlEffect.h"
#include "Main/Social/gc_res.h"
#include "Main/Battle/Panel/bp_root.h"





 // bp_root.c



// FUN_0024a6e0
void basRequestAnalyze(u32 unitId)
{
    BasWork* work;

    K_ASSERT(gBasMainWork != NULL, 0x1d);
    work = gBasMainWork;
    bpRootRequestAnalyze(unitId);
    work->unitId = unitId;
    work->flags |= BAS_PENDING;
}

// FUN_0024a750
u32 basIsAnalyzePending(void)
{
    K_ASSERT(gBasMainWork != NULL, 0x1d);
    return gBasMainWork->flags & BAS_PENDING;
}

// FUN_0024a7a0
void basClearAnalyzePending(void)
{
    K_ASSERT(gBasMainWork != NULL, 0x1d);
    gBasMainWork->flags &= ~BAS_PENDING;
}


#include "Main/Social/sfl_res.h"
#include "Main/Battle/Result/brp_res.h"
#include "rw/rwplcore.h"



static const BrpBirthVec sBrpBirthTranslation = {0.0f, 100.0f, 200.0f};
static const BrpBirthVec sBrpBirthAxis = {0.0f, 1.0f, 0.0f};
static const BrpBirthVec sBrpBirthRotation = {1.0f, 0.0f, 0.0f};
extern void func_00239170(void* work);

#define BRP_BIRTH_ALLOC(size, flags) \
    RwMalloc((size), (flags))

// FUN_0024A7F0
void func_0024a7f0(void)
{
    BrpBirthWork* work;

    work = (BrpBirthWork*)BRP_BIRTH_ALLOC(0xC570, 0x40000);
    func_00219c90(work->cameraWork);
    sflResInit(&work->sflResources);
    brpRes0024ba30(&work->resourceWork);
    func_00239170(work->renderWork);
    work->flags = 0;
    work->state = 0;
    gBrpBirthWork = work;
}








static void brpBirthSetColor(void* resource, u8 r, u8 g, u8 b, u8 a)
{
    BrpBirthColor color;

    color.r = r;
    color.g = g;
    color.b = b;
    color.a = a;
    mdlEffectSetPackedColor(resource, (s32*)&color);
}

static void brpBirthSetOrigin(void* resource, f32 x, f32 y, f32 z)
{
    BrpBirthVec origin;

    origin.x = x;
    origin.y = y;
    origin.z = z;
    mdlEffectSetChildPositionVec(resource, &origin.x);
}
