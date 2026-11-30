#include "rw/rwplcore.h"
#include "Main/OpEd/op_fade_mid.h"





#include "Main/Battle/Result/br_res.h"
#include "Kernel/Kwln/kwlnTask.h"
#include "Kosaka/k_assert.h"
#include "Main/OpEd/brp_seq.h"
#include "Main/Battle/Result/br_data.h"
#include "Main/Battle/Result/brp_param.h"
#include "Main/Battle/Result/br_item.h"
typedef int (*code)(...);

#define OP_MATCH_ASSERT(condition, line) \
    do {                                 \
        if (!(condition)) {              \
            K_Assert(__FILE__, (line));  \
        }                                \
    } while (0)

/* Retail helpers used by the opening/ending result state. */
extern char gBrpPrintCamera[4];

extern u16 *datPersonaGetSkills(void *persona);
extern u8 datPersonaGetTotalStat(void *persona, u16 stat);
extern u32 datPersonaCountValidSkills(void *persona);
extern void *FUN_001749a0(u16 id);
extern void func_0010a370(s32 channel, const char *message);
extern u32 func_001fc230(void *persona);
extern f32 sinf(f32 angle);
extern f32 func_00269c80(f32 value);
extern f32 func_00269ca0(f32 value);
extern void func_00272330(void *task);
extern void func_00272380(void);
extern void func_003c7e20(s32 mode, s32 x, s32 y, u64 value, s32 a,
                           s32 b, s32 c);
extern u32 fclMisc003c9ab0(u32 resource);
extern void fclMesWindowSetUserData(u32 resource, s32 value);
extern void FUN_003c9d00(u32 resource, s32 value);
extern void func_003c9d80(u32 resource, s32 value);
extern void memcpy(void *destination, const void *source, u32 size);
extern void printf(const void *message, ...);
extern void brLvpnlDisableDrawing(void);
extern void brLvpnlEnableDrawing(void);
#define opTexW(resource, frame) \
    ((s32)sflPsel00260900((u32 *)(uintptr_t)(resource), (frame)))
#define opTexH(resource, frame) \
    ((s32)sflPsel00260920((u32 *)(uintptr_t)(resource), (frame)))
#define opTexFrame(resource, frame) \
    (sflPsel00260940((u32 *)(uintptr_t)(resource), (frame)))

#define OP_WORD(base, index) (((u32 *)(base))[index])
#define OP_ALLOC(size, flags) RwMalloc((size), (flags))
#define OP_WORK0 ((u8 *)gBrpSeqWork)
#define OP_WORK4 ((u8 *)gBrpRootWork)
#define OP_WORK8 ((u8 *)gBrLvpnlWork)
#define OP_WORKC ((u8 *)gBrpPersonaWork)
#define OP_WORKD ((u8 *)gBrpParamWork)


static inline u8 opFadeColorByte(f32 value)
{
    return (u8)(u32)value;
}







typedef struct
{
    u8 pad[0x4500];
    u32 flags;
    KwlnTask* handle4504;
    KwlnTask* handle4508;
} BrpRootWork;

// FUN_00275520
void func_00275520(void)
{
    BrpRootWork *work;
    OP_MATCH_ASSERT(gBrpRootWork != NULL, 0x46);
    work = (BrpRootWork *)gBrpRootWork;
    func_00276c30();
    func_00272380();
    brRes00233e70();
    func_00275a80();
    func_00276920();
    func_00276d30();
    kwlnTaskDestroyWithHierarchy(work->handle4504);
    kwlnTaskDestroyWithHierarchy(work->handle4508);
    RwFree(work);
    gBrpRootWork = NULL;
}

// FUN_002755d0
void func_002755d0(const BrpSeqParam *param)
{
    BrpRootWork *work;
    OP_MATCH_ASSERT(gBrpRootWork != NULL, 0x46);
    work = (BrpRootWork *)gBrpRootWork;
    func_00275a90();
    func_00277070();
    func_00272400(param);
    func_00276d90();
    func_0010a370(3, "SOUND2\\EVENT\\EVE_530.ADX");
    work->flags |= 2;
    work->flags |= 1;
}

// FUN_00275670
u32 func_00275670(void)
{
    OP_MATCH_ASSERT(gBrpRootWork != NULL, 0x46);
    return ((BrpRootWork *)gBrpRootWork)->flags & 1;
}

// FUN_002756c0
u32 brpRootUpdatePersonaGrowTask(void)
{
    BrpRootWork *work;
    OP_MATCH_ASSERT(gBrpRootWork != NULL, 0x46);
    work = (BrpRootWork *)gBrpRootWork;
    brRes00234070();
    func_00275bc0();
    func_00272810();
    func_00276930();
    func_002770f0();
    if ((work->flags & 2) != 0 && func_00275370() == 0)
    {
        func_002753c0();
        work->flags &= ~2u;
    }
    if ((work->flags & 1) != 0 && func_002727c0() == 0)
        work->flags &= ~1u;
    return 0;
}

// FUN_002757A0
u32 brpRootUpdatePersonaGrowDrawTask(void)
{
    printf(gBrpPrintCamera,
                  rwGlobals.currCamera);
    func_00275cb0();
    func_00278550();
    return 0;
}

typedef struct
{
    u32 offset;
    u32 size;
} BrpResourceEntry;

typedef struct
{
    u8 unk0[4];
    u16 count;
    u16 pad6;
    BrpResourceEntry entries[3];
} BrpResourceHeader;

// FUN_002757e0
void func_002757e0(void *resource)
{
    BrpResourceHeader *header;
    u8 *data;
    s32 i;
    header = resource;
    data = resource;
    OP_MATCH_ASSERT(header->count == 3, 0xc9);
    for (i = 0; i < 3; i++)
    {
        switch (i)
        {
        case 0:
        {
            BrpResourceEntry *entry = header->entries;
            entry += i;
            brRes00234710(data + entry->offset, entry->size);
            break;
        }
        case 1:
        {
            brRes00234690(0, data + header->entries[i].offset);
            break;
        }
        case 2:
        {
            brRes00234690(1, data + header->entries[i].offset);
            break;
        }
        }
    }
}

// FUN_002758e0
void func_002758e0(struct KwlnTask *arg0, u16 arg1)
{
    u16 skills[14];
    s32 count;
    s32 i;
    void *persona;
    u16 *personaSkills;
    func_002769c0(arg0, arg1);
    func_00276ba0();
    persona = FUN_001749a0(arg1);
    count = (s32)datPersonaCountValidSkills(persona);
    personaSkills = datPersonaGetSkills(persona);
    for (i = 0; i < count; i++)
        func_002791b0(personaSkills[i]);
    func_001fb1f0(persona, skills, &count);
    if (func_001fc230(persona) != 0)
    {
        func_00279330(skills[0]);
        brpParamSetUnlockedSkillLevel(func_001fc3c0(persona));
    }
    if (count > 1)
        brpParamSetUnlockedSkillIndex((u32)(count - 1));
    else
        brpParamSetUnlockedSkillIndex(0);
    {
        u32 stat;
        s32 statIndex;
        for (statIndex = 0; statIndex < 5; statIndex++)
        {
            stat = datPersonaGetTotalStat(persona, (u16)statIndex);
            func_00279510(statIndex, stat);
            func_00279580(statIndex, stat);
            func_002795f0(statIndex, 0);
        }
    }
    func_00276d90();
}

// FUN_00275A70
void func_00275a70(u32 *work)
{
    *work = 0;
    gBrLvpnlWork = work;
}

// FUN_00275A80
void func_00275a80(void)
{
    gBrLvpnlWork = NULL;
}













typedef struct OpFadeEntry
{
    u32 drawHandle;
    u8 pad_004[0x0c];
    u8 draw[0x210];
    u8 panel18[0x100];
    u8 panel1b[0x100];
    u8 panel14[0x100];
    u8 panel14Alt[0x100];
    u8 panel15[0x100];
} OpFadeEntry;

typedef struct OpFadeWork
{
    u32 flags;
    u8 pad_004[0x0c];
    u8 list12[8][0x110];
    OpFadeEntry entries[5];
    u8 panel13[0x100];
    u8 panel15[0x100];
    u8 panel15Alt[0x100];
    u8 panel17[0x100];
    u8 list14[7][0x100];
    u32 pad_3730;
    u32 drawHandle;
    u32 pad_3738;
    u32 state;
    u32 frame;
    u8 pad_3744[0x0c];
    u8 draw[0x210];
    u8 texture1[0x100];
    u8 texture0[0x110];
    u8 texture0Alt[0x100];
} OpFadeWork;





