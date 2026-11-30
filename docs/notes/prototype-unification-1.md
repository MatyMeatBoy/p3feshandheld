# Prototype unification 1

Batch goal: one real prototype per function, found and unified without moving any function's status
(MATCH stays MATCH, NONMATCHING nd must not get worse). Numbers below are as of the last batch
(tip `db2b693e5`, full verify against p3fes-complete: 0 differences, 0 COMPILE_ERROR; 9466 MATCH, 4578 NONMATCHING).

## Tools (all committed)

| Tool | Use |
|---|---|
| `tools/decl_census.py` (+ `tests/test_decl_census.py`) | where one function (by address) is declared more than one way: `--function`, `--file`, `--kind`, `--vendor`, `--top`; counts `#define` bodies as uses |
| `tools/protos_lint.py` (+ `tests/test_protos_lint.py`, `config/protos_lint_baseline.json`) | calls with no prototype in scope (`-requireprotos`); `--gate` is a ratchet, `--write-baseline` may only shrink it, `--knr` counts K&R calls |
| `tools/auto_unify.py` | the driver: `--group ADDR... [--header H] [--auto-keep] [--no-commit]`, `--vendor --retry`, `--implicit`, or the plain candidate loop. Writes the prototype into the owning header, renames every spelling, drops the copies, adds the include, verifies every affected unit (status, nd) and runs protos_lint on every touched unit; a unit that fails to compile, moves a status or would be left with an implicit call keeps its own text (`--auto-keep`) and is listed. State lives in gitignored `build/` (`state_base.json`: refresh it from a full verify report after every merge; `auto_state.json`; `proto_deferred.json`) |
| `tools/unify_harvest.py` | compile units and print the compile errors compactly: the quickest check while hand-fixing a unit the driver kept |
| `tools/unify_prep.py` | `rename` puts one unit on a canonical name (drops the declarations of any spelling, renames the uses, adds the include); `voidcast` adds the SDK-idiom `(void*)` to the state argument of rejected `RpSkyRenderStateSet` calls (`--callee/--arg/--cast`); `tests/test_unify_prep.py` |
| `tools/report_cmp.py` | `report_cmp.py NEW.json BASE.json`: every function whose status or nd differs between two verify reports (`differences: 0` is the goal) |
| `tools/gen_deferred_doc.py` | renders `build/proto_deferred.json` as a playbook section |

A batch is: merge `p3fes-complete`, full verify of the head and of the tip (run both, compare with `report_cmp.py`), then the gates (plausibility with `--callcast --unions`,
name_audit, reloc_audit, defuse, literal_audit, ninja + link_report, protos_lint). Any move out of `include/temporary.h` needs the full verify (every unit force-includes it).

## Numbers

- Census, first party (addresses with a conflict / conflicting unit-sites): 2763 / 11585 at the start, 2652 / 8671 after batch 5, **2573 / 7792** now (-33% sites).
- protos_lint: 634 undeclared calls in 81 units at the start, **472 in 72** now.
- Link demotions stayed at 26 (27 until a batch fixed `k_draw` 001a5320); checksum OK throughout.

## Families unified (one prototype each, status-identical)

- Model/effect handles: `func_00318d10`, `func_00318ed0`, `func_00319490`, `func_0031b820`, `func_003192a0`, `mdlEffectSetChildPositionVec`, `mdlSetColor`/`mdlGetColor`,
  the effect wrappers `FUN_0034fcd0/fcf0/fd10/fd30/fd50/fd70/fdb0/ff70`, `mdlEffectBuildObjectMatrix` and its vector helpers, `ResrcEffect::handle`,
  `EvtEventWork::colorHandle/packedHandle`, `MdlEffectListNode`/`MdlEffectListData` pointers.
- SDK names registered at their addresses: `RwFrameTranslate`, `RpClumpClone`, `RpClumpDestroy`, `RwCameraSetViewOffset/NearClipPlane/FarClipPlane`; the rw shim prototypes
  for `RwMatrixCreate/Destroy/Rotate/Translate/Update/Optimize/Scale`, `RwV3dNormalize/Length/TransformPoint`, `RwV2dNormalize`, `RtQuatTransformVectors`, `RpRandom/RpRandomSeed`,
  `RwFrameGetLTM`, `RwCameraBegin/EndUpdate/FrustumTestSphere`, `RpSkyRenderStateSet` (53 units; the state value is passed as `(void*)0x44`), `func_004cbeb0`, `func_004cdce0`, `func_004ce0f0`.
- Persona/equipment/flags: `datGetMaxHp`, `FUN_00174b40`, `func_001fb130`, `datPersonaGetByPcId` (`u16`, own header; br_friend.c calls it old-style), `func_00177790`/`func_00177670`,
  `datEquipment.h` (`DatEquipment`, `func_00182c50`, `func_001830c0`, `func_001831e0`), `datGetFlag`/`datSetFlag`/`datSetFlagOn`/`datClearFlag`/`datIsFlagSet` (`g_flags.h`),
  `datGetScenarioMode`, `FUN_003088b0`, `datSocialLinkLevelIsNotZero`.
- Kernel/draw: `kwlnSetDrawLayer`/`kwlnGetDrawLayer`, `K_Assert` (40 units, typed file-name strings), `kwlnGetMainCamera` (the camera holders are `RwCamera*` in btlCamera, btlMain,
  mt_evtMain, mt_evtMisc, mt_misc, bp_ifont, ed_sr), the six H_Cdvd request/file functions (79 units), `frFontDrawTextEffect` (003b32d0; Camp's calls follow the real `(x, y, scale)` order),
  `MT_Scene_003b6000`, `K_FldFrame_CtlGetPos` (struct return), `scrForceTraceCode`.
- Battle: `btlTargetBlendVectors` (`btlTargetGeometry.h`; `RtQuat` outputs typed), `btlTargetCreateTargetPacket` (`BtlAction*`, typed work record), `btlTargetVectorDistance`, `btlUnit00286540`, `btlPacket0027edf0`.
- Scene/Comu: `FUN_003be8e0`, `FUN_003bdd50` (`ComuSasoiState*`), `comuSasoi.h` includes cleanly in mt_sceneFunc.c and scrComuCommand.c.
- `include/temporary.h` is down to the libc block and `sqrtf`.

## Measured facts worth keeping

- mwcc quoted includes resolve only through `-Iinclude`; undeclared calls compile silently (`-requireprotos` says so); an int/pointer implicit conversion is an error.
- A u16/s16/s8 prototype parameter makes mwcc narrow at the **call site** (`andi` / `dsll32+dsra32`) and the callee at entry; retail callers of one function can disagree
  (`datPersonaGetByPcId`, `FUN_003b32d0`, `btlUnitAnimate`, `FUN_003bebd0`). When they do, no single prototype keeps every unit: the owner keeps the callee-true type, the disagreeing
  unit calls with no prototype in scope (br_friend.c, comuSasoi.c: the original's implicit int), and the playbook records the nd.
- A permuted parameter order in a Camp/Fcl/btl declaration is not evidence: the real order, with the call rewritten, matched in every case measured.
- A 12-byte three-float struct copied through a pointer compiles to `lwc1/swc1`, copied between two named objects to `ld+lwc1 / sd+swc1`, whatever the struct type is: the
  `*(YajimaVec3*)&pos` copies reproduce a pointer-shaped copy, not a type difference (`YajimaVec3`, `YVec3f`, `RuntimeVec3` are layout-identical to `RwV3d`).
- The driver removing a declaration can leave an implicit call that compiles and keeps every status: only protos_lint sees it, so every batch runs it.

## Open (see `docs/recovery_playbook.md`)

- Handles held in `u32`/`s32` fields: H_Cdvd request/file handles in 13 units, the `003b0970` text-pointer tables (bcm_main keeps `(u32)` casts), the mdlEffect.c `MdlEffectCamera` casts and
  `RwV3dTransformPoint` cast macro, btlCamera.c / primitive.c stack scratch typed as float/u8 arrays, `RpClumpForAllAtomics` callbacks.
- The packed colour word (`s32*`/`u32*`/`RwRGBA*`/`void*`), no union (project's ruling): picked up after temporary.h.
- The gcPose helpers (`GcPoseController*` at the owner, position controllers / u8 arrays at the callers) and the sfl_result.h panel/pose helpers wait on the owner types.
- `datPersonaGetRow`, `H_Snd_*`, `datGetPhysicalCondition`, `K_Field_Get`, the `func_0021cca0` bp_tex family, `func_0010a4e0`, `003b32d0` in Fcl (the `s8` font argument).
- an earlier batch's local `memset` / `H_Cdvd_Destroy` / `kwlnTaskGetWorkData` declarations (~22 units): waiting for its notes file.
