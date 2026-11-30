# RwGlobals.device slot pointer locals -> SDK macros

Batch: replace `local = &rwGlobals.device.member; (*local)(...)` with `RwRenderStateSet`,
`RwRenderStateGet`, `RwIm2DRenderTriangle`, `RwIm2DRenderPrimitive`, `RwIm2DRenderIndexedPrimitive`,
`RwIm2DGetNearScreenZ` (include/rw/rwplcore.h), one unit per commit, status-identical.

Method: `build/batch/{rw,unit,batch}.py` (scratch, not committed). Each unit is converted whole and
verified through its **including unit** (h_cutin.c is compiled inside uttmx.c; _h_camp_*.c inside h_camp.c;
_frFont.c inside frTagTable.c); a regressed function is retried local by local, and every local whose
macro form keeps the function at its baseline `normalized_diff` is converted. A local listed below is the
only thing left of a pointer-local spelling in that function.

## Findings: the slot really sat in a saved register in retail

Converting these locals (alone, with the other locals of the function already converted) moves a MATCH
function off nd 0. The pointer local stays; the number is the function's nd with only this local converted.

| unit | function | local (device member) | nd with the macro |
|---|---|---|---|
| bi_main.c | 00241910 | setOverlayState (setRenderState) | 11 |
| br_hero.c | 00263db0 | setAtlasState (setRenderState) | 55 |
| bsa_main.c | 00213e80 | setFrame (setRenderState) | 11 |
| bsa_main.c | 00213e80 | setBadges (setRenderState) | 28 |
| bsa_main.c | 00213e80 | drawBadges (fpIm2DRenderTriangle) | 19 |
| bsa_main.c | 00213e80 | setSkills (setRenderState) | 11 |
| bcm_panel.c | 00224150 | setState | 11 |
| bcm_panel.c | 00225040 | setState | 24 |
| bcm_panel.c | 00225040 | setRecordState | 11 |
| bcm_panel.c | 00226040 | setState | 11 |
| bcm_panel.c | 002289b0 | setState2 | 11 |
| bcm_panel.c | 00229b40 | setBackdrop | 12 |
| bcm_panel.c | 0022ae80 | setBackdropTexture | 11 |
| bcm_panel.c | 0022ae80 | setDetailTexture | 11 |
| h_cutin.c (in uttmx.c) | 00114450 | nearZ (zBufferNear, `*nearZ`) | 899 |

Not a finding: bcm_panel.c 0022ae80 `setRowTexture` is also copied (`setNumberTexture = setRowTexture`),
so it is a value, not only a call target; it is left as is.

The first b98587783 commit of h_cutin.c converted 00114450 whole and went unnoticed (the per-file check of
h_cutin.c has no rows of its own under uttmx.c); 3652e3262 redoes it with `nearZ` kept.

## NONMATCHING functions converted

| unit | function | edit count |
|---|---|---|
| uttmx.c (h_cutin.c) | 001127d0 | 3488 -> 3455 (object 4404 -> 4428 B) |

Every other converted NONMATCHING function moved by 0.

## memFuncs allocator locals and second names (second pass)

`--rwslots` also lists `name = &rwGlobals.memFuncs.*` locals now (8c03f0d89). Converted to `RwMalloc`/`RwFree`/
`RwCalloc` (all status-identical): h_cdvd, h_fade, h_permixefc, h_fileSetup, kwln, k_draw, fmGslCont, sfl_res,
_h_camp_comu, _h_camp_fr_status, g_data_2 (its `#undef RwMalloc/RwFree/RwCalloc`, written because the file called
`rwGlobals.memFuncs.RwMalloc(...)` directly, and the two unused `ALLOCATE_SMALL`/`RELEASE` wrappers went with
the locals), btlSupport (func_002dd9b0 reused its `allocate` local for the third buffer; the macro form needs a
third `void*` local, `thirdMemory`, to stay nd 0: with `memory` reused it is nd 3).

No finding in this group: four free functions first looked like findings (`release`, `freeFn`, `freeMemory`,
`releaser`, nd 30-282). That was my driver deleting a bare `(*release)(p);` statement as if it were a
declaration; with the declaration pattern fixed all four convert at nd 0.

Direct member spellings converted to the SDK macros (status-identical): btlFade, _h_camp_comu, btlBossElizabeth,
primitive, frFontRaster, fmGslCont, effMisc, h_cutin, h_fade (`rwGlobals.device.setRenderState(...)` and
`(*rwGlobals.device.fpIm2DRenderPrimitive)(...)` -> RwRenderStateSet/Get, RwIm2DRenderPrimitive;
`.zBufferNear`/`.zBufferFar` reads -> RwIm2DGetNearScreenZ/FarScreenZ; the Far macro is new in rwplcore.h).

Second names of the device slots, removed (status-identical): dead externs/tentative definitions of
DAT_009600a0/a4, D_009600A0/A4/9C in mt_misc, _h_camp_comu, mt_evtEffect (a Ghidra dump that defined no function; deleted, see tu_census.md), scrTraceCode,
scrComuCommand, y_stparts, y_misc, btlBoss, btlAIScript, btlAICommand, btlEfficacy, btlSupport, br_item,
bp_persona, h_permixefc; used aliases now macro calls on the typed record: sfl_psel, sfl_psel2 (`D_0096009C`),
baus_main, bai_main (the opaque `BaiEffectSlot` is `BcmPanelSlot`), bp_select (`OpTailWork`), sfl_count (SflCountWork
slots, the `code*` cast and its typedefs), k_sequence (the unused `fldrc_render_begin` copy and its DAT_00960090).

## Left in non-skipped files

- op_menu.c: `D_0096009C` (10 occurrences). Its slots are `OpMenuVertex`/`OpMenuLayer` records and one function
  walks a `u32*` in word offsets; the macro needs `RwIm2DVertex*`, so this is a retyping of the file's three
  structs (OpMenuSprite is a BcmPanelSlot, `layers[3]` are the three vertices of the triangle), not a rename.
- the pointer locals listed in the finding table above (21 sites in bcm_panel, br_hero, bsa_main, bi_main, h_cutin).

## Third pass: the formerly owned files, op_menu, the gate

Converted status-identical: btlMain, btlUnit, itfMesManager, k_fldFrame, eff_afpack, bpe_main, bpo_main, op_title,
k_spipe, k_fldrc, mdlFile, btlEffect, mdlManager, k_sceneDraw, k_clump, op_wait, uttmx, mdlEffect (and its direct
`rwGlobals.device.*` spellings), op_menu (OpMenuSprite is BcmPanelSlot, the fade bar's three vertices are
RwIm2DVertex records, opMenuDrawTitleRasters walks OpMenuWork; D_0096009C gone), op_title (opTitle002699d0 takes
the OpTitleMesh and calls RwIm2DRenderIndexedPrimitive; D_009600A4 gone), sfl_count, mdlManager
(`DAT_0096012c` is RWSRCGLOBAL(dirtyFrameList): RwGlobals names the member that was unkData2).

New findings (the pointer local stays, nd with the macro form):

| unit | function | local | nd with the macro |
|---|---|---|---|
| br_root.c | 001f07a0 | drawQuad (fpIm2DRenderTriangle) | 12 |
| sfl_ground.c | 0023c8c0 | setState (setRenderState) | 233 |
| sfl_ground.c | 0023c8c0 | drawTable = D_0096009C (the table read) | draws as macros 106; setState and draws both 223 (336 -> 344/348 B) |

Gate: `plausibility_audit.py --rwslots --gate` (config/rwslots_allowlist.txt: 20 measured, 18 pending).
