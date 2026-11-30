# Recovery inventory 07

batch file the batch list (222 first-party `NONMATCHING` functions, sorted by `nd`). Every row below reached
`MATCH` in `tools/verify.py` with no other status in its file changing (checked per file against the previous report with a status
diff). Plausibility gate (`--gate --callcast`), name, reloc, literal, defuse and `protos_lint` gates were run after each landing.

Final full `tools/verify.py` (after merging `p3fes-complete` cc3b1f624): 7135 / 8228 first-party `MATCH`, 1092 `NONMATCHING`,
1 `SIZE_MISMATCH`; against the baseline report there are 56 `NONMATCHING -> MATCH` changes batch-wide and **no** `MATCH` lost
(14 of the 56 are mine; the rest arrived with the merges; the `GONE` entries in that diff are the Fcl unity re-layout, not lost matches). `configure.py && ninja`: both checksums OK, 27 demotions (the baseline the
batch owner gave). All gates: plausibility 0 new / 0 grandfathered, name gate clean, reloc exit 0, literal audit 2225 functions / 0
mismatches, defuse 0 conflicts, `protos_lint --gate` exit 0.

## Recovered (14)

| Address | Function | Commit | Shape of the fix |
|---|---|---|---|
| 00194b80 | `kwlnTaskCreateWithAutoPriority` | 482446327 | Ancestor-priority scan as an early-return `static inline` helper (several users of the shape, `ancestor = parent` initialised at the declaration), scoped `opt_loop_invariants on` around helper and caller (nd 131 -> 0). |
| 0010c7d0 | `func_0010c7d0` | de3520f11 | `HSfdAsyncEntry.byteCount` is `u32`, not `s32` (the retail compare is unsigned); nothing else (nd 22 -> 0). |
| 002e4f50 | `func_002e4f50` | d69527b79 | `btlCameraGetCloseView` early-return inline helper; the shared-exit branch layout of retail (`daddu $v1,$zero,$zero; b END`) is an inlined return, so the helper is the honest spelling (nd 98 -> 0). |
| 002be390 | `func_002be390` | 05edc74d2 | The font callee takes `(s32 x, s32 y, f32 depth, ...)` and returns `int`; the callee's argument order is what fixed 20 words. The prototype is single-sourced in `include/fr_font_internal.h` (2c6a1ffdb); the label table is `u32 D_00696D90[]` so no call-site cast is needed (a `(u32)` cast at the call sites turned MATCH into MISMATCH). |
| 002bc2f0 | `func_002bc2f0` | 32ce5d3c2 | Inline `btlEffectFormationSlot(Battle*, idx)` with two index variables (`formationIndex`, `releaseIndex`), scoped `opt_propagation off` (nd 12 -> 0). |
| 002bfcb0 | `func_002bfcb0` | 253f1c964 | Loop of early `continue`s with the store as fall-through, real `datCalcIsDead`/`datCalcChkBadStatus` prototypes (header `datCalc.h` now included), `memset(selection->entries, ...)`, scoped `opt_loop_invariants on` (nd 327 -> 0, 473 without the pragma). |
| 001d5f90 | `func_001d5f90` | a605bc64b | Switch in written order (0 falls into 1, 2 stops), `RwV3d target = {0,0,0}` and the axis read inside both branches, `angleDelta * (sine - lastSine)`; the pool constant is `gHalfPi` (81b0ea681: the value `0x3fc90fdb` is pi/2, the old `fGpffff8110` comment said 2*pi). nd 390 -> 0. |
| 001d6bc0 | `func_001d6bc0` | 95785b730 | One shared helper switching on camera type, function-scoped `opt_propagation off`, field ids passed uncast to `sprintf` (nd 501 -> 0). |
| 0042fd80 | `FUN_0042fd80` | 1fbd0492b | Dungeon cell scan: scoped `opt_loop_invariants on`, direct `dungeonCells[row][col]` subscripts, `column` declared before `row` (nd 49 -> 0). |
| 0043a0b0 | `FUN_0043a0b0` | f51daf737 | `YUnitWork.unk_1216` is `s8`, and `FUN_00435370`'s parameter and two prototypes follow (retail reads the byte signed). |
| 00439f60 | `FUN_00439f60` | 6b7dbbd95 | `FUN_001c6720` returns `YUnitBody*`; `FUN_001d8d80` returns `struct KwlnTask*` and takes `void*`. |
| 001a7370 | `func_001a7370` | 9fc16e1ec | Static rank table (the string is `per3FogDisable`), scoped `opt_loop_invariants on`, stale probe notes removed (nd 320 -> 0). |
| 00314170 | `mdlAnimLoopCallback` | 3837154ed | The two guards (no control block / clip found) reach one loop-setup block through the single noted shared-exit `goto`; resource null test before the single sign extension, clip count kept in a local for the repeated bound test. The comma form was nd 12, a duplicated block nd 220, an inline helper nd 289. |
| 002bdfb0 | `func_002bdfb0` | c27fe0cac | Formation menu input. Early `return`s per input class; the one-row/page step count is a ternary (`steps = pressed ? 1 : visibleEntries`, not an if/else: that changes the join layout); both descending branches are written the way the compiler lays out the *complex* arm first (`selected <= first + 1`, and `selected >= first + visible - 2 \|\| selected >= count - 2`), with the simple move last as in retail; `HPAD_BTN_*` masks; parameter typed `FormationMenuState*` (three callers lose their `(int)` cast). Scoped `opt_loop_invariants on` + `opt_lifetimes on`: the function differs in 121 words with neither, 56 with `opt_loop_invariants` alone, 120 with `opt_lifetimes` alone. |

Other landed changes: `gHalfPi` named at 0x007cae00 with a `name_sources` line (81b0ea681); every other use of the Ghidra spelling `fGpffff8110`
(`mdlEffect.c`, `y_timeLimit.c`, `y_stparts.c`, `rw/rtanim.c rpworld.c rpusrdat.c rprandom.c`, the six Fcl unity parts) was then
renamed to `gHalfPi`, the unused `fGpffff8110_y2` typed declarations in `y_timeLimit.c`/`y_stparts.c` dropped, and the
`symbol_aliases.txt` line deleted (13 units status-identical, 27 link demotions as before); `FUN_003b2cb0` declared once in `include/fr_font_internal.h` (2c6a1ffdb; three duplicate
declarations remain in `frTagTable.c`, `y_misc_callees.h`, `fclShopDraw.h`, not touched).

## Improved but still `NONMATCHING`

- `func_0031b220` 0031b220 (mdlManager, nd 413 -> **1**, 146/146 insns; commit 777ca4315). States 0..5 fall through in written order with one
  shared teardown label and `break`s to a common result return. One word left: after `func_00319970` fails retail writes `state = 1`
  and branches straight into the state-1 wait body (`b .L0031B378`, *inside* the `if (state == 1)` block); every structured
  spelling (`continue`, `for (;;)` with the case label inside, flag) branches to the dispatch top instead. Needs a goto into the block,
  which the single-forward-goto rule does not allow.
- `func_001d0e50` 001d0e50 (k_unit, nd 409 -> **222**, 207/212 insns; commit 3f86d429c). Rewritten in retail statement order with the
  sibling `func_001d1360`'s spellings. Found on the way: the front end makes its own address temporary (`&gFldUnitsPc[i]`, then `+ 0x54`)
  when the same `gFldUnitsPc[i].resrc` expression occurs several times, and folds a *single* occurrence onto `unit`; so the repeated
  `gFldUnitsPc[i].resrc->...` (not a `unitResource` pointer) is what reproduces retail's second resource pointer. One site is left:
  retail forms the `charId` address afresh (lui/addiu/addu then `lhu 0x1A8`), every spelling tried (`(&x)->`, `pc` local, `(x + i)->`,
  casts, three `unit` assignment spellings) folds the single occurrence onto `unit`.
- `FUN_0041abc0` 0041abc0 (y_misc, nd 8, 131/131 insns; commit 24e3060b6): typed draft behind `NON_MATCHING`; only the `cmd`/`item`
  `$s0`/`$s1` pair is exchanged.

## Closest misses and measured dead ends

Register-pair exchanges (retail `$s` order differs, bytes otherwise equal). The model in `docs/matching-levers.md` F.10 explains all of
them: with at most six call-crossing nodes the highest vreg gets `$s0`; with more, the lowest-spill-score (ties: highest vreg) picks are
coloured last. A declared local that is single-definition does not exist as a vreg; the temporary that holds its value stands in, numbered
by where the source creates it.

- `func_002f14a0` 002f14a0 (btlVoice, nd 13, 120/120): retail `i=$s0`, `count=$s1`; ours exchanged. Debugger capture: `i` is declared
  local r33 (multi-definition), `count` is the `lhu` temporary r39 (single definition), so `count` has the higher vreg and gets
  `$s0`. Retail needs `count` below `i`, i.e. `count` itself a surviving declared local (a second definition) declared before `i`.
  Declaration permutations (720), one vs two index variables (the original had two), `u16`/`s32` count and pragmas do not move it; an
  extra `count = 0` before the zeroing store would, but is a dead store.
- `FUN_001d5a90` 001d5a90 (k_fldCamera, nd 14): `work`/`parentTask`/two slot pointers permuted; all declaration orders nd 14-16
  (also with `RwCalloc` for the function-pointer allocation). Not explained by the vreg-order model; no lever found.
- `FUN_0043c180`, `FUN_0043c340` (y_misc, nd 10 each; same body except the skill id 0xcd/0xcc): retail `player=$s0`, `owner=$s1`; ours exchanged.
  Capture: 8 persistent nodes, so the two lowest-score picks (both score 4) are coloured last and the tie goes to the higher vreg; `owner` is
  the late `addu` temporary r69 (the declared local is propagated away) and `player` the entry `sext` temporary r46. Retail needs `owner`
  to survive as a declared local below `player`. 24 declaration orders, `owner` inner/top scoped, `owner = other`, no `self`,
  `slotIndex` used directly, owner null tests: nd 10 or worse (a repeated `gFldUnitsPc[slot].unit_id` instead of `owner` makes the
  second and third use a different temporary: nd 181).
- `FUN_0041abc0` (nd 8): same family (`cmd` declared local vs `item` join temporary); declaration order, scopes, ternary/else forms tie.
- `kwlnTaskUpdateAll` 00194100 (kwlnTask, still `INCLUDE_ASM`): best nd 74 (outer `if` + `while`, `opt_loop_invariants on`); retail normalises
  `prev != NULL` with `sltu/xori` inside the destroy-chain loop and is one word longer.
- `func_00313ca0` (nd 139) and `func_00318b90` (nd 213), mdlManager: retail forms `(entries + 0x40) + idx*0x50` with the 0x40 added to the base
  *before* the index scale and loads at offset 0, the typed `entries[idx].rtAnim` folds it into the load (`lw 0x40(...)`, which is
  what the matched sibling functions in the same file have). The only spellings that give the base-first order are raw stride
  arithmetic on a `RtAnimAnimation**` or an `(offset + (s32)base)` pointer, both banned; the child half of `func_00318b90` already
  matches the folded form.
- `func_002e3120` (btlVoice, nd 217 -> 214 best): needs `opt_loop_invariants on` (it hoists the `-1` and `gBtl` in loop 2 and keeps the
  per-iteration `gBtl` reload in loop 1 as retail does), an unsigned bound (`12u`) for `sltiu`, and `gBtl->voiceChars[i].genus/.id`
  reads with the slot pointer used only for the store; retail then also recomputes `(i & 0xffff) << 2` for the id clear and allocates `i`
  to `$t0`. Not landed (214 vs 217 is noise).
- `func_0010c5f0` (h_sfdply, nd 54 best, 20 further loop/`continue` forms nd 62-250): retail's `while (entry)` is a guarded do-while whose
  inner state switch ends in `entry = entry->next; if (entry == NULL) return; continue;`; with `opt_loop_invariants on` and a
  `queued` label nothing closes the branch layout.
- k_unit `func_001d1910`, `func_001d19d0`, `func_001d1b60`, `func_001d1c20` (nd 95-97): retail renormalises the validity test
  (`sltu $v1,$zero,$a1; bne ..,1`); same family as the `func_001ce880` floor in `docs/matching-levers.md` (E.7): `ready = ready != 0` / `? 1 : 0` are banned, an inline
  `IsLoaded`, `K_FldUnit_HasResources` and the `a && b` value form do not reproduce it.
- `FUN_004350e0` (y_misc, nd 220), large bodies (`func_001d32a0` nd 390, `K_SceneDraw_UpdateDrwTrnsNpcSrtTask` nd 303,
  `func_001a23e0` nd 425, `func_001d3ce0` nd 580, `func_00241910`, `sflResUpdate`, `func_001cd9a0`): not recovered. `func_001d32a0` still
  works through a raw `s32* work` and `func_001b9120[i*0x100 + j*0x10 + 0x48]` stride arithmetic and needs its work and grid types first.
- `func_002f14a0`-style permuter output (`#pragma optimization_level 1`, an `action_p` alias, `(0, gBtl->bossSlots[i]).object`): matched
  only with banned constructs; not landed.

## Levers worth reusing

1. **Condition direction is part of the layout.** `a <= b + 1` and `a >= b - 2 || ...` put the complex arm first and the simple move
   last (`func_002bdfb0`); the Ghidra spelling `b + 1 < a` with the simple arm first produces the mirror image.
2. **Ternary vs if/else for a small value** changes the join (`steps`), and early `return`s per class keep retail's `b` to the single `jr`.
3. **A callee prototype's argument order and width is part of the caller's bytes** (`func_002be390`: x/y/depth order, `u32` label table
   instead of a call-site cast).
4. **Signed vs unsigned field and parameter types** (`byteCount`, `unk_1216`) close small diffs that look like register or branch issues.
5. **Repeated `gArray[i].member` accesses make the front end create its own address temporary; a single occurrence is folded onto the local
   pointer** (`func_001d0e50`): do not introduce a pointer-to-member local to get a second base register.
6. **Scoped `opt_loop_invariants`/`opt_lifetimes`/`opt_propagation`** with a `measured:` note, never file-wide.
