# Camp recoveries 5

Takeover of an earlier batch's batch (`src/Camp/_h_camp_comu.c`, `_h_camp_status.c`).

## Batch 1

| Address | Source | Result |
|---|---|---|
| `0012ac60` | `_h_camp_status.c` | **MATCH 1,692 B** (`230532117`). an earlier batch's uncommitted draft had lost its pragma block (verify: MISMATCH nd 1254). It needs the settings of the matched sibling `0012b300`, now as a function-scoped push/pop: `opt_propagation off` (keeps the header/rank/footer coordinate snapshots), `opt_pulloutconstants off` (immediates at their uses), `opt_lifetimes on` (shared row and sprite registers). `opt_loop_invariants on` is not needed. |
| `0013be50` | `_h_camp_comu.c` | **MATCH 996 B.** The old `opt_common_subs off` pragma was the whole problem (nd 662): with the default CSE retail's constant `1` is materialised once and copied to `a1`/`a3`. The selected entry is addressed as `work->entries[selectedIndex]` at each use (no cached pointer). `CampEquipmentDetailWork` moved above its first user. |
| `0013e710` | `_h_camp_comu.c` | Typed guarded draft, **NONMATCHING nd 2714/5468 B** (26 aligned edits, 1,367 of retail's 1,376 instructions), no pragma. an earlier batch's refined draft with default pragmas starts at 45 edits. (a) `position.y` is read at each early use (`6.0f + position.y` written inline, no `selectionY`/`scrollbarY`/`thumbX` locals) and snapshotted once into `originY` after the scroll thumb, so b210 stops merging the loads into one hoisted `f30`. (b) The row item id is a `u16` local (retail `lh v0; daddu a0,v0`). (c) The unselected name draw is `1.0f + (textY + offset)`. **Residual:** retail recomputes the row pitch for the case-0 ones-digit row (`sll/addu` x5 at `0013ee8c` and `0013f75c`) instead of reusing the cached `offset` (`s3`). **Exact (nd 0, 5,508 B) with the literal `(row * 13) << 1` at the two `rowDigitY` lines; it is not used because it is steering arithmetic with no array or struct meaning** (the pitch is a pixel distance, not an element index). `row * 13 * 2`, `26 * row`, `(row + row) * 13`, a 13-wide shifted form through an inline helper, a one- or two-argument inline `rowDigitY` helper, a separate `offset`-like local, and every opt_* pragma on or off all CSE back to `s3`. |
| `0013d1a0` | `_h_camp_comu.c` | Typed guarded draft, **NONMATCHING nd 2712/5440 B**; same residual (exact, 5,480 B, with the shifted spelling). It is the 0013e710 body with the plain-font text call `FUN_003b2cb0(..., 0x10, 0)`, `helpY = 200.0f + originY`, `helpX = 10.0f + position.x`. The old macro overrides (`campEquipmentEntry` as a macro changes the address formation; nd 3565 -> 12) are removed. |
| `0013fca0` | `_h_camp_comu.c` | Typed guarded draft, **NONMATCHING nd 1159/2600 B (7 aligned edits)**, no pragma. Plain `work->entries[i].field` subscripts (retail forms index-first), position.y read at each early use. Residual: case 0's ones-digit row reloads `position.y` into a fresh register where our CSE keeps the origin register (`lwc1 f1,0x8c(sp)` at `001400f8`). A snapshot `CampPair origin` copy adds ld/sd and is worse (46 edits). |
| `0012e3b0` | `_h_camp_status.c` | **NONMATCHING nd 318 -> 6/4896 B.** The inherited first draw argument and the case-5 sprite are one variable (`sprite`). It then has a real definition (20 physical neighbours instead of 17), and declaring it before the loop counter gives retail's simplify order (`id, parent, category, slot, work, index, record`). Residual: case 4 colours `opacity` last (`s5`), `x` `s4`, `y` `s3`; ours `opacity` `s3`, `x` `s5`, `y` `s4`. Retail needs `opacity` numbered below `x`/`y` (they survive as direct call arguments, `opacity | ~0xff` folds to a temporary numbered after them). All-inline `x`/`y`/`item` reproduces the registers but evaluates the effect call before the id call (b210 evaluates the heavier operand first: `ID | EF` is only left-to-right when neither side has a shift or mask); direct-argument survivors, two-definition forms, function-scope locals and one- or two-parameter inline pack helpers all measured at nd 6 or worse (`build/batch-e3b0-t*.py`). `0012f6d0` has the identical case-6 pattern. |

## Batch 3: the Persona status panel family

| Address | Source | Result |
|---|---|---|
| `0012a560` | `_h_camp_status.c` | **MATCH 1,788 B.** The matched `0012ac60` body behind `if (frame < 5) { position.x += frame * 300 / 5; alpha = frame * 255 / 5; } else { return; }` (the else-return gives retail's `b .+4 / b exit` pair) with the same function-scoped `opt_propagation off`, `opt_pulloutconstants off`, `opt_lifetimes on`. |
| `00129b30` | `_h_camp_status.c` | **MATCH 2,600 B.** The staged transition (panel slide at 0-5, fade-out at 15, nine staggered stat icons, header/label/value/rank-row pieces at 3 and 5). The persona is the parameter itself (`DatPersonaWork* persona`, so frame is `s3` and persona `s4`; the `persona = personaData` local gives the reverse order), which needed the forward declaration in `h_camp.c` retyped (`0012a560` and `0012ac60` keep `void*`). `opt_propagation off`, `opt_pulloutconstants off` and `opt_loop_invariants on` (position.y held across the icon and rank loops); declaration order `fade, value, alpha, i, row` sets the loop-counter/value saved-register order; `value` is `u32` (the `value * fade / 5` is unsigned in retail), the extra width local `length` is computed before the sprite call. |
| `001293b0` | `_h_camp_status.c` | **MATCH 1,912 B.** The skill panel: eight skills in two columns of four, `CampStatPreview::inheritedSkills` marks newly inherited skills, rank badge, equipped-skill header and separators; names through `gSkillNameTable`. `opt_loop_invariants on` hoists the six constant-plus-origin coordinates in retail's order (so no locals for them or the colours), `opt_lifetimes on` gives the row/column registers (`col` declared before `row`). Retail recomputes `row * 24` in the marked branch; the natural all-inline `(f32)(row * 24)` does the same here (no row-pitch local). |

Preps in this batch (all status-identical across the full 14,047-row verify):

- `7e38fb56d`: `CampStatPreview` is the full 0x54 record (`inheritedSkills[8]` at 0x3e, `bonusExperience` at 0x50); Fcl's `FclMiscScreenWork` drops its flattened `unk_5c/socialLinkBonus/unk_b0` padding views (preview 0x1c and alternatePreview 0x70 are each one 0x54 record; the second ends at `drawTask` 0xc4) and `fclMisc.c` reads `preview.bonusExperience`.
- `4feb9d870`: `gSkillNameTable` (0x7ce4ec, was `iGpffffb7fc`/`gp0xffffb7fc`): one declaration in `Battle/Data/datCalc.h`, `name_sources` line, the datCalc.c/datScript.c/h_camp.c/itfMesManager.c externs retired.
- `func_001fc230` is declared `u32 func_001fc230(DatPersonaWork*)` in `h_camp.c` (the existing unused `FUN_001fc230` K&R alias becomes the real name): retail tests the full word after the call, and the canonical `u8` prototype adds an `andi`.

## Batch 4: the persona-panel slide setups (`_h_camp_comu.c`)

| Address | Result |
|---|---|
| `0014b210` h_campDrawPersonaList | **MATCH 2,764 B.** 22 `func_0018bc10` slide-ins: status records slide in from the left (start = end - 100), item records from the right (end = start + 100); records past `visibleCount` are deactivated. `opt_loop_invariants on` only. |
| `00146710` | **MATCH 3,548 B.** Closing page: blur strip slides out to the left (end pair -100), list records slide in from the right (start pair +100). `opt_loop_invariants on` + `opt_lifetimes on`. |
| `001474f0` | **MATCH 3,572 B.** Opening page, the mirror of 00146710. Same pragmas. |
| `001496f0` h_campDrawPersonaOverview | **MATCH 3,488 B.** Strip slides in from the right, card rows drawn at their own position (frames 7..10, the last row 9..10 with its alpha cleared before the call), Social Link list slides out to the left. Same pragmas. |
| `0014a490` h_campDrawPersonaEquipment | **MATCH 3,452 B.** Mirror of the overview page (the list-row start pair is the row origin minus the origin x). Same pragmas. |
| `00148c10` h_campDrawStatusComparison | **MATCH 2,772 B.** Comparison page: status records slide out to the left (end pair -100), Social Link records in from the right (start pair +100); both loops use the pair-copy form and clear `[i + 10].active` past `visibleCount` (written as the index-plus-ten record, which retail folds to the `0x2AC` offset). `opt_loop_invariants on` only (nd 28 without). |

Shared method: every `func_0018bc10` slide keeps its own `CampPair` (start or end of that call), declared first for the opening pair, then the shared `position`, then the remaining ones in reverse call order, because retail's stack slots rise with the call order. The loop guard is `i <= work->visibleCount - 1` (retail's `slt` takes the unreduced form). The pair copies are real start/end positions of the slides, not re-normalising temporaries. All five need only `opt_loop_invariants on` (+ `opt_lifetimes on` for the four larger pages); the old `opt_propagation off`/`opt_pulloutconstants off`/`opt_dead_assignments off` sweeps were stale (with the right declaration order they hurt or do nothing). The candidate harness `build/batch-var.py` runs a variant inside the file's own surrounding pragmas (`F.src` keeps the push/pop around the anchor): strip them (`build/batch-slide-t7.py`) before judging which pragmas matter.

Other drafts in this stretch: `0012f6d0` NONMATCHING nd 1844 -> 459 (size now equals retail 5,988 B; `FUN_0012e170` colours are `u8`, `else if (value > oldX)`), `001380e0` nd 123 and `001387b0` nd 122 (typed guarded drafts from asm only).

## Prerequisite prototypes

- `FUN_0017b860` (`b61607016`, `5cd6e6304`): one prototype in `include/Main/g_data.h`, `s32 FUN_0017b860(s16 player, s16 sourcePlayer, s32 skillId, u32 extra)`, moved from `Yajima/y_misc_callees.h` (not includable in the Camp unity: its nm declarations conflict). The body forwards typed `DatUnit` pointers to the canonical `FUN_00306610` (new in `Battle/btlCalls.h` beside `FUN_003068d0`). The skill id is **signed word**, not `u32` as on 0017bc20: the newly merged `func_001fccc0` passes its `u16` skill with no conversion, which a `u32` parameter breaks (`andi`) and `s32` keeps; the retail callee only forwards `a2` and masks at the switch. The old `u64` widths were Ghidra artifacts.

## Tools and method

- `tools/ra_trace.py`: pass-by-pass trace of the F.10 simplify model for chosen vregs, with spill-pick ratios and the live degrees. In `0012e3b0` it showed the inherited parent was pushed too early because its 17 physical neighbours (no definition) put it under the degree threshold; a definition gives 20.
- Retail shows when a scratch compile is merging loads or constants the original did not: first align with default pragmas, then count which hunks are real (`obj_insns`, not `nd`, which inflates with every shifted word).

## Gates (merge `4c88c0a41` of p3fes-complete `2b65b6d2f`, tip `5cd6e6304`)

Full verify against `merged411.json`: only the five Camp tuples above change; **+996 MATCH bytes** this batch (`0013be50`; +1,692 earlier: `0012ac60`). The first gate run of this batch counted the two list pages as +10,988 MATCH bytes via the shifted spelling; they were demoted to guarded drafts before the tip. 14,047 rows: 9,987 MATCH, 4,057 NONMATCHING, two STUB and the known CRI size mismatch. Plausibility, callcasts, unions and name provenance/name_dupes (0 stale) pass; 0 wrong call targets; 3,146 literals, 0 differences; def-use 0; protos_lint 362 calls; both retail checksums OK; link report 247 eligible units, 9,112 from C, 26 existing demotions.

## Gates (merge `67dc8f53a` of p3fes-complete `7a127e908`)

Full verify against `merged416.json`: only the six tuples above change; **+19,596 MATCH bytes** (10,007 MATCH, tip with `00148c10`). plausibility, name_audit, reloc, literals (0 mismatches), defuse, protos_lint (355, = baseline), configure, ninja, link_report (247 units, 26 demotions; 9,132 functions from C) all pass; `name_dupes --prune-stale` deletes nothing.
