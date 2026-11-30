# Y stparts member screen recoveries 2

Scope: the function plus the `y_stparts`/`y_misc` types it needs. Started from an earlier batch's 1,122 edit
instructions (nd 31,400, 12 instructions short, frame 0x1E0). Now: **object size, frame (0x1F0) and every arm's instruction count equal retail
(11,303 words)**, nd 987 → 578, **~420 edit instructions**, all of them in 12 arms (2, 26, 27, 29, 34, 35, 37, 39, 40, 41, 44, 45); the other arms
(1, 3-24, 28, 31-33, 36, 38, 42, 43, 46-48) are exact in isolation. Levers 1-12 are in `y-stparts-member-screen-recoveries-1.md`.

## Tools added (all in `tools/arm_search/`, run from the repo root)

- `arms2.py ADDR FN CAND.c`: `arms.py` with the per-arm `oursSizeDelta` computed from the edit script (the cumulative-offset version in `arms.py` drifts once
  arms are long); `hunkstruct.py ADDR FN CAND.c LO HI`: only the hunks that are **not** a pure register rename (opcode, immediate or count differs). A count
  of 0 structural hunks in an arm means everything left there is colouring.
- `redarm.py ARM CAND.c [--hunks]`: **single-arm reduced compile (0.4 s instead of 13 s)** and an opcode-skeleton (register-blind) comparison against the retail arm;
  `import redarm as R; R.ctx(text, arm, pad)` prints retail/ours context per hunk. It reproduces the structural hunks of the full function exactly (every hunk
  carries 2 artifact edits: the arm-final `b; nop`), so statement-order and expression-shape questions are answered in a second. It does **not** reproduce colours
  (`work` is `$s3`/`task` `$s4` only because of the whole function's push order, see below).
- `armsearch.py CAND.c ROUNDS SEED OUT.c`: per-arm search over (a) the counter of every `for (X = ..; X < ..; X++)` loop (any of i j k m n, nested loops differ, a name is only
  reused where the arm never reads it outside the loops using it) and (b) the ordered block-scope declaration list of the arm (its own variables keep their text; the
  function-scope helpers i j k m n done cell sprite alpha count last stepStart stepEnd raster may be redeclared). **All arms are mutated in one compile** (arm colouring is
  separable), each arm whose own edit count drops is accepted, the merged state is recompiled to confirm: 586 → 424 in ~10 rounds (13 s each, 2 compiles in parallel).
  `loopdecl.py` is the earlier counters-only version.
- `ra_sim.py` on the GPR snapshot of the whole function (rareduce: 7,388 nodes, replay MATCHES; the 70 MB JSON needs ~1 GB): the last pushed (= first coloured) nodes
  are the function-scope variables v44 `sprite` `$s0`, v37 `j` `$s1`, v35 `i` `$s2`, then `work` v33 `$s3`, `task` v32 `$s4`, `done` v42 `$s5`. A function-scope
  `done` has spill_score 18 on a degree-1069 node, so it is pushed early and coloured late; retail's `done` is `$s0`/`$s2` in every arm, i.e. it is a **block-scope local
  of each case** (small degree, high score). That is why the per-arm declaration lists are the right lever and why one function-scope `done` can never match.

## Levers (13-)

13. **Direct slot stores, no chained assignment, no `slot` local.** `work->extra[i] = campD8MakeSprite(...); work->extra[i]->alphaCutoff = 0xff;` keeps `&work->extra[i]` in a saved
    register across the call (the reload after the store is forwarded to the call result, but the address CSE stays); retail's `addiu $s1,$v0,0x33C ... sw $v0,0($s1)` is exactly that.
    `work->sprite[i] = sprite = call; sprite->alphaCutoff = 0xff; work->sprite[i]->x = ...` and the `slot = &work->icon[r][i]; *slot = sprite = call` forms (levers 8 of an earlier batch)
    are retired: same skeleton, no chained stores, `slot` local deleted (arm 5: 7 edits → exact).
14. **Statement order that moves a hoisted address**: `raster = work->textureC[i]->raster;` first in the colour loop and `r, g, b` order (arm 26); `cell = &D_006B46D0[28];` at the head of the
    else branch (arm 35, retail forms the pointer before `work->extra[i]` is addressed); the `visible = 0` store of the sprite table after `yScale` in the second of the two
    near-identical blocks (arm 41); `fade`/`fadeIn` locals that evaluate a nested call before the float arguments of the outer call (arms 41, 44).
15. **`alpha = fadeF;`** (u32 `alpha` from an f32 result) after the `if` that bumps the counter: the float→u32 expansion then sits before `&work->pos[i]` is formed, as in retail
    (arm 34; `(u32)fadeF | 0xffffff00` at the call site put the address first).
16. **Prototype/field facts from retail loads**: `FUN_00449fe0`/`FUN_0044a110` take `task` first (retail evaluates it first; float parameter order is only evidenced by the argument evaluation
    order); `FUN_0044a240(.., s8 frame, ..)` (`lb`, not an `andi`); `YSmapCfg.unk_c0` s32 (`lw`), `unk_a5`/`unk_250` s8 (`lb`), `YMapMemberWork.unk_258` s8, `YSpriteSlot.visible` s32 (`sw`).
17. **The third halfword of `trio`/`grow` is not padding**: `YMapTrio.fade` (stored by `fclEaseInterpolate`, then reused as the sprite alpha; retail `sh ... 0x488($s3)` then
    `lh $v0,0x488($s3)` in places) and `YMapGrow.delay` (counted down before the row animates); `YMapPair6.c` is only cleared.
18. **Expression shapes**: `(f32)0x101 - work->unk_950 * (f32)work->scroll` (the scroll-thumb `msub.s`), `done`/`last` merged (`last++` / `last--`), `x++` read-modify-write forms (an earlier batch lever 4),
    `D_006B46D0[k]` pointer vs direct per site, one `cell` per block.

19. **`#pragma opt_lifetimes on`, function-scoped (measured, nd 459 -> 283, edits 301 -> 107)** and one arm-local declaration order per arm: with live-range splitting a function-scope
    `sprite`/`done`/counter takes a different register per use, as retail does (case 39: `sprite` and `done` share `$s2`). Block-scope copies per loop alone (levers 10, 3 of an earlier batch) plateaued at 301;
    the pragma only pays once the declarations are searched again (`armsweep.py`), because it changes which declaration orders colour correctly. `loop_invariants on` is already in force at the function.
20. **Colour-robust edit count**: `lever_lib.align` latches onto the wrong copy of a repeated sequence once many registers differ (3,795 'edits' for an opcode-exact function). `edits2.py` aligns on the register-blind
    skeleton and counts differing words (`arms3.py` prints it per arm); every search after this point uses it.
21. **Comparison forms that change `slti $at,..` vs `slti $v0,..`**: `if (x >= 7)` is `slti $v0,$v0,7`, `if (x > 6)` is `slti $at,$v0,7`; retail uses the `$at` form for `listCount > 6` (four sites) and `cursor > 1`.
22. `u32 YMapMemberWork.scriptSize` (the `scrCreateTaskFromScriptMemory` size argument), arm 41's panel uses `unk_254`, not `unk_253`.

## Per-arm status (edit instructions; `arms2.py`)

| arm | edits | what is left |
|---|---|---|
| 2 | 5 | argument-load order of `RwCalloc(1, file->fileSize, hint)`: retail loads `fileSize` before the constant `1` |
| 26 | 10 | the three `color3[i]` byte stores come out r,g,b in ours (retail address-first `addiu $t1,$a1,0x444` then b,g,r); `&color2[i].g/.b/.a` pointer order |
| 29 | 36 | `&D_006B46D0[55]` pointer form (only the first `cell` assignment of an arm keeps `lui/addiu; lb 0($v0)`; the second folds into `lb 0x14A($v0)`), expression order of `(iconCount - i) * 0x1c + 0x76 + (6 - iconCount) * 0xe` (retail adds the constant first) |
| 35 | 7 | `selected` decrement sunk after the cell-33 stores (retail loads the id into `$a1`) |
| 44 | 32 | preheader order of the hoisted constants/pointers of the `j` loop (retail `&28 > 6 > 4.0f > &31 > 0xFF` by vreg), `top`/`y` evaluation order of the `columnCell` call |
| everything else | 0 | exact |

## Not closed / measured dead ends

- `chained assignment` forms for the colour loops (`a.g = a.b = a.r = 0xff`) would give retail's address-first order but are banned; a `RwRGBA *c` local gives `c+off` addressing, not the four
  separate saved address registers retail has.
- `cell`-pointer vs direct for `D_006B46D0[55]` in arm 29: every spelling gives the folded `lb 0x14A($v0)`, retail has `addiu $v0,$v0,0x481A; lb 0($v0)`.
- one-arm reduced functions do not reproduce `work`=`$s3`/`task`=`$s4` (they are coloured by the whole function's spill-pick order), so colours must be searched on the full function.

## Batch 2: asm-only functions and the chase-AI drafts (y_stparts.c)

Matched (asm-only stubs): `FUN_00454f50` (768 insns), `FUN_00457a40` (752), `FUN_00458cb0` (693), `FUN_0044d600` (622). Matched drafts: `FUN_004501b0` (608), `FUN_00450b30` (601), `FUN_0044fab0` (317).
Improved: `FUN_0044beb0` nd 74 -> 18, `FUN_0044f300` nd 204 -> 25 (both: saved-register naming only), `FUN_0043ca30` parked at nd 252 (levers 13-22 above).

23. **A `const RwV3d*` parameter that retail's callers bind to a call result is a by-value declaration at the call sites (the key lever of this batch).** Retail's Yajima code calls
    `FldEvent_HasLineOfSight`, `func_001afa20` and `func_001b0020` with `K_FldFrame_CtlGetPos(..)` / `mdlGetMatrix(..)->pos` as the position: an unnamed call-result temp that sits among the other
    call temps, with the matrix pointer spilled with `sq`/`lq` across the position call. The callee bodies (k_event.c, k_fldFrame.c, 400 B for the first) read the position through the incoming pointer, whereas a
    by-value *definition* copies the parameter into the callee frame (k_event.c: 416 B against 400 B, MISMATCH). On this ABI a by-value `RwV3d` is passed by address (an lvalue argument is not copied), so the
    declaration in `Yajima/y_misc_callees.h` (which k_event.c and k_fldFrame.c never include) is by value and the definitions keep the pointer. All other call sites (lvalue arguments) are unchanged bytes.
    Before this, every named `sight`/`matrix` local shifted every call temp by one slot per use and made the matrix spill `sw` instead of `sq` (the whole "retail's unnamed sight temp" residual of the drafts):
    `FUN_00458cb0` 6 edits -> 0, `FUN_004501b0`/`00450b30` 129/126 -> 0, `FUN_0044d600` 54 -> 0, `FUN_0044fab0` 5 -> 0, `FUN_0044beb0` 74 -> 18, `FUN_0044f300` 204 -> 25.
    The expression has to be written in place (`HasLineOfSight(mdlGetMatrix(..), K_FldFrame_CtlGetPos(..), r, r)`): a named `matrix` local changes the evaluation order of the two calls and keeps a variable home.
24. **One local per use is wrong when retail's slots are temps**: per-use named `sight1..N` locals fix the frame size but put the slots on top of the frame (named locals come before temps); only the unnamed temps give retail's interleaving.
25. **`dont_inline on` + `opt_loop_invariants on` + `opt_lifetimes on` as a measured trio (FUN_00458cb0)**: leaving out `dont_inline` costs 245 edits (+450 bytes), `opt_loop_invariants` 100, `opt_lifetimes` 64.
    A probe that splices the candidate into the stub's place also inherits the `#pragma` lines *before* the marker, so test pragma necessity by putting them after the marker in the candidate, not by deleting them.
26. **Loop that tests the same field twice** (`if (slot != j) { w = p->work; if (w->unk_07 == 0 || w->unk_07 == 8) w->unk_07 = 8; }`): `w` as a real local and the nested `if` give retail's single `lb` and the `beq` before the work load (edits 104 -> 6).
27. Duplicated tail: when retail repeats a block after both outcomes of an `if (a) { if (b) {..return} }` (FUN_00458cb0's walk-away branch), the C has to write it twice (`if (near) {..; far} else {far}`), with its own position locals before the by-value fix.

Tools added to `tools/arm_search/`: `probefn.py`, `dumpfn.py`, `skeldiff.py` (register/offset-blind hunk diff), `regmap2.py` (which saved registers are exchanged), `declsweep.py` (hill-climb over the leading
declaration order), `pragsweep.py` (every single `opt_*` toggle), `extractfn.py` (copy a marked function out for editing).

Not closed in this batch (state at the end):
- `FUN_0044beb0` (nd 18): `gridX`/`gridZ` take `$s3`/`$s2`, retail `$s5`/`$s4`, and the start-cell narrowings the reverse; 28 persistent nodes (rareduce), declaration permutations of the four and a 70-round hill-climb over all 13 do not move it.
- `FUN_0044f300` (nd 25): retail keeps `id` in `$s0` and re-narrows it into a throwaway `$v0` for each `id != 0`; ours shares the narrowed copy with the call argument and the stores (`s32`/`u8` id, an explicit `(s8)` and a declaration hill-climb tried).
- `FUN_004523c0` (248 edits): retail forms `&gFldUnitsPc[i].resrc` afresh in three regions (`addiu $s1,$v0,0x54` beside the direct `lw 0x54($v0)`; the folded `symbol + 0x54 + i * 0x1c0` in the route branch); value numbering shares the first.
- `FUN_00452a70` (27 edits): the folded player-resource address is formed at the top of the fall-through block in retail; `$s3`/`$s4` exchanged.
- `FUN_004514a0` (407), `FUN_004534b0` (515): untouched this batch (structure: `iterations`/`count` homes, a 0x10-larger frame; path-node address re-formed per member store).
- `FUN_00447f90` (2 edits): retail loads the config pointer (`lw $t0,-0x4604($gp)`) after the slot sign-extension; ours hoists it to the top (cfg local, expression form, unsigned literals, `opt_propagation` on/off tried).
- Pun cleanup of `FUN_00453d90`: no `*(T *)&lvalue` remains in y_stparts.c at this tip (regex over the whole file finds none).

## Notes of src/Yajima/y_stparts.c (to batch-1)

State at the notes: 111 of 121 first-party functions MATCH. Ten NONMATCHING, nd is the verify `normalized_diff` at this tip:

| function | bytes | nd | state |
|---|---|---|---|
| `FUN_0043ca30` | 45,216 | 252 (92 edits, 90 on the colour-robust count) | NONMATCHING, 11,303 words equal, frame 0x1F0 equal, function-scoped `opt_lifetimes on`; five structural hunks below |
| `FUN_0044beb0` | 5,968 | 18 (14 edits) | opcodes and stack offsets exact; only saved-register naming: `gridX`/`gridZ` take `$s3`/`$s2`, retail `$s5`/`$s4`, and the third start-cell narrowings (`0xc1c`/`0xc50`) take `$s5`/`$s4`, retail `$s3`/`$s2` |
| `FUN_0044f300` | 1,968 | 25 (17 edits) | opcodes and stack exact; the narrowed player `id` (see "Not closed" above) |
| `FUN_00452a70` | 1,280 | 111 (27 edits) | two hunks: `$s3`/`$s4` exchanged (retail `pcSlot`=`$s4`), and the folded `&gFldUnitsPc[pcSlot].resrc` address is formed at the top of the fall-through block in retail |
| `FUN_00447f90` | 208 | 10 (2 edits) | one load placed differently: retail `lw $t0,-0x4604($gp)` after the slot sign-extension |
| `FUN_004523c0` | 1,712 | 674 (248 edits) | 6 instructions short; `&gFldUnitsPc[i].resrc` re-formed per region in retail (see above); the draft still has named `matrix`/`sightPosition`/`startPosition`/`routePosition` locals: the all-expression spelling measured 247 against 248 edits, so it was not applied |
| `FUN_004514a0` | 2,256 | 1,602 (407 edits) | untouched this batch: retail keeps `iterations` in the stack slot and `count` in `$fp` (reverse here), narrows the `s16` bound at every read, tests `direction == -1` first, frame 0x10 larger (one more spill slot) |
| `FUN_004534b0` | 2,272 | 1,604 (515 edits) | untouched: retail re-forms the path-node address per member store (`opt_common_subs off` measured 676 -> 515) |
| `FUN_00452010` | 944 | 562 | untouched (C draft from an earlier batch) |
| `FUN_00452f70` | 864 | 617 | untouched (C draft under `#ifdef NON_MATCHING`, `INCLUDE_ASM` otherwise) |

The `HasLineOfSight` / by-value conversion (lever 23): finished for every y_stparts function. `FldEvent_HasLineOfSight`, `func_001afa20` and `func_001b0020` are declared by value in `Yajima/y_misc_callees.h`
(definitions in k_event.c / k_fldFrame.c keep the pointer); all call sites in y_stparts.c (17 + 17 + 8) and y_misc.c (5 + 13) pass lvalues or call results without `&`. Any further chase-AI helper that
retail calls with `K_FldFrame_CtlGetPos(..)` as a pointer argument needs the same by-value declaration (check k_fldFrame.h for the definition first: a by-value definition copies the parameter and mismatches).
Use `tools/arm_search/skeldiff.py` first on any new draft: when the skeleton diff is 0 and the offsets differ by a constant per region, a named position local is the cause.

### FUN_0043ca30 (parked at nd 252)

Five small structural hunks, all in `docs/notes/y-stparts-member-screen-recoveries-2.md` above (per-arm table and levers 13-22); the role tools (`tools/reg_webs.py`, `tools/ra_want.py`) refuse the function ("47 opcode differences, close the structure first"), so
the hunks must be closed by source shape first:

| arm | edits | hunk | tried |
|---|---|---|---|
| 2 | 5 | `RwCalloc(1, file->fileSize, hint)`: retail loads `fileSize` before the constant `1` | argument spellings, a `size` local, `(u32)` casts, swapped operands (`armsweep.py`); all give constant-first |
| 26 | 10 | the three `color3[i]` byte stores come out r,g,b (retail address-first `addiu $t1,$a1,0x444`, then b,g,r); `&color2[i].g/.b/.a` pointer order | colour orders of the stores, `raster` hoist, `rect.height = size.height = raster->height` (ruled acceptable), field-pointer locals (give `c+off` addressing, not the four saved address registers) |
| 29 | 36 | `&D_006B46D0[55]` pointer form (only the first `cell` assignment of an arm keeps `lui/addiu; lb 0($v0)`; the second folds into `lb 0x14A($v0)`), expression order of `(iconCount - i) * 0x1c + 0x76 + ..` | `cell` local vs direct, index-first spelling, `[55]` pointer in a block-scoped local; every spelling gives the folded `lb 0x14A($v0)` |
| 35 | 7 | `selected` decrement sunk after the cell-33 stores (retail loads the id into `$a1`) | statement order of the decrement and the cell stores, `selected` as `s32`/`u32` |
| 44 | 32 | preheader order of the hoisted constants/pointers of the `j` loop (retail `&28 > 6 > 4.0f > &31 > 0xFF` by vreg), `top`/`y` evaluation order of the `columnCell` call | declaration order sweeps (`armsweep.py`, `fnsweep.py`), nested-call locals (`fade`/`fadeIn`) |

Tools for it, all in `tools/arm_search/` (run from the repo root): `arms3.py` (per-arm colour-robust edit table), `armsweep.py` / `armsearch.py` / `fnsweep.py` (declaration and statement-order searches per arm or whole function), `edits2.py` (the count),
`redarm.py` / `hunkstruct.py` (reduce to one arm; one-arm reductions do not reproduce `work`=`$s3`/`task`=`$s4`, so colours must be searched on the full function), plus `probefn.py` / `dumpfn.py` / `skeldiff.py` / `declsweep.py` / `pragsweep.py` / `extractfn.py` / `regmap2.py` from this batch.
an earlier batch's lever for register-only floors (one local per value, capture, `build/batch-capture.py`/`batch-whatif.py` in the fcl worktree) has not been tried on 0043ca30 or 0044beb0; for 0044beb0 splitting `startX`/`startZ` per site and a 100-round declaration hill-climb stayed at 14 edits.

## fclFacility.c (new batch after the y_stparts notes)

`src/Event/Fcl/fclFacility.c` is a unity of the part files `fclMisc.c`, `fclBankManager.c`, `fclCombine*.c`, `fclShop*.c`, `fclDrawSprite.c`. From 664 MATCH / 38 NONMATCHING to **673 / 29** in this batch:
asm-only `FUN_003ce2a0`, `003cea50`, `003f67e0`, `003f61d0`, `0040fb90`, `00414320` (`0040d640` is a NONMATCHING draft, nd 2, see lever 31); drafts `FUN_003f1720` (and its callee `FUN_0017d1a0` in g_data_2.c), `0040a5b0`, `0040a640` closed; `FUN_003fe020` nd 111 -> 18.

Tooling: `tools/arm_search/probe.py` now inlines the unity's part files (`P3_SRC=src/Event/Fcl/fclFacility.c python tools/arm_search/probefn.py ADDR FN CAND.c`, `dumpretail.py`, `dumpfn.py`, `pragsweep.py`, `skeldiff.py`
all work on part-file functions). `extractfn.py FUN_XXXXXXXX out.c` copies a marked function (through its `#endif` when it is a `#ifdef NON_MATCHING` draft). A stale prototype in `fclFacility.c`
(`u64 FUN_...(u64 param_1)`) is the first compile error of every asm-only function: fix it before probing.

28. **Position/matrix arguments that retail builds as call results** (`FldEvent_HasLineOfSight`, `func_001afa20`, `func_001b0020`): by-value declaration for the Yajima callers, see lever 23 above. The Fcl unity has the same
    shape in `FUN_003cea50` (light colours are `RwRGBAReal`, passed by address to `RpLightSetColor`).
29. **By-value struct parameter vs retail's pointer callee** (`FUN_0017d1a0(DatPairKey key, ..)`): retail stores both halves of a 4-byte `{u16, u16}` key and reloads the word at the call, i.e. the callee takes the *struct* by value
    (it spills the struct, then reads `.low` with `lhu`). The `u32 key` form needed `(u16)key` and a `*(u32 *)&key` view; the struct parameter closes both `FUN_0017d1a0` (nd 136) and its caller `FUN_003f1720` (nd 42).
30. **Parameter order follows the callers' argument order even across the int/float split** (`FUN_0040d640(int x, int y, float depth, ...)`): retail copies `a0`, `a1`, then `$f12`, then `a2`.. into saved registers in that order.
31. **Frame size 0x40 larger than the locals explain** (`FUN_0040d640`): retail's frame has an extra 0x40-byte slot above the four vertices; a `RwIm2DVertex vertices[5]` reproduces it but the fifth element is never written or passed (count 4, no sibling uses five), which is a frame-padding local (ruled out). The function is NONMATCHING, nd 2 (frame 0x1b0 against 0x1f0); the cause of the slot is open.
32. **Per-arm `& 0xffff` into an `s32` local** (`value = func(..) & 0xffff;` in both arms of an `if`, then `sprintf(.., value)`): a `u16` local drops the `andi` (the callee is declared `u16`), a `(s16)` cast adds a second narrowing.
    **Calls through an implicit declaration**: `datGetEquipmentIdx` has no prototype in the Fcl unity; callers write `(s16)datGetEquipmentIdx(1, (s16)category)` and retail narrows both.
33. **`opt_lifetimes on`, function-scoped** closed `FUN_003f67e0` (a `$v0`/`$v1` swap of the dimmed-row alpha); the twin `FUN_003f61d0` needs no pragma.
34. **Chained float store order** (`scale.x = scale.y = scale.z = work->scale + record.scale;`): retail stores z, y, x from one sum; three separate statements keep x, y, z and load the operands in another order.
35. **Local table initialisers** compile to byte/halfword copy loops from the rodata (`const s8 dim[5] = {..}`, `s16 origin[4] = {..}`, `const s8 statIds[5][2] = {..}`); read the values from the retail bytes (`env.retail.bytes_at`).
36. **Two comparators** (`FUN_0040a5b0/0040a640`): hold only the two row words (`void *dataA = ((FclShopListMeta *)(*linkA)->obj)->data;`), write `((FclShopSkillPickNode *)dataA)->info->index` etc. in full at each use, and the
    persona table as plain `gPersonaTable[index].arcana` (retail forms `table + member offset` before the scaled index when the same member address appears twice, and evaluates the right operand of a subtraction first).

Remaining asm-only / draft functions of the unit, with what is known (all with the first compile error already fixed where noted):
- `FUN_00401de0` (1,568 B): persona -> shop item builder; at least eight inlined accessors with `K_Assert` line numbers (0x1b5d, 0x1b5e, 0x1b2f, 0x1a47, 0x1afa, 0x1b05, 0x1b37, 0x1b51, 0x1b52) and two inlined table lookups; not started beyond m2c.
- `FUN_004064e0` (1,472 B): persona details panel; nested switches on the persona kind, `sprintf` of five name sources, a 5-segment gauge loop; `gFclShopSlots` stride 0x40.
- `FUN_003f2320` (496 B): `adda.s`/`msub.s` (fused `x - a * b`) in the second loop; m2c only.
- `FUN_004044c0` (272 B, draft nd 166, `#ifdef NON_MATCHING`): retail computes `slot * 0x40` into `$s1` right after narrowing `a0`, before the first call, and adds the table base at each use (`lw base; addu base, off; lhu 0x14(base)`);
  ours re-derives it after the calls and forms `base + 0x14` first. A `u16` check, an `s32 slot` parameter and `opt_*` toggles did not help. Retail reads `gFclShopSlots[id].reward.stat[4]` into `$s0` before calling `FUN_003e6dc0`.
- `FUN_003fe020` (464 B, nd 18): the 16-byte data quad is copied field by field; retail loads the four floats first and stores after (each with its own `lui`).
- Untouched: 003cacc0, 003d5510, 003d5e60, 003d6f80, 003d74f0, 003d7ac0, 003d7da0, fclCombineList003dd260 (nd 912), 003e5b00 (nd 520), 003f33d0, 003f39a0, 003f3fc0, 003f4350, 003f45e0, 003f7390, 003fbc00, 003ff630, 003ffe60, 00401a00, 00403970, 00405f70, 004105e0, 00412bc0, 00414320.
- After every close run `python tools/link_report.py --explain src/Event/Fcl/fclFacility.c` (verify masks call targets and the low 16 bits of offsets); it reported "nothing to explain" at this tip.

### fclFacility.c, later in the batch

Closed: `FUN_003f2320` (stock highlight/discount pass: the row search is a `static inline` that returns the node or NULL, `s32 id` so the `s16` parameter narrows at the call, `opt_loop_invariants on` hoists the 0.25/0.3/0.5 factors),
`FUN_00414320` (background layer callback: two alpha conversions of one float, `FUN_0040e3c0(x, y, depth, f32 -> u8, ..)`). `FUN_0040d640` is NONMATCHING again after the padding-local ruling (frame 0x1b0 against 0x1f0, nd 2).
`FUN_003d6f80` is a draft (nd 56 / 24 edits): `fclCombineRollBounded`, the retry loops, the `FUN_003d7ac0` call and the `FUN_00176680` call match; the open hunk is the level-window predicate
(retail loads `output->persona.level` before `datGetLevel(1)` and expands a 0/1 predicate through two branches; an inlined `(a >= b - 10 && b + 1 >= a) ? 1 : 0` widens both operands).

Shape shared by `FUN_00401a00` (656 B) and `FUN_00401de0` (1,568 B), analysed but not closed: three inlined table lookups plus a membership test over a 16-byte id table.
- `.sdata` globals `0x7cd8e8` / `0x7cd8ec` (`{u16 key, u16 value} *` and a signed count), `0x7cd8c0` / `0x7cd8c4` (same layout, unsigned index compare) and `0x7cd8d0` / `0x7cd8d4` (16-byte rules `{u32 flags; s16 key; u16 result; u8 pad[8]}`, unsigned count,
  `flags & FUN_004016d0(persona)` tested only after the key matches, `K_Assert(DAT_006aede8, 0x1a47)` on the entry before it is read); retail loads the pointer and count before each loop.
- The id table `0x6af180` (eight `u16`) is copied to the stack once (`lq`/`sq`) and then again at every loop iteration by a four-pass copy loop (`lh`/`lh`/`sh`/`sh`): an inlined by-value accessor (`index >= 8 ? 0 : table.ids[index]`) called inside the search loop.
  A `typedef struct { u16 ids[8]; }` by-value parameter gives `lq`/`sq` for both copies, not the loop; the element type of the inner copy (retail loads with `lh`) is still unknown.
- Both functions are called with `K_Assert` line numbers from a different source file (0x1aa8, 0x1a47, 0x1afa, 0x1b05, 0x1b2f, 0x1b37, 0x1b51, 0x1b52, 0x1b5d, 0x1b5e), so the accessors are inlined from one header-like unit.
- `DAT_006af180` is declared as three `u32` leftovers in fclShop.c / fclShopMisc.c (`DAT_006af180`, `DAT_006af188`, `DAT_006af18c`); retyping it as the 16-byte table is needed first (and `FUN_00401a00`'s prototype is stale: `(s16 itemId, DatPersonaWork *persona, s16 *outSkill)`).
