# Prototype unification 4
Tools: `tools/auto_unify.py --batch N --jobs 2` (one verify and one commit per owner-file batch, failures bisected; any NONMATCHING nd increase defers a family), `tools/decl_census.py` (`Census.refresh` rescans only changed files), `tools/verify_par.py -j 2` (process-pool verify, identical report), `tools/protos_lint.py`.
## Numbers
- First-party conflicts: 2,180 addresses / 5,828 unit-sites at the start of round 4 -> 1,749 / 4,591.
- Ownerless declarations (defined in one .c, declared only locally elsewhere): 2,448 candidates / 6,019 sites -> 1,217 / 1,452 (152 / 387 with two or more units; the rest are single-unit families and the deferred set).
- About 560 ownerless prototypes landed in ~100 batch commits (y_misc, y_timeLimit, btlAICommand/btlEffect/btlTarget/datCalc, mt_evt*, g_data, sfl/br/bp panels, comuFunction families).
- protos_lint: 355 -> 343 undeclared calls.
- One NONMATCHING mover found and fixed: K_FldEvent_UpdateFldEventTask (nd 7752 -> 7897) via a u8 return prototype for FUN_0042ba30; k_event.c keeps a documented old-style `s32 func_0042ba30`.
## Type-pun triage (`build/pun_scan.py`: `*(T *)&lvalue` and byte-stride indexing in MATCH functions)
Functions with a pun: 116 at -> 51 (47 of them the accepted RwRGBA/u_long128 idioms in mdlEffect.c, the two scanner false positives, h_cdvd, k_draw, mt_evtMenu packedColor, and the batch-owned y_misc/y_stparts grid index). Every change is status- and nd-identical (full verify, 0 differences).
### Fixed (retyped, no pun)
- `EffMeshColor` (`u8 c[4]`) is retired: the material colour is the SDK `RwRGBA` (`r,g,b,a`); `RpMaterial::color`, `MdlMatAnimNode::color`, `Color4`, `gEffectTint` (the `LineNovaColor iGpffffb854` mirror is gone) and `func_001a4b70(KwlnTask*, RwRGBA*)` follow. 38 `*(EffMeshColor*)&tint` copies are plain `material->color = tint`.
- `SpawnParticle::color`, `uGpffff8164` read as an `f32` global.
- btlVoice: the twelve `*(VoiceSlots*)value2 = *(VoiceSlots*)&uGpffff..` / `work.ids = *(VoiceIds*)&..` copies were the *aggregate initializers* of the locals: `s16 value2[3] = {0, 1, 3}` and `VoiceXZ value3[3] = {{-350.0f, 250.0f}, ...}` (the retail `lw/sw` loop and `lh/sh` triple are mwcc's copy of the initializer image from .sdata/.rodata). The values are read from retail; 70 dead data externs went with them. Local order matters (an initialised local is allocated before an uninitialised one: `RwV3d position` is declared before `s16 ids[3] = ..`).
- sfl_data: 77 `*(u32*)&field = 0x3f630000` stores are float literals (mwcc emits `lui+sw` for floats whose low half is zero) and 52 `*(PanelVec3*)&..dir = v` copies take `PscVec` locals.
- btlEffect: node `formation/effect/model` tests and clears (24 int/u32 views of pointer fields), `func_002bc830` is a `BtlPacketUpdateFunc` (`void*` work), the genus read goes through `BtlTargetSelection::entries[]->unit`.
- btlMain: `BtlMainLerpWork` carries `RwRGBAReal value, target`; the scene light copies are `RwRGBAReal` assignments. btlCamera: `scratch.focus.y = 0.0f`, `sp4C` is the `RtQuat`. btlPacket: `(u16)packet->id == id`. itfMesManager: `sprite->depth = 0.0f` (17 sites). mt_scene: the heading axis is a `RwV3d` copied from the constant vector global. g_data: hero equipment `.id` through the typed record. k_vpad, h_pad, mt_evtMenu (two `s16` gp reads), datCalc (dead `DAT_*` view macros): plain accesses.
### Accepted idioms (left, by ruling)
- RwRGBA packed word: `*(u32 *)&tint = effectVuPackColorViaSlotV0` (and V1, `windModulateParticleColor`, `materialColor = instance->packedColor`, `packed`, `color = outWord`), the `row->mirroredInner/Outer = *(const RwRGBA *)&row->inner/outer` copies and the `config->palette[n]` word reads in mdlEffect.c; mt_evtMenu.c `menu->packedColor`; k_draw.c, k_sceneDraw.c colour copies.
- Real qword transfers through `u_long128` (VU0 loads and stores): mdlEffect.c `*snapshot = *(u_long128 *)&particle->position` (20 sites in the wave/spark emitters), `state->offset/orientation`; h_cdvd.c `long128` result copy.
- False positives of the scanner: `static u8 sHmallocInputRecords[0x34 * 0x100]` (array size, h_malloc.c/h_memcard.c) and y_misc.c `work->path[x + y * 0x10]` (a flattened 16-wide grid, not a byte stride).
### Demoted to NONMATCHING (honest typed form kept in the body; measured nd; 5,744 + 0 bytes of retail windows)
Each body now holds the typed form and a `// Residual (nd N, honest form)` note; the pun that kept it matching is gone.
- itfMesManager.c FUN_003a8350 (240 B, nd 156): `RwV2d` local; retail keeps the dead vector as an address-taken u64 stack object.
- mt_evtMenu.c FUN_0037a790 / FUN_0037e460 / FUN_00380a30 (1088 + 1648 + 832 B, nd 7 each): `choices.x/.y` from the gp floats; retail loads both floats before storing either (a `RwV2d` struct copy is `ld/sd`, nd 540-1129).
- mdlFile.c mdlBlendTrackSamples / mdlBlendTrackWithAlpha (352 + 288 B, nd 142 / 90): typed `MdlScalarSample` globals (`gMdlScalarSample0/1`, registered in config/symbols_recovered.txt) and struct copies.
- mt_sceneFunc.c FUN_003bb620 (384 B, nd 161): `matrixCopy = matrix` (RwMatrix 16-byte `lq/sq`); retail copies 8-byte halves.
- g_data_2.c FUN_0017d1a0 (176 B, nd 136): `(u16)key`; retail reloads the low halfword from the spilled argument.
- fclShopMisc.c FUN_003f1720 (272 B, nd 42): `key.lo`; retail reloads the low word from the stack pair. FUN_003fe020 (464 B, nd 111): `DAT_006af170.vector` quad copy.
- Typed and still MATCH (found while measuring): k_fldFrame `RwRGBA debugColor`, k_misc and k_sceneDraw RwRGBA colour words, h_fileSetup `func_00104d10(RwV2d pair, ...)` with the pair as `values.v2[1]`, fclMisc FUN_003cda60 `RwV3d` constant-vector copies, fclShopMisc `(u8)item->attrs`, resrcManager (dead `CONCAT44_F32` macro removed).
- btlCommandGetPlacementCategory (00284040, NONMATCHING): `(BtlUnit*, BtlUnit*, s32 commandId, s32 paired)`; the canonical s16 `FUN_002d6370` narrows at the call (nd 129 -> 130); a K&R `FUN_002d6370` raises four MATCH callers to MISMATCH; an `s32` with the old `u64` alias extern is nd 28 but needs the banned prototype.
### Batch-owned files (not touched; per-function site lists)
- `src/Yajima/y_stparts.c`: 00453d90 (1 site)
- `src/Graphics/Model/mdlManager.c`: 00312e80 (7 sites); 00312f90 (3 sites); 00314650 (2 sites); 00316360 (1 site); 00318b10 (14 sites)
- `src/Camp/_h_camp_comu.c`: 00139660 (3 sites); 0014c290 (1 site)
- `src/Battle/btlAction.c`: 0028cda0 (1 site)
- `src/Yajima/y_misc.c`: 004177e0 (1 site); 0041c140 (1 site); 00433de0 (24 sites); 004343d0 (1 site)
- Fcl (`src/Event/Fcl/fclMisc.c`, `fclShopMisc.c`): 003cda60 (4 sites); 003f1720 (1 site); 003fe020 (1 site); 00401c90 (1 site); 00401cf0 (1 site)

## Pragma audit (b210 pragma model, `tools/pragma_scope.py`, `plausibility_audit.py --pragmas`)
The question: batch-1 saw a `push` / `opt_loop_invariants on` / `pop` block leak `on` into five later fclShopBGManager functions, and
batch-1 measured that `pop` does restore. Both are explained by the stacks. `tools/pragma_lab.py` compiles one probe (a loop with an
invariant `k * m`) under random pragma sequences and compares the compiler with the model: 450 sequences, 0 disagreements.
- `opt_X on|off` pushes the knob's previous value on a stack of its own; `opt_X reset` pops it (empty: the level's default).
- `#pragma push` / `pop` save and restore the knob values and the optimisation level, NOT those stacks. So a `reset` after a
  `push` / `on` / `pop` block pops the block's DEAD entry and can re-expose an older `on` (the value after the pop was already the old one).
- `optimization_level N` and `optimization_level reset` (re-applies the popped level, 2 when none) set EVERY knob to that level's
  defaults (a bare `opt_loop_invariants on` before it is gone, also before `optimization_level reset`), leave every knob's own stack
  alone, and keep a stack of levels that push/pop do save. Not modelled before: `pragma_leaks.py` / `pragma_sim.py` treated the level
  as one more independent knob (both updated).
- Pragma state flows through a unit's `#include`d parts in include order (Fcl has nine parts, Camp five, g_data three): the audit
  now simulates the unit, not the file.

`pragma_scope.py` runs the model next to a "lexical" reading of the text (a setting is open until its own `reset`, the `pop` of its
push, or a level pragma; `reset` closes the innermost open setting) and reports `leak` (a function compiled under a state the text does
not give it, keyed to the pragma that made them diverge), `open` (a bare setting that nothing closes: to the end of the file with two or
more functions, or into the next part) and `unbalanced`. It found, and the following changes (each verified status-identical on the unit)
fixed:
- btlAction.c `opt_loop_invariants on` before btlActionUpdateStateRoundUp ran to the end of the file (22 functions): only FUN_00298610
  needs it (MATCH -> MISMATCH without), now push/pop around it.
- bcm_main.c `opt_loop_invariants on` before FUN_00206740 ran to the end of the file (42 functions): only FUN_00206740 needs it
  (nd 466 without), now push/pop around it; two stale `reset`s (after the 1670 and 2025 blocks) are explicit `off`.
- mt_misc.c a stray `reset` before FUN_003964c0 popped the dead entry of the FUN_00395950 region and re-exposed `on` for 27 functions
  through the end of the unit and into the mt_evtCutin part: none depends on it (deleted).
- btlTarget.c, h_cutin.c, mdlEffect.c (one each): the `reset` after a push/`on`/pop block read as closing an `on` that b210 had
  already left; written as the explicit `opt_loop_invariants off`.
No function moved: no MATCH function was depending on a leak in the first-party tree (the two real dependencies, FUN_00298610 and
FUN_00206740, were already the only users of their `on` and are now explicit). Left alone: src/cri/cri_adx.c (`schedule on` to the end,
2 functions) and src/rw/rwplcore.c (`optimization_level 3` to the end, 7 functions): vendor sources, outside the gate.
Scratch (not committed): `build/prag/` (lab, fuzz, fix loop).

## Case-twin names and SDK mirrors
- `name_dupes.py` gate: two address-spelled names equal when the case is folded (`FUN_00171B50` / `FUN_00171b50`) fail; 52 existed
  (37 FUN_, 5 func_, 8 D_, 2 DAT_), every conflicting one a dead second declaration with other parameter types; `--case-twins`, `--fold-case`.
- One shared RenderWare world-plugin header, `include/rw/rpworldTypes.h` (SDK member names/offsets; `include/rw/world/*.h` stay
  unincluded: angle includes, RWFORCEENUMSIZEINT), plus `include/rw/rpcollisTypes.h` (RwLine, RpIntersectType, RpIntersection):
  RpAtomic (0x70 bytes: interpolator, renderFrame, llWorldSectorsInAtomic, pipeline), RpInterpolator, RpMaterial (0x1c: surfaceProps,
  referenceCount), RwSurfaceProperties, RpWorld (prefix). Folded onto them, status-identical: mdlManager.c, k_clump.c, k_fldrcTwinTypes.h,
  k_fldFrame.c/.h (FldFrameLine is the SDK RwLine now, six users renamed), primitive.c (RtAnimAnimation of rw/rtanim.h), mdlEffect.c
  (dead twin `struct RwMatrix`), y_misc.c/y_stparts.c (dead `#ifndef RWPLCORE_H` mirrors of RwV2d/RwV3d/RwV4d/RwMatrix).
- `include/effect_mesh_internal.h` no longer carries the RpGeometry/RpMorphTarget/RpTriangle/RpMaterial/RpAtomic/RwSurfaceProperties mirrors
  (it includes rw/rpworldTypes.h): mdlEffect.c, mdlFile.c and k_sceneDraw.c read `matList.materials/numMaterials`, `preLitLum`,
  `morphTarget->verts` (RwV3d*), `numVertices`... Where the code reads vertices as RwV3d the SDK member is indexed directly (the
  RwV3d*/RwRGBA* casts of the old f32*/u32* members are gone). Two spots keep a view: the 14 `colors = (u32 *)...->preLitLum` sites write packed
  colour words into the RwRGBA array (retail stores words; the RwRGBA struct copy does not compile to the same code, matching-levers RwRGBA
  notes), and k_sceneDraw's `(KWindowQuad *)...->verts` quad views. GeometryCloneBlock and FUN_00324160 copy RpTriangle::vertIndex[] through
  RpTriangle pointers; mdlEffectSetAllColors writes RpMaterial::color; the local mirrors MdlEffectTriangle/GeometryData/GeometryModel/MaterialList,
  EffGeometryTriangle/Atomic/Material are deleted. Different-name mirrors elsewhere (k_vpad.c's RuntimeQuadRender RpGeometryLock/Unlock,
  k_draw.c's void* versions) are untouched.

## Notes (an earlier batch -> next prototype-unification contributor)
, <worktree> for baseline verifies. Goal unchanged: one real prototype and one name per
function address, owner headers, status-identical changes (no function's status or nd moves); declarations, includes and call-expression typing
only, never a live owner's function bodies. Project rulings that still apply: no u64/s64 (decompiler-width) parameters; no per-call alias spellings or
`func_` alias to dodge a prototype; a documented old-style split needs measured evidence in its comment (nd, caller site); a shared caller-view
header that contradicts an owner definition names the owner and one retail call-site address; literal-pool floats are literals, not externs.

### State (measured at 6b1067c80 + k_sceneDraw comment)
- Prototype census (`python build/p4_conf.py`): first-party addresses with conflicting declarations 1,508 / 3,911 declaration sites (round start
  2,180 / 5,828). Candidates the driver can try: 1,350 addresses (695 with >= 2 conflicting units), 116 already deferred. `config/protos_lint_baseline.json`
  is 51 units / 260 calls (was 355). `config/name_dupes_allowlist.txt` 115 lines (was 128), vendor lines about 25 of them.
- Landed this round (all status-identical, full verify each): ~700 ownerless/conflict-family prototype commits, the launder (37 -> 0, gate), pun (116 -> 0,
  gate), pragma-scope (gate), case-twin (gate) and goto-allowlist (one site per entry) tooling, the SDK mirror folds, 14 allowlist lines removed.
- Gates and the full command: `build/p4_gates.sh BASE_REPORT` (BASE = `tools/verify_par.py -j 2 --json build/p4_headN.json` of the checked-out
  p3fes-complete in protos-head: `git checkout -q --detach p3fes-complete && python configure.py`, copy `tools/verify_par.py` in, run, `git checkout -- tools/verify_par.py`).
  It runs the full verify and `report_cmp` (0 differences), `plausibility_audit.py --gate --callcast --unions --puns --launder --pragmas`, `configure.py` + full
  `ninja` (verify compiles with -DNON_MATCHING: only ninja catches header conflicts in matched units), reloc/literals/defuse, `name_audit --gate`,
  `name_dupes --prune-stale` + `--gate`, `protos_lint --gate` (then `--write-baseline` to ratchet), `link_report` (26 demotions). Header changes need a FULL verify
  of every includer before commit (one gate was broken by verifying a single unit). Never `git stash`; never `sed -i` on CRLF files (it strips the CRs: use `build/p3lib.py`
  `edit`/`load`/`store`); never run two full verifies in one worktree; at most 2 parallel compiles; background jobs die on restart; a dry run killed by a tool timeout

### Tools (all committed; scratch ones are force-added under build/)
- `tools/auto_unify.py` (driver): `--batch 10 --jobs 2` (bisecting batches; a failing family is DEFERred into `build/proto_deferred.json` with its reason; touch `build/stop` to end a
  run between batches), `--addr A B ...` (restrict), `--min-units N`, `--keep FILE ...` (files whose declarations stay), `--ownerless` / `--implicit` / default (conflict
  families), `--retry` (forget deferrals whose reason starts with `compile`), `--keep-failed`. Before a run: `cp build/verify.json build/state_base.json; cp build/verify.json build/p4_base_cur.json;
- `build/p4_free.py N` writes `build/p4_free_addrs.txt`: candidate addresses with >= N conflicting units outside the keep list (`build/p4_keep3.txt`) and outside vendor dirs;
  run the driver with `--addr $(cat build/p4_free_addrs.txt | tr '\n' ' ') --keep $(cat build/p4_keep3.txt | tr '\n' ' ')`. Pitfall: a keep list written on Windows with CRs silently keeps nothing (write LF).
- `build/p4h.py`: `attempt(file, [(old, new), ...], units=[...])` applies exact edits, verifies the units against `build/p4_base_cur.json`, reverts (git checkout of that file: commit first!) on any
  difference; `diffs(units)`, `revert`, `demote`. `build/p4_fn.py NAME_OR_ADDR` lists every declaration/definition of a function; `build/p4_callsites.py`, `build/p4_rd.py` read retail;
  `build/p4_hdrcheck.py HEADER` lists prototypes contradicting their definitions; `build/p4_alrm.py "file legacy"` removes allowlist lines; `build/p4_sdkmig.py UNIT` renames mirror members from compile errors.
- Gates added by this batch: `plausibility_audit.py --puns/--launder/--pragmas` (+ `config/pun_allowlist.txt`, `launder_allowlist.txt`, `pragma_scope_allowlist.txt`, goto exceptions in `config/goto_allowlist.txt`),
  `name_dupes.py --case-twins/--fold-case`, `tools/pragma_scope.py`, `tools/pragma_lab.py` (model vs compiler). All documented in CONTRIBUTING.md / AGENTS.md.

### --keep list (live owners,): `build/p4_keep3.txt` (57 files)
Do not touch declarations/bodies in these without the owner: batch-1 btlFormation.c, btlVoice.c, sfl_card.c, k_encount.c, mt_evtMisc.c, bpo_main.c, k_fldFilter.c, bpe_main.c; batch-1 mt_sceneFunc.c, k_shadow.c, itfMesManager.c, h_sndcom.c,
eff_afpack.c, btlAction.c, datCalendar.c, mt_evtMessage.c, br_root.c, mt_evtMain.c, mt_evtMenu.c, k_fldFrame.c, k_spipe.c, op_root.c, uttmx.c; other the btl* battle files, mdlFile.c, k_fldrc.c; batch-1 mdlManager.c, op_wait.c, k_unit.c, k_clump.c,
k_sceneDraw.c; plus Camp/Fcl/br_*/brp_*/bpp_panel/datCalc/g_data batches whose owners changed . keep3 predates the last owner list: regenerate it from the owners above before a run.

### Remaining conflict families (what blocks them)
- datCalc/skill-id families (batch-1's pass is done; remaining `datCalcGetLevel/Hp/MaxHp/MaxSp` in datScript.c are an APPROVED old-style split: with datCalc.h's canonical prototypes exactly one function moves,
  FUN_0030fdf0 MATCH -> MISMATCH nd 3412; the comment in datScript.c has the evidence). Do not retry.
- The btl* units carry hundreds of `extern u64 func_xxxxxxxx;` Ghidra K&R externs (btlSupport 56, btlFormation 56, btlEfficacy 49, btlVoice 34, btlEffect 33, btlTarget 18, btlCamera 13): any prototype the driver puts in
  a header they include collides with them. Lifting --keep for the declaration lines of those files (project-approved for btlFormation/btlVoice/btlCamera/btlTarget in the last round) unlocked ~45 families; the rest need typed locals
  at the call sites. `build/proto_deferred.json` has 154 entries (status 74, lint 25, compile 25): look at the reason text before retrying, they were measured.
- Allowlist (115): vendor units (rw/cri/sce/libcdvd/libc: ~25, leave), Camp/Fcl/Yajima batch lines, plus gc_model.c (PscLight is RxObjSpace3DVertex under other field names: 18 casts or a header-wide rename),
  eff_afpack.c (RuntimeRenderMaterial vs RpMaterial layout), nmCmdList/frFontRaster/frTagTable (Ghidra-form bodies with (u32) address arithmetic around memcpy/printf), br_data.c (arity).
- protos_lint (260): per unit in `config/protos_lint_baseline.json`; `python tools/protos_lint.py UNIT --list` shows the call sites; the implicit-prototype run (`auto_unify --implicit`) landed 45, 119 candidates remain (most
  in --keep files).

### Different-name SDK mirror leads (nothing folded yet)
`tools/c_layout.py` cannot lay out the SDK structs (RwObject/RwSLLink dependencies), so same-layout-different-name mirrors need a compiler probe (sizeof/offsetof of the SDK type vs the first-party struct).
Leads: `src/Kosaka/k_vpad.c` declares `RpGeometryLock/Unlock` over its own `RuntimeQuadRender` (+ RuntimeWork/FieldRuntime* node structs that overlay RpAtomic/RpGeometry/RwFrame spans), `src/Kosaka/k_draw.c` declares t
with `void*`;
`PscLight` (sfl_dataTwinTypes.h) is an RxObjSpace3DVertex (x/y/z, RGBA, normal, u, v: 0x24 bytes); `EffMeshColor` was retired into RwRGBA earlier; `KWindowQuad` is four RwV3d. The folded ones are in the "Case-twin names and SDK mirrors" section above.
Shared SDK headers for the next fold: `include/rw/rpworldTypes.h` and `include/rw/rpcollisTypes.h` (include/rw/world/*.h cannot be included).

