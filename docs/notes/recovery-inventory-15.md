

# Recovery inventory 15

Order switched to bytes: the batch file is sorted biggest first. Method for the large functions: m2c skeleton, a scratch copy with raw-offset macros to get the load widths and control shapes from the diff, then a mechanical conversion of the macros into typed views.

| Address | Function/file | Reconstruction |
|---|---|---|
| `003760A0` | `FUN_003760a0`, `mt_evtMenu.c` (14,096 B) | Per-child row draw of the event debug menu. 29 cell codes through `DAT_0069e1a0` label rows (same walk as `FUN_00375f30`), 13 local string tables as initialisers (retail copies them with `lwc1/swc1`), one `evtMenuDrawText` per cell. `EvtChildPayload` gained 39 tagged layout views (`mt_evtNode.h`) generated from the measured field set per (cell, kind). **Shapes that mattered:** an m2c `if` chain on a kind is a `switch` whose labels are listed in *ascending* order (mwcc emits the compare chain in reverse source order; stacked labels inside one case group are reversed relative to m2c); two-case `if/else if` chains and `switch (x) { case 0: ... }` are different code (the latter tests 0 first); `case 7:`/`case 22:` jump-table holes must be explicit empty cases (the `.rodata` jump-table entry otherwise points at the assert); `"%4d"` vs `"%d"` are different sdata strings (verify masks them, `literal_audit` caught it); `lb/lh/lbu/lhu` per vararg is the field type. `7aa7e5714` |
| `00435C00` | `FUN_00435c00`, `y_misc.c` (8,704 B) | Unit AI state machine (16 states). **Seven inlined copies of `Y_FindNearbyFoe` (`static inline`, loop with `return i` / `return 0`).** The retail loop keeps `Y_UnitRow_IsActive(..) == 1` unfolded; a nested `static inline` expands it folded (`sltu/beqz`) while a standalone helper does not, so `Y_UnitRow_IsActive` is now a function-like macro (every y_misc/y_stparts/y_timeLimit row status-identical). Locals declared function-level in retail frame order (`goalPos, cell, cellRow, delta13, delta14, best, cell3`) and block-level triples as `(delta, heroPos, otherPos)` in cases 7/8/10/11 but `(heroPos, otherPos, delta)` in case 12. `withinHero = IsUnitWithinDistOfHero(..) != 0; if (withinHero == ..)` keeps the `sltu`; `distant = length >= 800.0f; if ((distant ^ 1) == 0)` keeps the `xori/bnez`. `FUN_004359f0` now takes `(s32, s32, YVec3f*, s8, s8)` and returns `s32` (callee still nd 0; the caller no longer re-extends), `FUN_00434920` gets `(task, target, limit, reach)`, `FUN_00437e00(slot, mode)`. `ae04582c6` |

### Typed demotions

- `FUN_00438010` (y_misc, 5,104 B, nd 7): walking-party AI, typed end to end (`FldEventCollisionEntry` `item`/`equipment`, `YUnitWork` `collision`/`unk_2c`, `FldUnit.heldItemId/Amount`, `YArgTaskWork.arg` pointer, `func_00170b90` value `s16`, `FUN_00456620(slot)`). Retail enters the case 2 tail from a redundant `unk_100 != 0` retest and from the `unk_100 == 0` arm's fall-out, and places the case 5 tail after case 4. Measured: two labels (`goto toCell`, `goto waitDone`) nd 0; one label plus a never-repeating `for (;;)` with `if (unk_100 != 0) break;` nd 0 (banned: do-once loop, dummy test); duplicating the case 5 tail nd 16; plain fall-through into the case 2 tail (the landed body, one `goto waitDone` with a shared-exit note) nd 7. `opt_loop_invariants on` nd 152 -> 7.
- `func_002c0ac0` (btlEffect, 880 B, 17 edits): three-label `switch`es written in ascending order give retail's compare order, local `i`/`j` per block. Retail reads the two status words as `(base + 0x1c) + off`, which has no typed spelling (measured 2-edit floor).
- `FUN_0038ab00` (mt_evtMisc, 1,136 B, 3 edits): `FUN_0038a920` now returns its resource (retail leaves its argument in `$v0`); `opt_propagation off` plus colour copies through locals; the residual is the shared constant 1 in `$v1`.

### Gates

Full `tools/verify.py`: 7,642 first-party MATCH of 8,227 (9,831 total), no MATCH regressed against the batch-2 report; plausibility/callcast/unions 0, names clean, `reloc_audit` 0 wrong targets, `literal_audit` 2,464 functions / 0 mismatches, defuse 0 conflicts, `protos_lint --gate` 442 (under the 453 baseline), both checksums OK, 8,955 functions from C, 26 link demotions unchanged.

## an earlier batch — batch 4 (biggest-first): 4 MATCH, 9,264 B; two large typed NONMATCHING bodies

Gate (merged p3fes-complete 14777e314): full verify 7,659 first-party MATCH of 8,227 (full6.json; no MATCH regressions
other than the known FUN_00438010 demotion); plausibility 0; reloc 0 wrong targets; literals 0 mismatches; defuse 0;
name gate clean; protos_lint 433 calls (below the 442 baseline); ninja checksums OK; 8,973 functions from C, 26 link demotions.

MATCH
- `func_0018f2c0` (h_memcard.c, 4,800 B): the save/load card-dialog state machine, ported from the P4 twin
  `H_Memcard_PrepareSaveFileStep`. `MemcardIconSys` (0x3c4-byte icon.sys block) typed locally; a five-argument prototype for
  `FUN_00513cc8` fixes the $t0 argument order; `size = fileSize` (u32 to s32) puts the size load right after the cache lookup.
- `FUN_00425690` (y_misc.c, 1,296 B): lmap model task; the `ResrcLightChar` / save-restore-light idiom of k_sceneDraw.c
  plus `opt_loop_invariants on` (nd 1 -> 0).
- `FUN_0043a2f0` (y_misc.c, 1,648 B): unit event-script task. The tail (script from memory) is the `else` of the outer
  test and `state = 1` is the join that falls into case 1; the K_Field early exits are `else { break; }`; per-case `i`.
- `FUN_00433de0` (y_misc.c, 1,520 B): path-search step. No `x`/`y` locals: indexing `dungeonCells[work->savedY][work->savedX]`
  directly gives retail's register allocation.

Typed NONMATCHING
- `FUN_004281f0` (y_misc.c, 6,768 B): Tartarus map draw task, 48 edit instructions of 1,688 (from 894). Left: struct-by-value
  argument vs char argument order at FUN_00431110, the 12-byte `there = here` copy, flat tile index vs 2D.
- `FUN_00426590` (y_misc.c, 4,272 B): screen-sprite draw task, 10 edits of 1,068. Left: the near-Z load sits before the vertex
  address in the five vertex loops.

Supporting changes: YajimaVec2/Vec3 alias RwV2d/RwV3d; YSpriteWork vertex[4], RwTexture*, signed flags; YSmapDrawWork tile[16][16];
FldEventCollisionEntry 0x134 tail; YUnitWork.scriptTask; K_FldEvent_001cd670 declared in k_event.h; FUN_0042fd80 returns RwV3d.
Levers: no `scale` local (all `work->scale` reloads), per-branch locals, `case 0: case 1:` order, per-case loop counters,
`opt_loop_invariants on`, `else { break; }` for an early exit with a direct branch, struct-return calls.

### an earlier batch — batch 5 (after the merge at 14777e314): 2 more MATCH, 3,888 B

Gate: full verify 7,661 MATCH of 8,227 (full7.json); plausibility 0; reloc 0 wrong targets; literals 0 mismatches; defuse 0;
name gate clean; protos_lint 433; ninja checksums OK; 8,975 functions from C; 26 link demotions.

- `FUN_00439520` (y_misc.c, 2,624 B): party NPC follow/battle task. Per-case vector locals, `resultA/resultB` as function-level
  locals (the 8-byte-aligned copies sit above the 12-byte vectors), `break` rather than a second `return` after the if,
  `(s8)work->unitIndex` into a signed `FUN_0044e530` parameter (retail loads the byte signed).
- `FUN_0042a550` (y_misc.c, 1,264 B): map-cell reveal. Parameters are `s32` with `(s8)` casts at the uses and the
  call-site args `(s8)`; `FUN_00435260` / `FUN_0043c730` became K&R `char` definitions with `(int)` prototypes
  (the retail callers pass the raw register and read an int result), status-identical.
- Field types: `YUnitWork.unk_04/unk_1214/unk_1218/unk_1219` s8, `YUnitRadius.unk_04`, `YUnitWork.battleTask` (0x1258),
  `FldUnitSavedState.wasPcMode5` s8.

### an earlier batch — batch 6: 2 more MATCH, 1,920 B; one typed demotion

Gate: full verify 7,663 MATCH of 8,227 (full8.json); plausibility 0; reloc 0 wrong targets; literals 0 mismatches; defuse 0;
name gate clean; protos_lint 433; ninja checksums OK.

- `FUN_004260a0` (y_misc.c, 1,024 B): lmap model preview task; same light save/restore idiom as FUN_00425690;
  `DAT_007ce6b4` is `s8` (retail `lb`), `DAT_007e094c` needs the `.bss` extern attribute for lui/lhu.
- `FUN_004312b0` (y_misc.c, 896 B): NPC think dispatcher; the inner `DAT_007ce6bc` test is an if / else-if chain, not a switch;
  `FUN_004311f0` returns an `RwV3d` (hidden return pointer).
- `FUN_00424b60` (y_misc.c, 944 B): typed NONMATCHING, 33 edits of 236 (see the Residual comment: shared row pointer vs the unfolded
  active test, RwV3d copy shape).
- Not landed: `FUN_0042b050` (hero-centred arrow sprites, floor table read inline each time; 146 diff instrs), `FUN_0042aa40`
  (register colouring 52 diff instrs after a 90-permutation search), `FUN_004339d0` (retail keeps an inlined always-0 probe with a
  K_Field_Get call; mwcc folds every spelling tried, incl. a static inline helper and opt_propagation/opt_dead_code off).

### an earlier batch — batch 7: tile-symbol drawers as typed NONMATCHING bodies

Gate on the merged tip (p3fes-complete 8bee8dc41): full verify 7,669 MATCH of 8,227 (full10.json, zero MATCH regressions); reloc 0 wrong
targets; literals 0 mismatches; defuse 0; name gate clean; plausibility 0; protos_lint 426; ninja checksums OK.

- `FUN_0042ea60` (y_misc.c, 2,528 B): object-marker drawer, 26 edit instructions of 631, all callee-saved colouring.
- `FUN_0042f440` (y_misc.c, 2,368 B): single-marker drawer, 50 of 589 (retail copies D_0086E684/88/8C one float at a time).
- Lever for the whole family (FUN_0042c0a0 / 0042cfc0 / 0042dd90 are the same template over party units, enemies and the marker
  table): retail inlines the cell-to-screen projections (FUN_00429ef0 .. FUN_0042a4a0), which is where adda.s/msub.s come from, so the
  bodies are expanded as `static inline Y_Smap*` copies (Unit/Fixed/Hero x X/Z) and the m2c `M2C_ERROR` rows are just those inlines.
  Also needed: write the sprite-position stores as direct member stores, `case 0..` / loop locals as in the notes above, and the
  (s8) narrowing at the FUN_00433810 call (K&R definition) must stay a local pair inside the inner `if` or it is hoisted.
