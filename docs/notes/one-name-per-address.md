# One name per address

Batch a work branch. Task: every address registered under one name; every use of the other spellings renamed.

## Result

- Census at `71b4ff599`: **763** addresses with more than one registered name (802 extra names; the task text said about 128). Now: 0, enforced by `python tools/name_dupes.py --gate` inside `python tools/name_audit.py --gate`.
  - real name + extras: 386
  - placeholders only: 293
  - module-address name + extras: 74
  - several real names: 10
- Allowlist (`config/name_dupes_allowlist.txt`): **171** (file, legacy spelling) lines in 88 files that cannot take the canonical name yet; each carries a reason.
- Base for the final merge: `56fc35a0c`.

## Method

1. `tools/name_dupes.py`: census, canonical choice (real name with the strongest `name_sources.txt` provenance, then splat's map, then the definition, then the most used; placeholders: the one a definition uses), rename in `src/` and `include/` (code, `#define` bodies, comments; never strings, never the `// FUN_XXXXXXXX` marker), registry edit.
2. `tools/namefold/greedy.py`: apply every rename of a family at once, verify the affected units, redo a failing unit name by name. A rename that fails is retried after dropping the unit's own one-line or wrapped `extern` of the legacy spelling (only a line that spelled the legacy name before). A pair that still fails stays spelled the old way.
3. `tools/namefold/retry.py` runs the leftover pairs to a fixpoint; `hdrclean.py` drops header declarations nobody spells any more; `classify.py` + `mkallow.py` write the allowlist with its reason.
4. Splat map: the 360 extras that lived in `config/symbol_addrs.txt` were deleted after a measurement: a re-split with them gone gives the same line counts in `asm/code1.s` and `asm/code2.s`; only label spellings differ. `config/symbols_recovered.txt` extras were deleted; address-spelled names resolve through their digits (`tools/symnames.py`).
5. The ten several-real-name addresses were decided with the maintainer (below); `OVERRIDES` in `tools/name_dupes.py` records the one provenance could not settle.

## Addresses with several real names (decided)

| address | kept | dropped |
| --- | --- | --- |
| 0016dba0 | `datGetSocialLinkLevel` | `datGetSocialLinkMaxLevel` |
| 0017db00 | `clndGetCurrentWeekDay` | `datGetCurrentWeekDay` |
| 00194b20 | `kwlnTaskCreate` | `FUN_00194b20`, `campTaskCreate` |
| 00194b80 | `kwlnTaskCreateWithAutoPriority` | `func_00194b80`, `kwlnCreateTaskWithAutoPriority` |
| 00194e10 | `kwlnTaskInitEx` | `func_00194e10`, `kwlnInitTaskEx` |
| 00195550 | `kwlnTaskAddChild` | `kwlnAddTaskChild` |
| 003b5d50 | `MT_Scene_GetResListHead` | `FUN_003b5d50`, `MT_Scene_GetResListHead_y2` |
| 005288c8 | `vsprintf` | `evtMenuVFormatText`, `func_005288c8` |
| 00546638 | `ADXSTM_Stop` | `adxstm_stop`, `func_00546638` |
| 007ce544 | `gEffectTint` | `gEffectTint2` |

## Inventory: every address, the name kept, the names dropped

| address | kept | dropped |
| --- | --- | --- |
| 001008b0 | `H_Cdvd_FileExists` | `func_001008b0` |
| 00100d80 | `H_Cdvd_Request` | `func_00100d80` |
| 00100ec0 | `H_Cdvd_Destroy` | `FUN_00100ec0`, `func_00100ec0` |
| 001016b0 | `H_Cdvd_IsFileLoaded` | `func_001016b0` |
| 001021c0 | `H_Cdvd_CacheFindFile` | `FUN_001021c0` |
| 001023a0 | `H_Cdvd_ReadSync` | `func_001023a0` |
| 00103c30 | `H_Pad_StartRumblePattern` | `func_00103c30` |
| 00108570 | `H_Fade_FadeOut` | `func_00108570` |
| 00108670 | `H_Fade_SetType` | `func_00108670` |
| 001086a0 | `H_Fade_SetDuration` | `func_001086a0` |
| 00108f70 | `H_Snd_StopBgm` | `func_00108f70` |
| 0010a100 | `func_0010a100` | `FUN_0010a100` |
| 0010a2e0 | `func_0010a2e0` | `FUN_0010a2e0` |
| 0010a4e0 | `scrClearTextBox` | `FUN_0010A4E0`, `FUN_0010a4e0`, `func_0010a4e0` |
| 001124b0 | `func_001124b0` | `FUN_001124b0` |
| 001127d0 | `campD8SetSprite` | `FUN_001127d0`, `func_001127d0` |
| 001158b0 | `campD8MakeSprite` | `FUN_001158b0`, `func_001158b0` |
| 00115980 | `campD8SubmitSprite` | `FUN_00115980`, `func_00115980` |
| 00117470 | `func_00117470` | `FUN_00117470` |
| 00133d30 | `FUN_00133d30` | `func_00133d30` |
| 0013bcb0 | `func_0013bcb0` | `FUN_0013bcb0` |
| 001599f0 | `func_001599f0` | `FUN_001599f0` |
| 0015c460 | `FUN_0015C460` | `func_0015c460` |
| 0016c920 | `datGetPhysicalCondition` | `FUN_0016c920` |
| 0016dba0 | `datGetSocialLinkLevel` | `datGetSocialLinkMaxLevel` |
| 0016dce0 | `func_0016dce0` | `FUN_0016dce0` |
| 0016dfb0 | `func_0016dfb0` | `FUN_0016dfb0` |
| 0016e2b0 | `func_0016e2b0` | `FUN_0016e2b0` |
| 0016e410 | `func_0016e410` | `FUN_0016e410` |
| 0016f190 | `datGetFlag` | `FUN_0016f190` |
| 0016f1f0 | `datSetFlag` | `FUN_0016f1f0` |
| 0016f380 | `datGetAuxData` | `FUN_0016f380` |
| 0016f3e0 | `datSetAuxData` | `FUN_0016f3e0` |
| 001717c0 | `FUN_001717c0` | `func_001717c0` |
| 00171c40 | `FUN_00171c40` | `func_00171c40` |
| 00172160 | `FUN_00172160` | `func_00172160` |
| 00172200 | `FUN_00172200` | `func_00172200` |
| 001728d0 | `FUN_001728d0` | `func_001728d0` |
| 00172990 | `FUN_00172990` | `func_00172990` |
| 00172e50 | `FUN_00172e50` | `func_00172e50` |
| 00172f70 | `FUN_00172f70` | `func_00172f70` |
| 00173040 | `FUN_00173040` | `func_00173040` |
| 00173220 | `func_00173220` | `FUN_00173220` |
| 00173380 | `datPersonaGetSkillsByPcId` | `FUN_00173380` |
| 00173780 | `FUN_00173780` | `func_00173780` |
| 001749a0 | `FUN_001749a0` | `func_001749a0` |
| 001752b0 | `FUN_001752b0` | `func_001752b0` |
| 00175360 | `FUN_00175360` | `func_00175360` |
| 001756f0 | `FUN_001756f0` | `func_001756f0` |
| 00176fb0 | `func_00176fb0` | `FUN_00176fb0` |
| 001770d0 | `func_001770d0` | `FUN_001770d0` |
| 0017b180 | `datAddBattleCount` | `func_0017b180` |
| 0017c960 | `FUN_0017c960` | `func_0017c960` |
| 0017d2e0 | `FUN_0017d2e0` | `func_0017d2e0` |
| 0017d700 | `FUN_0017d700` | `func_0017d700` |
| 0017d800 | `datGetScenarioMode` | `FUN_0017d800`, `func_0017d800` |
| 0017db00 | `clndGetCurrentWeekDay` | `datGetCurrentWeekDay` |
| 001919c0 | `H_Malloc_Init` | `func_001919c0` |
| 00191a10 | `H_Free` | `FUN_00191a10` |
| 00194b20 | `kwlnTaskCreate` | `FUN_00194b20`, `campTaskCreate` |
| 00194b80 | `kwlnTaskCreateWithAutoPriority` | `func_00194b80`, `kwlnCreateTaskWithAutoPriority` |
| 00194e10 | `kwlnTaskInitEx` | `func_00194e10`, `kwlnInitTaskEx` |
| 00195020 | `kwlnTaskDestroyWithHierarchy` | `FUN_00195020`, `func_00195020` |
| 00195290 | `kwlnTaskGetState` | `FUN_00195290` |
| 00195460 | `kwlnTaskExists` | `func_00195460` |
| 00195540 | `kwlnTaskGetWorkData` | `FUN_00195540` |
| 00195550 | `kwlnTaskAddChild` | `kwlnAddTaskChild` |
| 001956d0 | `kwlnTaskEnableFlags` | `func_001956d0` |
| 00198590 | `kwlnGetMainCamera` | `FUN_00198590` |
| 0019c310 | `func_0019c310` | `FUN_0019c310` |
| 0019d3f0 | `K_Assert` | `FUN_0019d3f0` |
| 001a0a90 | `K_Scene_InitCharLight` | `func_001a0a90` |
| 001a0ee0 | `K_Scene_InitNpcLight` | `func_001a0ee0` |
| 001a8910 | `func_001a8910` | `FUN_001a8910` |
| 001b7900 | `K_Seq_CallField2` | `func_001b7900` |
| 001b79a0 | `K_Seq_ExitField2` | `func_001b79a0` |
| 001b79f0 | `K_Seq_CheckField2` | `func_001b79f0` |
| 001b9130 | `func_001b9130` | `FUN_001b9130` |
| 001bfcc0 | `func_001bfcc0` | `FUN_001bfcc0` |
| 001c0040 | `func_001c0040` | `FUN_001c0040` |
| 001d50c0 | `FUN_001d50c0` | `func_001d50c0` |
| 001d5130 | `FUN_001d5130` | `func_001d5130` |
| 001ee220 | `func_001ee220` | `FUN_001ee220` |
| 001f1b00 | `func_001f1b00` | `FUN_001f1b00` |
| 001f1b20 | `func_001f1b20` | `FUN_001f1b20` |
| 001f1b40 | `func_001f1b40` | `FUN_001f1b40` |
| 001f1b60 | `brRoot001f1b60` | `FUN_001f1b60` |
| 001f1c20 | `func_001f1c20` | `FUN_001f1c20` |
| 001f1f40 | `func_001f1f40` | `FUN_001f1f40` |
| 001f6e80 | `brRewardAnimateCurrentEntry` | `FUN_001f6e80`, `func_001f6e80` |
| 001fdd20 | `bpRoot001fdd20` | `FUN_001fdd20` |
| 001fe5f0 | `bpRoot001fe5f0` | `func_001fe5f0` |
| 001fe630 | `bpRoot001fe630` | `func_001fe630` |
| 001fec50 | `bpRoot001fec50` | `FUN_001fec50` |
| 001fecc0 | `bpRoot001fecc0` | `FUN_001fecc0` |
| 001feec0 | `func_001feec0` | `FUN_001feec0` |
| 001ff310 | `bpRoot001ff310` | `FUN_001FF310` |
| 001ff330 | `bpRoot001ff330` | `FUN_001FF330` |
| 001ff350 | `bpRoot001ff350` | `func_001ff350` |
| 001ff3b0 | `func_001ff3b0` | `FUN_001ff3b0` |
| 00201c30 | `func_00201c30` | `FUN_00201c30` |
| 00201d10 | `func_00201d10` | `FUN_00201d10` |
| 00201e00 | `func_00201e00` | `FUN_00201e00` |
| 002079c0 | `func_002079c0` | `FUN_002079c0` |
| 00207a10 | `bcm00207a10` | `FUN_00207a10` |
| 00207a60 | `func_00207a60` | `FUN_00207a60` |
| 00207ab0 | `func_00207ab0` | `FUN_00207ab0` |
| 00207b00 | `func_00207b00` | `FUN_00207b00` |
| 00207b50 | `func_00207b50` | `FUN_00207b50` |
| 00207ba0 | `func_00207ba0` | `FUN_00207ba0` |
| 00207bf0 | `bcm00207bf0` | `FUN_00207bf0` |
| 00207c40 | `func_00207c40` | `FUN_00207c40` |
| 00207c90 | `func_00207c90` | `FUN_00207c90` |
| 00207ce0 | `func_00207ce0` | `FUN_00207ce0` |
| 00207d30 | `func_00207d30` | `FUN_00207d30` |
| 00207d80 | `func_00207d80` | `FUN_00207d80` |
| 00207dd0 | `func_00207dd0` | `FUN_00207dd0` |
| 002085e0 | `func_002085e0` | `FUN_002085e0` |
| 00208630 | `func_00208630` | `FUN_00208630` |
| 00208680 | `func_00208680` | `FUN_00208680` |
| 002086d0 | `func_002086d0` | `FUN_002086d0` |
| 00208b30 | `func_00208b30` | `FUN_00208b30` |
| 002094f0 | `func_002094f0` | `FUN_002094f0` |
| 0020f3b0 | `bppMain0020f3b0` | `func_0020f3b0` |
| 0020f570 | `bppMain0020f570` | `func_0020f570` |
| 0020f9a0 | `bppMain0020f9a0` | `func_0020f9a0` |
| 0020fce0 | `func_0020fce0` | `FUN_0020fce0` |
| 0020fd30 | `func_0020fd30` | `FUN_0020fd30` |
| 00210d60 | `func_00210d60` | `FUN_00210d60` |
| 0021b940 | `func_0021b940` | `FUN_0021b940` |
| 0021bb00 | `bpRes0021bb00` | `FUN_0021bb00` |
| 0021bb50 | `func_0021bb50` | `FUN_0021bb50` |
| 0021c3f0 | `func_0021c3f0` | `FUN_0021c3f0` |
| 0021c7f0 | `func_0021c7f0` | `FUN_0021c7f0` |
| 0021c930 | `bpRes0021c930` | `FUN_0021c930` |
| 0021cc20 | `func_0021cc20` | `FUN_0021cc20` |
| 0021cca0 | `func_0021cca0` | `FUN_0021cca0` |
| 0021d3b0 | `func_0021d3b0` | `FUN_0021d3b0` |
| 0021d8e0 | `func_0021d8e0` | `FUN_0021d8e0` |
| 0021d950 | `func_0021d950` | `FUN_0021d950` |
| 0021e380 | `func_0021e380` | `FUN_0021e380` |
| 0021ea00 | `func_0021ea00` | `FUN_0021ea00` |
| 0021eac0 | `func_0021eac0` | `FUN_0021eac0` |
| 00222b90 | `bcmPanel00222b90` | `func_00222b90` |
| 00224660 | `bcmPanel00224660` | `func_00224660` |
| 00233d70 | `brRes00233d70` | `FUN_00233d70` |
| 002350f0 | `brPanel002350f0` | `func_002350f0` |
| 0023d2a0 | `func_0023d2a0` | `FUN_0023d2a0` |
| 0023d650 | `func_0023d650` | `FUN_0023d650` |
| 00242ae0 | `func_00242ae0` | `FUN_00242ae0` |
| 00242b80 | `func_00242b80` | `FUN_00242b80` |
| 002449d0 | `FUN_002449d0` | `func_002449d0` |
| 00244a00 | `FUN_00244a00` | `func_00244a00` |
| 00245e00 | `FUN_00245e00` | `func_00245e00` |
| 00248500 | `FUN_00248500` | `func_00248500` |
| 00248580 | `FUN_00248580` | `func_00248580` |
| 002491f0 | `FUN_002491f0` | `func_002491f0` |
| 00249690 | `FUN_00249690` | `func_00249690` |
| 0024cf00 | `FUN_0024cf00` | `func_0024cf00` |
| 0024d0c0 | `baiMainIsActive` | `baiMain0024d0c0` |
| 0024d3b0 | `sflCamera0024d3b0` | `FUN_0024d3b0` |
| 0024d430 | `sflCamera0024d430` | `FUN_0024d430` |
| 0024d5e0 | `func_0024d5e0` | `FUN_0024d5e0` |
| 0024d7d0 | `func_0024d7d0` | `FUN_0024d7d0` |
| 0024daf0 | `func_0024daf0` | `FUN_0024daf0` |
| 00251a80 | `bpTutaUpdate` | `func_00251a80` |
| 00251e10 | `bpTutaStart` | `func_00251e10` |
| 00251e80 | `bpTutaIsActive` | `func_00251e80` |
| 00251ed0 | `bpTutaClose` | `func_00251ed0` |
| 00251f40 | `FUN_00251f40` | `func_00251f40` |
| 00252e90 | `bpd00252e90` | `FUN_00252e90` |
| 00252ee0 | `bpd00252ee0` | `FUN_00252ee0` |
| 00256430 | `bpTexHasPendingNode` | `func_00256430` |
| 002584e0 | `sflCard002584e0` | `FUN_002584e0` |
| 0025c110 | `bpDialog0025c110` | `FUN_0025c110` |
| 0025c190 | `bpDialog0025c190` | `FUN_0025c190` |
| 0025c1e0 | `bpDialog0025c1e0` | `FUN_0025c1e0` |
| 00260c20 | `sflPsel00260c20` | `FUN_00260c20` |
| 002630e0 | `brHero002630e0` | `FUN_002630e0` |
| 00265030 | `func_00265030` | `FUN_00265030` |
| 00265c20 | `opRootCreateTask` | `func_00265c20` |
| 002663c0 | `gmRootStartOpeningTask` | `gmRoot002663c0` |
| 00266430 | `gmRootStartCalendarTask` | `gmRoot00266430` |
| 00266660 | `gmRootSetResult` | `func_00266660` |
| 00266b30 | `opResDestroyTitle` | `opRes00266b30` |
| 00267390 | `bsRootGetRushRaster` | `func_00267390` |
| 00268e20 | `opTitle00268e20` | `func_00268e20` |
| 00269690 | `func_00269690` | `FUN_00269690` |
| 00269f50 | `func_00269f50` | `FUN_00269f50` |
| 0026e000 | `opWait0026e000` | `func_0026e000` |
| 00271d70 | `func_00271d70` | `FUN_00271d70` |
| 002720c0 | `func_002720c0` | `FUN_002720c0` |
| 002767e0 | `brLvpnlStartEntranceAnimation` | `brLvpnl002767e0` |
| 00276870 | `brLvpnlDisableDrawing` | `brLvpnl00276870` |
| 002768c0 | `brLvpnlEnableDrawing` | `brLvpnl002768c0` |
| 00279450 | `brpParamSetUnlockedSkillLevel` | `brpParam00279450` |
| 002794c0 | `brpParamSetUnlockedSkillIndex` | `brpParam002794c0` |
| 00279750 | `func_00279750` | `FUN_00279750` |
| 0027d380 | `func_0027d380` | `FUN_0027d380` |
| 0027ec10 | `btlPacketCreate` | `FUN_0027ec10` |
| 0027ed20 | `btlPacketRegister` | `func_0027ed20` |
| 0027edf0 | `btlPacket0027edf0` | `func_0027edf0` |
| 00280050 | `btlUnitGetGridSphereCenter` | `func_00280050` |
| 00286540 | `btlUnit00286540` | `func_00286540` |
| 00287400 | `btlUnitDrawAll` | `func_00287400` |
| 00287490 | `FUN_00287490` | `func_00287490` |
| 00287510 | `FUN_00287510` | `func_00287510` |
| 002891e0 | `btlAction002891e0` | `func_002891e0` |
| 0028a780 | `btlAction0028a780` | `func_0028a780` |
| 0029a320 | `FUN_0029a320` | `func_0029a320` |
| 0029abe0 | `FUN_0029abe0` | `func_0029abe0` |
| 0029ac70 | `FUN_0029ac70` | `func_0029ac70` |
| 0029ae40 | `btlOrder0029ae40` | `func_0029ae40` |
| 0029b040 | `FUN_0029b040` | `func_0029b040` |
| 0029e420 | `btlMain0029e420` | `func_0029e420` |
| 0029e4b0 | `btlMainDrawColorOverlay` | `func_0029e4b0` |
| 002a3110 | `FUN_002a3110` | `func_002a3110` |
| 002a3b40 | `btlCameraCreateSetStatePacket` | `FUN_002a3b40`, `func_002a3b40` |
| 002a3e80 | `btlCameraSetupActionGeometry` | `func_002a3e80` |
| 002a4470 | `FUN_002a4470` | `func_002a4470` |
| 002a44b0 | `FUN_002a44b0` | `func_002a44b0` |
| 002a4a70 | `btlCamera002a4a70` | `func_002a4a70` |
| 002b0210 | `FUN_002b0210` | `func_002b0210` |
| 002b2060 | `FUN_002b2060` | `func_002b2060` |
| 002b4db0 | `FUN_002b4db0` | `func_002b4db0` |
| 002b4f40 | `FUN_002b4f40` | `func_002b4f40` |
| 002b58f0 | `btlCameraFrameAllUnits` | `func_002b58f0` |
| 002b8c00 | `btlFormation002b8c00` | `func_002b8c00` |
| 002b8d60 | `btlFormation002b8d60` | `func_002b8d60` |
| 002b8dc0 | `btlFormation002b8dc0` | `func_002b8dc0` |
| 002bb3a0 | `btlEffectDrawAll` | `func_002bb3a0` |
| 002bb760 | `btlFormation002bb760` | `func_002bb760` |
| 002bd8e0 | `btlFormationUpdate050aPacket` | `func_002bd8e0` |
| 002bf970 | `btlFormation002bf970` | `func_002bf970` |
| 002bf990 | `btlFormation002bf990` | `func_002bf990` |
| 002bf9a0 | `btlFormation002bf9a0` | `func_002bf9a0` |
| 002bfc50 | `func_002bfc50` | `FUN_002bfc50` |
| 002bff60 | `func_002bff60` | `FUN_002bff60` |
| 002c08c0 | `func_002c08c0` | `FUN_002c08c0` |
| 002c0970 | `func_002c0970` | `FUN_002c0970` |
| 002c3770 | `func_002c3770` | `FUN_002c3770` |
| 002c7250 | `func_002c7250` | `FUN_002c7250` |
| 002d15a0 | `btlTargetReset` | `FUN_002d15a0` |
| 002d1ac0 | `btl002d1ac0` | `func_002d1ac0` |
| 002d3d70 | `btlTarget002d3d70` | `func_002d3d70` |
| 002d5bc0 | `FUN_002d5bc0` | `func_002d5bc0` |
| 002d7560 | `FUN_002d7560` | `func_002d7560` |
| 002d8780 | `btlEfficacyGetResultIndexForOneToFourEnemies` | `btlEfficacy002d8780` |
| 002d87e0 | `btlEfficacyGetResultIndexForTwoToFiveEnemies` | `btlEfficacy002d87e0` |
| 002dae30 | `FUN_002dae30` | `func_002dae30` |
| 002db8d0 | `btlMsg002db8d0` | `func_002db8d0` |
| 002db960 | `btlMsg002db960` | `func_002db960` |
| 002dba60 | `FUN_002dba60` | `func_002dba60` |
| 002dc5e0 | `FUN_002dc5e0` | `func_002dc5e0` |
| 002dcbc0 | `btlSound002dcbc0` | `func_002dcbc0` |
| 002dcc40 | `btlSound002dcc40` | `func_002dcc40` |
| 002dced0 | `btlSound002dced0` | `func_002dced0` |
| 002dcf10 | `FUN_002dcf10` | `func_002dcf10` |
| 002dcf80 | `btlSound002dcf80` | `func_002dcf80` |
| 002e2a60 | `btlVoice002e2a60` | `func_002e2a60` |
| 002e2f20 | `btlVoice002e2f20` | `func_002e2f20` |
| 002e2f30 | `btlVoice002e2f30` | `func_002e2f30` |
| 002e4290 | `func_002e4290` | `FUN_002e4290` |
| 002e42c0 | `func_002e42c0` | `FUN_002e42c0` |
| 002e4330 | `func_002e4330` | `FUN_002e4330` |
| 002e43a0 | `func_002e43a0` | `FUN_002e43a0` |
| 002f6e00 | `btlBoss002f6e00` | `func_002f6e00` |
| 002faab0 | `func_002faab0` | `FUN_002faab0` |
| 002facc0 | `btl002facc0` | `func_002facc0` |
| 002fb690 | `func_002fb690` | `FUN_002fb690` |
| 002fd2e0 | `FUN_002fd2e0` | `func_002fd2e0` |
| 002fd4a0 | `FUN_002fd4a0` | `func_002fd4a0` |
| 002fed10 | `btlFadeUpdate` | `func_002fed10` |
| 002ff310 | `btlFadeAllowsBattleTransition` | `btlFade002ff310` |
| 002ff330 | `btlFadeSuppressesFormationUpdates` | `func_002ff330` |
| 002ffbc0 | `datCalcRand` | `func_002ffbc0` |
| 00300580 | `datCalcChkBadStatus` | `func_00300580` |
| 00300af0 | `FUN_00300af0` | `func_00300af0` |
| 00301540 | `FUN_00301540` | `func_00301540` |
| 00301750 | `FUN_00301750` | `func_00301750` |
| 00302380 | `FUN_00302380` | `func_00302380` |
| 00302c50 | `FUN_00302c50` | `func_00302c50` |
| 00302d40 | `FUN_00302d40` | `func_00302d40` |
| 00308930 | `FUN_00308930` | `func_00308930` |
| 00308c60 | `datCalcGetHeldWeaponType` | `FUN_00308c60` |
| 0030bb40 | `FUN_0030bb40` | `func_0030bb40` |
| 0030bbb0 | `FUN_0030bbb0` | `func_0030bbb0` |
| 003111f0 | `datScript003111f0` | `FUN_003111f0` |
| 00316410 | `func_00316410` | `FUN_00316410` |
| 00316f70 | `mdlStreamRead` | `FUN_00316f70` |
| 003174e0 | `mdlDestroy` | `FUN_003174e0` |
| 003189f0 | `mdlAnimSetSpeed` | `FUN_003189f0` |
| 00318ad0 | `mdlSetColor` | `func_00318ad0` |
| 00318b80 | `mdlGetClump` | `FUN_00318b80` |
| 00321120 | `kwlnSetDrawLayer` | `func_00321120` |
| 00322ab0 | `mdlEffectAdvanceTrackQuad` | `func_00322ab0` |
| 00323240 | `mdlEffectCreateStripGeometry` | `func_00323240` |
| 00323fb0 | `mdlEffectCreateMultipartStripGeometry` | `func_00323fb0` |
| 00348110 | `mdlEffectApplyShakeEnvelope` | `func_00348110` |
| 0034c670 | `EffHelperCreate` | `func_0034c670` |
| 0034cc00 | `mdlEffectCommitTreeFrame` | `func_0034cc00` |
| 0034cf30 | `mdlEffectFlushTreeFrame` | `func_0034cf30` |
| 0034fcf0 | `FUN_0034fcf0` | `func_0034fcf0` |
| 0034fd70 | `FUN_0034fd70` | `func_0034fd70` |
| 003500e0 | `FUN_003500e0` | `func_003500e0` |
| 00351bb0 | `FUN_00351bb0` | `func_00351bb0` |
| 00351e70 | `FlashRefreshRandomRows` | `func_00351e70` |
| 003579b0 | `mdlEffectCloneKindBlock` | `func_003579b0` |
| 0035ae10 | `dds3GetProcessWorkData` | `FUN_0035ae10` |
| 0035ed20 | `scrGetIntPara` | `FUN_0035ed20`, `func_0035ed20` |
| 0035f060 | `scrSetIntReturnVal` | `FUN_0035f060` |
| 0035f140 | `scrGetMesHandleIdx` | `func_0035f140` |
| 0035f160 | `func_0035f160` | `FUN_0035f160` |
| 00386b70 | `FUN_00386b70` | `func_00386b70` |
| 00395170 | `datSetFlagOn` | `FUN_00395170`, `func_00395170` |
| 003951a0 | `datClearFlag` | `FUN_003951a0`, `btlLoadResource`, `func_003951a0` |
| 003951d0 | `datIsFlagSet` | `FUN_003951d0`, `func_003951d0` |
| 003952d0 | `FUN_003952d0` | `func_003952d0` |
| 0039b8b0 | `FUN_0039b8b0` | `func_0039b8b0` |
| 0039ee80 | `FUN_0039ee80` | `func_0039ee80` |
| 003a0960 | `evtMessageAttachSceneEffect` | `func_003a0960` |
| 003a2090 | `FUN_003a2090` | `func_003a2090` |
| 003a4010 | `FUN_003a4010` | `func_003a4010` |
| 003a4220 | `FUN_003a4220` | `func_003a4220` |
| 003a4270 | `FUN_003a4270` | `func_003a4270` |
| 003acbc0 | `itfMesCmdPlayEventVoice` | `func_003acbc0` |
| 003afad0 | `FUN_003afad0` | `func_003afad0` |
| 003b0170 | `FUN_003b0170` | `func_003b0170` |
| 003b0c70 | `FUN_003b0c70` | `func_003b0c70` |
| 003b1a90 | `FUN_003b1a90` | `func_003b1a90` |
| 003b2020 | `FUN_003b2020` | `func_003b2020` |
| 003b22a0 | `FUN_003b22a0` | `func_003b22a0` |
| 003b2400 | `FUN_003b2400` | `func_003b2400` |
| 003b2a10 | `FUN_003b2a10` | `func_003b2a10` |
| 003b2cb0 | `FUN_003b2cb0` | `func_003b2cb0` |
| 003b32d0 | `frFontDrawTextEffect` | `campDrawTextAltXScale`, `func_003b32d0` |
| 003b54c0 | `resrcMngGetRes` | `FUN_003b54c0` |
| 003b5d10 | `MT_Scene_GetRes` | `FUN_003b5d10` |
| 003b5d50 | `MT_Scene_GetResListHead` | `FUN_003b5d50`, `MT_Scene_GetResListHead_y2` |
| 003b7090 | `FUN_003b7090` | `func_003b7090` |
| 003b95a0 | `MT_Scene_IsResMoving` | `func_003b95a0` |
| 003baa70 | `MT_Scene_GetFloorMaterial` | `func_003baa70` |
| 003bd880 | `Comu_GetSiteibiEvtTable` | `func_003bd880` |
| 003bdde0 | `FUN_003bdde0` | `func_003bdde0` |
| 003bded0 | `FUN_003bded0` | `func_003bded0` |
| 003be8e0 | `FUN_003be8e0` | `func_003be8e0` |
| 003beab0 | `FUN_003beab0` | `func_003beab0` |
| 003beb10 | `FUN_003beb10` | `func_003beb10` |
| 003beca0 | `FUN_003beca0` | `func_003beca0` |
| 003bee80 | `FUN_003bee80` | `func_003bee80` |
| 003bffa0 | `FUN_003bffa0` | `func_003bffa0` |
| 003c2350 | `FUN_003c2350` | `func_003c2350` |
| 003c33c0 | `FUN_003c33c0` | `func_003c33c0` |
| 003c3f40 | `FUN_003c3f40` | `func_003c3f40` |
| 003c3f80 | `FUN_003c3f80` | `func_003c3f80` |
| 003c43f0 | `FUN_003c43f0` | `func_003c43f0` |
| 003c44d0 | `FUN_003c44d0` | `func_003c44d0` |
| 003c45f0 | `FUN_003c45f0` | `func_003c45f0` |
| 003c4910 | `FUN_003c4910` | `func_003c4910` |
| 003c49e0 | `FUN_003c49e0` | `func_003c49e0` |
| 003c4de0 | `FUN_003c4de0` | `func_003c4de0` |
| 003c4e60 | `FUN_003c4e60` | `func_003c4e60` |
| 003c4e70 | `FUN_003c4e70` | `func_003c4e70` |
| 003c5180 | `FUN_003c5180` | `func_003c5180` |
| 003c5220 | `FUN_003c5220` | `func_003c5220` |
| 003c5460 | `FUN_003c5460` | `func_003c5460` |
| 003c5470 | `FUN_003c5470` | `func_003c5470` |
| 003c5490 | `FUN_003c5490` | `func_003c5490` |
| 003c5760 | `FUN_003c5760` | `func_003c5760` |
| 003c5a20 | `FUN_003c5a20` | `func_003c5a20` |
| 003c6270 | `FUN_003c6270` | `func_003c6270` |
| 003c6380 | `FUN_003c6380` | `func_003c6380` |
| 003c6c80 | `FUN_003c6c80` | `func_003c6c80` |
| 003c6ca0 | `FUN_003c6ca0` | `func_003c6ca0` |
| 003c6cc0 | `FUN_003c6cc0` | `func_003c6cc0` |
| 003c6ce0 | `FUN_003c6ce0` | `func_003c6ce0` |
| 003c6d10 | `FUN_003c6d10` | `func_003c6d10` |
| 003c6ee0 | `FUN_003c6ee0` | `func_003c6ee0` |
| 003c6f10 | `FUN_003c6f10` | `func_003c6f10` |
| 003c6f50 | `FUN_003c6f50` | `func_003c6f50` |
| 003c7000 | `FUN_003c7000` | `func_003c7000` |
| 003c7430 | `FUN_003c7430` | `func_003c7430` |
| 003c74e0 | `FUN_003c74e0` | `func_003c74e0` |
| 003c77a0 | `FUN_003c77a0` | `func_003c77a0` |
| 003c7b90 | `FUN_003c7b90` | `func_003c7b90` |
| 003c8f20 | `func_003c8f20` | `FUN_003c8f20` |
| 003c8f70 | `FUN_003c8f70` | `func_003c8f70` |
| 003c9850 | `FUN_003c9850` | `func_003c9850` |
| 003c9ab0 | `fclMisc003c9ab0` | `FUN_003c9ab0`, `func_003c9ab0` |
| 003c9b00 | `fclMisc003c9b00` | `FUN_003c9b00`, `func_003c9b00` |
| 003c9d00 | `FUN_003c9d00` | `func_003c9d00` |
| 003c9e00 | `FUN_003c9e00` | `func_003c9e00` |
| 003c9e30 | `FUN_003c9e30` | `func_003c9e30` |
| 003c9e70 | `FUN_003c9e70` | `func_003c9e70` |
| 003c9fb0 | `FUN_003c9fb0` | `func_003c9fb0` |
| 003cf520 | `fclCombine003cf520` | `FUN_003cf520` |
| 003d1df0 | `fclCombine003d1df0` | `func_003d1df0` |
| 003d21d0 | `fclCombine003d21d0` | `FUN_003d21d0` |
| 003d2200 | `fclCombine003d2200` | `func_003d2200` |
| 003d3760 | `fclCombine003d3760` | `func_003d3760` |
| 003d5cd0 | `FUN_003d5cd0` | `func_003d5cd0` |
| 003d74b0 | `fclCombineMisc003d74b0` | `FUN_003d74b0` |
| 003d9820 | `FUN_003d9820` | `func_003d9820` |
| 003db580 | `fclCombineList003db580` | `FUN_003db580` |
| 003ded40 | `fclCombineList003ded40` | `FUN_003ded40` |
| 003ded70 | `fclCombineList003ded70` | `FUN_003ded70` |
| 003deda0 | `fclCombineList003deda0` | `FUN_003deda0` |
| 003def80 | `fclCombineList003def80` | `FUN_003def80` |
| 003df010 | `fclCombineList003df010` | `FUN_003df010` |
| 003dfac0 | `FUN_003dfac0` | `func_003dfac0` |
| 003dfeb0 | `FUN_003dfeb0` | `func_003dfeb0` |
| 003dff00 | `FUN_003dff00` | `func_003dff00` |
| 003e04e0 | `FUN_003e04e0` | `func_003e04e0` |
| 003e0650 | `FUN_003e0650` | `func_003e0650` |
| 003e0680 | `FUN_003e0680` | `func_003e0680` |
| 003e0780 | `FUN_003e0780` | `func_003e0780` |
| 003e0920 | `FUN_003e0920` | `func_003e0920` |
| 003e0b70 | `FUN_003e0b70` | `func_003e0b70` |
| 003e6400 | `FUN_003e6400` | `func_003e6400` |
| 003e6d40 | `FUN_003e6d40` | `func_003e6d40` |
| 003f33d0 | `FUN_003f33d0` | `func_003f33d0` |
| 003f9e30 | `FUN_003f9e30` | `func_003f9e30` |
| 003fd820 | `FUN_003fd820` | `func_003fd820` |
| 003fd8a0 | `FUN_003fd8a0` | `func_003fd8a0` |
| 003fe3e0 | `FUN_003fe3e0` | `func_003fe3e0` |
| 003fef30 | `FUN_003fef30` | `func_003fef30` |
| 00400d60 | `FUN_00400d60` | `func_00400d60` |
| 00400e30 | `FUN_00400e30` | `func_00400e30` |
| 00400e90 | `FUN_00400e90` | `func_00400e90` |
| 00401170 | `FUN_00401170` | `func_00401170` |
| 00401420 | `FUN_00401420` | `func_00401420` |
| 004014e0 | `FUN_004014e0` | `func_004014e0` |
| 00403130 | `FUN_00403130` | `func_00403130` |
| 00403220 | `FUN_00403220` | `func_00403220` |
| 00405ac0 | `FUN_00405ac0` | `func_00405ac0` |
| 00405d60 | `FUN_00405d60` | `func_00405d60` |
| 00409f50 | `FUN_00409f50` | `func_00409f50` |
| 0040a200 | `FUN_0040a200` | `func_0040a200` |
| 0040c6f0 | `FUN_0040c6f0` | `func_0040c6f0` |
| 0040c9a0 | `FUN_0040c9a0` | `func_0040c9a0` |
| 0040cad0 | `FUN_0040cad0` | `func_0040cad0` |
| 0040e360 | `FUN_0040e360` | `func_0040e360` |
| 0040e3c0 | `FUN_0040e3c0` | `func_0040e3c0` |
| 00420340 | `FUN_00420340` | `func_00420340` |
| 00447e70 | `FUN_00447e70` | `func_00447e70` |
| 0045a400 | `Y_TimeLimit_Stop` | `Y_TimeLimit_0045a400` |
| 00465b40 | `HAnimDestructor` | `func_00465b40` |
| 004734d0 | `PTankAtomicDestruct` | `func_004734d0` |
| 00488f30 | `RpRandom` | `FUN_00488f30` |
| 0048a2a0 | `FUN_0048a2a0` | `func_0048a2a0` |
| 0048da30 | `FUN_0048da30` | `func_0048da30` |
| 0048e890 | `_rpUserDataArrayAdd` | `func_0048e890` |
| 00491100 | `_rpAtomicResyncInterpolatedSphere` | `func_00491100` |
| 00491cc0 | `RpClumpClone` | `func_00491cc0` |
| 00491ea0 | `RpClumpDestroy` | `func_00491ea0` |
| 004932c0 | `FUN_004932c0` | `func_004932c0` |
| 004933d0 | `RpGeometryUnlock` | `FUN_004933d0`, `func_004933d0` |
| 00499b90 | `_rpSectorDefaultRenderCallBack` | `func_00499b90` |
| 0049a7c0 | `FUN_0049a7c0` | `func_0049a7c0` |
| 004a4d60 | `pluginObjectDestroy` | `func_004a4d60` |
| 004a4da0 | `pluginGeometryCopy` | `func_004a4da0` |
| 004a4e40 | `pluginAtomicCopy` | `func_004a4e40` |
| 004a4ef0 | `pluginSectorCopy` | `func_004a4ef0` |
| 004a4f90 | `initAtomicMeshCache` | `func_004a4f90` |
| 004a5080 | `initSectorMeshCache` | `func_004a5080` |
| 004b1870 | `Rt2dAnimGotoKeyFrameListByIndex` | `FUN_004b1870`, `func_004b1870` |
| 004b1a60 | `Rt2dAnimGetCurrentTime` | `FUN_004b1a60`, `func_004b1a60` |
| 004b1a70 | `Rt2dAnimGetFinalKeyFrameListTime` | `FUN_004b1a70`, `func_004b1a70` |
| 004b4410 | `Rt2dMaestroDestroy` | `func_004b4410` |
| 004b8740 | `UVAnimOpen` | `func_004b8740` |
| 004b9030 | `UVAnimSize` | `func_004b9030` |
| 004bdde0 | `RtQuatRotate` | `func_004bdde0` |
| 004c06c0 | `RwFexist` | `func_004c06c0` |
| 004c12d0 | `ChunkIsComplex` | `func_004c12d0` |
| 004c1c50 | `RwErrorSet` | `func_004c1c50` |
| 004c1d10 | `_rwerror` | `func_004c1d10` |
| 004c2090 | `_rwSListGetArray` | `FUN_004c2090`, `func_004c2090` |
| 004c21b0 | `FUN_004c21b0` | `func_004c21b0` |
| 004c32a0 | `RwMatrixInvert` | `func_004c32a0` |
| 004c3760 | `RwMatrixTransform` | `func_004c3760` |
| 004c3880 | `RwMatrixDestroy` | `func_004c3880` |
| 004c38c0 | `RwMatrixCreate` | `func_004c38c0` |
| 004c3d10 | `_rwFreeListAllocReal` | `func_004c3d10` |
| 004c45f0 | `ResourcesInit` | `func_004c45f0` |
| 004c5250 | `RwStreamRead` | `func_004c5250` |
| 004c5960 | `_rwPluginRegistryAddPluginStream` | `func_004c5960` |
| 004c5a00 | `_rwPluginRegistryAddPlgnStrmRightsCB` | `func_004c5a00` |
| 004c5a50 | `_rwPluginRegistryReadDataChunks` | `func_004c5a50` |
| 004c6560 | `_rwPluginRegistryDeInitObject` | `func_004c6560` |
| 004c6ac0 | `RwV3dLength` | `FUN_004C6AC0` |
| 004c6c60 | `RwV3dTransformVector` | `func_004c6c60` |
| 004c89a0 | `CameraUpdateZShiftScale` | `func_004c89a0` |
| 004c9d70 | `RwCameraSetNearClipPlane` | `FUN_004c9d70`, `func_004c9d70` |
| 004ca030 | `func_004ca030` | `FUN_004ca030` |
| 004ca3e0 | `_rwDeviceSystemRequest` | `func_004ca3e0` |
| 004cab70 | `rwFrameCloneRecurse` | `func_004cab70` |
| 004caf80 | `FUN_004caf80` | `func_004caf80` |
| 004cb2f0 | `RwFrameGetLTM` | `func_004cb2f0` |
| 004cb750 | `RwFrameTranslate` | `func_004cb750` |
| 004cb7f0 | `RwFrameTransform` | `func_004cb7f0` |
| 004cb890 | `RwFrameRotate` | `func_004cb890` |
| 004cbeb0 | `RwImageDestroy` | `func_004cbeb0` |
| 004cc050 | `RwImageFreePixels` | `func_004cc050` |
| 004ccac0 | `RwImageRead` | `func_004ccac0` |
| 004cdce0 | `RwRasterSetFromImage` | `func_004cdce0` |
| 004cde90 | `func_004cde90` | `FUN_004cde90` |
| 004ce0f0 | `RwRasterCreate` | `func_004ce0f0` |
| 004cf1b0 | `FrameSyncHierarchy` | `func_004cf1b0` |
| 004cf690 | `PalettizeImage` | `func_004cf690` |
| 004cf790 | `PalettizeMipmaps` | `func_004cf790` |
| 004cf9b0 | `TextureImageReadAndSize` | `func_004cf9b0` |
| 004d0f00 | `RwTextureDestroy` | `FUN_004d0f00`, `func_004d0f00` |
| 004d1840 | `func_004d1840` | `FUN_004d1840` |
| 004f1780 | `FUN_004f1780` | `func_004f1780` |
| 004f1ed0 | `RwIm3DTransform` | `func_004f1ed0` |
| 004f22b0 | `RwIm3DRenderLine` | `func_004f22b0` |
| 004f2ad0 | `PipelineNodeDestroy` | `func_004f2ad0` |
| 004ff9d0 | `thunk_FUN_004fd7d0` | `func_004ff9d0` |
| 00502e40 | `AddIntcHandler` | `func_00502e40` |
| 00502e60 | `RemoveIntcHandler` | `func_00502e60` |
| 00503050 | `GetThreadId` | `func_00503050` |
| 00503080 | `PS2RNA_Init` | `func_00503080` |
| 00503180 | `SignalSema` | `func_00503180` |
| 005031a0 | `WaitSema` | `func_005031a0` |
| 005033e0 | `FlushCache` | `func_005033e0` |
| 00503500 | `sceSifDmaStat` | `func_00503500` |
| 005035c0 | `GetMemorySize` | `func_005035c0` |
| 005035d0 | `_InitTLB` | `func_005035d0` |
| 00503ca8 | `EnableIntc` | `func_00503ca8` |
| 00506088 | `sceSifSetDma` | `func_00506088` |
| 005068a8 | `sceSifInitRpc` | `func_005068a8` |
| 00508670 | `func_00508670` | `func_00508670_2` |
| 0050b598 | `sceSifInitIopHeap` | `func_0050b598` |
| 0050c4e8 | `sceSifLoadModule` | `func_0050c4e8` |
| 0050c9c8 | `sceSifSyncIop` | `func_0050c9c8` |
| 0050ca18 | `sceSifRebootIop` | `func_0050ca18` |
| 00511138 | `scePadInit` | `func_00511138` |
| 00511590 | `scePadPortOpen` | `func_00511590` |
| 005119e0 | `scePadRead` | `func_005119e0` |
| 00511a58 | `scePadGetState` | `func_00511a58` |
| 00511bc0 | `scePadGetReqState` | `func_00511bc0` |
| 00511c50 | `scePadInfoAct` | `func_00511c50` |
| 00511fb8 | `scePadSetMainMode` | `func_00511fb8` |
| 00512070 | `scePadSetActDirect` | `func_00512070` |
| 00512138 | `scePadSetActAlign` | `func_00512138` |
| 005130e8 | `sceMc2Init` | `func_005130e8` |
| 00513368 | `sceMc2CreateSocket` | `func_00513368` |
| 005136f8 | `FUN_005136f8` | `func_005136f8` |
| 005137b8 | `FUN_005137b8` | `func_005137b8` |
| 00513968 | `FUN_00513968` | `func_00513968` |
| 00514900 | `FUN_00514900` | `func_00514900` |
| 0051c3b8 | `sceDbcInit` | `func_0051c3b8` |
| 005211b8 | `memcmp` | `func_005211b8` |
| 00521250 | `memcpy` | `FUN_00521250`, `func_00521250` |
| 00521408 | `memset` | `FUN_00521408`, `func_00521408` |
| 005225a8 | `printf` | `FUN_005225a8`, `func_005225a8` |
| 00523ac8 | `sprintf` | `FUN_00523ac8`, `func_00523ac8` |
| 00524128 | `strcmp` | `func_00524128` |
| 00524270 | `strcpy` | `func_00524270` |
| 005244c0 | `strncat` | `func_005244c0` |
| 00524670 | `strncmp` | `func_00524670` |
| 00524828 | `strncpy` | `func_00524828` |
| 005288c8 | `vsprintf` | `evtMenuVFormatText`, `func_005288c8` |
| 0052e328 | `sin` | `cos`, `func_0052e328` |
| 0052e9a0 | `acos` | `func_0052e9a0` |
| 0052e9e8 | `acosf` | `func_0052e9e8` |
| 0052ea78 | `__muldi3` | `func_0052ea78` |
| 0052eeb0 | `__divdi3` | `func_0052eeb0` |
| 00530da0 | `fptodp` | `func_00530da0` |
| 00531230 | `dpmul` | `func_00531230` |
| 00531720 | `litodp` | `func_00531720` |
| 005317d0 | `dptoli` | `func_005317d0` |
| 005318a0 | `dptofp` | `func_005318a0` |
| 00534010 | `ACSSND_Start` | `func_00534010` |
| 00534b60 | `ACSSVR_Finish` | `func_00534b60` |
| 00534c98 | `ACSSVR_CreatSnd` | `func_00534c98` |
| 00535a88 | `adxamp_extract` | `func_00535a88` |
| 00535e08 | `ADXB_SetAc3DecSmpl` | `func_00535e08` |
| 00536080 | `ADXB_AhxTermSupply` | `func_00536080` |
| 005360b0 | `AIFF_GetInfo` | `func_005360b0` |
| 005366d0 | `ADXB_ExecOneAiff16` | `func_005366d0` |
| 00536868 | `ADXB_ExecOneAiff8` | `func_00536868` |
| 00536a10 | `AU_GetInfo` | `func_00536a10` |
| 00537fe8 | `ADXB_GetTotalNumSmpl` | `func_00537fe8` |
| 00538038 | `ADXB_GetAinfLen` | `func_00538038` |
| 005389b0 | `ADXB_ExecHndl` | `func_005389b0` |
| 00538f18 | `ADX_DecodeInfoWav` | `func_00538f18` |
| 00539818 | `ADXCRS_Lock` | `func_00539818` |
| 00539830 | `ADXCRS_Unlock` | `func_00539830` |
| 00539858 | `ADX_GetCoefficient` | `func_00539858` |
| 005399b8 | `ADX_ScanInfoCode` | `func_005399b8` |
| 0053a5f0 | `ADX_DecodeSte4AsMono` | `func_0053a5f0` |
| 0053a9b8 | `ADX_DecodeSte4AsSte` | `func_0053a9b8` |
| 0053aed0 | `adxerr_itoa` | `func_0053aed0` |
| 0053b060 | `ADXF_Ocbi` | `func_0053b060` |
| 0053c198 | `adxf_CloseLdptnwHn` | `func_0053c198` |
| 0053d450 | `ADXF_Stop` | `func_0053d450` |
| 0053ea90 | `ADXT_Init` | `func_0053ea90` |
| 00541aa8 | `ADXRNA_GetTime` | `func_00541aa8` |
| 00541bb8 | `ADXRNA_SetOutBalance` | `func_00541bb8` |
| 00541ce8 | `SFA_Init` | `func_00541ce8` |
| 00541de8 | `adxsjd_reset` | `func_00541de8` |
| 00542008 | `ADXSJD_GetStat` | `func_00542008` |
| 00542f68 | `ADXSJD_GetDecNumSmpl` | `func_00542f68` |
| 00542f88 | `ADXSJD_SetDecPos` | `func_00542f88` |
| 005430a8 | `ADXSJD_EntryTrapFunc` | `func_005430a8` |
| 00543100 | `ADXSJD_GetSfreq` | `func_00543100` |
| 00543130 | `ADXSJD_GetOutBps` | `func_00543130` |
| 005431d8 | `ADXSJD_GetLpStartPos` | `func_005431d8` |
| 00543220 | `ADXSJD_GetLpEndPos` | `func_00543220` |
| 005433a8 | `ADXSJD_TakeSnapshot` | `func_005433a8` |
| 005433c0 | `ADXSJD_RestoreSnapshot` | `func_005433c0` |
| 00545b50 | `ADXSJE_ExecHndl` | `func_00545b50` |
| 00545fc8 | `ADXSTM_Create` | `func_00545fc8` |
| 005460e0 | `ADXSTM_BindFileNw` | `func_005460e0` |
| 005462e0 | `ADXSTM_ReleaseFile` | `func_005462e0` |
| 005463a8 | `ADXSTM_Seek` | `func_005463a8` |
| 00546498 | `ADXSTM_Start` | `func_00546498` |
| 00546638 | `ADXSTM_Stop` | `adxstm_stop`, `func_00546638` |
| 005466b8 | `ADXSTM_EntryEosFunc` | `func_005466b8` |
| 00546718 | `ADXSTM_SetEos` | `func_00546718` |
| 00546fa0 | `ADXSTM_SetBufSize` | `func_00546fa0` |
| 00548078 | `ADXT_Destroy` | `func_00548078` |
| 00548318 | `adxt_start_sjd` | `func_00548318` |
| 00548b38 | `adxt_GetTime` | `func_00548b38` |
| 00548eb8 | `ADXT_GetNumSmpl` | `func_00548eb8` |
| 00548f40 | `ADXT_GetSfreq` | `func_00548f40` |
| 00548fc8 | `ADXT_GetNumChan` | `func_00548fc8` |
| 005491b0 | `ADXT_SetOutPan` | `func_005491b0` |
| 00549450 | `ADXT_GetOutBalance` | `func_00549450` |
| 00549ea0 | `ADXT_ExecServer` | `func_00549ea0` |
| 0054b3f0 | `ADXT_StartMem2` | `func_0054b3f0` |
| 0054cd10 | `ADXPD_SetExtPrm` | `func_0054cd10` |
| 0054cd80 | `ADXPD_GetStat` | `func_0054cd80` |
| 0054ce90 | `ADXPD_ExecHndl` | `func_0054ce90` |
| 00552830 | `aixp_Create` | `func_00552830` |
| 005528b0 | `aixp_Create3D` | `func_005528b0` |
| 00555918 | `cvFsError` | `func_00555918` |
| 00558768 | `SRD_GetReadStatusDvd` | `func_00558768` |
| 005598b0 | `DTX_Destroy` | `func_005598b0` |
| 00559c10 | `DTX_CallUrpc` | `func_00559c10` |
| 0055a1d0 | `dvci_free` | `func_0055a1d0` |
| 0055a638 | `dvCiStopTr` | `func_0055a638` |
| 0055d240 | `lsc_SearchFreeObj` | `func_0055d240` |
| 0055db88 | `LSC_LockCrs` | `func_0055db88` |
| 0055dba8 | `LSC_UnlockCrs` | `func_0055dba8` |
| 0055e1d8 | `dvci_call_errfn` | `func_0055e1d8` |
| 0055e220 | `sfmps_TermIfInTerm` | `func_0055e220` |
| 00560af8 | `AXRNA_Destroy` | `func_00560af8` |
| 00560c88 | `AXRNA_SetTransSw` | `func_00560c88` |
| 00560d20 | `AXRNA_SetPlaySw` | `func_00560d20` |
| 00562218 | `SJMEM_GetBufSize` | `func_00562218` |
| 00562388 | `SJRBF_Create` | `func_00562388` |
| 00562de0 | `SJRBF_GetBufPtr` | `func_00562de0` |
| 00562e10 | `SJRBF_GetFlowCnt` | `func_00562e10` |
| 00563e68 | `SJ_SearchTag` | `func_00563e68` |
| 00564aa8 | `SVM_CallErr` | `func_00564aa8` |
| 0056ded0 | `CFT_SetMaxAlpha` | `func_0056ded0` |
| 00575410 | `MEM_Copy` | `func_00575410` |
| 00575880 | `UTY_MemsetDword` | `func_00575880` |
| 005776b0 | `MPS_CheckDelim` | `func_005776b0` |
| 005777f8 | `MPS_GetPackHd` | `func_005777f8` |
| 00577be0 | `MPSLIB_SetErr` | `func_00577be0` |
| 00577dd8 | `MPS_Create` | `func_00577dd8` |
| 00577f78 | `MPS_Destroy` | `func_00577f78` |
| 00578e88 | `MPVERR_SetCode` | `func_00578e88` |
| 00579450 | `MPV_DecodePicAtrSj` | `func_00579450` |
| 0057aab8 | `mpvhdec_DecSeqUdsc` | `func_0057aab8` |
| 0057b648 | `MPV_SetCond` | `func_0057b648` |
| 0057c730 | `MWSFCRE_SetSupplySj` | `func_0057c730` |
| 0057f740 | `MWSFLIB_GetLibWorkPtr` | `func_0057f740` |
| 0057fc60 | `MWSFLIB_SetErrCode` | `func_0057fc60` |
| 00581070 | `MWDMA_WaitEnd` | `func_00581070` |
| 005816f0 | `MWSFD_SetFlowLimit` | `func_005816f0` |
| 005827c0 | `mwsfsfx_SfxErrCbFn` | `func_005827c0` |
| 005827f0 | `MWSFSFX_CalcHnWorkSiz` | `func_005827f0` |
| 005833d8 | `mwsftag_IsNoAinf` | `func_005833d8` |
| 005833e8 | `MWSFTAG_IsUseAinfSj` | `func_005833e8` |
| 00585590 | `MWSFSVM_Error` | `func_00585590` |
| 005865a8 | `MWSTM_ReqStart` | `func_005865a8` |
| 00586610 | `MWSTM_GetStat` | `func_00586610` |
| 00586b58 | `sfadxt_CopyData` | `func_00586b58` |
| 005876f0 | `sfadxt_IsDecoded` | `func_005876f0` |
| 00588138 | `sfadxt_GetAhdr` | `func_00588138` |
| 00588408 | `sfadxt_CreateSub` | `func_00588408` |
| 00588d38 | `SFBUF_SetSupplySj` | `func_00588d38` |
| 00589000 | `SFBUF_RingGetWrite` | `func_00589000` |
| 005890d8 | `SFBUF_RingAddWrite` | `func_005890d8` |
| 00589510 | `SFBUF_GetRingBufSiz` | `func_00589510` |
| 00589cf0 | `SFBUF_SetTermFlg` | `func_00589cf0` |
| 00589d10 | `SFBUF_GetTermFlg` | `func_00589d10` |
| 00589d30 | `SFBUF_RingGetDataSiz` | `func_00589d30` |
| 00589ec8 | `sfbuf_IsSjrbf` | `func_00589ec8` |
| 00589f00 | `sfbuf_IsSjmem` | `func_00589f00` |
| 0058a488 | `sfcre_AnalyCreInf` | `func_0058a488` |
| 0058b5c8 | `sfhds_DoProcessHdr` | `func_0058b5c8` |
| 0058be40 | `SFLIB_SetErr` | `func_0058be40` |
| 0058c060 | `SFLIB_CheckHn` | `func_0058c060` |
| 0058c100 | `SFLIB_LockCs` | `func_0058c100` |
| 0058c118 | `SFLIB_UnlockCs` | `func_0058c118` |
| 0058e888 | `sfmpv_SetPicUsrBuf` | `func_0058e888` |
| 0058fc30 | `sfmpv_ConcatSub` | `func_0058fc30` |
| 0058fec8 | `sfmpv_AddRtot` | `func_0058fec8` |
| 00592958 | `sfmpv_UpdateFlowCnt` | `func_00592958` |
| 00595868 | `SFPL2_Pause` | `func_00595868` |
| 00595bc0 | `sfply_IsHnSvrWait` | `func_00595bc0` |
| 00595d10 | `sfply_ExecOne` | `func_00595d10` |
| 00596038 | `adxsjd_pad_out` | `func_00596038` |
| 005960e0 | `adxsjd_decode` | `func_005960e0` |
| 00596168 | `adxsjd_skip_out` | `func_00596168` |
| 00596818 | `sfply_IsAudBufFull` | `func_00596818` |
| 005972b0 | `SFD_Start` | `func_005972b0` |
| 005973c0 | `sfply_StopHn` | `func_005973c0` |
| 00597fa0 | `SFPTS_WritePtsQue` | `func_00597fa0` |
| 005982a0 | `SFPTS_IsPtsQueFull` | `func_005982a0` |
| 005992e0 | `sfset_IsSettable` | `func_005992e0` |
| 00599c08 | `sftim_VbInHn` | `func_00599c08` |
| 00599e48 | `sftim_ChkStagnant` | `func_00599e48` |
| 0059a168 | `SFTIM_GetTime` | `func_0059a168` |
| 0059a560 | `SFD_CmpTime` | `func_0059a560` |
| 0059b5a0 | `sftrn_CallInit` | `func_0059b5a0` |
| 0059bb50 | `sftrn_ConnBufTrn` | `func_0059bb50` |
| 0059bc20 | `SFTRN_CallTrtTrif` | `func_0059bc20` |
| 0059bc88 | `SFTRN_GetPrepFlg` | `func_0059bc88` |
| 0059bcb8 | `SFTRN_GetTermFlg` | `func_0059bcb8` |
| 0059bcf0 | `SFTST_Create` | `func_0059bcf0` |
| 0059c8e0 | `SFD_SetUsrSj` | `func_0059c8e0` |
| 0059cfc0 | `SFH_Init` | `func_0059cfc0` |
| 0059d098 | `SFH_Create` | `func_0059d098` |
| 0059d160 | `SFH_Destroy` | `func_0059d160` |
| 0059d2b0 | `SFH_IsSfdHeader` | `func_0059d2b0` |
| 0059e8f0 | `SFXA_Destroy` | `func_0059e8f0` |
| 0059f970 | `SFX_Init` | `func_0059f970` |
| 0059fa90 | `SFX_SetErrFn` | `func_0059fa90` |
| 005a0388 | `SFXZ_Destroy` | `func_005a0388` |
| 005a03b0 | `SFXZ_SetTagInf` | `func_005a03b0` |
| 005a1868 | `UTY_InitTmr` | `func_005a1868` |
| 005e3098 | `D_005e3098` | `D_005E3098` |
| 0068e1c0 | `sSflTutorialArchivePath` | `DAT_0068e1c0` |
| 0068e1e0 | `sSflPersonaChangeSpritePath` | `DAT_0068e1e0` |
| 007caf24 | `gFldShadowFarScale` | `DAT_007caf24` |
| 007caf38 | `gPI2` | `fGpffff8248` |
| 007cd4e8 | `DAT_007cd4e8` | `uGpffffa7f8` |
| 007cd540 | `gMtScene` | `PTR_DAT_007cd540` |
| 007ce290 | `gUnitRadiusTable` | `DAT_007ce290` |
| 007ce358 | `iGpffffb668` | `uGpffffb668` |
| 007ce3ec | `gBtl` | `DAT_007ce3ec`, `iGpffffb6fc` |
| 007ce4a8 | `gEncountTbl` | `iGpffffb7b8` |
| 007ce544 | `gEffectTint` | `gEffectTint2` |
| 007ce67c | `iGpffffb98c` | `uGpffffb98c` |
| 007ce680 | `gFclBankManager` | `DAT_007ce680` |
| 007ce688 | `uGpffffb998` | `iGpffffb998` |
| 007ce6f4 | `DAT_007ce6f4` | `uGpffffba04` |
| 007ce6f8 | `gYTimerTask` | `iGpffffba08` |
| 00836200 | `gGlobalWork` | `DAT_00836200` |
| 0083ab30 | `gCalendarScenarioTable` | `D_0083AB30` |
| 00847ea0 | `sTaskCameraFallbackView` | `D_00847EA0` |
| 0086bdc0 | `DAT_0086bdc0` | `D_0086BDC0` |
| 0086be80 | `gFldObjects` | `DAT_0086be80` |
| 00960070 | `rwGlobals` | `DAT_00960070` |
| 00960178 | `DAT_00960178` | `D_00960178`, `jtbl_00960178` |
| 0096017c | `DAT_0096017c` | `D_0096017c`, `jtbl_0096017C` |
| 00960184 | `DAT_00960184` | `D_00960184` |

## Prototype debt (the allowlist, by unit)

Each unit below still spells a legacy name because its own declaration of the function has a raw-int, K&R or otherwise different type from the real prototype (`real` is what the header or the canonical declaration says; `local` is what the unit declares). Retyping the call sites to the real prototype and deleting the local declaration removes the allowlist line. `src/Event/Fcl` units are listed too: they take pure renames only until the Fcl batch agrees to retype.

| unit | legacy -> canonical | local type | real type | why it does not fold |
| --- | --- | --- | --- | --- |
| `src/Battle/btlAICommand.c` | `func_00195460` -> `kwlnTaskExists` | `unsigned long long (...)` | `unsigned int (struct KwlnTask *)` | the real prototype of kwlnTaskExists rejects the unit's call sites (1093: if (kwlnTaskExists(work->procedureTask) == 0) { / illegal implicit |
| `src/Battle/btlAction.c` | `FUN_002c08c0` -> `func_002c08c0` | `unsigned int (struct BtlTarget *)` | `struct BtlAction * (struct BtlTargetSelection *)` | the real prototype of func_002c08c0 rejects the unit's call sites (1883: func_002c08c0((BtlTarget*)&action->selection) == 0) / illegal impli |
| `src/Battle/btlCamera.c` | `FUN_00308c60` -> `datCalcGetHeldWeaponType` | `unsigned char (...)` | `unsigned int (struct DatUnit *)` | the real prototype of datCalcGetHeldWeaponType rejects the unit's call sites (1368: RwV3d center; // The wide-view blend reads sp+0x150..0x1 |
| `src/Battle/btlCamera.c` | `iGpffffb6fc` -> `gBtl` | `unsigned char *` | `struct Battle *` | the real prototype of gBtl rejects the unit's call sites (316: g = gBtl; / illegal implicit conversion from 'struct Battle *' to 'unsigned c |
| `src/Battle/btlEffect.c` | `func_00300580` -> `datCalcChkBadStatus` | `unsigned long long (...)` | `unsigned int (struct DatUnit *, unsigned int)` | dropping the unit's own declaration of datCalcChkBadStatus changes the status of a MATCH function (unify drops 1 decl: 1 compile error(s...) |
| `src/Battle/btlEfficacy.c` | `iGpffffb6fc` -> `gBtl` | `unsigned char *` | `struct Battle *` | dropping the unit's own declaration of gBtl changes the status of a MATCH function (002db420 MATCH->MISMATCH) |
| `src/Battle/btlFormation.c` | `func_002b8dc0` -> `btlFormation002b8dc0` | `unsigned int (struct BtlFormationPacket002b8f40 *)` | `unsigned int (void *)` | the real prototype of btlFormation002b8dc0 rejects the unit's call sites (1990: if ((work->flags & 1) != 0) { / not a struct/union/class) |
| `src/Battle/btlFormation.c` | `func_00300580` -> `datCalcChkBadStatus` | `unsigned int (unsigned int, unsigned int)` | `unsigned int (struct DatUnit *, unsigned int)` | dropping the unit's own declaration of datCalcChkBadStatus changes the status of a MATCH function (unify drops 1 decl: 1 compile error(s...) |
| `src/Battle/btlMain.c` | `DAT_007ce3ec` -> `gBtl` | `unsigned char *` | `struct Battle *` | dropping the unit's own declaration of gBtl changes the status of a MATCH function (002a1b70 MATCH->MISMATCH) |
| `src/Battle/btlMain.c` | `FUN_002bfc50` -> `func_002bfc50` | `` | `` | retail passes one argument to func_002bfc50 (void in btlEffect.c); the defuse gate links same-named call sites to the definition and rejects |
| `src/Battle/btlSupport.c` | `FUN_0010a2e0` -> `func_0010a2e0` | `` | `` | the real prototype of func_0010a2e0 rejects the unit's call sites (4583: func_0010a2e0(gBtl->voicePlayback.bank,4,voice & 0xffff); / illegal |
| `src/Battle/btlTarget.c` | `FUN_002bff60` -> `func_002bff60` | `unsigned char (unsigned long long, long, unsigned int, long)` | `unsigned short (struct BtlAction *, struct BtlTarget *, unsigned short, unsigned int)` | the real prototype of func_002bff60 rejects the unit's call sites (return func_002bff60(action, NULL, specificId, 0) == 0; / illegal implici |
| `src/Battle/btlTarget.c` | `func_0027ed20` -> `btlPacketRegister` | `unsigned long long (...)` | `unsigned long long (struct BtlPacket *, unsigned char)` | the real prototype of btlPacketRegister rejects the unit's call sites (362: btlPacketRegister(value,0); / illegal implicit conversion from ' |
| `src/Battle/btlTarget.c` | `func_002a3b40` -> `btlCameraCreateSetStatePacket` | `unsigned long long (...)` | `struct BtlPacket * (struct BtlAction *, unsigned short)` | the real prototype of btlCameraCreateSetStatePacket rejects the unit's call sites (363: value = btlCameraCreateSetStatePacket(gBtl->actionLi |
| `src/Battle/btlTarget.c` | `func_002b8d60` -> `btlFormation002b8d60` | `unsigned long long (...)` | `struct BtlPacket * (int, unsigned int)` | the real prototype of btlFormation002b8d60 rejects the unit's call sites (361: value = btlFormation002b8d60(3,0xfff); / illegal implicit con |
| `src/Battle/btlVoice.c` | `DAT_007ce3ec` -> `gBtl` | `unsigned int` | `struct Battle *` | dropping the unit's own declaration of gBtl changes the status of a MATCH function (002efb40 MATCH->MISMATCH) |
| `src/Battle/btlVoice.c` | `FUN_0010a2e0` -> `func_0010a2e0` | `` | `` | the real prototype of func_0010a2e0 rejects the unit's call sites (638: func_0010a2e0(gBtl->voicePlayback.bank,4,*work); / illegal implicit  |
| `src/Camp/_h_camp_comu.c` | `func_001158b0` -> `campD8MakeSprite` | `struct CampD8Object * (unsigned int, void *, unsigned int)` | `int (...)` | the unit declares campD8MakeSprite as `struct CampD8Object * (unsigned int, void *, un...`, the real prototype is `int (...)` |
| `src/Camp/_h_camp_comu.c` | `func_00115980` -> `campD8SubmitSprite` | `void (struct CampD8Object *)` | `int (...)` | the unit declares campD8SubmitSprite as `void (struct CampD8Object *)`, the real prototype is `int (...)` |
| `src/Camp/_h_camp_status.c` | `func_001158b0` -> `campD8MakeSprite` | `struct CampD8Object * (unsigned int, void *, unsigned int)` | `int (...)` | the unit declares campD8MakeSprite as `struct CampD8Object * (unsigned int, void *, un...`, the real prototype is `int (...)` |
| `src/Camp/_h_camp_status.c` | `func_00115980` -> `campD8SubmitSprite` | `void (struct CampD8Object *)` | `int (...)` | the unit declares campD8SubmitSprite as `void (struct CampD8Object *)`, the real prototype is `int (...)` |
| `src/Camp/_h_camp_system.c` | `func_001158b0` -> `campD8MakeSprite` | `struct CampD8Object * (unsigned int, void *, unsigned int)` | `int (...)` | the unit declares campD8MakeSprite as `struct CampD8Object * (unsigned int, void *, un...`, the real prototype is `int (...)` |
| `src/Camp/_h_camp_system.c` | `func_00115980` -> `campD8SubmitSprite` | `void (struct CampD8Object *)` | `int (...)` | the unit declares campD8SubmitSprite as `void (struct CampD8Object *)`, the real prototype is `int (...)` |
| `src/Camp/h_camp.c` | `func_001158b0` -> `campD8MakeSprite` | `struct CampD8Object * (unsigned int, void *, unsigned int)` | `int (...)` | the unit declares campD8MakeSprite as `struct CampD8Object * (unsigned int, void *, un...`, the real prototype is `int (...)` |
| `src/Camp/h_camp.c` | `func_00115980` -> `campD8SubmitSprite` | `void (struct CampD8Object *)` | `int (...)` | the unit declares campD8SubmitSprite as `void (struct CampD8Object *)`, the real prototype is `int (...)` |
| `src/Event/Fcl/fclBankManager.c` | `FUN_00194b20` -> `kwlnTaskCreate` | `` | `` | Fcl batch, pure renames only: the real prototype of kwlnTaskCreate rejects the unit's call sites (406: kwlnTaskCreate(0, DAT_006a3f60, 0x18bf |
| `src/Event/Fcl/fclBankManager.c` | `FUN_00195540` -> `kwlnTaskGetWorkData` | `int (...)` | `void * (struct KwlnTask *)` | Fcl batch, pure renames only: the unit declares kwlnTaskGetWorkData as `int (...)`, the real prototype is `void * (struct KwlnTask *)` |
| `src/Event/Fcl/fclBankManager.c` | `FUN_003db580` -> `fclCombineList003db580` | `void (int)` | `int (struct FclList *)` | Fcl batch, pure renames only: the unit declares fclCombineList003db580 as `void (int)`, the real prototype is `int (struct FclList *)` |
| `src/Event/Fcl/fclBankManager.c` | `FUN_003deda0` -> `fclCombineList003deda0` | `void (int)` | `void (struct FclNodeListContext *)` | Fcl batch, pure renames only: the unit declares fclCombineList003deda0 as `void (int)`, the real prototype is `void (struct FclNodeListContex |
| `src/Event/Fcl/fclBankManager.c` | `FUN_003def80` -> `fclCombineList003def80` | `void (int)` | `int (struct FclNodeListContext *)` | Fcl batch, pure renames only: the unit declares fclCombineList003def80 as `void (int)`, the real prototype is `int (struct FclNodeListContext |
| `src/Event/Fcl/fclBankManager.c` | `FUN_00521408` -> `memset` | `void (void *, int, unsigned int)` | `void * (void *, unsigned char, unsigned int)` | Fcl batch, pure renames only: the unit declares memset as `void (void *, int, unsigned int)`, the real prototype is `void * (void *, unsigned |
| `src/Event/Fcl/fclCombine.c` | `FUN_00195540` -> `kwlnTaskGetWorkData` | `int (...)` | `void * (struct KwlnTask *)` | Fcl batch, pure renames only: the unit declares kwlnTaskGetWorkData as `int (...)`, the real prototype is `void * (struct KwlnTask *)` |
| `src/Event/Fcl/fclCombine.c` | `FUN_003db580` -> `fclCombineList003db580` | `void (int)` | `int (struct FclList *)` | Fcl batch, pure renames only: the unit declares fclCombineList003db580 as `void (int)`, the real prototype is `int (struct FclList *)` |
| `src/Event/Fcl/fclCombine.c` | `FUN_003def80` -> `fclCombineList003def80` | `void (int)` | `int (struct FclNodeListContext *)` | Fcl batch, pure renames only: the unit declares fclCombineList003def80 as `void (int)`, the real prototype is `int (struct FclNodeListContext |
| `src/Event/Fcl/fclCombine.c` | `FUN_00521408` -> `memset` | `void (void *, int, unsigned int)` | `void * (void *, unsigned char, unsigned int)` | Fcl batch, pure renames only: the unit declares memset as `void (void *, int, unsigned int)`, the real prototype is `void * (void *, unsigned |
| `src/Event/Fcl/fclCombineList.c` | `iGpffffb998` -> `uGpffffb998` | `int` | `struct NmContext *` | Fcl batch, pure renames only: the unit declares uGpffffb998 as `int`, the real prototype is `struct NmContext *` |
| `src/Event/Fcl/fclCombineMisc.c` | `FUN_0017d800` -> `datGetScenarioMode` | `unsigned int ` | `int ` | Fcl batch, pure renames only: the unit declares datGetScenarioMode as `unsigned int `, the real prototype is `int ` |
| `src/Event/Fcl/fclDrawSprite.c` | `FUN_001158b0` -> `campD8MakeSprite` | `` | `` | Fcl batch, pure renames only: the real prototype of campD8MakeSprite rejects the unit's call sites (631: sprite = campD8MakeSprite(0, work->s |
| `src/Event/Fcl/fclDrawSprite.c` | `FUN_00521408` -> `memset` | `void (void *, int, unsigned int)` | `void * (void *, unsigned char, unsigned int)` | Fcl batch, pure renames only: the unit declares memset as `void (void *, int, unsigned int)`, the real prototype is `void * (void *, unsigned |
| `src/Event/Fcl/fclMisc.c` | `FUN_00100ec0` -> `H_Cdvd_Destroy` | `void (int)` | `unsigned int (struct HCdvd *)` | Fcl batch, pure renames only: the unit declares H_Cdvd_Destroy as `void (int)`, the real prototype is `unsigned int (struct HCdvd *)` |
| `src/Event/Fcl/fclMisc.c` | `FUN_001124b0` -> `func_001124b0` | `void (int)` | `void (void *)` | Fcl batch, pure renames only: the unit declares func_001124b0 as `void (int)`, the real prototype is `void (void *)` |
| `src/Event/Fcl/fclMisc.c` | `FUN_001158b0` -> `campD8MakeSprite` | `` | `` | Fcl batch, pure renames only: the real prototype of campD8MakeSprite rejects the unit's call sites (631: sprite = campD8MakeSprite(0, work->s |
| `src/Event/Fcl/fclMisc.c` | `FUN_0017d800` -> `datGetScenarioMode` | `unsigned int ` | `int ` | Fcl batch, pure renames only: the unit declares datGetScenarioMode as `unsigned int `, the real prototype is `int ` |
| `src/Event/Fcl/fclMisc.c` | `FUN_00194b20` -> `kwlnTaskCreate` | `` | `` | Fcl batch, pure renames only: the real prototype of kwlnTaskCreate rejects the unit's call sites (406: kwlnTaskCreate(0, DAT_006a3f60, 0x18bf |
| `src/Event/Fcl/fclMisc.c` | `FUN_00195540` -> `kwlnTaskGetWorkData` | `int (...)` | `void * (struct KwlnTask *)` | Fcl batch, pure renames only: the unit declares kwlnTaskGetWorkData as `int (...)`, the real prototype is `void * (struct KwlnTask *)` |
| `src/Event/Fcl/fclMisc.c` | `FUN_003db580` -> `fclCombineList003db580` | `void (int)` | `int (struct FclList *)` | Fcl batch, pure renames only: the unit declares fclCombineList003db580 as `void (int)`, the real prototype is `int (struct FclList *)` |
| `src/Event/Fcl/fclMisc.c` | `FUN_003deda0` -> `fclCombineList003deda0` | `void (int)` | `void (struct FclNodeListContext *)` | Fcl batch, pure renames only: the unit declares fclCombineList003deda0 as `void (int)`, the real prototype is `void (struct FclNodeListContex |
| `src/Event/Fcl/fclMisc.c` | `FUN_003def80` -> `fclCombineList003def80` | `void (int)` | `int (struct FclNodeListContext *)` | Fcl batch, pure renames only: the unit declares fclCombineList003def80 as `void (int)`, the real prototype is `int (struct FclNodeListContext |
| `src/Event/Fcl/fclMisc.c` | `FUN_00521408` -> `memset` | `void (void *, int, unsigned int)` | `void * (void *, unsigned char, unsigned int)` | Fcl batch, pure renames only: the unit declares memset as `void (void *, int, unsigned int)`, the real prototype is `void * (void *, unsigned |
| `src/Event/Fcl/fclMisc.c` | `uGpffffb98c` -> `iGpffffb98c` | `unsigned int` | `struct FclAssistManager *` | Fcl batch, pure renames only: the unit declares iGpffffb98c as `unsigned int`, the real prototype is `struct FclAssistManager *` |
| `src/Event/Fcl/fclShop.c` | `FUN_00521408` -> `memset` | `void (void *, int, unsigned int)` | `void * (void *, unsigned char, unsigned int)` | Fcl batch, pure renames only: the unit declares memset as `void (void *, int, unsigned int)`, the real prototype is `void * (void *, unsigned |
| `src/Event/Fcl/fclShopMisc.c` | `FUN_001158b0` -> `campD8MakeSprite` | `` | `` | Fcl batch, pure renames only: the real prototype of campD8MakeSprite rejects the unit's call sites (631: sprite = campD8MakeSprite(0, work->s |
| `src/Event/Fcl/fclShopMisc.c` | `FUN_00521408` -> `memset` | `void (void *, int, unsigned int)` | `void * (void *, unsigned char, unsigned int)` | Fcl batch, pure renames only: the unit declares memset as `void (void *, int, unsigned int)`, the real prototype is `void * (void *, unsigned |
| `src/Event/mt_evtCardEffect.c` | `FUN_00100ec0` -> `H_Cdvd_Destroy` | `void (int)` | `unsigned int (struct HCdvd *)` | the real prototype of H_Cdvd_Destroy rejects the unit's call sites (184: H_Cdvd_Destroy(work->handle10); / illegal implicit conversion from  |
| `src/Event/mt_evtCustomEvent.c` | `FUN_001021c0` -> `H_Cdvd_CacheFindFile` | `int (...)` | `void * (const char *, unsigned int *)` | the real prototype of H_Cdvd_CacheFindFile rejects the unit's call sites (244: streamId = H_Cdvd_CacheFindFile(DAT_006a12d0, loadBuffer); /  |
| `src/Event/mt_evtCustomEvent.c` | `FUN_003b5d10` -> `MT_Scene_GetRes` | `` | `` | the real prototype of MT_Scene_GetRes rejects the unit's call sites (1510: resource = MT_Scene_GetRes((u16)resourceId); / illegal implicit c |
| `src/Event/mt_evtMain.c` | `FUN_003b5d10` -> `MT_Scene_GetRes` | `` | `` | renaming changes the status of a MATCH function |
| `src/Event/mt_evtMain.c` | `FUN_005225a8` -> `printf` | `` | `` | the real prototype of printf rejects the unit's call sites (3267: s32 window; /) |
| `src/Event/mt_evtMain.c` | `FUN_00523ac8` -> `sprintf` | `` | `` | the real prototype of sprintf rejects the unit's call sites (3267: s32 window; /) |
| `src/Event/mt_evtMenu.c` | `FUN_00523ac8` -> `sprintf` | `unsigned int (...)` | `int (char *, const char *, ...)` | the real prototype of sprintf rejects the unit's call sites (2438: sprintf(text,DAT_0069ebd8,res->base.resTypeId & 0x3ff); / illegal implici |
| `src/Event/mt_evtMessage.c` | `FUN_003189f0` -> `mdlAnimSetSpeed` | `void (float, unsigned int, int)` | `void (struct Model *, unsigned short, float)` | the real prototype of mdlAnimSetSpeed rejects the unit's call sites (529: mdlAnimSetSpeed(speed,(u32)res->mdl,0); / illegal implicit convers |
| `src/Event/mt_evtMisc.c` | `FUN_00523ac8` -> `sprintf` | `void (unsigned char *, const char *, unsigned int)` | `int (char *, const char *, ...)` | the real prototype of sprintf rejects the unit's call sites (609: sprintf(text,DAT_006a0a20,usedMb); / illegal implicit conversion from 'uns |
| `src/Event/mt_misc.c` | `FUN_00100ec0` -> `H_Cdvd_Destroy` | `` | `` | the real prototype of H_Cdvd_Destroy rejects the unit's call sites (949: H_Cdvd_Destroy(list->entries[i].handle); / illegal implicit convers |
| `src/Event/mt_misc.c` | `FUN_00194b20` -> `kwlnTaskCreate` | `void (unsigned long long, const char *, unsigned int, void *, void *, void *)` | `struct KwlnTask * (struct KwlnTask *, const char *, unsigned int, void * (*)(struct KwlnTask *), void (*)(struct KwlnTask *), void *)` | the real prototype of kwlnTaskCreate rejects the unit's call sites (546: kwlnTaskCreate(project,DAT_006a0ea0,0x106f,FUN_003953b0,0,0); / ille |
| `src/Event/mt_misc.c` | `FUN_00195290` -> `kwlnTaskGetState` | `` | `` | the real prototype of kwlnTaskGetState rejects the unit's call sites (1169: ((result = kwlnTaskGetState(slots[i].handle)) == 3)) { / illegal |
| `src/Event/mt_misc.c` | `FUN_00195540` -> `kwlnTaskGetWorkData` | `int (...)` | `void * (struct KwlnTask *)` | the real prototype of kwlnTaskGetWorkData rejects the unit's call sites (1158: slots = (EvtEffectSlot *)kwlnTaskGetWorkData; / function ca |
| `src/Event/mt_misc.c` | `FUN_00521250` -> `memcpy` | `` | `` | the real prototype of memcpy rejects the unit's call sites (347: memcpy(block,&defaults,0x20); / illegal implicit conversion from 'unsigned  |
| `src/Event/mt_misc.c` | `FUN_00521408` -> `memset` | `` | `` | the real prototype of memset rejects the unit's call sites (295: memset(movie,0,0x130); / illegal implicit conversion from 'int' to 'void *' |
| `src/Event/mt_misc.c` | `FUN_00523ac8` -> `sprintf` | `` | `` | the real prototype of sprintf rejects the unit's call sites (391: sprintf(path,&DAT_006a0d70,groupNo,eventNo,partNo); / illegal implicit con |
| `src/Graphics/Effect/eff_afpack.c` | `func_00494d50` -> `RpMaterialSetTexture` | `void (void *, void *)` | `struct RpMaterial * (struct RpMaterial *, struct RwTexture *)` | the real prototype of RpMaterialSetTexture rejects the unit's call sites (1044: RpMaterialSetTexture(node->renderObjects[i].material, materi |
| `src/Graphics/Model/mdlEffect.c` | `FUN_00198590` -> `kwlnGetMainCamera` | `int ` | `struct RwCamera * ` | the real prototype of kwlnGetMainCamera rejects the unit's call sites (5869: camera = kwlnGetMainCamera; / illegal implicit conversion fro |
| `src/Graphics/Model/mdlEffect.c` | `FUN_003174e0` -> `mdlDestroy` | `unsigned long long (...)` | `void (struct Model *)` | the real prototype of mdlDestroy rejects the unit's call sites (21859: mdlDestroy; / function call 'mdlDestroy' does not match 'mdlDestr |
| `src/Graphics/Model/mdlEffect.c` | `FUN_003189f0` -> `mdlAnimSetSpeed` | `` | `` | the real prototype of mdlAnimSetSpeed rejects the unit's call sites (3814: f32 scale; /* never assigned: retail 003252A0 saves $f21 and read |
| `src/Graphics/Model/mdlEffect.c` | `FUN_00521408` -> `memset` | `unsigned long long (...)` | `void * (void *, unsigned char, unsigned int)` | the real prototype of memset rejects the unit's call sites (10210: memset(instance,0,0x38); / illegal implicit conversion from 'unsigned int |
| `src/Kernel/Kwln/kwln.c` | `DAT_00960070` -> `rwGlobals` | `unsigned char[]` | `struct ` | the real prototype of rwGlobals rejects the unit's call sites (1160: DAT_007ce0c4 = rwGlobals; / illegal implicit conversion from 'struct '  |
| `src/Kernel/h_malloc.c` | `func_00521250` -> `memcpy` | `void (void *, unsigned int, unsigned int)` | `void * (void *, const void *, unsigned int)` | the real prototype of memcpy rejects the unit's call sites (515: memcpy(destination, (u32)(uintptr_t)resource->fileMemory, fileSize); / ille |
| `src/Kernel/h_memcard.c` | `FUN_00523ac8` -> `sprintf` | `int (...)` | `int (char *, const char *, ...)` | the real prototype of sprintf rejects the unit's call sites (283: sprintf(D_00846DA0, D_005E4840, sMemcardFile, sMemcardFile); / illegal imp |
| `src/Kosaka/Field/k_enemy.c` | `PTR_DAT_007cd540` -> `gMtScene` | `unsigned int *` | `struct  *` | the real prototype of gMtScene rejects the unit's call sites (276: (gMtScene[0] == 4 // gMtScene[0] == 5)) / illegal operands 'struct ' == ' |
| `src/Kosaka/Field/k_enemy.c` | `func_001016b0` -> `H_Cdvd_IsFileLoaded` | `unsigned int ` | `unsigned int (struct HCdvd *)` | the real prototype of H_Cdvd_IsFileLoaded rejects the unit's call sites (337: if (H_Cdvd_IsFileLoaded == 0) / function call 'H_Cdvd_IsFile |
| `src/Kosaka/Field/k_enemy.c` | `func_00521250` -> `memcpy` | `void (void *, const void *, int)` | `void * (void *, const void *, unsigned int)` | dropping the unit's own declaration of memcpy changes the status of a MATCH function (001d4290 MATCH->MISMATCH) |
| `src/Kosaka/Field/k_fldCamera.c` | `PTR_DAT_007cd540` -> `gMtScene` | `unsigned int *` | `struct  *` | the real prototype of gMtScene rejects the unit's call sites (579: if (gMtScene[0] == 0xffffffff) / illegal operands 'struct ' == 'unsigned  |
| `src/Kosaka/Field/k_fldCamera.c` | `func_00521250` -> `memcpy` | `void (void *, const void *, int)` | `void * (void *, const void *, unsigned int)` | dropping the unit's own declaration of memcpy changes the status of a MATCH function (001d7260 MATCH->MISMATCH) |
| `src/Kosaka/Field/k_fldrc.c` | `FUN_00318b80` -> `mdlGetClump` | `unsigned int (...)` | `struct RpClump * (struct Model *)` | the real prototype of mdlGetClump rejects the unit's call sites (270: Model* model = (Model*)mdlGetClump((u32)modelList->mdl); / illegal imp |
| `src/Kosaka/Field/k_fldrc.c` | `PTR_DAT_007cd540` -> `gMtScene` | `unsigned int *` | `struct  *` | the real prototype of gMtScene rejects the unit's call sites (1710: if (*gMtScene == 0xffffffff) / illegal operands 'struct ' == 'unsigned i |
| `src/Kosaka/Field/k_unit.c` | `PTR_DAT_007cd540` -> `gMtScene` | `unsigned int *` | `struct  *` | the real prototype of gMtScene rejects the unit's call sites (276: (gMtScene[0] == 4 // gMtScene[0] == 5)) / illegal operands 'struct ' == ' |
| `src/Kosaka/Field/k_unit.c` | `func_001016b0` -> `H_Cdvd_IsFileLoaded` | `unsigned int ` | `unsigned int (struct HCdvd *)` | the real prototype of H_Cdvd_IsFileLoaded rejects the unit's call sites (337: if (H_Cdvd_IsFileLoaded == 0) / function call 'H_Cdvd_IsFile |
| `src/Kosaka/Field/k_unit.c` | `func_00195460` -> `kwlnTaskExists` | `unsigned int (unsigned int)` | `unsigned int (struct KwlnTask *)` | the real prototype of kwlnTaskExists rejects the unit's call sites (1249: if (kwlnTaskExists(markerValue) == 1) / illegal implicit conversio |
| `src/Kosaka/Field/k_unit.c` | `func_00521250` -> `memcpy` | `void (void *, const void *, int)` | `void * (void *, const void *, unsigned int)` | dropping the unit's own declaration of memcpy changes the status of a MATCH function (001d4290 MATCH->MISMATCH) |
| `src/Kosaka/k_data.c` | `PTR_DAT_007cd540` -> `gMtScene` | `unsigned int *` | `struct  *` | dropping the unit's own declaration of gMtScene changes the status of a MATCH function (001b81f0 MATCH->MISMATCH) |
| `src/Kosaka/k_spipe.c` | `func_004f1ed0` -> `RwIm3DTransform` | `void * (void *, unsigned int, unsigned int, unsigned int)` | `void (struct RxObjSpace3DVertex *, unsigned int, struct RwMatrixTag *, unsigned int)` | the real prototype of RwIm3DTransform rejects the unit's call sites (672: if (RwIm3DTransform(work, vertexCount, 0, 0x19) != 0) / illegal im |
| `src/Kosaka/k_support.c` | `PTR_DAT_007cd540` -> `gMtScene` | `int *` | `struct  *` | the real prototype of gMtScene rejects the unit's call sites (320: if (gMtScene[0] == 0x21) / illegal operands 'struct ' == 'int') |
| `src/Kosaka/k_vpad.c` | `PTR_DAT_007cd540` -> `gMtScene` | `int *` | `struct  *` | the real prototype of gMtScene rejects the unit's call sites (1061: if (gMtScene[2] == 0 // gMtScene[0] == -1) / illegal operands 'struct '  |
| `src/Kosaka/k_vpad.c` | `func_00100ec0` -> `H_Cdvd_Destroy` | `void (void *)` | `unsigned int (struct HCdvd *)` | the real prototype of H_Cdvd_Destroy rejects the unit's call sites (2074: H_Cdvd_Destroy(request); / illegal implicit conversion from 'struc |
| `src/Kosaka/k_vpad.c` | `func_001016b0` -> `H_Cdvd_IsFileLoaded` | `void * (void *)` | `unsigned int (struct HCdvd *)` | the real prototype of H_Cdvd_IsFileLoaded rejects the unit's call sites (1843: if (H_Cdvd_IsFileLoaded(request) != NULL) / illegal operand) |
| `src/Kosaka/k_vpad.c` | `func_004c3880` -> `RwMatrixDestroy` | `int (void *)` | `int (struct RwMatrixTag *)` | the real prototype of RwMatrixDestroy rejects the unit's call sites (3457: RwMatrixDestroy(work->next); / illegal implicit conversion from ' |
| `src/Main/Battle/Cmd/bcm_main.c` | `func_003b0170` -> `FUN_003b0170` | `void (unsigned int)` | `struct FrFontLineLayout * (struct FrFontLineLayout *)` | the real prototype of FUN_003b0170 rejects the unit's call sites (1226: FUN_003b0170(*slot); / illegal implicit conversion from 'unsigned in |
| `src/Main/Battle/Cmd/bp_rush.c` | `FUN_0021d950` -> `func_0021d950` | `void (void *, const void *)` | `void (void *, const unsigned char *)` | the real prototype of func_0021d950 rejects the unit's call sites (165: func_0021d950(work->mainQuad.vertices, &color); / illegal implicit c |
| `src/Main/Battle/Cmd/bpc_main.c` | `func_003b0170` -> `FUN_003b0170` | `void (unsigned int)` | `struct FrFontLineLayout * (struct FrFontLineLayout *)` | the real prototype of FUN_003b0170 rejects the unit's call sites (88: FUN_003b0170(sBpcWork[0x1b30]); / illegal implicit conversion from 'un |
| `src/Main/Battle/Cmd/bpd_main.c` | `FUN_0021d8e0` -> `func_0021d8e0` | `void (void *, const struct RwV4dTag *)` | `void (void *, const float *)` | the real prototype of func_0021d8e0 rejects the unit's call sites (183: func_0021d8e0(&entry->slot, &layout.rect); / illegal implicit conver |
| `src/Main/Battle/Cmd/bpd_main.c` | `FUN_0021d950` -> `func_0021d950` | `void (void *, const struct RwRGBA *)` | `void (void *, const unsigned char *)` | the real prototype of func_0021d950 rejects the unit's call sites (188: func_0021d950(&entry->slot, &layout.color); / illegal implicit conve |
| `src/Main/Battle/Data/datCalc.c` | `FUN_0016c920` -> `datGetPhysicalCondition` | `unsigned int (...)` | `unsigned short (short)` | dropping the unit's own declaration of datGetPhysicalCondition changes the status of a MATCH function (003005a0 MATCH->MISMATCH) |
| `src/Main/Battle/Data/datCalc.c` | `FUN_00308c60` -> `datCalcGetHeldWeaponType` | `` | `` | the real prototype of datCalcGetHeldWeaponType rejects the unit's call sites (4093: weaponType = datCalcGetHeldWeaponType; / function call |
| `src/Main/Battle/Result/br_data.c` | `func_00308930` -> `FUN_00308930` | `` | `` | the unit declares `u16 func_00308930(void)` and retail passes no unit argument; FUN_00308930 is defined with one parameter (datCalc.c), the  |
| `src/Main/OpEd/ed_res.c` | `func_001016b0` -> `H_Cdvd_IsFileLoaded` | `unsigned int (struct HCdvd *)` | `void * (void *)` | the real prototype of H_Cdvd_IsFileLoaded rejects the unit's call sites (f ((work[0] & 1) != 0 && H_Cdvd_IsFileLoaded((void*)(uintptr / ille |
| `src/Main/Social/gc_model.c` | `func_004f1ed0` -> `RwIm3DTransform` | `void (void *, unsigned int, void *, unsigned int)` | `void (struct RxObjSpace3DVertex *, unsigned int, struct RwMatrixTag *, unsigned int)` | the real prototype of RwIm3DTransform rejects the unit's call sites (308: RwIm3DTransform(model->u.m01.b0, 4, matrix, 3); / illegal implicit |
| `src/Main/Social/sfl_camera.c` | `DAT_00960070` -> `rwGlobals` | `unsigned int[]` | `struct ` | the real prototype of rwGlobals rejects the unit's call sites (86: do { if (!(rwGlobals[0] == 0)) { K_Assert( "sfl_camera.c", (0x58)); } } w |
| `src/Main/Social/sfl_card.c` | `func_005225a8` -> `printf` | `void (unsigned int, ...)` | `int (const char *, ...)` | the real prototype of printf rejects the unit's call sites (1210: printf((u32)"speed:%d\n", work->scriptDuration); / illegal implicit conver |
| `src/Main/Social/sfl_persona.c` | `func_00195020` -> `kwlnTaskDestroyWithHierarchy` | `void (unsigned int)` | `unsigned char (struct KwlnTask *)` | the real prototype of kwlnTaskDestroyWithHierarchy rejects the unit's call sites (104: kwlnTaskDestroyWithHierarchy(work->resource); / illeg |
| `src/Main/g_data.c` | `DAT_00836200` -> `gGlobalWork` | `unsigned char[]` | `struct DatGlobal` | the real prototype of gGlobalWork rejects the unit's call sites (4392: s8* data = (s8*)gGlobalWork; / illegal explicit conversion from 'stru |
| `src/Main/g_data.c` | `FUN_0016f3e0` -> `datSetAuxData` | `void (unsigned int, unsigned int)` | `int (...)` | the unit declares datSetAuxData as `void (unsigned int, unsigned int)`, the real prototype is `int (...)` |
| `src/Main/g_data_2.c` | `DAT_00836200` -> `gGlobalWork` | `unsigned char[]` | `struct DatGlobal` | the real prototype of gGlobalWork rejects the unit's call sites (4392: s8* data = (s8*)gGlobalWork; / illegal explicit conversion from 'stru |
| `src/Main/g_data_2.c` | `FUN_00523ac8` -> `sprintf` | `` | `` | the real prototype of sprintf rejects the unit's call sites (363: sprintf(DAT_00833bf0, gp0xffff9388, DAT_00833bd0, DAT_00833bb0); / illegal |
| `src/Scene/mt_sceneFunc.c` | `FUN_00195540` -> `kwlnTaskGetWorkData` | `` | `` | the real prototype of kwlnTaskGetWorkData rejects the unit's call sites (3020: state = (SceneBootState*)kwlnTaskGetWorkData; / function ca |
| `src/Scene/mt_sceneFunc.c` | `FUN_003b5d10` -> `MT_Scene_GetRes` | `` | `` | the real prototype of MT_Scene_GetRes rejects the unit's call sites (742: res = (Resrc*)MT_Scene_GetRes; / function call 'MT_Scene_GetRes( |
| `src/Yajima/y_misc.c` | `FUN_00100ec0` -> `H_Cdvd_Destroy` | `void (unsigned int)` | `unsigned int (struct HCdvd *)` | the real prototype of H_Cdvd_Destroy rejects the unit's call sites (7549: H_Cdvd_Destroy(file); / illegal implicit conversion from 'unsigned |
| `src/Yajima/y_misc.c` | `FUN_001158b0` -> `campD8MakeSprite` | `` | `` | the real prototype of campD8MakeSprite rejects the unit's call sites (6802: sprite = campD8MakeSprite(0, DAT_007ce6e4, 7); / illegal implici |
| `src/Yajima/y_misc.c` | `PTR_DAT_007cd540` -> `gMtScene` | `unsigned char *` | `struct  *` | the unit declares gMtScene as `unsigned char *`, the real prototype is `struct *` |
| `src/Yajima/y_stparts.c` | `FUN_00100ec0` -> `H_Cdvd_Destroy` | `void (unsigned int)` | `unsigned int (struct HCdvd *)` | the real prototype of H_Cdvd_Destroy rejects the unit's call sites (7337: H_Cdvd_Destroy(work->handle); / illegal implicit conversion from ' |
| `src/Yajima/y_stparts.c` | `FUN_001158b0` -> `campD8MakeSprite` | `` | `` | the real prototype of campD8MakeSprite rejects the unit's call sites (2819: sprite = campD8MakeSprite(0, work->spriteSet, D_006B46D0[i].fram |
| `src/Yajima/y_stparts.c` | `FUN_003b5d10` -> `MT_Scene_GetRes` | `` | `` | the real prototype of MT_Scene_GetRes rejects the unit's call sites (7716: resource = MT_Scene_GetRes(0x3c00); / illegal implicit conversion |
| `src/Yajima/y_stparts.c` | `PTR_DAT_007cd540` -> `gMtScene` | `unsigned char *` | `struct  *` | the unit declares gMtScene as `unsigned char *`, the real prototype is `struct *` |
| `src/Yajima/y_timeLimit.c` | `FUN_001158b0` -> `campD8MakeSprite` | `` | `` | the real prototype of campD8MakeSprite rejects the unit's call sites (2527: sprite = campD8MakeSprite(0, timeLimit->handle, 0); / illegal im |
| `src/cri/cri_adx.c` | `FUN_00521250` -> `memcpy` | `unsigned long long (...)` | `void * (void *, const void *, unsigned int)` | the real prototype of memcpy rejects the unit's call sites (16839: memcpy(uStack_50,uStack_60); / illegal implicit conversion from 'unsigned |
| `src/cri/cri_adx.c` | `FUN_00521408` -> `memset` | `unsigned long long (...)` | `void * (void *, unsigned char, unsigned int)` | the real prototype of memset rejects the unit's call sites (6896: memset(0x7833a8,0,0x300); / illegal implicit conversion from 'int' to 'voi |
| `src/cri/cri_adx.c` | `FUN_00523ac8` -> `sprintf` | `unsigned long long (...)` | `int (char *, const char *, ...)` | the real prototype of sprintf rejects the unit's call sites (9276: sprintf(auStack_30,0x7c1a08,param_4); / illegal implicit conversion from  |
| `src/cri/re4/adx_tlk_6910.c` | `func_00562388` -> `SJRBF_Create` | `` | `` | the unit also declares SJRBF_Create under its own raw type |
| `src/frFontRaster.c` | `FUN_00521250` -> `memcpy` | `` | `` | the real prototype of memcpy rejects the unit's call sites (338: memcpy(entry->bitmap,glyphData,0x200); / illegal implicit conversion from ' |
| `src/frTagTable.c` | `FUN_00521250` -> `memcpy` | `` | `` | the real prototype of memcpy rejects the unit's call sites (283: memcpy(DAT_0095abf0,base + offset,index); / illegal implicit conversion fro |
| `src/frTagTable.c` | `FUN_00523ac8` -> `sprintf` | `` | `` | the real prototype of sprintf rejects the unit's call sites (361: sprintf(text, &D_007CD524, value); / illegal implicit conversion from 'uns |
| `src/h_cutin.c` | `func_001127d0` -> `campD8SetSprite` | `void (void *, unsigned int)` | `int (...)` | the unit declares campD8SetSprite as `void (void *, unsigned int)`, the real prototype is `int (...)` |
| `src/h_perefect2.c` | `func_001158b0` -> `campD8MakeSprite` | `` | `` | the real prototype of campD8MakeSprite rejects the unit's call sites (1004: MaestroRenderNode* node = campD8MakeSprite(NULL, work->blob, 0); |
| `src/h_permixefc.c` | `func_001158b0` -> `campD8MakeSprite` | `` | `` | the real prototype of campD8MakeSprite rejects the unit's call sites (1018: void* unused; /) |
| `src/itfMesManager.c` | `FUN_0010a2e0` -> `func_0010a2e0` | `` | `` | the real prototype of func_0010a2e0 rejects the unit's call sites (4590: func_0010a2e0(2, 2, packed); / illegal implicit conversion from 'in |
| `src/itfMesManager.c` | `FUN_001158b0` -> `campD8MakeSprite` | `` | `` | the real prototype of campD8MakeSprite rejects the unit's call sites (2987: sprite = campD8MakeSprite(0, DAT_007ce654, frame); / illegal imp |
| `src/itfMesManager.c` | `FUN_00191a10` -> `H_Free` | `` | `` | the real prototype of H_Free rejects the unit's call sites (1374: H_Free((u32)object); / illegal implicit conversion from 'unsigned int' to  |
| `src/libc_core.c` | `FUN_00521250` -> `memcpy` | `` | `` | the real prototype of memcpy rejects the unit's call sites (1133: u64 in_a0_udw; /) |
| `src/libcdvd.c` | `FUN_00521250` -> `memcpy` | `` | `` | the real prototype of memcpy rejects the unit's call sites (840: memcpy(param_3,auStack_a0,uStack_40); / illegal implicit conversion from 'u |
| `src/libcdvd.c` | `FUN_00521408` -> `memset` | `` | `` | the real prototype of memset rejects the unit's call sites (732: memset(uVar4,0xff,0x20); / illegal implicit conversion from 'unsigned int'  |
| `src/nmCmdList.c` | `FUN_005225a8` -> `printf` | `` | `` | the real prototype of printf rejects the unit's call sites (662: f32 inheritedComponent; /) |
| `src/rw/rprandom.c` | `DAT_00960070` -> `rwGlobals` | `unsigned int` | `struct ` | the real prototype of rwGlobals rejects the unit's call sites (2744: piVar2 = (int *)((int)(u8 *)rwGlobals + iGpffffba88); / illegal explici |
| `src/rw/rpworld.c` | `DAT_00960070` -> `rwGlobals` | `unsigned char[]` | `struct ` | the real prototype of rwGlobals rejects the unit's call sites (6974: ((code)FUN_004c4200)(*(u32 *)((int)(u8 *)rwGlobals + iGpffffbb30),0x490 |
| `src/rw/rt2d.c` | `FUN_00521250` -> `memcpy` | `` | `` | the real prototype of memcpy rejects the unit's call sites (1182: u32 uStack_5c; /) |
| `src/rw/rt2d.c` | `FUN_00521408` -> `memset` | `` | `` | the real prototype of memset rejects the unit's call sites (1182: u32 uStack_5c; /) |
| `src/rw/rtanim.c` | `DAT_00960070` -> `rwGlobals` | `unsigned int` | `struct ` | the real prototype of rwGlobals rejects the unit's call sites (6785: param_1 = *(int *)(rwGlobals + 4); / illegal operands 'struct ' + 'int' |
| `src/rw/rwcore.c` | `DAT_00960070` -> `rwGlobals` | `unsigned char[]` | `struct ` | the real prototype of rwGlobals rejects the unit's call sites (1206: *(int *)((int)rwGlobals + iGpffffbc40) = iVar1; / illegal explicit conv |
| `src/rw/rwcore.c` | `FUN_00521250` -> `memcpy` | `` | `` | the real prototype of memcpy rejects the unit's call sites (1858: memcpy(iVar2,pcVar6,iVar4); / illegal implicit conversion from 'int' to 'v |
| `src/rw/rwcore.c` | `FUN_00521408` -> `memset` | `` | `` | the real prototype of memset rejects the unit's call sites (2237: int iStack_1c; /) |
| `src/rw/rwplcore.c` | `FUN_004c9d70` -> `RwCameraSetNearClipPlane` | `unsigned long long (unsigned int, unsigned long long)` | `struct RwCamera * (struct RwCamera *, float)` | the real prototype of RwCameraSetNearClipPlane rejects the unit's call sites (501: RwCameraSetNearClipPlane(*(u32 *)(iVar14 + 0x80),lVar4);  |
| `src/rw/rwplcore.c` | `FUN_004d0f00` -> `RwTextureDestroy` | `` | `` | the real prototype of RwTextureDestroy rejects the unit's call sites (1522: u32 uStack_8; /) |
| `src/rw/rwplcore.c` | `FUN_00521250` -> `memcpy` | `` | `` | the real prototype of memcpy rejects the unit's call sites (1522: u32 uStack_8; /) |
| `src/rw/rwplcore.c` | `FUN_00521408` -> `memset` | `` | `` | the real prototype of memset rejects the unit's call sites (413: memset(*(u32 *)(iVar4 + 0x30),0,*(u32 *)(iVar4 + 0x24)); / illegal implicit |
| `src/sce/libmc2.c` | `FUN_00521250` -> `memcpy` | `` | `` | the real prototype of memcpy rejects the unit's call sites (2767: int iStack_dc; /) |
| `src/sce/libmc2.c` | `FUN_00521408` -> `memset` | `` | `` | the real prototype of memset rejects the unit's call sites (2882: memset(iStack_ac,0,0x80); / illegal implicit conversion from 'int' to 'voi |
| `src/sce/loadfile.c` | `FUN_00521250` -> `memcpy` | `` | `` | the real prototype of memcpy rejects the unit's call sites (317: memcpy(0x969fc4,param_3,param_2); / illegal implicit conversion from 'int'  |
| `src/sce/loadfile.c` | `FUN_00521408` -> `memset` | `` | `` | the real prototype of memset rejects the unit's call sites (283: memset(callAddr,0,4); / illegal implicit conversion from 'unsigned int' to  |
| `src/sce/sifrpc.c` | `FUN_00521250` -> `memcpy` | `` | `` | the real prototype of memcpy rejects the unit's call sites (1371: memcpy(piVar13[5],piVar13 + 7,uVar10); / illegal implicit conversion from  |

### Header declarations still carrying a legacy spelling

- `include/Event/Fcl/fclMiscTypes.h`: `FUN_00194b20` -> `kwlnTaskCreate`. legacy declaration kept for the unit(s) that still spell it: fclFacility.c, mt_misc.c
- `include/Event/mt_evtMiscTwinTypes.h`: `FUN_00198590` -> `kwlnGetMainCamera`. legacy declaration kept for the unit(s) that still spell it: mdlEffect.c
- `include/Graphics/Model/mdlEffectCallees.h`: `FUN_003189f0` -> `mdlAnimSetSpeed`. legacy declaration kept for the unit(s) that still spell it: mt_evtMessage.c, mdlEffect.c
- `include/Graphics/uiSprite.h`: `FUN_001158b0` -> `campD8MakeSprite`. legacy declaration kept for the unit(s) that still spell it: fclFacility.c, y_misc.c, y_stparts.c, y_timeLimit.c ...
- `include/Main/g_data.h`: `FUN_0016f3e0` -> `datSetAuxData`. legacy declaration kept for the unit(s) that still spell it: g_data.c
- `include/Yajima/y_misc_callees.h`: `FUN_001124b0` -> `func_001124b0`. legacy declaration kept for the unit(s) that still spell it: fclFacility.c
- `include/Yajima/y_misc_callees.h`: `FUN_0016c920` -> `datGetPhysicalCondition`. legacy declaration kept for the unit(s) that still spell it: datCalc.c
- `include/Yajima/y_misc_callees.h`: `FUN_003174e0` -> `mdlDestroy`. legacy declaration kept for the unit(s) that still spell it: mdlEffect.c
- `include/Yajima/y_misc_callees.h`: `FUN_003b5d10` -> `MT_Scene_GetRes`. legacy declaration kept for the unit(s) that still spell it: mt_evtCustomEvent.c, mt_evtMain.c, mt_sceneFunc.c, y_stparts.c
- `include/Yajima/y_misc_callees.h`: `FUN_00521250` -> `memcpy`. legacy declaration kept for the unit(s) that still spell it: mt_misc.c, cri_adx.c, frFontRaster.c, frTagTable.c ...
- `include/h_maestro.h`: `func_001127d0` -> `campD8SetSprite`. legacy declaration kept for the unit(s) that still spell it: uttmx.c
- `include/h_maestro.h`: `func_001158b0` -> `campD8MakeSprite`. legacy declaration kept for the unit(s) that still spell it: h_camp.c, h_perefect2.c, h_permixefc.c
- `include/h_maestro.h`: `func_00115980` -> `campD8SubmitSprite`. legacy declaration kept for the unit(s) that still spell it: h_camp.c
- `include/itfMesCallees.h`: `FUN_00191a10` -> `H_Free`. legacy declaration kept for the unit(s) that still spell it: itfMesManager.c
- `include/itfMesCmd.h`: `FUN_0010a2e0` -> `func_0010a2e0`. legacy declaration kept for the unit(s) that still spell it: btlSupport.c, btlVoice.c, itfMesManager.c

## Merge handling and units taken from the tip

Each merge of p3fes-complete conflicted in 2 to 130 files. Conflicts were resolved by taking p3fes-complete's file (only this batch's renames are lost, and they are re-applied afterwards). After the last merge (`56fc35a0c`) four units (`src/Battle/btlVoice.c`, `src/itfMesManager.c`, `src/Camp/h_camp.c` with its parts, `src/Main/Battle/Cmd/bpc_main.c`) and the headers did not verify with the auto-merged declarations; they were restored to the tip and then went through the same per-unit rename, so their remaining legacy spellings are the allowlist lines above.

## What went wrong once, and the fix

The rename pass dropped a header's legacy declaration when no source spelled it any more, and the sources it had renamed then called the canonical name with no prototype in scope. Status stayed identical (an implicit declaration compiles the same) but `protos_lint` regressed in 15 units, and `defuse` flagged two same-named call sites whose arity differs from the definition. Fixed in the last commit: `tools/namefold/hdrfix.py` puts the canonical declaration back in the header that had the legacy one (same signature only; another header declaring the name with another type is skipped), five units got a local prototype (btlAICommand.c, btlCamera.c, y_stparts.c, h_perefect2.c, h_permixefc.c) and two units keep the legacy spelling for `defuse` (btlMain.c `FUN_002bfc50`, br_data.c `func_00308930`). Run `python tools/protos_lint.py --gate` and `python tools/defuse_check.py --gate` after any namefold pass.

## Gates on the final commit

- full verify: 14,047 rows status-identical to the baseline report (9,906 MATCH, 4,138 NONMATCHING, 2 STUB, 1 SIZE_MISMATCH), 0 COMPILE_ERROR
- `plausibility_audit.py --gate --callcast --unions`: 0 new flagged, 0 grandfathered, 0 unexempted unions
- `name_audit.py --gate` (provenance + `name_dupes` gate): clean
- reloc: exit 0; literals: exit 0 (0 mismatches); defuse: 0 conflicts; `protos_lint --gate`: exit 0 (17 units below baseline)
- `python configure.py && ninja`: loadable image and `SLUS_216.21` checksums OK; `link_report`: 247 eligible, 26 demoted (unchanged)
- unit tests: 613 run; the one error, `test_sdk_match.TargetTests.test_p4_shortcut_resolves_sibling_repository`, needs a sibling `Persona4-Decompilation` checkout this machine does not have (not related to this batch).
