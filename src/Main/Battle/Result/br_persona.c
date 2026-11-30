#include "Kernel/Kwln/kwlnTask.h"
#include "Kosaka/k_assert.h"
#include "Main/Battle/Result/br_persona.h"


static BrPersonaWork* sBrPersona; // 007ce380

u32 FUN_001749a0(u32 personaId);
u32 FUN_003c9850(int param_1, int param_2, u16 param_3, u16 param_4);
void fclMisc003c9b00(u32 task, u32 resource, void* param);
void fclMesWindowSetUserData(u32 task, s32 value);
void FUN_003c9d00(u32 param_1, u32 param_2);

// FUN_00264d80
void brPersonaInit(BrPersonaWork* work)
{
    K_ASSERT(sBrPersona == NULL, 0x2d);
    work->flags = 0;
    sBrPersona = work;
}

// FUN_00264dd0
void brPersonaShutdown(void)
{
    K_ASSERT(sBrPersona != NULL, 0x27);
    if (sBrPersona->flags & 1) {
        brPersonaDestroy();
    }
    sBrPersona = NULL;
}

// FUN_00264e30
void brPersonaLoad(u32 personaId)
{
    BrPersonaWork* work;
    u32 resource;
    u32 task;

    K_ASSERT(sBrPersona != NULL, 0x27);
    work = sBrPersona;
    work->personaId = (u16)personaId;
    resource = FUN_001749a0(personaId);
    task = FUN_003c9850(0, 0, 0, 0);
    work->task = task;
    fclMisc003c9b00(task, resource, NULL);
    fclMesWindowSetUserData(work->task, -1);
    FUN_003c9d00(work->task, 8);
    work->flags |= 1;
}

// FUN_00264ef0
void brPersonaSetPersona(u32 personaId)
{
    BrPersonaWork* work;
    u32 resource;

    K_ASSERT(sBrPersona != NULL, 0x27);
    work = sBrPersona;
    K_ASSERT(work->personaId != (u16)personaId, 0x59);
    resource = FUN_001749a0(personaId);
    fclMisc003c9b00(work->task, resource, NULL);
}

// FUN_00264f90
void brPersonaDestroy(void)
{
    BrPersonaWork* work;

    K_ASSERT(sBrPersona != NULL, 0x27);
    work = sBrPersona;
    kwlnTaskDestroyWithHierarchy((KwlnTask*)work->task);
    work->flags &= 0xfffffffe;
}

// FUN_00264ff0
u32 brPersonaGetResource(void)
{
    K_ASSERT(sBrPersona != NULL, 0x27);
    return sBrPersona->task;
}
