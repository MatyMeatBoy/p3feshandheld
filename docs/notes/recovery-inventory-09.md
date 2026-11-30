# Recovery inventory 09

batch file the batch list (209 first-party `NONMATCHING` functions). Every row below reached `MATCH` in
`tools/verify.py` with no other status changing in the files that include the touched headers (per-file status diff against a
baseline taken right after each merge). Gates after the batch: full `verify.py` (7187 first-party `MATCH` after the merge, the five
MATCH->NONMATCHING rows are upstream an earlier batch demotions), `plausibility_audit --gate --callcast --unions` 0, `name_audit` clean,
`reloc_audit` 0 wrong targets, `literal_audit` 2253 functions / 0 mismatches, `defuse_check` 0, `protos_lint --gate` (only the
upstream `uttmx.c` line), `configure.py && ninja` both checksums OK, `link_report` 26 demotions, none in my files. Final state of the
branch (batch 3 included): 7258 first-party `MATCH` after merging `p3fes-complete` (1755797cd), literal audit 2298 functions / 0 mismatches,
`protos_lint --gate` clean, `link_report` 8572 functions from C and 26 demotions, SLUS checksum OK.

## Where the yield was

The batch's first 22 rows (nd 10..2592) are floors that batch/batch already measured. The assembly-only rows are mostly big bodies
with untyped structs, but **`src/Yajima/y_misc.c` 0x004178c0..0x0041c180 is the fusion combine-effect player**: its types
(`FclCmbEff*`, `NmlistManager`, `RtQuat`) are in `include/Yajima/y_misc_internal.h`, its callees have prototypes, and thirty
siblings are already `MATCH`. Seven of its ten raw functions recovered in a few compiles each once the tools were set up:
`python tools/vendor/m2c/m2c.py --target mipsee-mwcc-c --globals=used -f LABEL extracted.s` (no `--context`; `tools/m2c_decompile.py`
fails on the K&R declarations in the y_misc context) gives the control flow, the retail assembly gives widths and order.

## Recovered (7)

| Address | Function | Commit | Shape of the fix |
|---|---|---|---|
| 0041b5c0 | `FUN_0041b5c0` | 92c18134e | Combine-effect step. Block-local `u32 (*updaters[29])` table (retail copies it from `.data` with the five-word loop, so it is a local initialiser, not a static); `FclCmbEffCmd.id` is the `s16` view of `kind`/`sub` (retail `lh` then `lb`, `(s16)(u8)kind` for kinds >= 0x40); `entry = node; node = node->next` before the call so the current entry survives removal. `FUN_0041abc0`'s draft returns `u32` (the update-table type). |
| 0041a3f0 | `FUN_0041a3f0` | 8f708d18d | Panel ring spin-in. Local initialisers: `RwV2d angles[5]`, `f32 radius[5]`, three `RwV3d`; locals are laid out by declaration order (small vectors first, then arrays/matrices, later declared = lower address), so `position, matrix, radius` order fixed the frame. `panels` is an initialiser so it loads before the table copies. Scoped `opt_loop_invariants` keeps the two centre offsets in `$f20/$f21` (nd 578 -> 0). The compiler adds the `0.0f +` accumulator term itself. |
| 0041a900 | `FUN_0041a900` | 2002e8419 | Same tables, swing amplitude from `radius * (1 + sin(-pi/2 + pi (5 - t) / 5)) / 2`, pooled `fGpffffad78` tilt, scoped `opt_loop_invariants` (nd 481 -> 0). |
| 00419f20 | `FUN_00419f20` | 9fe7807e2 | Same tables plus the tilt ease `35 + 20 sin(pi/2 t / d)` stored to `fGpffffad78`; two `FUN_003c4b50` lookups. The last 10 words were argument order: `FUN_004bdde0` is the SDK `RtQuatRotate` and takes `(quat, axis, angle, op)`, not Ghidra's angle-first order (retail loads the pooled angle after the pointers); six call sites reordered, all status-identical. It and `RwFrameRotate` (004cb890) / `RwMatrixTransform` (004c3760) are registered at their addresses with the `include/rw` prototypes (d198e6fe9, 5885ce61c); the local declarations in about 24 units are gone. |
| 00418880 | `FUN_00418880` | 245d28cf5 | Euler rotation into a matrix then per item kind. `RtQuatConvertToMatrix` (the existing SDK macro) for the panel quaternion, so `FclCmbEffSprite.rotation` is an `RtQuat`; no cached sprite pointer (retail reloads `item->object` around the call); `RwOpCombineType modes[3]` local initialiser (a `u32` table changes case 2). `mdl00318a70` (a straight `FUN_004c3760` forwarder) takes `RwOpCombineType combineOp` like `mdlRotate`/`mdlScale`: the `u32 flags` parameter made the compiler hoist the mode load ahead of the other arguments (nd 9 -> 0). Verified status-identical: mdlManager, mdlEffect, k_command, k_fldrc, y_misc, y_stparts, y_timeLimit. |
| 00419050 | `FUN_00419050` | 940d0ec4e | Item rotation blend (slerp between the captured start and the commanded Euler target). **MWCC passes a by-value struct as a pointer to the caller's own object, no copy** (measured with `RtQuat` in the project headers); retail's `jal memcpy` around the slerp are therefore explicit `memcpy(&from, &startQuat, sizeof(RtQuat))` calls and a copy of the result out of its scratch slot. `FUN_003c7070` is an earlier batch's (`nmQuat.h`, `(result, from, to, t)`, included from `y_misc.c` in 29b2b528c). |
| 0041aff0 | `FUN_0041aff0` | 7b178eaed | Debug free camera driven by `gPads[HPAD_PORT_1]` (`btn[0].justPressed`, `btn[1].released`, sticks as `(f32)stick - 128`). **A zero-initialised local aggregate (`RwV3d move = { 0.0f, 0.0f, 0.0f };`) is the retail byte-clear loop with the `beqz` null guard**, not a `memset` call (a call forces `work`/`node` into saved registers). `FclCmbEffCmdNode.freeCamera` is the word at +0x10; `RwFrameRotate` (the SDK name of 004cb890) takes `(frame, axis, angle, op)`. The pooled `0.025f`/`-0.025f` steps are literals. |

## Levers worth reusing

1. **Locals with initialisers are retail's `.data` copies.** A local aggregate initialiser compiles to a unit-local data object plus a copy at entry
   (`ld`/`lwc1` for a 12-byte float struct, a word loop for arrays, byte loop with a null guard for all-zero). Do not copy from a named extern
   (`DAT_...`) and do not use `memset`. Declaration order fixes both the init order and (with the small-vectors-first rule) the stack slot.
2. **A callee's float argument loaded from memory is evaluated in parameter order, a literal is hoisted.** When retail loads `$f12` after the pointer
   arguments, the real prototype has the float after them (`RtQuatRotate`, `RwFrameRotate`: SDK order). Fix the TU-local declaration and its call
   sites; literal-float callers keep their bytes.
3. **A narrower parameter on a matched forwarder can hoist an argument** (`mdl00318a70(Model*, RwMatrix*, u32)`): the real parameter is the enum.
4. **`opt_loop_invariants` keeps loop-invariant struct member loads in saved FP registers** (`$f20/$f21`): every ring step needed it; measured `nd 481..642 -> 0`.
5. **Struct returns/by-value arguments leave no copies in MWCC**: if retail shows `jal memcpy` before a call, the source has `memcpy`.

## Closest misses and measured dead ends

- `FUN_0038a180` (mt_evtMisc, 40 insns): the retail loop copies ten floats and four halfwords per iteration with the four `lui`s hoisted but the `lh`
  loads left in the loop, grouped before the four `sh`. Every direct-global form hoists the `lh` as well (`opt_loop_invariants on`); with
  the loads through a pointer local they stay in the loop but share one base register; a struct assignment of the four halfwords goes through
  a stack temporary; no pragma changes it. First 38 words match (`switch (uGpffffb924)` / `if`), the loop body does not.
- `func_001d1910/19d0/1b60/1c20`, `func_001d4180` (k_unit): the `valid = 0; if (a && b) valid = 1; sltu; == 1` validity test only comes from a
  multiply-assigned local; a `static inline u32` helper returning it folds the flag into branches (`sltu` per pointer test, nd 79..108), the
  `K_FldUnit_HasResources` form gives nd 85. Recovering them needs the banned boolean-normalisation local.
- `FUN_0041abc0` (nd 8): `regalloc_order.py` capture (reduced, preprocessed unit): `item` is the join temporary r63, `cmd` the entry load r41;
  retail wants `cmd` above `item`, but `cmd` must load in the entry block (before the effect-id table copy) while `item` is created after the call.
  No source order creates `item` first without a dead initialiser.
- `func_00313ca0`, `func_00318b90`: retail's `(entries + 0x40) + idx*0x50`; same as an earlier batch's note.
- `kwlnTaskUpdateAll`: typed body landed `NONMATCHING` at 13 of 56 words (fedf0063a). Semantics: update each running task; after one that stopped, step back over destroyed predecessors (state 3) and resume from the live task's `next` or the list head. Scoped `opt_loop_invariants` hoists the state constant; `if (kwlnTaskUpdate(task))` (not `!= 0`) drops the `u8` mask. The last words are the `sltu a0,zero,s0; xori a0,a0,1; bnez` value test of the walk pointer: no natural spelling produces it (`!(p == 0)`, early `break`s, a bool local, a `u32` pointer all fold to `beqz`), only the self-cancelling `((prev != NULL) ^ 1) == 0` is byte-identical (edit instructions 0), so the body keeps the plain test and the note names the exact spelling.
- `func_0031b220` nd 1: the retry branch into the state-1 body (jump threading through the switch); unchanged.

## Batch 2: battle formation menu draws and the HP gauge (btlEffect.c)

`src/Battle/btlEffect.c` has typed menu state (`FormationMenuState`) and gauge state (`BtlUnitGauge`), and an earlier batch had already recovered
its text/input siblings, so three more drew in a few compiles each (3 recoveries; 10 in total with the seven fusion functions).

| Address | Function | Commit | Shape of the fix |
|---|---|---|---|
| 002bea80 | `func_002bea80` | 9333b390e | Menu with message-id labels (`func_00171110(4001 + entry)`). Scoped `opt_propagation off` (width/height before the position args, nd 102 -> 0); the row count is `s32 count = (u16)(visible <= limit ? visible : limit)` (a `u16` local masks twice), `row = 0` before the id base (retail zeroes the counter before the hoisted `first + 0xfa1`), label id staged in a `u16`. FUN_003b2cb0's slot is `u32`, so the label pointer is cast at the call. |
| 002be720 | `func_002be720` | 46d390015 | Skill-name variant: entry count from `func_002bde10` (or 0x26f), `u16 skills[16]` list pointer, names from `DAT_007ce4ec`, now typed `char (*)[19]` (the two matched users index it instead of stride arithmetic). Same pragma and the same two ordering facts. |
| 002bce10 | `func_002bce10` | a7469331b | HP gauge draw. `BtlUnitGauge.from/to` (0x08/0x0c); the texture handle is **staged in a local before the float arguments** (a call as the last argument is evaluated after the floats and forces saved FP registers); `top`/`left` as new locals give retail's constant-first `add.s` (H.7) and, in 120 of 720 declaration orders, the register colouring; the old `btlEffectAddFloatFirst` helper and lifetimes pragma were not needed. `bpRoot001fef10` is a typed `u32 (u32, RwV2d*)` forwarder (the inner `func_00242b80` call stays unprototyped: a `u16` prototype masks inside the wrapper). |

Also: `y_misc.c` includes an earlier batch's `nmQuat.h` for FUN_003c7070 (29b2b528c).

New measured dead ends (btlEffect.c):
- `func_002c0ac0` (target pick by status / lowest HP / lowest SP): structure matches (switch of cases 1,3,2 written in that order for the 2,3,1 tests, switch of
  the five type ids, three scans), 210 vs 218 words; what is left is retail's `offset = specificId * 0x2c` held in `$s1` with a fresh `lw -0x48F8($gp)` per field and
  C-first displacement adds (`addiu 0x1c; addu offset`): E.5's reverse floor on a global table pointer, needs the banned raw-offset form (draft kept in `build/e/c0ac_best_a3.c`).
- `func_002bc9c0`/`func_002c1080`: RenderWare device-slot quad draw (blocked as below) and a goto-shaped target filter (m2c shows `goto block_14/20/25` over a 12-way condition); not attempted. `func_002bef20` recovered in batch 3.
- Changing `func_002bc9c0` to the colour/texture-first order (as m2c prints it) breaks the three menu draws that match with the float-first prototype (constants materialise last there),
  so the float-first declaration stays and call results are staged in locals instead.

## Batch 3: result screen (sfl_result.c) and the battle menu task

`src/Main/Social/sfl_result.c` already had typed `SflResultWork`/`SflResultEntry`/`SflResultStatPair` and a dozen matched siblings; five more of its
raw bodies and the menu update task of `btlEffect.c` fell once their structure was read off the retail asm (jump tables dumped from the
executable: `struct.unpack` on `build/SLUS_216.21` through the program headers) and the same four checks were applied each time: the switch
case order, the base-first `addu` (index slot pointer), the saved-register pair, and a scoped `opt_loop_invariants` probe.

| Address | Function | Commit | Shape of the fix |
|---|---|---|---|
| 001f9a80 | `sflResult001f9a80` | 09572d2b1 | Non-persona card layout. `u32* indexPtr = &work->nonPersonaIndices[i]; entry = &work->entries[*indexPtr];` gives retail's base-first `addu`; locals ordered `position[2], output[3], scale[3], RtQuat rotation, RwV3d axis` (later declared = lower address). |
| 001f6a60 | `brRewardAdvanceState` | ecede3438 | State machine over `work->state` (`for (;;) switch`, `continue` per notes). `scrForceTraceCode` returns `u32` (it forwards `scrTraceCode`'s result); the equipment buffer is `DatEquipment[8]` (was `u8[8][20]`); the last state saves `work = sBrReward` after the assert (a plain `sBrReward->` reload is one instruction too many). Removing the old `INCLUDE_ASM` kept `FUN_001f9680` MATCH (the stale W161 note is gone). |
| 001f6630 | `func_001f6630` | fd2657118 | Reward layout setup. Scoped `opt_loop_invariants` (nd 29 -> 0: the first loop keeps `0x670` and its counter in temporaries); `switch (work->mode) { case 1: ...; case 0: break; }` (**mwcc emits the compare chain in reverse source order**: `case 0` last tests 0 first); the `personaCount` overflow test is two statements (`owned = FUN_001756f0 & 0xffff; capacity = FUN_00175410 & 0xffff;`, retail calls 1756f0 first and reloads the count after both calls); the first loop's counter is a block-local `slot`; `K_ASSERT(count <= 8, 0x272)` (the `< 9` spelling puts the `slti` result in `$v0`, `<= 8` in `$at`). |
| 001f5b20 | `func_001f5b20` | a2849b152 | Per-frame update: two 30-frame alpha fades (`fade-out` keeps `ratio = timer / 30.0f` in a local so the `256` constant loads between the ratio and the `1.0`), nine-state dispatch with the message-window sequence, per-entry colour/position refresh. `SflResultStatPair.amount` / `statPairCount` are `s32` (signed `lw`/`slt`); `FUN_003c7c20` is `(s32 group, s32 id, s32 kind)` in `nmCmdList.h` and its definition (the `u64` form made the amount a zero-extending `lwu` and moved the load before the constant; nmCmdList.c status-identical). The uninitialised `release` read in sub-state 1 is retail's own (it keeps `$s0` from the other sub-states). |
| 002bef20 | `func_002bef20` | a797582c2 | Battle command-menu update task. `FormationMenuState.onInput` at 0x14 (a `u16` hook; the call result is re-masked); **explicit empty `case 0:`/`case 5:` keep the 7-entry switch dense so mwcc emits the jump table** (5 cases of 7 compile to a compare chain); `parent` staged in a local (`work->current = parent; parent->child = NULL`); the second switch lists `case 10` before `case 6`/`case 7` (reverse-order compare chain 13, 7, 6, 10, 5, ...). `FormationUpdateResult` (flags, state, value0..3, value4) for `func_001fdf10`. |

Shared prototypes added to `sfl_result.h` for the panel and pose helpers the result screens use (`sflDataSetupLayoutPanel`, `sflDataSetupFramePanel`,
`func_0020c590/0020c5f0`, `func_0024fd80/0024da60/0024f090/0024f9f0`, `brRewardAdvanceState`, `func_0021a120`, `sflCard00259380`, `sflCardResetAllNodes`,
`func_001b07d0`, `pscPanelSetColor`, `gcPose0024f960`, `func_0020ac90`); the identical local copies in `br_root.c`, `sfl_root.c`, `sfl_card.c` are removed. Not
moved: `br_friend.c` (does not include the header). `scrForceTraceCode` still has local `void*` externs in `br_root.c`, `br_friend.c`, `sfl_root.c`, `sfl_result.c`.

New measured dead ends:
- `FUN_00389b50` (mt_evtMisc, copy of the child list into the template table): structure and statuses recovered (`EvtChildTemplate{count, entries, kind}`, two `FUN_00386ae0`
  allocations inlined by retail, so the source writes `RwCalloc(1, size, 0x40000)` + assert + `FUN_00386c40` twice); nd 242 floor. Retail takes `&rwGlobals.memFuncs.RwCalloc` once into
  `$s1` (CSE across the two calls) and does not strength-reduce `index * 0x54`; ours keeps `lui/lw` per call and a running offset, and the pointer local that forces the address CSE
  adds a sixth saved register. `-inline auto` on the unit inlines `FUN_00386ae0` but loses `FUN_0038d790` (nd 49). Best draft: `build/e/b50_best_nd242.c`.
- `func_002f14a0` (btlVoice, nd 13): the loop counter / slot count pair is a regalloc-order swap (retail wants the count below the counter, F.10: the count is a single-definition local, so its
  temporary is numbered above the counter). Single index variable, `u16`/`s32` count and 23 declaration orders all stay at nd 13.
- `FUN_001d5a90` (k_fldCamera, nd 14): same kind of swap (`work` is `$s0`, task `$s1`, ours is task `$s0`, work `$s3`); not retried.
- `func_002c1080`: m2c shows a goto web over a 12-way condition; not attempted.

## Batch 4: AI skill pickers (btlAIScript.c) and battle voice/camera (btlVoice.c)

`btlAIScript.c` already had three matched siblings of the skill-list pickers (`func_002c4a90`, `func_002c4c80`, the usability helper at 0x2c2b20 written
out inline), so their neighbours came by copying the proven shapes; the camera/voice handlers in `btlVoice.c` have typed twins in `btlCamera.c`.
`build/e_m2c.py` now emits the jump tables (read from `build/SLUS_216.21` through the program headers, with `.L` labels inserted at the case
targets), which removed the "jr without a jump table" failure that hid about half of the unattempted bodies; `build/e_score.py` / `e_put.py`
score and splice whole-function candidates (the `e_probe` region excludes the signature).

| Address | Function | Commit | Shape of the fix |
|---|---|---|---|
| 002c4e50 | `func_002c4e50` | a372c4f82 | Heal-skill pick by closest remaining HP; the `func_002c4c80` body with `u16 count, u16 modeArg` parameters (no masking locals), a signed 64-bit `distance` through `func_0051e0e0`, `u32 bestSkill`. Scoped `opt_loop_invariants` (nd 181 -> 0). |
| 002c5030 | `func_002c5030` | 2500b375c | Candidate list by element and flag. `index` declared before `count` (F.10 pair), `s64 element = (s16)func_003082f0(...)` (retail spills it wide and passes it to the K&R `func_003080c0` unconverted), `usable` chain as in the matched sibling, switch with cases 0 then 1 (the compare chain runs in reverse source order). No pragma. `func_002c2ed0` and the two forwarders now take `BtlAction*`. |
| 002c2ed0 | `func_002c2ed0` | d18235008 | Element usability test: `s32 element` with `(s16)` casts at the callee (the callers' s16 casts and the callee's re-extension are the retail pair), `u32` result (the `bool`/`u8` form adds an `andi`; the forwarders became `u32` too), scan over the three skill ids as a `switch`, tail `!((x & m) != 0)`. Scoped `opt_loop_invariants` (nd 56 -> 0). |
| 002c5fc0 | `func_002c5fc0` | 492f487a4 | The same list builder for one element; single exit `return result` with `result = -1` in an else (the m2c "duplicate return" is that, not two returns); the hand-over to `func_002c5380` is an unprototyped no-argument call (retail leaves a0..a3 untouched). |
| 002f5030 | `func_002f5030` | 26173f653 | Least-used party member voice pick. `BtlWork.unk_b5cTable` (no readers) became `u16 voiceUses[11]`; the second loop indexes `gBtl->voiceUses[candidates[index]->charId]` directly (a `unit` local or an element pointer folds the `addiu 0x40` that retail keeps); scoped `opt_loop_invariants` (nd 557 -> 0). |
| 002e7330 | `func_002e7330` | 8cd1d04f0 | Camera script pick for party actors, twin of `FUN_002b1e00` (weapon-typed table for char 1, `BtlCameraSeqTable` stride 0xf4). `if (unit->genus != 0) return;` right after the unit load (an `else { return; }` branches to a stub), declaration order script before unit. |

Measured dead ends of the batch:
- `func_002c3770` (target pick by HP ratio with a bubble sort, 1136 B): landed `NONMATCHING` at 19 of 280 words (83077c214). The index-first skill-table read closes under **E.5a with an offset local**: `s32 skillOffset = id * sizeof(BtlSkillEntry); ((BtlSkillEntry*)(skillOffset + (s32)DAT_007ce3f8))->effectKind` compiles `lw base; addu offset, base` (the inline `id * 0x2c + (s32)base` and the typed `[id]` stay base-first), the same-line `addu order:` note satisfies the gate. Also: separate counters per loop, `count > 4` for the fused compare, scoped `opt_loop_invariants` (58 -> 19), the weights loop on `(u16)count`. Residual: the swap's second `ranks[j].ratio` pointer (`addiu a1, a2, 4`) and the hoisted `limit - 1` / `1` / `swapped` temporaries' registers; ratio-slot pointers, element pointers, struct copies and 450 declaration orders stay at 19..29. `func_002e3120` (voice slot lookup) went 217 -> 201 nd (4c4a3ec51, NONMATCHING): the second loop's own counter, direct `gBtl->voiceChars[i]` reads next to the slot pointer, scoped `opt_loop_invariants`; retail recomputes the scaled index for the id clear (2 words).
- `func_002f2550`: the nd 17 `action`/`parent` saved-register pair (W421) is F.10's single-definition floor; unchanged.
- `func_002ecc60` (0x2ecc60, vector dot products with `mula.s`/`madd.s`), `func_002eabf0` (a 1.6 KB packet builder with 15 unnamed callees): not attempted.
- `func_002c5380` (revive/heal/cure skill picker, jump-table switches): structure recovered (draft `build/e/c5380_best_nd465.c`, 400 vs 398 words). What is left is the per-case limit: retail keeps `skillCount` unmasked in `$s1`, masks it into a separate temporary per case (`$s6` in the revive loop, a spilled copy in the heal loop, an inline `(u16)` in the cure loop) and holds `mode` in `$fp`; the single-variable `skillCount = (u16)skillCount` spelling that closed `func_002c5030` spills `mode` here. `func_002c59d0` and `func_002c1080` (goto web over twelve conditions) were not attempted.

Tools promoted from this batch's scratch (06aabc9ee): `tools/m2c_decompile.py` now emits jump tables (read from the retail image) and accepts `-` for no C context; `tools/fn_splice.py put|score` replaces or scores a whole function definition. Lever worth reusing from batch 5: **an offset local followed by `(T*)(offset + (s32)base)` is E.5a's integer form** (the inline sum folds back to base-first).
