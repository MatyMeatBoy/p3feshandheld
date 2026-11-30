# Prototype unification 3

Batch goal as in `prototype-unification-1.md` / `prototype-unification-2.md`: one name and one truthful prototype per function, every function's status and nd
unchanged. Every change below was verified against a full verify of the head it started from (`tools/report_cmp.py`).

## Batch 1: the render-state setter units, `func_0021cce0`, `func_0010c1a0`

### The RW device pointers (0x00960090 setRenderState, 0x00960094 getRenderState, 0x0096009c fpIm2DRenderTriangle, 0x00960088 zBufferNear)

`rwGlobals` is at 0x00960070 and `RwDevice` sits at +0x10, so the old absolute names are fields of the real device:
`D_00960090` = `rwGlobals.device.setRenderState`, `D_00960094` = `.getRenderState`, `D_0096009C` = `.fpIm2DRenderTriangle`, `D_00960088` = `.zBufferNear`.
The idiom the matched units use (and the moved ones now use): a local `RwRenderStateSetFunc* setState = &rwGlobals.device.setRenderState;`
and `(*setState)(rwRENDERSTATE..., (void*)value)` (the slot is reloaded per call exactly like the retail `lw`/`jalr` pairs), a local
`RwIm2DRenderTriangleFunction*` for the quad renderer with `RwIm2DVertex*` quads, and `RwRenderStateSet(state, value)` / `RwRenderStateGet` for a
single call. State numbers became the enum (`rwRENDERSTATEZWRITEENABLE` = 8, `ZTESTENABLE` = 6, `TEXTUREFILTER` = 9, `CULLMODE` = 20, `TEXTURERASTER` = 1,
`FOGENABLE` = 14), values `rwFILTERLINEAR`/`rwCULLMODECULLBACK` where the number is an enum value.

Moved onto the real types (each status and nd identical): `op_logo`, `sfl_ground`, `bpe_main`, `bpm_main`, `gc_model`, `bi_main`, `op_menu`, `bai_main`, `baus_main`,
`bpd_main`, `bp_select`, `ed_sr`, `br_lvpnl`, `br_root`, `bp_rush`, `bpp_panel` (the `(f32*)D_00960090 - 2` read is `&rwGlobals.device.zBufferNear`),
`k_sceneDraw` (an `if (D_00960090 != NULL)` on an array name folded to true; the typed form drops it), `sfl_count`, `bp_dialog`.
Dead declarations and macro stubs dropped: `sfl_script`, `sfl_cursor`, `frTagTable`, `_h_camp_comu`, `uttmx`/`h_cutin`, `y_stparts`, `y_misc`, the four Fcl parts,
`brp_persona`, `brp_root`, `br_res`, `op_wait`.

Two measured wins:
- **`func_002095a0` (BAUS row draw) is now MATCH** (was nd 577): its residual note said the real render-state hook changed the hook-address materialisation. The private
  `(BpSetRenderState*)&D_00960090` typedef was the cause, the real `RwRenderStateSetFunc*` reproduces retail. The NONMATCHING marker and the `#ifdef`/`INCLUDE_ASM` guard are gone.
- `bi_main` `func_00241910` (still NONMATCHING) nd 1613 -> 1338 for the same reason.

Left on their own text, and why:
- `k_sequence.c` / `k_fldrc.c`: `(*DAT_00960090)(0x0e)` with one argument (the second argument register still holds the `1` of the previous call); not touched.
- the raw Ghidra dumps `src/rw/*.c` and `src/sce/mc.c` (an nd would move by renaming inside a NONMATCHING dump, see an earlier batch).
- the 0x9c triangle renderer where the quad record is a first-party mirror, not a vertex array: `op_menu` (`OpMenuSprite`), `bp_select` (`u32* work + 4`), `sfl_ground`
  (`SflGroundQuad`), `bpe_main` (dead `sflGroundDraw`), `bai_main` (`BaiEffectSlot`), `bi_main` (`(u8*)base + 0x100` cursors), `sfl_count` (`work + i * 0x40 + 4`),
  `sfl_psel`/`sfl_psel2`/`sfl_card` (`u32*` quads). They keep a private `u32[]`/`code` declaration for 0x9c; the fix is the record type (`RwIm2DVertex[4]`, or
  `BcmPanelSlot`, which is `pack(4)` for the 16-byte vertex alignment), not a prototype. Where a record is the real thing it moved: `BpmGlyph`, `BrLvpnlWork::vertices`,
  `BrRootWork::drawQuad`, `BpRushWork` (`BpRushQuad` is `BcmPanelSlot`), `OpLogoWork::render`.
- the rest of the `D_00960088` (zBufferNear) family: ~20 units still declare it as `f32`/`u32`/`char[]` (`h_dbprt`, `h_permixefc`, `datCalendar`, `mt_evtMisc`, `sfl_psel`,
  `sfl_psel2`, `sfl_ground`, `itfMesManager`, ...). Census item.

### `func_0021cce0` -> `RwRaster*` (bp_tex raster getter)

`BpTexTexture::rasters` is `RwRaster**` (was `u32*`), `func_0021cce0` returns `RwRaster*`, and the consumers take it: `btlEffect` (`func_002bc9c0`'s last parameter is a
`const RwRaster*`), `bp_select`, `op_title`, `bcm_panel` (the `u32 texture` locals), `baus_main` (`func_00209c00` returns `RwRaster*` too), `op_menu`, `bpm_main`, `bpd_main`,
`bpo_main`, `bp_dialog`, `bp_rush`, `bi_main`, `op_wait`. The BrRes handle tables followed: `BrRes::texture/icon/panel` are `void*`, `raster` is `RwRaster*`, and
`brRes00233d70/00233df0/00234570/002345d0/00234630` return the pointers (`br_res`, `br_panel`, `br_lvpnl`, `brp_param` lost their `u32` handle locals and their private
`func_0021cca0/d3b0/e380` declarations in favour of `bp_tex.h`). `bp_rush` also calls `bsRootGetRushRaster` (0x00267390, `bs_root.h`) instead of the K&R `FUN_00267390`.
Still on their own `u32` handle chain: `sfl_psel`, `sfl_psel2` (the sprite handle is `sflResGetPersonaChangeSprite`, a `u32` field of `SflResourceManager`), `sfl_card`
(private `BpTexTexture` copy); their `(void*)raster` casts predate this batch and go with the sflRes handle fields (item 4).

### `func_0010c1a0` (SFD/parser constructor) now has its 12 parameters

`struct HSfdAsyncEntry* func_0010c1a0(s32 kind, const char* name, const char* path, s32 requestFlags, void* source, void* buffer, s32 byteCount, const char* cacheName,
void* result2, void* result3, const char* file, s32 line)` in `include/h_sfd_async.h`; the definition in `h_sfdply.c` takes the same list (the callee reads neither `file` nor
`line`). Retail evidence (k_fldrc.c `001B2C88`-`001B2CC8`): eight register arguments, then four `sd` stack slots: `result2`, `result3` (NULL), the source file
literal, the line. Callers moved: `h_camp` (+ `_h_camp_persona`, `_h_camp_comu`), `h_fade`, `h_cutin`/`uttmx`/`h_sndcom`, `h_dbprt`, `mt_evtCustomEvent`
(`EvtCustomMovieTaskWork::stream` is a `struct HSfdAsyncEntry*`, `texture` a `void*`); dead declarations in `datCalendar`, `y_misc`, `y_timeLimit`, `k_sequence` dropped.

The callers genuinely disagree on the argument count, which is why the units look different in retail:
- 12 arguments (file at +0x10, line at +0x18): Camp, fade, cut-in, custom-event, the field task (an earlier batch).
- 10 arguments (file at +0, line at +8): `h_perefect2.c` (25 calls). It keeps its own old-style `extern void* func_0010c1a0(void*, const char*, ...)` and does not include
  `h_sfd_async.h`; a 12-parameter call there would add two stack stores and MISMATCH every caller.
- `h_dbprt` had written an 11-argument approximation (`"h_chrdsp.c"` in the ninth slot); retail's call is the 12-argument one. With the true call the first site is
  byte-identical to retail (fndiff shows the four `sd` stores aligned), but `H_Chrdsp_UpdateWork` (NONMATCHING, 3456-byte window, one retail call site where the source has two)
  goes from nd 2191 to 2335: the old form was one word short and accidentally balanced the other call. Left as the truthful form.

## Measured facts

- `RwIm2DVertex` has 16-byte alignment (`u_long128`): a record embedding it moves every later member unless the offset is already a multiple of 16 or the record uses
  `#pragma pack(4)` (`BcmPanelSlot` does, with the measured reason in its header). `BpmGlyph`, `BrLvpnlWork`, `BrRootWork`, `OpLogoWork` kept their sizes (the
  `sizeof` checks in the headers stayed green).
- `tools/auto_unify.py --group ... --auto-keep` writes its own prototype into the header and restores any unit it cannot compile, including the definition's unit (it
  restored my hand-edited `h_sfdply.c`); killing it mid-run leaves a doubled prototype and a stray include in the header. Check `git diff` of the header after any
  interrupted run, and re-apply the definition edit after it.
- A function with a 12th argument that the callee ignores is invisible to its definition's bytes: the unused `line` parameter changes nothing in `h_sfdply.c`.

## Numbers (tip of this batch, merged with p3fes-complete `9c8133228`)

- Full verify: 7581 first-party MATCH of 8227 (was 7580 at the head), 0 COMPILE_ERROR; against a full verify of `9c8133228` the only differences are
  `func_002095a0` NONMATCHING -> MATCH, `func_00241910` nd 1613 -> 1338, `H_Chrdsp_UpdateWork` nd 2191 -> 2335 (above).
- Gates: plausibility `--gate --callcast --unions` 0 flagged / 0 union findings; `ninja reloc` and `ninja literals` (2439 functions in 208 units, 0 mismatches) and
  `ninja defuse` exit 0; `protos_lint --gate` exit 0 (448 undeclared calls in 70 units, baseline ratcheted: `mt_evtCustomEvent` 14 -> 12, `bp_rush` 2 -> 1);
  `python configure.py && ninja`: loadable image and `SLUS_216.21` SHA-1 both OK; 26 matched functions demoted by the link checks (unchanged).
- Census (first party, addresses with a conflict / conflicting unit-sites): 2587 / 7606 at the head, 2582 / 7574 at the tip.

## Batch 2: itfMes owner types, the bpIFont family, the sflRes sprite handle, K&R/name families

### itfMes owner types (`FrFontLineLayout*`)
`ItfMesLabel/Row/Selection::list` are `FrFontLineLayout*`; `FUN_003b0170` and `FUN_003affd0` (the same fade-or-release body) take and return it; `FUN_003b1300`,
`frFontDrawListMode`, `FUN_003b1360`, `frFontBuildTextSimple`, `FUN_003b2900` (it returned the list through its tail call although declared `void`), `FUN_003a52c0/53b0/5540/5570/56f0/6140`
all carry the pointer. Every call site passes list heads (lines), so `FUN_003b0c20` and `FUN_003b0d70` take `FrFontLineLayout*` (they were typed on a glyph). The two declarations
`itfMesCallees.h` kept (`FUN_003b0170`, `thunk_FUN_003b0e54`) are gone: `itfMesManager.c` includes `frFont.h`. The `ItfMesFontLine`/`ItfMesFontGlyph` mirrors are retired
(`include/itfMesFont.h` deleted): the mirror's `next` (0x24) is `prev`, `newer` is `next`, `tailGlyph` is `lastGlyph`, `head` is `line`, glyph `hidden` is `effect`,
`color` at 0x14 of a line is the `scaleFixed` word; `FrFontLineLayout::glyphHeight` is `s16` (itfMesManager reads it with `lh`). `bp_dialog` holds `FrFontLineLayout*` nodes and
calls `FUN_003a52c0` in its real argument order (the float `scale` is the third parameter); `bsa_main`/`br_hero` follow (`FrFontLineLayout* resource/entries[]`, one cast in `br_hero`'s
flat work array). Twelve other units keep `func_003b0170(u32)` on their own text (their handles are `u32` fields).

### bpIFont family (`00238980`, `00238dc0`, `00239140`)
One prototype each in `Main/Battle/Result/bp_ifont.h`; 19 units dropped their private declarations (several were dead). **`value` is `u32`, not `s32`**: the callers pass `u32` fields and the
`s32` prototype moves the argument materialisation order (`lw $a2` before `addiu $a0`, nd 11-71); the definitions stay MATCH either way. `br_panel` passes an `s32` field and needs the
`s32` form, so it keeps its own declaration (it does not include the header). `func_00238dc0`'s `void*` result in `sfl_psel` was a dead `handle` kept alive by `(void)handle`; gone.

### sflRes persona-change sprite
`SflResourceManager::personaChangeSprite` and `sflResGetPersonaChangeSprite` are `void*` (a bp_tex handle); `sfl_psel`/`sfl_psel2` use `bp_tex.h` (`func_0021cca0/cce0/d3b0/e380`),
`func_002180b0` returns the frame pointer, the `(void*)raster` and `(uintptr_t)` casts are gone. `sfl_card`'s dead private `BpTexTexture` copy is gone.

### Name and K&R families (auto_unify `--addr`, each landed as its own commit, status-identical)
`0017B260` is `func_0017b260(u16 charId)` (definition was `FUN_0017b260(u32 id)` with an `& 0xffff` mask: 84 units conflicted); `btlFindFreeCharResId`, `func_002fac80`, `MT_Scene_Destroy`,
`K_Fldrc_DestroyArchives` definitions became `(void)`; `opTitle002699a0`, `func_00177410`, `func_001d8c60`, `func_001ded40`, `func_001e13c0`, `brPanel002362e0`, `FUN_0025b4f0`, `FUN_0025bbf0`,
`brHero00262790`, `brLvpnlStartEntranceAnimation`, `FUN_00434f70`, `K_Fldrc_DestroyArchives`, `MT_Scene_Destroy` got one prototype in their owner header. Deferred by the driver (reasons
in `build/proto_deferred.json`): `FUN_0016f380/f3e0` (gm_root/op_root hold a `clndCreateTask` task pointer in a `u32` field: owner-type work), `H_Snd_StopBgm` (h_snd.h's other
prototypes conflict with local declarations in op_root), `clndIsDateInRange`, the nmMesWindow/itfMesMng group (btlMain/bp_tut local declarations), `FUN_002d3fe0` (a btlAI struct clash).
`func_0010a4e0` (33 units) was tried with the driver and not landed: `mdlFile.c` calls it with `s16` arguments (MISMATCH nd 35 with the typed form) and h_snd.h pulls other prototypes into
units that declare them differently; the caller disagreement is the approved split (owner typed, the `s16`/`s8` callers old-style) and needs h_snd.h's `func_0010a370`/`H_Snd_PlayBgm` set fixed first.

### Numbers (batch 2 tip `a00de443c` + this note, merged with p3fes-complete `9f072560a`)
- Full verify: 7624 first-party MATCH of 8227 (same as the head), 0 COMPILE_ERROR, **0 differences against a full verify of `9f072560a`** (status and nd identical).
- Gates: plausibility `--gate --callcast --unions` 0 flagged / 0 union findings; `ninja reloc`, `literals` (2451 functions in 208 units, 0 mismatches), `defuse` exit 0; `protos_lint --gate`
  exit 0 (442 undeclared calls in 70 units, baseline ratcheted: `btlMain` 8 -> 7, `itfMesManager` 16 -> 11); `ninja`: loadable image and `SLUS_216.21` SHA-1 OK; 26 link demotions (unchanged).
- Census (first party, addresses with a conflict / conflicting unit-sites): 2595 / 7614 at the head, 2566 / 7348 at the tip.
- Largest remaining families: `func_0010a4e0` (33), `datPersonaGetRow` (33, `u16` argument narrowing and `u32`/`void*` result spellings), `kwlnTaskExists` (29), `kwlnTaskCreateWithAutoPriority` (27),
  `K_Field_Get` (27), `scrGetUnkF0` (22), `MT_Scene_GetRes` (20), `H_Fade_FadeOut` (20): mostly task/handle-in-`u32` callers whose return sign or width moves branch codegen.

## Batch 3: the kwlnTask family, H_Fade, and the name/K&R sweep (auto_unify)

- **kwlnTask family** (`kwlnTaskExists`, `kwlnTaskCreate`, `kwlnTaskCreateWithAutoPriority`, `kwlnTaskInitEx`, `kwlnTaskAddChild`, `kwlnTaskGetWorkData`): one prototype each in `kwlnTask.h`
  (driver group run: 158 units verified, no status or nd moved); ten units keep their own declarations because their callers disagree (`btlAICommand`, `mt_evtMain`, `mt_misc`, `eff_afpack`,
  `k_unit`, `brp_seq`, `op_root`, `mt_sceneFunc`, `fmGslCont`, `mt_evtPMFileReader`).
- **H_Fade** (`H_Fade_FadeOut`, `H_Fade_SetType`, `H_Fade_FadeIn`): landed only as a group (each alone fails on the other two's local declarations): one prototype each in `h_fade.h`, 44 units.
- **Name/K&R sweep**: every first-party address whose conflict is only spelling (`FUN_`/`func_`/real name) or K&R `` against a prototype, with at least three conflicting units and a MATCH
  definition, was run through `tools/auto_unify.py --addr` (one commit per function, driver-verified): 78 of 87 candidates landed (e.g. `bpTex*`, `btlUnitCreateModelPacket`, `MT_Scene_*`, the
  `sflScriptQueue*` commands, `btlAICommandSideIdQuery*`, `FUN_00287510`). The driver's commit messages name each function and owner header.
- Not landing with the driver (owner types, not prototypes): `K_Field_Get` (callers index the returned pointer as `u8[]` in `k_unit`; `mt_scene` callers of the same header disagree: FUN_003b58c0/3b5980
  MISMATCH), `scrGetUnkF0` (btlAI/btlTarget/y_misc hold the result in three different struct pointer types), `MT_Scene_GetRes` (mt_evtMain `FUN_00364e40`/`FUN_003650c0` MISMATCH nd 220-362 with the typed
  parameter), `datCalcIsDead` (`func_002ce4e0`/`func_002cfa40` MISMATCH), `mdlDestroy` (btlEffect/mdlEffect pass `*(int*)&node->model`), `scrCreateTaskFromHeader`, `datGetPhysicalCondition`.
- Merge note: p3fes-complete's `campTaskCreate` (a second name for 0x00194b20 declared locally in `_h_camp_comu.c`) lost its declaration to the kwlnTask unification in the merge; the call is
  `kwlnTaskCreate` now. `config/symbols_recovered.txt` still lists `campTaskCreate = 0x00194b20` (no user left).

### Numbers (batch 3 tip + this note, merged with p3fes-complete `330807b36`)
- Full verify: 7640 first-party MATCH of 8227, 0 COMPILE_ERROR; 0 differences against a full verify of `da52aba67` (everything except `btlEffect.c`, which did not compile there: the
  batch fixed it in `330807b36`) and 0 differences for `btlEffect.c` against its verify at `330807b36`.
- Gates: plausibility `--gate --callcast --unions` 0 flagged / 0 union findings; `ninja reloc`, `literals` (2462 functions in 208 units, 0 mismatches), `defuse` exit 0; `protos_lint --gate` exit 0
  (440 undeclared calls in 70 units, baseline ratcheted: `itfMesManager` 11 -> 10, `uttmx` 2 -> 1); `ninja`: loadable image and `SLUS_216.21` SHA-1 OK; 26 link demotions (unchanged).
- Census: 2570 / 7360 at the head, 2489 / 6955 at the tip.

## Batch 4: FUN_003b2cb0, the (void) definitions, the dead typed-alias sweep, the driver sweep

- **`FUN_003b2cb0`** (font text draw): one prototype, `int FUN_003b2cb0(s32 x, s32 y, f32 scale, u32 color, u32 character, u32 fontId, const char* text, u32 flags, u32 unused)`, in
  `include/fr_font_internal.h` (`frFont.h` includes it); `FUN_003b0970`'s `text` is `const u8*` (it reads unsigned bytes and calls `strlen((const char*)text)`). Thirteen units dropped their declarations and
  typed aliases. The Fcl `font` argument that looked like a separate `s8` prototype is the caller's `s8` variable narrowing to the `u32` parameter at the call site (`dsll32/dsra32`); the Fcl units need the
  canonical header included (a call with no declaration in scope is implicit and moves the ninth argument to the stack). Float-first call spellings (`depth, x, y, ...`) in datCalendar, h_permixefc,
  nmCmdList, k_event became the real order `(x, y, scale, ...)`. an earlier batch's `FUN_00156F80` improves NONMATCHING nd 104 -> 82 with the canonical prototype.
- **97 zero-argument K&R `` definitions** (25 files, plus the same-file forward declarations and five header declarations) are `(void)`: the definition-vs-header "knr" conflicts are gone.
  Moving the definitions first exposed the callers' own K&R declarations as conflicts (the census sites went up before the driver sweep took them down).
- **Dead typed-alias declarations**: 449 TU-local externs with `_typed/_y2/_u64/_u32/_s16/_ptr/_abs/...` suffixes (61 units; all of y_timeLimit's Yajima sprite API aliases were dead), ~100 more in the
  Fcl files (non-extern prototypes), 150 dead `#pragma alias` lines and 28 dead zBufferNear declarations; every one re-verified status- and nd-identical (4000+ functions per sweep). The remaining
  `#pragma alias` lines are live aliases in `fclShop.c` (~50), `libc_core.c`, `cri_adx.c`: Fcl is an earlier batch's file, the rest vendor.
- **zBufferNear readers** (`D_00960088`) in sfl_psel, sfl_ground, op_wait, br_res, bp_ifont, itfMesManager now read `RwIm2DGetNearScreenZ` / `&rwGlobals.device.zBufferNear`; `datCalendar` keeps its absolute read (the
  typed read moves `func_001875f0` nd 1010 -> 1011).
- **Driver sweep**: every spelling-only / K&R-only conflict with two or more units and a MATCH definition went through `tools/auto_unify.py --addr` (one commit per function): about 130 more landed.
  The families that do not land (owner types or measured caller disagreement): `datPersonaGetRow` (the callee masks `& 0xffff` itself and takes a full-width argument; u16 callers need the u16 prototype at the call site, the
  `u16` definition mismatches nd 51; the result is the persona *name* string, the callers hold it as `u32`/`void*`), `func_0010a4e0`, `scrGetUnkF0`, `MT_Scene_GetRes`, `mdlDestroy`, `K_Field_Get`, `datCalcIsDead`.
- Merge notes: `mdlEffect.h`'s `FUN_00324310` takes `struct EffMultipartBlock*` (the batch typed the definition after the driver had written the `int` prototype); `y_timeLimit.c`'s TU-local extern
  block was removed by the batch, kept theirs.

### Numbers (batch 4 tip + this note, merged with p3fes-complete `a0d3fa751`)
- Full verify: 7664 first-party MATCH of 8227 (same as the head), 0 COMPILE_ERROR; one difference against a full verify of `a0d3fa751`: `FUN_00156F80` NONMATCHING nd 104 -> 82.
- Gates: plausibility `--gate --callcast --unions` 0 flagged / 0 union findings; `ninja reloc`, `literals` (2479 functions in 208 units, 0 mismatches), `defuse` exit 0; `name_audit --gate` clean; `protos_lint --gate` exit 0 (426
  undeclared calls in 69 units, baseline ratcheted); `ninja`: loadable image and `SLUS_216.21` SHA-1 OK; 26 link demotions (unchanged).
- Census: 2353 addresses / 6745 conflicting unit-sites (2489 / 6955 at the batch 3 tip, 2570 / 7360 at the batch 3 head).

## Batch 5: the script owner pointer, bp_root, the second driver sweep

- **Script owner pointer** (`0035f160`, `0035c1a0`): `ScrData::userData` (was `unk_f0`) is the owner object the script task works on; `scrGetUnkF0` returns `void*`, `func_0035c1a0(KwlnTask*, void*)` sets it.
  About 130 getter calls and 13 setter calls take real pointers (no `(s32)`/`(u32)` casts); the local declarations (btlAICommand, btlAIScript, k_command, y_misc's `YScrUnk*` view, k_encount, k_fldCamera,
  k_battle, k_support, btlEffect, btlBoss, btlFormation) are gone. `btlBossElizabeth` `FUN_002fd2e0` is MATCH (was nd 8: its residual was the integer form of the setter argument); `k_support`
  `func_001d9860` NONMATCHING 1160 -> 1164. **Incident**: the driver's group run for this family died with FATAL and left six units on their old text; an intermediate commit (38c1535d4) was merged
  before the hand fixes (e2be812f4) and broke eight units until the fixed tip. Rule from here: after any driver run that prints FATAL, hand-fix every kept unit (`unify_harvest.py` the kept list), verify, and only then
  report; merge the latest p3fes-complete and run the full verify on the merged tip before every report.
- **bp_root**: 35 zero-argument K&R definitions that the batch merge had reintroduced are `(void)` again; the 69 spelling/K&R-only families with two or more units went through the driver a second time (42 more landed).
- Not landing, owner-type or measured caller disagreement: `MT_Scene_GetRes` (mt_evtMain's callers pass `u32` without the `u16` narrowing), `mdlDestroy` (callers hold the model in `u32`/`u64`), `datPersonaGetRow`, the h_snd.h
  set (`func_0010a4e0`, `func_0010a370`, `H_Snd_PlayBgm`: units that include h_snd.h declare the same functions with `void`/`s32` forms and need the old-style split), `datCalcIsDead`, `scrCreateTaskFromHeader`.

## Batch 7: first-party `#pragma alias` lines, the allocator callbacks

- **`#pragma alias`**: every first-party alias is gone except the Camp unity's per-slice `#define FUN_x FUN_x_skill` renames and the libc/libcdvd/cri vendor files. 60 more dead alias declarations (the `_i/_fcl/_p/_3/_alt/_f32`
  spellings in the Fcl files), the 12 float-table `_abs` aliases and macros of fclShop, `FUN_003f39a0_u32ret` (an `INCLUDE_ASM` stub named after its alias: it is `FUN_003f39a0` now), the self aliases
  (`FUN_0040e3f0_y2`, `func_0021c3f0`, `func_0021cca0`), `DAT_008717f4_y2`, `DAT_0095c100_y2`, and `DAT_007ce3d0_y2` -> `DAT_007ce3d0` in brp_param. Each status- and nd-identical.
- **Allocator callbacks (0x00960178 alloc, 0x0096017c free, 0x00960184 calloc)** are `rwGlobals.memFuncs.RwMalloc/RwFree/RwCalloc`: 110 dead declarations in 58 units and about 85 call sites in 36 units
  (`DAT_/D_/jtbl_` spellings, `(*(void* (**)(...))0x009601xx)` literal forms, `HMemFuncs DAT_00960178[0].alloc/free`) now use the SDK macros, with `rwMEMHINTDUR_GLOBAL` for 0x40000; `include/Kernel/h_memFuncs.h` is
  retired. The pointer-to-slot idiom (`allocator = &rwGlobals.memFuncs.RwCalloc; (*allocator)(...)`, as for the render-state setter) stays where the retail code keeps the slot address in a register
  (`h_cdvd`, `g_data_2`, `sfl_res` shutdown: a direct `RwFree` there moves nd 315). Handles held in integers became pointers where the owner is local: `BtlVoicePlayback::buffer/idBuffer`, btlCamera's
  `heap`, comuTimerSequence's `work`. The k_vpad `RwFree(ptr, request)` calls drop the dead second argument (it is already in `a1`).

### Numbers (batch 7 tip + this note, merged with p3fes-complete `b0b58c043`)
- Full verify: 7681 first-party MATCH of 8227 (same as the head), 0 COMPILE_ERROR, 0 differences against a full verify of `b0b58c043`.
- Gates: plausibility `--gate --callcast --unions` 0/0; `ninja`: image and `SLUS_216.21` SHA-1 OK; `reloc`, `literals`, `defuse` exit 0; `name_audit --gate` clean; `protos_lint --gate` exit 0 (422 calls in 69 units).
- Census 2292 addresses / 6494 unit-sites (function families only; the allocator globals are data names the census does not track).

## Batch 8: stale optimisation pragmas, k_fldCamera/FUN_003952b0 prototypes

### b210 pragma semantics (measured with tiny probes, `build/pz/t*.c` style: one loop function repeated under each sequence)
- Each optimisation knob has a **stack of its previous values**. `on`, `off` and `optimization_level N` push the old value; `reset` pops it
  (empty stack: the default). So `on` ... `off` ... `reset` leaves `on` in force, and a `reset` without an opener re-exposes whatever an
  earlier `on`/`off` pair left on the stack.
- `#pragma push` / `pop` save and restore the knob **values only**; the stacks are global and not restored. A `reset` after a `pop` can
  therefore still pop an entry pushed inside the push/pop.
- Defaults at -O2: `opt_loop_invariants off`, `opt_lifetimes off`, `opt_propagation on`, `opt_common_subs on`, `opt_dead_assignments on`,
  `schedule off`. `tools/pragma_leaks.py` now models this and `tools/pragma_sim.py` prints the effective per-function state
  (`--cmp OLD NEW` for state differences, `--origins OLD NEW` for functions whose state now comes from a different pragma line).
- Pitfall: a pragma edit can keep every function's state equal and still turn an explicit per-function region into a leak of its
  neighbour's pragma (delete the closer of one function and the opener of the next). `--origins` shows it; verify alone does not.

### What changed (about 70 commits, every one status- and nd-identical unless noted)
- Leaks that ran into functions that never needed them: btlFormation (leftover `opt_lifetimes on` over a stub's removed body; `opt_propagation off`
  over seven functions, now only btlFormationPlaceStep), fclShopMisc, h_perefect2 (52-line graveyard of `on`/`off`/`optimization_level` pairs
  and the `on` that ran over eleven functions), y_timeLimit, uttmx (graveyard + stray reset/off/reset), datPersona (`on` re-exposed by a stray
  pop: func_00175820 now has its own measured `on`), g_data_2 (an `on` that ran over 16 functions), btlVoice, h_permixefc, bpe_main
  (stray `reset`s that re-exposed stale states).
- File-wide or multi-function regions narrowed to the functions that need them (each with a `/* measured: */` note):
  btlCamera 103 -> 2, g_data 39 -> 1 (+ 12 -> 1, 5 -> 3, and two removed), btlOrder 14 -> 2, h_fade 13 -> 5, mt_sceneFunc 58 -> 1,
  btlEffect, datCalc (3 -> 1, one removed), datPersona (7 -> 6, 3 -> 2), gc_model, bp_list (`tailcall on` over three functions that do not need
  it), fclShopBGManager (13 NONMATCHING functions under `opt_common_subs off` that did not need it), sfl_cursor.
  **Payoff:** func_0016dfb0 (g_data, NONMATCHING) nd 122 -> 68 once the stale `opt_propagation off` region is gone; the other functions
  in those regions are unchanged.
- 45 files lost 400+ pragma lines that wrapped only INCLUDE_ASM stubs (`tools`-free: `build/p3_stubwrap.py`, model-checked against the
  per-function state and origin of every C function in the file, then verified).
- Not touched (owners): Camp, y_misc, y_stparts, mdlEffect, btlAction, mt_evtMain, k_event, bsa_main, bcm_panel; their per-file lists were
 . br_root: the removal of an `opt_propagation off` region (commit 57d1a0523) turned out to be load-bearing for
  func_001f1c90 after the base it was verified against; batch-1 owns that function. **Rule: re-verify a pragma removal against the
  latest p3fes-complete, and turn a region that a matched function depends on into that function's own push/pop with a measured note.**

### Prototypes
- `FldCameraRuntimeCmr` (the 0x60-byte runtime camera record) lives in k_fldCamera.h; `func_001d68e0`/`func_001d69e0` take it instead of
  `CmrFile*`; k_event.h's duplicate `FldEventCameraState` is retired and k_event.c's local declarations are gone.
- `FUN_003952b0` is `s32 FUN_003952b0(s32 handle, s32 id)` (both ignored, returns 0) in the new include/Event/mt_misc.h. `id` is `s32`, not
  `s16`: an `s16` parameter narrows the argument at the call and moves FUN_00363030 from nd 91 to 99.

## Batch 9: RuntimeTask mirrors, owner-type families

- `RuntimeTask` (a local mirror of `KwlnTask` with a typed `workData`) is gone from k_vpad, eff_afpack and br_root: update callbacks are `KwlnTaskUpdateFunc` (`void*`, `KWLNTASK_CONTINUE`/`STOP`), destroy callbacks lost an ignored `request` parameter,
  the `(void*)` function-pointer casts and the `kwlnTaskCreateWithAutoPriority` self-cast macro went with them; the nine runtime-task callbacks are declared once in br_root.h, `func_001ef500` once in eff_afpack.h
  (`KwlnTask* func_001ef500(KwlnTask*)`), and eff_afpack calls the canonical kwlnTaskCreateWithAutoPriority/InitEx/AddChild.
- `scrCreateTaskFromHeader`: one prototype (15 old spellings gone); `MtSceneData::unk_b4` is the `ScrHeader* scriptHeader` (the old "combo counter" guess was wrong).
- `datCalcIsDead` returns `s32` (a 0/1 value). `u32` made the callers' `s64 excluded` locals zero-extend (`dsll32/dsrl32`), `s64` locals of an `s32` result sign-extend (`dsll32/dsra32`); retail has neither, so those
  locals are `s32` (the extension is what made btlAICommand's func_002ce4e0/func_002cfa40 MISMATCH under every other spelling). **btlActionUpdateStateRoundUp NONMATCHING nd 4 -> MATCH.**
- `mdlDestroy` returns `void` everywhere; the callers' u32/u64/K&R spellings are gone. **FUN_003628f0 (nd 26) and FUN_00363030 (nd 91) in mt_evtMain -> MATCH.** `BtlEffectNode::model` is `Model*`.
- `datPersonaGetRow` indexes the persona *name* table (0x11-byte rows): it returns `const char*` (`iGpffffb7f4` is `const char*`). The caller side is still open: the 33 units narrow the id differently (`u16` prototypes that make
  the caller `andi` before the call; retail's callee masks itself) and hold the result in `u32`/`void*`; the driver run needs per-unit `(u16)` narrowing or kept old-style declarations.
- Open: `MT_Scene_GetRes` (mt_evtMain's FUN_00364e40/FUN_003650c0 move argument registers with the typed result; mt_sceneFunc calls it with no arguments; mt_misc declares an unrelated `MT_Scene_WrapAngles(float*)` too), `func_0010a4e0` and the
  h_snd.h set (narrowing `s16`/`s8` prototypes in mdlFile, h_cutin, k_support), the Fcl units' `void FUN_003174e0(u32)`, and the func_003b0170/003b0d70 handle fields. All of them also carry alias spellings that a work branch's rename batch
  retires, so they wait for that tip.
- tools: `tools/pragma_audit.py` (`stubwrap`, `narrow`) is the committed form of the batch-8 scripts.

## Batch 10: families left for the rename, the allowlist

- Merged the rename batch (an earlier batch). `datPersonaGetRow`: 25 units on `const char* datPersonaGetRow(s32)`; three keep a measured u16-narrowing declaration (`func_00173220(u16)` in btlEffect.h/bpe_main, `u32 datPersonaGetRow(u16)` in
  scrComuCommand, whose datPersona.h view moves two other functions). `sfl_psel`'s panel font handle is `FrFontLineLayout*` and calls the canonical `FUN_003b0970`/`FUN_003b0d70` (`(s8)group` as the other callers do).
- `MT_Scene_GetRes`: every `FUN_003b5d10` call now goes through the header, except `evtCustomEventReleaseRes` (one explicit K&R `FUN_003b5d10`: the `(u16)` narrowing is shared by the lookup and by `FUN_003b7090`, a u16-parameter call
  narrows at each call: nd 4). `FUN_003b9550`/`FUN_003bb010` take the u16 id their other callers pass; mt_evtMain's model-resource handlers keep the id in a `u16` local (retail's argument register).
- an earlier batch's datCalc transition: `datCalcAnalyze.h` is folded into `datCalc.h`; `FUN_003082f0/00308bb0/0030bb40/00300e90/0030b130` have one prototype each. btlAICommand and btlEffect keep a documented `func_003082f0(DatUnit*, u16)`
  (retail narrows the id with `andi` at each call; the canonical definition takes `u32` and masks itself).
- `scrClearTextBox` (0x0010a4e0, the sound-play wrapper; the name is an earlier batch's) has one prototype in h_snd.h in 20 units; mdlFile and k_support keep their `s16` forms.
- gMtScene: the `PTR_DAT_007cd540` `u32*/s32*/u8*` views in k_support, k_unit, k_vpad, k_fldCamera, k_fldrc, k_data became `gMtScene->fldMajorId/fldMinorId/resManager/unk_14`; dead declarations in y_misc, y_stparts, k_enemy.
- Handles: `EvtMessageWork::handle10` and `MtMiscMovieEntry::handle` are `HCdvd*`.
- **Allowlist** `config/name_dupes_allowlist.txt`: 171 -> 144 entries (stale lines of every family above deleted). What is left falls in four groups, each needs per-unit handle typing and none is a prototype guess:
  libc (memset's real definition takes `u8`; the Fcl units call it with an `s32`), `H_Cdvd_*`/`kwlnTask*` handles held as `u32` in y_misc/y_stparts (live batches) and mt_misc, `campD8*` (the 19-unit family: callers hold the sprite in `u32`/`void*`), and vendor files.
- tools: `tools/pragma_audit.py` (batch 9).

## Still open

- the leftover bp_tex units' own handle fields: `bcm_main`, `bpc_main`, `bsa_main` (`u32` handle fields behind `func_003b0170(u32)` and the `FUN_00239140` consumers), `bp_tut`,
  `bai_main`'s `func_0021c790` frame; twelve units keep `func_003b0170`/`func_003b0d70` on `u32` handle fields;
- the 0x9c quad-record mirrors and the `D_00960088` (zBufferNear) family listed in batch 1;
- the census families listed under batch 2 (`func_0010a4e0` needs the h_snd.h prototype set fixed first; the kwlnTask family is a per-caller measurement job; `datPersonaGetRow` needs the `u16`
  narrowing and result spellings decided with the callers).
