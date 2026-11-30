#include "Main/Battle/Result/br_friend.h"
#include "Main/Battle/Result/br_data.h"
#include "Main/Battle/Data/datEquipment.h"
#include "include_asm.h"




// TODO


#include "Main/Social/sfl_res.h"
#include "Kernel/Kwln/kwlnTask.h"
#include "Kosaka/k_assert.h"
#include "Main/Battle/Data/datPersona.h"
#include "Main/g_data.h"
#include "Main/Social/sfl_psel.h"
#include "Script/scrTraceCode.h"
#include "Main/Battle/Cmd/gc_pose.h"










extern void func_0021a760(u16);
extern void func_0034fe30(float, u32, float, float);
extern void FUN_0034fd70(u32, u32);

void func_001fb1b0(u32 param_1,u32 param_2);
u8 func_001fc230(DatPersonaWork* persona);
void func_001fc980(u8* event, u16* result, s32* count);
void func_001fce20(u8* persona, u16* skills, s32 count);
extern char gp0xffff9700[];
extern char gp0xffff9708[];
extern char gp0xffff9710[];

extern u8* gEncountTbl;



/* W389 measured sflResult001f9170 opt_lifetimes on: nd 471 -> 465; object 1212/1216 -> 1212/1216. */

/* Removing this loses FUN_001f9680 (MATCH nd0 -> MISMATCH nd57) - measured W161. */



extern void* sflResGetTutorialFileUnchecked();
extern s32 printf(const char *, ...);
extern void brPanel002350f0(void);
extern void func_00278550(void);
extern void func_00275cb0(void);
extern void func_00275a80(void);
extern void func_00276920(void);
extern void func_00276d30(void);
extern void func_00275a90(void);
extern void func_0010a370(s32, const char *);
extern s32 func_0016d280(s32);
extern void func_0024da00(void *);
extern void sflCamera0024d110(void *);
extern void sflScript00259610(void *);
extern void func_00215fc0(void);
extern u32 func_00254f70(void);
extern u32 func_00259740(void);
extern u32 sflCount0025b640(void);
extern void sflCount0025b5f0(void);
extern u8 *func_00256030(void);
extern void func_003c7990(s32);
extern u32 nmMesWindowCloseCurrent(s32);
extern u32 func_003c78d0(void);
extern void func_003c94e0(void *);
extern void func_003c9790(s32);
extern void sflCamera0024d1c0(void);
extern void func_0023b990(void);
extern void bpTexSortVisibleNodes(void);
extern void func_002168f0(void);
extern void sflPersonaShutdown();
extern void sflCount0025b4b0(void);
extern void func_00215aa0(void);
extern void sflPsel00260a10(void);
extern void sflScriptClearWork(void);
extern void sflCamera0024d160(void);
extern void func_0024fd10(void *);
extern void func_0024d8d0(void *);
extern void sflCamera0024d2e0(s32, void *);
extern void sflCamera0024d940(void *, void *);
extern void sflCamera0024d9a0(void *, void *);
extern void sflCamera0024d280(void *);
extern void func_0024d4c0(s32);
extern u32 func_00255130(void);
extern void func_002551b0(void *);
extern void sflScript00259690(void *, u32);
extern void func_0020b250(void *);
extern void sflDataSetupLayoutPanel(void *);
extern void func_0020c590(void *, u16);
extern void sflDataSetupFramePanel(void *);
extern void func_0020c5f0(void *, u32, u32);
extern void func_0024fd80(void *);
extern f32 pscModelPanelScale(void *, f32);
extern void func_0020c400(void *, const float *, float, float *);
extern void pscPanelSetColor(void *, const u8 *);
extern void sflResSetSpriteScale(void *, const f32 *);
extern void sflResSetSpriteRotation(void *, const f32 *);
extern void func_0020ac90(void *);
extern void *sflResGetBaseSpriteData(void);
extern void func_00217590(u16);
extern void func_00215b00(void);
extern void scrReleaseScript(void *);
extern void *scrStartScriptFirstPrcd(void *header);
extern void func_0021ab80(u16 id);
extern u32 func_00255130(void);
extern void func_002599c0(u32, u32);
extern void func_00259a60(u32, s32);
extern f32 fptodp(f32);
extern void sflResRequestBaseArchive(void);
extern u32 func_0021a120(void);
extern void *sflResGetBaseDataFile(s32);
extern void datSetMoney(u32);
extern void func_001828d0(s16, void *, void *);
extern void func_001828d0_2arg(s16, void *);
extern void memcpy(void *, const void *, u32);
extern u32 func_003c7c20(s32, u32, u32);
extern const char *h_camp_getAcademicLevelString(s16);
extern const char *h_camp_getCharmLevelString(s16);
extern const char *h_camp_getCourageLevelString(s16);
extern u32 sflCard00259380(void);
extern u32 func_0016c6f0(u32);
extern u32 func_00177280(u32);
extern u32 func_0011a810(u32);
extern u32 func_0016c740(u32);
extern u32 func_001772f0(u32);
extern u32 func_0011a840(u32);
extern u32 func_0016c790(u32);
extern u32 func_00177360(u32);
extern u32 func_0011a870(u32);
extern u32 func_0016c920(u32);
extern void sflResRequestTutorialArchive(void);
/* Retail's calls in this unit (func_001fb130, func_001fb1b0, FUN_001f9e90) hand datPersonaGetByPcId the caller's
 * register at full width: no `andi $a0, $a0, 0xffff` before the jal, and some pass no argument at all (a0 is still the
 * caller's pcId). Against a u16 prototype every call site narrows (g_data.c and btlUnit.c show that form), so br_friend
 * is the one unit that never saw the prototype: an old-style declaration under the canonical name, and this file must
 * not include datPersonaGetByPcId.h. */
DatPersonaWork* datPersonaGetByPcId();
extern void func_0016cfe0(u32, u32);
extern void func_0016d090(u32, u32);
extern void func_0016d160(u32, u32);
void func_001f13b0(KwlnTask *);
void func_001f3270(KwlnTask *);
void func_001f4a00(void);
void brRewardAdvanceState(void);
extern void *func_001f2300_update(KwlnTask *);
void *brRootUpdateShuffleRootTask(KwlnTask *);
// FUN_001f9d70
void sflResult001f9d70(u32 pcId)
{
    switch ((u16)pcId) {
    case 2: datSetFlag(0x1211, 1); break;
    case 3: datSetFlag(0x1212, 1); break;
    case 4: datSetFlag(0x1213, 1); break;
    case 5: datSetFlag(0x1214, 1); break;
    case 7: datSetFlag(0x1216, 1); break;
    case 8: datSetFlag(0x1217, 1); break;
    case 9: datSetFlag(0x1218, 1); break;
    case 10: datSetFlag(0x1219, 1); break;
    default: K_ASSERT(false, 0x49); break;
    }
}

// FUN_001F9E90
void sflResult001f9e90(s32 pcId, s32 exp)
{
    u16 partyMember;
    DatPersonaWork* persona;
    s32 previousLevel;
    DatPersonaInitBonus result;
    s32 firstSkill;
    s32 skillCount;
    s32 i;
    DatPersonaLearnEntry* skills;
    BrDataPartyLearnTable* row;
    BrDataPartyLearnTable* partyLearn;

    K_ASSERT(exp >= 0, 0x5e);
    partyMember = pcId;
    printf("friend %d\n", partyMember);
    switch (partyMember) {
    case 2:
    case 3:
    case 4:
    case 5:
    case 6:
    case 7:
    case 8:
    case 9:
    case 10:
        break;
    default:
        K_ASSERT(false, 0x6f);
        break;
    }
    previousLevel = datGetLevel(pcId);
    persona = datPersonaGetByPcId(pcId);
    K_ASSERT(persona != NULL, 0x75);
    datPersonaAddExp(persona, exp);
    if (datPersonaCanLevelUp(persona) != 0) {
        func_00175ce0(persona, &result);
        partyLearn = gDatPersonaPartyLearnTable;
        row = &partyLearn[persona->id - 0xc0];
        func_001fb4b0(row->skills, 0x20, persona->level, result.bonusLevel,
                       &firstSkill, &skillCount);
        skills = &row->skills[firstSkill];
        func_00176100(persona, &result);
        for (i = 0; i < skillCount; i++, skills++) {
            switch (skills->type) {
            case 1:
                printf("add skill %x\n", skills->skillId);
                datPersonaSetSkill(persona, skills->skillId);
                break;
            case 2:
                printf("remove skill %x\n", skills->skillId);
                datPersonaResetSkill(persona, skills->skillId);
                break;
            }
        }
        printf("f%x lv up %d\n", partyMember, previousLevel);
    }
}

// FUN_001FA0D0
void func_001fa0d0(void)
{
    DatEquipment equipment;
    s32 pcId;
    const BrDataEquipmentPreset* preset;

    for (pcId = 0; pcId < PC_MAX; pcId++) {
        switch (pcId) {
        case PC_YUKARI:
        case PC_AIGIS:
        case PC_MITSURU:
        case PC_JUNPEI:
        case PC_AKIHIKO:
        case PC_KEN:
        case PC_SHINJIRO_OR_METIS:
        case PC_KOROMARU:
            switch ((u16)pcId) {
            case PC_YUKARI:
                preset = sYukariEquipmentPresets;
                break;
            case PC_AIGIS:
                preset = sAigisEquipmentPresets;
                break;
            case PC_MITSURU:
                preset = sMitsuruEquipmentPresets;
                break;
            case PC_JUNPEI:
                preset = sJunpeiEquipmentPresets;
                break;
            case PC_AKIHIKO:
                preset = sAkihikoEquipmentPresets;
                break;
            case PC_KEN:
                preset = sKenEquipmentPresets;
                break;
            case PC_SHINJIRO_OR_METIS:
                preset = sShinjiroOrMetisEquipmentPresets;
                break;
            case PC_KOROMARU:
                preset = sKoromaruEquipmentPresets;
                break;
            default:
                K_ASSERT(false, 0x35);
                preset = NULL;
                break;
            }
            K_ASSERT(preset->level == 0, 0xc8);
            if (preset->equipmentIds[EQUIPMENT_TYPE_WEAPON] != 0) {
                func_00182c50(preset->equipmentIds[EQUIPMENT_TYPE_WEAPON], &equipment);
                func_001831e0(pcId, EQUIPMENT_TYPE_WEAPON, &equipment);
                datSetEquipmentIdx(pcId, EQUIPMENT_TYPE_WEAPON, EQUIPMENT_TYPE_WEAPON);
            }
            if (preset->equipmentIds[EQUIPMENT_TYPE_ARMOR] != 0) {
                func_00182c50(preset->equipmentIds[EQUIPMENT_TYPE_ARMOR], &equipment);
                func_001831e0(pcId, EQUIPMENT_TYPE_ARMOR, &equipment);
                datSetEquipmentIdx(pcId, EQUIPMENT_TYPE_ARMOR, EQUIPMENT_TYPE_ARMOR);
            }
            if (preset->equipmentIds[EQUIPMENT_TYPE_BOOTS] != 0) {
                func_00182c50(preset->equipmentIds[EQUIPMENT_TYPE_BOOTS], &equipment);
                func_001831e0(pcId, EQUIPMENT_TYPE_BOOTS, &equipment);
                datSetEquipmentIdx(pcId, EQUIPMENT_TYPE_BOOTS, EQUIPMENT_TYPE_BOOTS);
            }
            if (preset->equipmentIds[EQUIPMENT_TYPE_ACCESSORY] != 0) {
                func_00182c50(preset->equipmentIds[EQUIPMENT_TYPE_ACCESSORY], &equipment);
                func_001831e0(pcId, EQUIPMENT_TYPE_ACCESSORY, &equipment);
                datSetEquipmentIdx(pcId, EQUIPMENT_TYPE_ACCESSORY, EQUIPMENT_TYPE_ACCESSORY);
            }
            break;
        case PC_FUUKA:
            // Fuuka uses fixed equipment IDs instead of a level-based preset.
            func_00182c50(0xfe, &equipment);
            func_001831e0(pcId, EQUIPMENT_TYPE_WEAPON, &equipment);
            datSetEquipmentIdx(pcId, EQUIPMENT_TYPE_WEAPON, EQUIPMENT_TYPE_WEAPON);
            func_00182c50(0x43f, &equipment);
            func_001831e0(pcId, EQUIPMENT_TYPE_ARMOR, &equipment);
            datSetEquipmentIdx(pcId, EQUIPMENT_TYPE_ARMOR, EQUIPMENT_TYPE_ARMOR);
            func_00182c50(0x821, &equipment);
            func_001831e0(pcId, EQUIPMENT_TYPE_BOOTS, &equipment);
            datSetEquipmentIdx(pcId, EQUIPMENT_TYPE_BOOTS, EQUIPMENT_TYPE_BOOTS);
            func_00182c50(0xc47, &equipment);
            func_001831e0(pcId, EQUIPMENT_TYPE_ACCESSORY, &equipment);
            datSetEquipmentIdx(pcId, EQUIPMENT_TYPE_ACCESSORY, EQUIPMENT_TYPE_ACCESSORY);
        }
    }
}


// FUN_001fa450
void func_001fa450(void)
{
    s32 busy;

    busy = datGetScenarioMode();
    if (busy == 0) {
        printf("brfUpdateFriendEquip\n");
        func_001fa4f0(2);
        func_001fa4f0(3);
        func_001fa4f0(4);
        func_001fa4f0(5);
        func_001fa4f0(7);
        func_001fa4f0(8);
        func_001fa4f0(9);
        func_001fa4f0(10);
    }
}
/* measured: func_001fa4f0 nd 746 -> 0 with scoped propagation disabled; preserve
 * the separate original and working slot masks and the narrow free-slot scans. */
#pragma push
#pragma opt_propagation off
// FUN_001FA4F0
void func_001fa4f0(u32 pcId)
{
    s32 firstIndex;
    s32 indexCount;
    DatEquipment record;
    s32 i;
    s32 level;
    u16 boots;
    u16 accessory;
    s32 weaponRating;
    s32 armorRating;
    s32 bootsRating;
    s32 accessoryRating;
    u16 weapon;
    u16 armor;
    const BrDataEquipmentPreset* presets;
    const BrDataEquipmentPreset* preset;
    u32 occupiedSlots;
    u32 originalSlots;
    u32 changedSlots;
    s32 previousLevel;
    s32 partyIndex;
    s16 member;

    partyIndex = (u16)pcId;
    switch (partyIndex) {
    case PC_YUKARI:
    case PC_AIGIS:
    case PC_MITSURU:
    case PC_JUNPEI:
    case PC_AKIHIKO:
    case PC_KEN:
    case PC_SHINJIRO_OR_METIS:
    case PC_KOROMARU:
        break;
    default:
        K_ASSERT(false, 0x136);
        break;
    }
    member = pcId;
    level = datGetLevel(member);
    previousLevel = dat00177d10(partyIndex);
    if (previousLevel < level) {
        switch (partyIndex) {
        case PC_YUKARI:
            presets = sYukariEquipmentPresets;
            break;
        case PC_AIGIS:
            presets = sAigisEquipmentPresets;
            break;
        case PC_MITSURU:
            presets = sMitsuruEquipmentPresets;
            break;
        case PC_JUNPEI:
            presets = sJunpeiEquipmentPresets;
            break;
        case PC_AKIHIKO:
            presets = sAkihikoEquipmentPresets;
            break;
        case PC_KEN:
            presets = sKenEquipmentPresets;
            break;
        case PC_SHINJIRO_OR_METIS:
            presets = sShinjiroOrMetisEquipmentPresets;
            break;
        case PC_KOROMARU:
            presets = sKoromaruEquipmentPresets;
            break;
        default:
            K_ASSERT(false, 0x35);
            presets = NULL;
            break;
        }
        func_001fb3f0(presets, previousLevel, level - previousLevel, &firstIndex, &indexCount);
        preset = &presets[firstIndex];
        originalSlots = 0;
        changedSlots = 0;
        {
            s16 equippedSlot = datGetEquipmentIdx(member, EQUIPMENT_TYPE_WEAPON);
            if (equippedSlot != -1) {
                weapon = datGetEquipmentId(member, equippedSlot);
                weaponRating = ((const DatResource0*)func_00170d60(weapon))->upgradeRating;
                originalSlots |= (1 << EQUIPMENT_TYPE_WEAPON);
            }
        }
        {
            s16 equippedSlot = datGetEquipmentIdx(member, EQUIPMENT_TYPE_ARMOR);
            if (equippedSlot != -1) {
                armor = datGetEquipmentId(member, equippedSlot);
                armorRating = ((const DatResource1*)func_00170da0(armor))->upgradeRating;
                originalSlots |= (1 << EQUIPMENT_TYPE_ARMOR);
            }
        }
        {
            s16 equippedSlot = datGetEquipmentIdx(member, EQUIPMENT_TYPE_BOOTS);
            if (equippedSlot != -1) {
                boots = datGetEquipmentId(member, equippedSlot);
                bootsRating = ((const DatResource2*)func_00170df0(boots))->upgradeRating;
                originalSlots |= (1 << EQUIPMENT_TYPE_BOOTS);
            }
        }
        {
            s16 equippedSlot = datGetEquipmentIdx(member, EQUIPMENT_TYPE_ACCESSORY);
            if (equippedSlot != -1) {
                accessory = datGetEquipmentId(member, equippedSlot);
                accessoryRating = ((const DatResource3*)func_00170e40(accessory))->upgradeRating;
                originalSlots |= (1 << EQUIPMENT_TYPE_ACCESSORY);
            }
        }
        // Track the best available item in each slot over the newly unlocked rows.
        occupiedSlots = originalSlots;
        for (i = 0; i < indexCount; i++, preset++) {
            if (preset->equipmentIds[EQUIPMENT_TYPE_WEAPON] > 0) {
                s32 rating = ((const DatResource0*)func_00170d60(preset->equipmentIds[EQUIPMENT_TYPE_WEAPON]))->upgradeRating;
                if (occupiedSlots & (1 << EQUIPMENT_TYPE_WEAPON)) {
                    if (weaponRating < rating) {
                        weapon = preset->equipmentIds[EQUIPMENT_TYPE_WEAPON];
                        weaponRating = rating;
                        changedSlots |= (1 << EQUIPMENT_TYPE_WEAPON);
                    }
                } else {
                    weapon = preset->equipmentIds[EQUIPMENT_TYPE_WEAPON];
                    weaponRating = rating;
                    occupiedSlots |= (1 << EQUIPMENT_TYPE_WEAPON);
                    changedSlots |= (1 << EQUIPMENT_TYPE_WEAPON);
                }
            }
            if (preset->equipmentIds[EQUIPMENT_TYPE_ARMOR] > 0) {
                s32 rating = ((const DatResource1*)func_00170da0(preset->equipmentIds[EQUIPMENT_TYPE_ARMOR]))->upgradeRating;
                if (occupiedSlots & (1 << EQUIPMENT_TYPE_ARMOR)) {
                    if (armorRating < rating) {
                        armor = preset->equipmentIds[EQUIPMENT_TYPE_ARMOR];
                        armorRating = rating;
                        changedSlots |= (1 << EQUIPMENT_TYPE_ARMOR);
                    }
                } else {
                    armor = preset->equipmentIds[EQUIPMENT_TYPE_ARMOR];
                    armorRating = rating;
                    occupiedSlots |= (1 << EQUIPMENT_TYPE_ARMOR);
                    changedSlots |= (1 << EQUIPMENT_TYPE_ARMOR);
                }
            }
            if (preset->equipmentIds[EQUIPMENT_TYPE_BOOTS] > 0) {
                s32 rating = ((const DatResource2*)func_00170df0(preset->equipmentIds[EQUIPMENT_TYPE_BOOTS]))->upgradeRating;
                if (occupiedSlots & (1 << EQUIPMENT_TYPE_BOOTS)) {
                    if (bootsRating < rating) {
                        boots = preset->equipmentIds[EQUIPMENT_TYPE_BOOTS];
                        bootsRating = rating;
                        changedSlots |= (1 << EQUIPMENT_TYPE_BOOTS);
                    }
                } else {
                    boots = preset->equipmentIds[EQUIPMENT_TYPE_BOOTS];
                    bootsRating = rating;
                    occupiedSlots |= (1 << EQUIPMENT_TYPE_BOOTS);
                    changedSlots |= (1 << EQUIPMENT_TYPE_BOOTS);
                }
            }
            if (preset->equipmentIds[EQUIPMENT_TYPE_ACCESSORY] > 0) {
                s32 rating = ((const DatResource3*)func_00170e40(preset->equipmentIds[EQUIPMENT_TYPE_ACCESSORY]))->upgradeRating;
                if (occupiedSlots & (1 << EQUIPMENT_TYPE_ACCESSORY)) {
                    if (accessoryRating < rating) {
                        accessory = preset->equipmentIds[EQUIPMENT_TYPE_ACCESSORY];
                        accessoryRating = rating;
                        changedSlots |= (1 << EQUIPMENT_TYPE_ACCESSORY);
                    }
                } else {
                    accessory = preset->equipmentIds[EQUIPMENT_TYPE_ACCESSORY];
                    accessoryRating = rating;
                    occupiedSlots |= (1 << EQUIPMENT_TYPE_ACCESSORY);
                    changedSlots |= (1 << EQUIPMENT_TYPE_ACCESSORY);
                }
            }
        }
        // Replace equipment already in a slot, or use the first empty inventory slot.
        if (changedSlots & (1 << EQUIPMENT_TYPE_WEAPON)) {
            s32 destination;
            func_00182c50(weapon, &record);
            if (originalSlots & (1 << EQUIPMENT_TYPE_WEAPON)) {
                destination = datGetEquipmentIdx(member, EQUIPMENT_TYPE_WEAPON);
                if (func_00177ca0(partyIndex, EQUIPMENT_TYPE_WEAPON)) {
                    func_00177b90(pcId, EQUIPMENT_TYPE_WEAPON, destination);
                    func_00177c50(partyIndex, destination);
                }
                func_001831e0(member, destination, &record);
            } else {
                s16 slotOwner;
                K_ASSERT(datGetEquipmentIdx(member, EQUIPMENT_TYPE_WEAPON) == -1, 0x1df);
                destination = 0;
                slotOwner = member;
                for (; destination < 4; destination++) {
                    if (datGetEquipmentId(slotOwner, destination) == 0) {
                        break;
                    }
                }
                func_001831e0(member, destination, &record);
            }
        }
        if (changedSlots & (1 << EQUIPMENT_TYPE_ARMOR)) {
            s32 destination;
            func_00182c50(armor, &record);
            if (originalSlots & (1 << EQUIPMENT_TYPE_ARMOR)) {
                destination = datGetEquipmentIdx(member, EQUIPMENT_TYPE_ARMOR);
                if (func_00177ca0(partyIndex, EQUIPMENT_TYPE_ARMOR)) {
                    func_00177b90(pcId, EQUIPMENT_TYPE_ARMOR, destination);
                    func_00177c50(partyIndex, destination);
                }
                func_001831e0(member, destination, &record);
            } else {
                s16 slotOwner;
                K_ASSERT(datGetEquipmentIdx(member, EQUIPMENT_TYPE_ARMOR) == -1, 0x1f7);
                destination = 0;
                slotOwner = member;
                for (; destination < 4; destination++) {
                    if (datGetEquipmentId(slotOwner, destination) == 0) {
                        break;
                    }
                }
                func_001831e0(member, destination, &record);
            }
        }
        if (changedSlots & (1 << EQUIPMENT_TYPE_BOOTS)) {
            s32 destination;
            func_00182c50(boots, &record);
            if (originalSlots & (1 << EQUIPMENT_TYPE_BOOTS)) {
                destination = datGetEquipmentIdx(member, EQUIPMENT_TYPE_BOOTS);
                if (func_00177ca0(partyIndex, EQUIPMENT_TYPE_BOOTS)) {
                    func_00177b90(pcId, EQUIPMENT_TYPE_BOOTS, destination);
                    func_00177c50(partyIndex, destination);
                }
                func_001831e0(member, destination, &record);
            } else {
                s16 slotOwner;
                K_ASSERT(datGetEquipmentIdx(member, EQUIPMENT_TYPE_BOOTS) == -1, 0x210);
                destination = 0;
                slotOwner = member;
                for (; destination < 4; destination++) {
                    if (datGetEquipmentId(slotOwner, destination) == 0) {
                        break;
                    }
                }
                func_001831e0(member, destination, &record);
            }
        }
        if (changedSlots & (1 << EQUIPMENT_TYPE_ACCESSORY)) {
            s16 slotOwner;
            s32 destination;
            func_00182c50(accessory, &record);
            if (originalSlots & (1 << EQUIPMENT_TYPE_ACCESSORY)) {
                destination = datGetEquipmentIdx(member, EQUIPMENT_TYPE_ACCESSORY);
                if (func_00177ca0(partyIndex, EQUIPMENT_TYPE_ACCESSORY)) {
                    func_00177b90(pcId, EQUIPMENT_TYPE_ACCESSORY, destination);
                    func_00177c50(partyIndex, destination);
                }
                func_001831e0(member, destination, &record);
            } else {
                K_ASSERT(datGetEquipmentIdx(member, EQUIPMENT_TYPE_ACCESSORY) == -1, 0x229);
                destination = 0;
                slotOwner = member;
                for (; destination < 4; destination++) {
                    if (datGetEquipmentId(slotOwner, destination) == 0) {
                        break;
                    }
                }
                func_001831e0(member, destination, &record);
            }
        }
        if (changedSlots != 0) {
            sflResult001f9d70(pcId);
        }
        dat00177ce0(partyIndex, level);
    }
}
#pragma pop
/* measured: func_001faea0 nd 8 -> 0; retain the narrow snapshot owner and
 * the full-width evolution ID through their separate call paths. */
#pragma push
#pragma opt_propagation off
// FUN_001FAEA0
u32 func_001faea0(void)
{
    u8 bonusStats[PERSONA_STAT_MAX];
    u16 statOwner = scrGetIntPara(0);
    s32 pcId = statOwner;
    DatPersonaWork* original = datPersonaGetByPcId(statOwner);

    if (datGetScenarioMode() == 0 && original != NULL) {
        s32 stat;
        for (stat = 0; stat < PERSONA_STAT_MAX; stat++) {
            bonusStats[stat] = datPersonaGetBonusStat(original, stat);
        }
    }
    switch ((u16)pcId) {
    case 1:
        if (datGetScenarioMode() != 0 && original->id == 0xc3) {
            FUN_00174e20(1);
            FUN_00175130(1);
            FUN_00174b40(original->id);
        }
        break;
    case 2:
        if (original->id == 0xc0) {
            func_001fb130(pcId, 0xc1);
        }
        break;
    case 3:
        if (original->id == 0xc2) {
            func_001fb130(pcId, 0xc3);
        }
        break;
    case 4:
        if (original->id == 0xc4) {
            func_001fb130(pcId, 0xc5);
        }
        break;
    case 5:
        if (original->id == 0xc6) {
            func_001fb130(pcId, 0xc7);
        }
        break;
    case 6:
        if (original->id == 0xc8) {
            func_001fb130(pcId, 0xc9);
        }
        break;
    case 7:
        if (original->id == 0xca) {
            func_001fb130(pcId, 0xcb);
        }
        break;
    case 8:
        if (original->id == 0xcc) {
            func_001fb130(pcId, 0xcd);
        }
        break;
    default:
        K_ASSERT(false, 0x2ca);
        break;
    }
    /* Retail repeats the save test (001faed4 and 001fb0c4); the setter at
     * 001fb0f8 reuses the snapshot with no separate initialization. */
    if (datGetScenarioMode() == 0 && original != NULL) {
        s32 stat;
        for (stat = 0; stat < PERSONA_STAT_MAX; stat++) {
            u16 id = stat;
            u8 bonus = bonusStats[stat];
            datPersonaSetBonusStatByPcId(statOwner, id, bonus);
        }
    }
    return 1;
}
#pragma pop


// FUN_001fb130
void func_001fb130(s32 pcId, s32 personaId)
{
    DatPersonaWork* persona;
    u32 skill;
    u16 level;

    persona = datPersonaGetByPcId();
    level = persona->level;
    func_00175820(pcId, personaId);
    persona = datPersonaGetByPcId(pcId);
    skill = func_00176210(persona, level);
    sflResult001f9e90(pcId, skill);
}

// FUN_001FB1B0
void func_001fb1b0(u32 source, u32 amount)
{
    DatPersonaWork* persona;

    persona = datPersonaGetByPcId();
    func_001770d0(persona->id, amount);
}

// W389 residual nd2: the sole differing instruction is commutative mul.s operand order (retail f0*f1 vs. ours f1*f0); this is a documented compiler floor.
/* W389 measured func_001fbfa0 opt_dead_assignments off: nd 260 -> 219; object 580/592 -> 584/592. */





#include "Main/Battle/Result/br_panel.h"
#include "Main/Battle/Result/br_res.h"
#include "Main/Social/sfl_script.h"
#include "h_fade.h"
#include "rw/rwcore.h"
#include "rw/rprandom.h"


static u8 *sBrRoot;       /* GP-relative -0x4a18 */
static u8 *sBrCard;       /* GP-relative -0x4a14 */
static u8 *sBrReward;     /* GP-relative -0x4a10 */


/* Result-resource and data helpers not yet described by public headers. */
 






static void brCopyWords(u8 *dst, const u8 *src, u32 count)
{
    u32 i;
    for (i = 0; i < count; i++) {
        dst[i] = src[i];
    }
}

static u32 brRootFlags(void)
{
    return sBrRoot != NULL ? ((BrResultRootHeader*)sBrRoot)->flags : 0;
}

static u32 brCardFlags(void)
{
    return sBrCard != NULL ? ((BrResultCardHeader*)sBrCard)->flags : 0;
}

static u32 brRewardFlags(void)
{
    return sBrReward != NULL ? ((BrResultRewardHeader*)sBrReward)->flags : 0;
}








typedef struct BrRootSetupParams {
    u32 flags;
    struct {
        u16 id;
        u16 pad;
        u32 value;
    } entries[3];
    u32 entryCount;
    u32 field20;
    u16 partyIds[4];
    u32 partyCount;
    u32 field30;
    u32 field34;
    u32 field38;
    u32 field3c;
    u32 field40;
} BrRootSetupParams;













/* Retail 0x1f13f0-0x1f1a64: level-up propagation, hero/party EXP, and
 * newly learned-skill collection. */










#pragma opt_propagation reset












/* Retail 0x1f3270-0x1f4648: reconstructed result-card selection and reward dispatch. */






















/* Retail reconstruction spans 0x001f6630-0x001f6a5c: reward reset, card setup, and two indexed animation passes. */



