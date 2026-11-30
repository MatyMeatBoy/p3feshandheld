# Notes 02: contributor notes
Do not merge 9c03da525 until the tip is green. an earlier batch's owner follow-ups (FUN_0044e530 s8, slot-raw prototypes,
wasPcMode5) are already in p3fes-complete (b14236431); drop my local y_misc.c declarations of them when merging.

Method that worked (all scratch in build/s13, build/s14; gitignored):
- m2c skeleton: `python tools/m2c_decompile.py - func_XXXXXXXX` (label is func_, not FUN_), then a typed body.
- Score without touching tracked files: `build/s13/ss.py FILE MARKER SYMBOL cand.c [-d]`; `build/s14/cmpx.py func_X cand.c FILE MARKER SYM [N]`
  diffs retail vs ours ignoring branch targets/relocs (look for hunks that are not pure register names); `build/s14/var2.py` runs variants
  (env VF/VM/VS/VFN); `build/s14/rps.py cand.c FILE MARK SYM FUNC N` does a random declaration-order search; `build/s13/psw.py` sweeps pragmas.
- Land with `python tools/fn_splice.py put FILE MARKER cand.c`, then `python tools/fnalign.py FILE FUNC --quiet` (0 edit instructions = MATCH),
  then file-level `python tools/verify.py FILE --json out.json` compared with `python build/s13/cmp.py new.json old.json`.
- The tool harness rewrites backslash escapes inside heredocs; write files with the Write tool, use chr(92) for a literal backslash.

## 1. Map-symbol family (y_misc.c; the Tartarus map screen)

Functions (all NONMATCHING today):
| function | bytes | what it draws | status |
|---|---|---|---|
| FUN_0042ea60 | 2,528 | object markers (DAT_0086be80[32], stride 0x138) | typed body, 26 edit instrs of 631, colouring only |
| FUN_0042f440 | 2,368 | single marker (DAT_0086e580 / DAT_0086e684) | typed body, 50 of 589 |
| FUN_0042c0a0 | 3,296 | party units 1..3 (kind arg 1/2/3), same template | not started |
| FUN_0042cfc0 | 3,536 | enemy markers (gFldUnitsEc, DAT_0095c210 flags) | not started |
| FUN_0042dd90 | 3,280 | smap marker table (DAT_0086be00, stride 0x10) | not started |
| FUN_0042b050 / FUN_0042b540 | 1,264 each | hero-centred arrows (RwMatrix, sprite frame 7) | FUN_0042b050 body reached 146 diff instrs, reverted; b540 not started |
| FUN_0042ba50 / FUN_0042bd80 / FUN_0042aa40 | 448 / 592 / 544 | tile sprite create/refresh, floor scan | FUN_0042aa40 floor: 52 diff instrs (register colouring) after a 90-permutation search; the others not started (FUN_0042ba50 needs FUN_00427bf0's texture arg to be RwTexture*) |

Why m2c prints `M2C_ERROR adda.s / msub.s`: retail inlines FUN_00429ef0 / 00429fe0 / 0042a0d0 / 0042a180 / 0042a3f0 / 0042a4a0
(and 0042a230 / 0042a310 for enemy slots) into these drawers instead of calling them. The `(f32)(s32)(half + 0.0f - delta*ratio)` bodies
compile to `adda.s` + `msub.s`. FUN_004281f0 (the task update) still CALLS them (retail calls there), so the standalone functions stay.

Helpers: the six `static inline Y_SmapUnitX/UnitZ/FixedX/FixedZ/HeroX/HeroZ` are currently defined directly above FUN_0042EA60 in y_misc.c
(search `Retail inlines the cell-to-screen projections`). Keep them there (they must precede their first use), or move them to a small
block just before FUN_0042C0A0 (the first drawer) if you start that one, and give them one evidence note: "retail expands the bodies of
FUN_00429ef0..FUN_0042a4a0 (adda.s/msub.s, `pos = *position` copies) in FUN_0042c0a0/cfc0/dd90/ea60/f440; bodies copied from those functions".
Variants: Unit = FUN_0042a3f0/FUN_0042a4a0 (no truncation, position pointer); Fixed = FUN_0042a0d0/FUN_0042a180 (truncating, work->position);
Hero = FUN_00429ef0/FUN_00429fe0 (truncating, slot 0); Enemy slot variants FUN_0042a230/FUN_0042a310 (not yet inlined anywhere; needed by FUN_0042cfc0).

Template (see FUN_0042EA60): loop over the source table; `if (column == smapWorldToColumn(pos) && row == smapWorldToRow(pos))`; sprite =
FUN_001158b0(0, DAT_007ce6e4, <frame>); two branches on work->useFixedPosition; each of x and y is
`(f32)(scale/2) + (((scroll + (f32)(scale*arg) + HeroOrFixed) - Unit) - (f32)(scale*2)) - func_001126b0|func_00112740(sprite)/2.0f`;
then depth, x/y copy, variant 0xff, the visibility compare chain with FUN_00433810 and DAT_0095c110, FUN_001127d0, FUN_00115980.

Levers found (all in the y_misc.c Residual comments):
- project via direct member stores (`work->objectPos[i].x = ...`), no `entry`/`screenX` locals (each cost 40-50 edits);
- declare `s32 i;` before `UiSprite *sprite;` (declaration order changed 95 -> 64);
- the `(s8)column,(s8)row` arguments of FUN_00433810 (K&R definition with char params, prototype `u32 FUN_00433810;`) are hoisted by CSE unless
  they come from a local `s8 cell = column; s8 line = row;` pair declared inside the innermost `if`; do not give FUN_00433810 a char prototype:
  it breaks FUN_0042a550 (retail passes raw there). The two retail units clearly came from different original TUs.
Residuals to attack: FUN_0042ea60 callee-saved colouring (retail: column $s3, row $s5, x $s7, y $fp, i $s2, work $s0, sprite $s1,
work+i*8 pointer $s6, +0xA04 pointer $s4; ours puts column/row in $s5/$s6 and has one pointer). Adding a `screenY` pointer local makes y spill
(324 diff instrs) because the (s8) pair then costs two more registers; try combining the pair trick with a screenY pointer only in the Fixed branch,
or a different cut of which values are block-local. FUN_0042f440: retail copies the marker position (D_0086E684/88/8C) member-wise with a lui per
member (ours: ld + lwc1 from the RwV3d global); try three f32 externs or a helper variant that copies x/y/z individually.

## 2. Typed NONMATCHING drafts (each has a Residual comment above its marker; counts are `fnalign` edit instructions)
- FUN_004281f0 (6,768 B): 48 of 1,688. Residuals: struct-by-value vs char argument order at FUN_00431110 (the lb is loaded before the ldr/ldl in ours,
  4 sites); `there = here` 12-byte copy (ld/sd vs lwc1x3/swc1x3; `there = FUN_0042fd80(task)` drops the temporary); retail indexes the tile as
  (row*16+column)*8 and DAT_0095c110 with a fresh row*16 after kwlnTaskExists (ours keeps it in a register); pragmas opt_loop_invariants on + opt_lifetimes on kept.
- FUN_00426590 (4,272 B): 10 of 1,068. Only the near-Z load position in the five vertex loops (retail: after sll/addu of the vertex address;
  inline `RwIm2DGetNearScreenZ - work->depth` loads depth first, a `nearZ` local loads it before the address). pragma opt_loop_invariants on.
- FUN_00424b60 (944 B): 33 of 236. Retail shares one row pointer between the active test and the AreUnitsWithinDist argument while keeping the unfolded
  `(active != 0) == 1` compare; a `row` local folds the compare. Plus the 12-byte copy.
- FUN_00438010 (5,104 B): 7 edits with one `shared exit` goto; two-label and do-once-loop forms measured nd 0 but are banned; see its Residual note.
- Other typed bodies already in tree (unchanged): func_002c0ac0, FUN_0038ab00 (see docs/notes/recovery-inventory-15.md).

## 3. Blocked items and what unblocks each
- btlVoice.c (19 NONMATCHING, ~25 KB): earlier contributors measured register-colouring floors (e.g. func_002f2550 nd 17; notes in the file above the stubs); the
  callee prototypes (btlEffectCreateReleasePacket, func_002f87e0, ...) live in other batches' btl headers; func_002e6a20 also needs the btlCamera twin callees
  named. Unblocks: a battle-batch owner adds the missing prototypes to btlEffect.h/btlBoss.h; then re-measure with rps.py.
- mt_evtCustomEvent.c (FUN_00398530 4,864 B, FUN_0039a8a0 3,984 B, FUN_00399c40/FUN_0039c440 2,336 B each, FUN_0039b950 1,856 B): many callees have no
  prototype (func_003b89f0, func_003b91c0, func_003a2090, ...); adding them would breach the protos_lint baseline unless done through an earlier batch. Unblocks: an earlier batch
  prototype batch for the evtCustomEvent callees.
- mt_evtMenu FUN_00373700 (4,256 B), FUN_0037cfe0, FUN_0037d5d0, mt_evtMisc FUN_003877c0: untyped global float track tables (D_009585D0..D_00958848 etc.).
  Unblocks: type those globals (EvtCamTrack-style struct) in a prep commit first.
- H_SfdPlay_UpdateTask (4,768 B): P4 twin movieNativeTaskUpdate exists but is raw (extern-in-function, stride hacks); ~25 callees lack prototypes. Unblocks: an earlier batch
  prototypes for the func_004aa550 / func_004b6350 / func_0057xxxx movie callees, then type the 0x20c-byte work struct.
- FUN_0043a9d0 (4,016 B), FUN_0042c0a0/cfc0/dd90 (see 1), FUN_0041c180, FUN_004178c0 (fusion effect player, many missing callee prototypes), FUN_004339d0
  (retail keeps an inlined always-0 probe including a K_Field_Get call; mwcc folds it for every spelling tried incl. static inline, opt_propagation/opt_dead_code off).
- Shared-surface follow-ups: sprite-creator `u32 texture` params (y_stparts passes u32) vs RwTexture* (4 casts in y_misc.c until retyped); y_timeLimit `_typed` sprite externs.
