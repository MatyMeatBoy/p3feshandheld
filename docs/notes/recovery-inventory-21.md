# Recovery inventory 21

an earlier batch continued an earlier batch's batch (`op_menu.c`, `op_title.c`, `bcm_panel.c`, `brp_param.c`, `sfl_psel.c`, `h_camp.c`, `_h_camp_system.c`) on a work branch.

## Recoveries

| Address | File | Size | Reconstruction |
|---|---|---|---|
| `00267430` `opTitle00267430` | `Main/Battle/Panel/op_title.c` | 6,640 B | **MATCH**, was assembly-only. Title update and draw: seven layers (frames 0xe/0xd/0x24/0x25/0x25/0x11, then the star strips and the nine strip slots) with a mode 0 fade-in ladder and a mode 1 pop-out ladder per layer. See "Levers" for what closed it (189 -> 57 -> 0 edits). `OpTitleSlot` gets `age` (s32) and `kind`, `OpTitleStar` fields are s32 (`slt`, not `sltu`). |
| `002265D0` `FUN_002265D0` | `Main/Battle/Panel/bcm_panel.c` | 4,656 B | **MATCH** (was 27 edits). Ruling (project): the case 3 state test `if (unk_4644 == 0 \|\| == 2 \|\| == 1) { fade = <same division>; }` is a meaningful store with structural retail evidence (the compare chain at `002269A4`; b210 deletes the store because `fade` already holds the value). The frame block's y is the row loop's `y` (a second web, numbered after the reloaded origin.y), the scroll thumb's bottom is `91.0f + origin.y + shiftUp` (no 3.0f), the row's `rect[0]` is stored before `y`. |
| `0026A2C0` `opMenu0026a2c0` | `Main/OpEd/op_menu.c` | 9,296 B | **MATCH** (was 11 edits). The quad-rotation `angleSwing` and the title `scaleX` are the earlier `angle` / `scale` locals again (a later web): that numbers them after the inline `opMenuFade` return temporaries, which is the order retail colours. No helper is expanded at a site. |
| `00227F30` `FUN_00227F30` | `Main/Battle/Panel/bcm_panel.c` | 2,688 B | **MATCH** (was 66, then 26 edits; `bcm_panel.c` is now 50/50). `rowY` is read back from the origin it was stored into (`origin.x = 38.0f; origin.y = 237.0f; rowY = origin.y;`): b210 forwards the stored word as `mtc1 $v0, $fN` (the same `lui` as the `sw`), so the value is not a rematerialisable constant and lives in `$f23` across the calls (`mov.s $f0, $f23` for `y = rowY`). `y = rowY; ... y += 4.0f` gives the variable-first `add.s`. The list rows' `rowX` / `listY` are written inside the loop with scoped `opt_loop_invariants on`, so `j = 0` precedes the hoists. `rect[0]` is stored before `y`; `rect` is `f32[4]` (colour at 0x8c); the frame block's y is the row loop's `y`. Declaration order of the float locals by permutation search (weight, y, fade, rowY, rowX, frameX, x, listY). |
| `0015C840` `FUN_0015C840` | `Camp/_h_camp_system.c` | 1,552 B | **MATCH**, was assembly-only (the "blocked" Camp function). Builds the skill list of the hero's twelve personas (skill id, persona id, persona index, SP/HP cost by `FUN_0017b500` type: 1 = HP cost, 2 = SP cost) keeping the highest-level persona per skill, then sorts it (ids 0xC0..0xFF first, then ascending) with 20-byte struct swaps (`current`/`candidate` locals, three duplicated swap bodies). Levers: the u16 caller view of `FUN_0017b480` (h_camp.c block); `FUN_00173660(persona) > FUN_00173660(other)` (the left call is evaluated first, `other` lives across it, which creates retail's `sq` spill); the new entry's cost fields use `index` (== count after the search loop, retail's copy-paste); `slot` reused as the sort index (a later web numbers the pointer temp below it: 25 -> 2); `current > candidate` operand order and `> 0xff` for the `$at` compares; candidate declared before current (stack layout); scoped opt_loop_invariants + opt_lifetimes. |
| `00160800` `FUN_00160800` | `Camp/_h_camp_system.c` | 3,792 B | **MATCH** (was 31 edits; the other "blocked" Camp function). The skill-id callee views of FUN_0017b480 / dat0017b4e0 / FUN_0017b660 are u16 (h_camp.c block: 31 -> 7); the party id slot is an element pointer formed right before the store and the load (`&work->partyIds[i]`, E.5: 7 -> 5), the first skill entry is read by `index` like FUN_0015C520 (-> 4); the four settle checks re-form the draw record through a `static inline campDrawRecordAt(records, index)` accessor (as `campMenuItemAt` does for the menu items), which gives retail's base-first `addu` after the draw callback without the CSE that a pointer local triggers (104 / 15 / 128 edits for `&work->records[index]`, two direct reads and a base pointer plus index) -> 0. The typed body is no longer guarded: the NONMATCHING marker alone is enough, and a MATCH needs no marker suffix. |

## Not closed (NONMATCHING, measured)

- `0015C520` `FUN_0015C520` (Camp/_h_camp_system.c, 800 B): typed draft at 7 edits. With u16 views of FUN_0017b860 / FUN_0017bc20 it is exact (0 edits, retail's `andi $a2, $s0, 0xFFFF` per call is the parameter narrowing; wide prototypes plus `(u16)` casts CSE the mask into one saved register), but `_h_camp_comu.c`'s MATCH `FUN_0013BE50` passes a u16 field and needs the wide forms (hoisted `lhu`) in the same unit. `tools/tu_pools.py` forces one TU for the whole range, so no split is provable; mwcc accepts a block-scope redeclaration (0 edits) but that was ruled out (two incompatible declarations).

- `00278550` `func_00278550` (brp_param.c, 3,024 B): 133 -> 99 edits by using one `setState` for the block/entry/loop state pointers (`blockState`, `entryState` merged) — **not landed** (the file is at 133; the merge is in
  `build/s29_d_V3.c`), because the remaining roles are still miscoloured; see "Web numbering".
- `00269690` `opTitle00269690` (op_title.c): 59 edits. Unifying the two case blocks' locals into function-scope ones is worse (72); unchanged.
- `0011bbb0` `h_campDrawRootUi` (h_camp.c): 97 edits. `ra_want`: the parameter copy (`work`, v32) must be numbered above the unset parent local (v33). A parameter is always the lowest vreg; copying it into a local
  (`work = root`) is coalesced and changes nothing.

## Levers

- **Inline-return ladders and the unthreaded join.** b210 threads jump-to-jump, but not through the join of a ladder whose arms assign the inline helper's return temporary (C.5): retail's `b` to a following `b` appears
  only with a `static inline` helper that returns from each arm (`opTitleRamp(timer, start, end)`, `opTitleFadeInOut`). Written as if/else arms the join is threaded and every later branch offset differs.
- **Variable-first operands.** `fade *= 0.4f;` puts the variable first in `mul.s` (`alpha = fade * 0.4f` and the ternary spelling put the constant first); `rect[2] = x + width` with `width` a named local keeps `x` first in `add.s`
  (a literal gives constant-first). Retail's variable-first `add.s` means a named value, not a literal.
- **`opt_loop_invariants on` for an inlined three-loop transform** hoists the `320.0f` / `224.0f` constants above the first and third loop exactly as retail does (`opTitleSetPoly`, 189 -> 57). **`#pragma pop` does not restore it**:
  end the block with `#pragma opt_loop_invariants reset` (done for op_title.c, op_menu.c and the bcm_panel.c block).
- **A one-case `switch`** for retail's `beq X; nop; b Y`; **`continue`** in the else arm for a `b` over a block that is placed before the rest of the loop body.
- **A redundant store that keeps a compare chain.** An empty switch, an empty `||` chain and a dead local all disappear; `if (a == 0 || a == 2 || a == 1) { v = <value v already holds>; }` leaves the compares (`beqz; addiu 2; beq; addiu 1`,
  last compare deleted) because the store is removed after the branches are laid out. Plain `switch` with the same redundant stores keeps the last compare and a `b`.
- **Web numbering (what `tools/ra_want.py` moves mean).** The first web of a local gets its declaration number; later webs of the same local are numbered after the declared block **in reverse order of creation** (the last
  def gets the lowest of them), and inline helper return temporaries come after those. So a colouring move "A below B" is made by reusing an existing local for A's value (it becomes a later web), not by moving a declaration:
  `opMenu0026a2c0` (angle/scale), `FUN_002265D0` (y). Declaration orders of the other locals did not move any of these (120 random orders of 15 floats: all 11).
- **`origin.y` temp vs a named local.** A declared local that is assigned once from a struct member changes the callee-saved count (the load temp and the local coalesce); reuse of `y` keeps the temp and the local apart.
- **Store-to-load forwarding is not a constant.** `origin.y = 237.0f; rowY = origin.y;` makes `rowY` a vreg defined by `mtc1` from the GPR that the integer `sw` also uses; `rowY = 237.0f` is propagated and rematerialised after every call. (`opt_propagation off` also keeps it in a callee-saved register but costs 56 other edits.)
- **Tools.** `tools/rareduce.py FILE FUNC --tag T` then `tools/ra_want.py FILE FUNC T --class gpr|fpr --search` needs a closed structure (no opcode differences); `tools/fn_splice.py score FILE MARKER FUNC cand.c [more.c | dir/]` scores
  candidates (it also splices over a `#ifdef NON_MATCHING` guard); `build/s29_alb.sh` / `build/s29_ra.sh` (put + align / put + capture + ra_want) are scratch drivers. `fn_splice put`-style scripts write into the real file: check
  `git diff --stat` before every commit.

## Launder and gates

- `brp_param.c` 00279ac0 `(uintptr_t)value`: another contributor landed the same retype first (`void func_00279ac0(void* data)`), taken in the merge. `_h_camp_system.c`'s `camp_draw_ptr32` / `camp_draw_addr32` had no users and are deleted.
- Gates on `9a6de477d`-era tip: verify (op_title.c, bcm_panel.c, op_menu.c and the includers of brp_param.h compared with the merged report: only the targets changed), plausibility + callcast + unions + puns + launder 0, reloc 0,
  literals 0 mismatches, defuse 0, name gate clean, configure + ninja both SHA-1 OK, nulscan 0.

## Second batch (asm-only recoveries, all MATCH)

| Address | File | Size | Reconstruction |
|---|---|---|---|
| `002760F0` `func_002760f0` | `Main/Battle/Result/br_lvpnl.c` | 1,812 B | **MATCH**, was assembly-only. Explicit if/else fade ladders keep retail's dead duplicate compare (`else if (timer < 6)` twice); `BpTexGeometry rect`; `slide` is unset in some arms (the caller's `$f21`). |
| `00208F60` `func_00208f60` | `Main/Battle/Panel/baus_main.c` | 1,420 B | **MATCH**. Battle panel rows: turn/HP quads with the 0x420-byte `BausPanelRow`. The unfolded runtime `(u8)255.0f` conversion (retail expands the unsigned float-to-byte sequence at both alpha stores) comes from `f32 opaque = 255.0f; color[3] = (u8)opaque;`: a literal `(u8)255.0f` folds even with `opt_foldconstants off`, a local keeps the conversion. `opt_loop_invariants on` hoists `47+y-3`, `40+y`, `30+(39+x)` in first-use order after `j = 0` (so `x` and `y` are the only values computed before the loop, the cell offsets are written in the arms); `span = uv[2] - uv[0]; span *= ratio;` gives variable-first `mul.s`. |
| `001D7300` `K_Encount_001d7300` | `Kosaka/Field/k_fldCamera.c` | 744 B | **MATCH**. Weighted encounter id over the 0x7c-byte `EncountTable` (three rate buckets, 30 id/weight slots, `func_001c0040 == 3` forces the last bucket). Scoped `opt_loop_invariants on` hoists the record address out of both slot loops; a separate accumulator (`sum`) for the second loop closed the last three edits (24 -> 5 -> 0). |
| `0018C780` `func_0018c780` | `h_permixefc.c` | 1,736 B | **MATCH** (sibling of the matched `func_0018ce50` / `func_0018d320`). `scale` and `fade` are computed before `campD8MakeSprite` (retail keeps them in saved registers); scoped `opt_lifetimes on`. **Fix commit `dd684d052`**: the first landing replaced `func_0018ce50` (see "Splice pitfall"). |
| `0018A9F0` `func_0018a9f0` | `h_permixefc.c` | 2,168 B | **MATCH**. Loading-screen task state machine over `GsB270Work` (timer at 0xa74-4, archive records at +0x44 of each entry, cache slot at +0x154 and size at +0x15c). Levers: an explicit `case 4:` falls into `default` so b210 emits retail's jump table (a five-case switch becomes a compare chain without it); `opt_loop_invariants on` + `opt_lifetimes on` (153 -> 82); `alpha` local before the `func_00114af0` call (23 -> 19); the cache slot is stored in the same statement as the call (`work->entries[i].cache = H_Cdvd_ArchiveGetFile(...)`, then read back for the next call) so the slot address is formed before the call (19 -> 7); the wait loop in case 2 has its own counter (7 -> 0). `func_00113d80` / `func_00114af0` prototypes are in `h_cutin.h`. |
| `00104710` `H_Dbprt_DrawText3D` | `h_dbprt.c` | 1,536 B | **MATCH**. The three/two bare `kwlnGetMainCamera;` calls are retail's (the dead camera field reads were deleted, the calls stay). Scoped `opt_loop_invariants on` + `opt_lifetimes on` with propagation **on**: the old `opt_propagation off` wrapper was wrong (197 -> 2 with loop invariants alone, 2 -> 0 with the top-tested `while (true) { if (text == NULL) break; ... }`). `glyph -= ' '` reuses the glyph register; `tileColumn`/`tileRow` locals put each `0.0625f` load after its own fix-up block. |
| `00274590` `func_00274590` | `Main/OpEd/brp_seq.c` | 1,648 B | **MATCH**. The skill power-up / skill change roll after a level-up, with the retail debug strings (`skill power up change check`, `rand_change : %d < %d`, ...; the two short ones live in `.sdata`). The power-up table is `gBrpSkillUpgrades` (0x007ce438, `BrpSkillUpgrade` rows, zero-terminated). Levers: `opt_loop_invariants on` + `opt_lifetimes on` (205 -> 95); the table scan is a top-tested `while (true) { if (from == 0 && to == 0) break; ... upgrade++; }` (95 -> 66); `(s32)RpRandom % count` for the picks (`div`, not `divu`); case 1 has its own loop counters (`skillIndexB`, `candidateIndexB`, `candidateIndexC`, `mapIndexB`: retail colours the two cases' counters differently, and a counter that is a later web of its variable gets the other register); `mapIndex++; mapEntry++` written inside the body of a `while` so the counter increments first; declaration order by hill climb. |
| `001FCE20` `func_001fce20` | `Main/Social/pb_main.c` | 1,320 B | NONMATCHING, typed draft at **34 edits** (was assembly-only). Four inlined skill-use blocks (`pbUseHealSkill`) and the heal-skill chooser; remaining diff: retail copies the persona's pcId through `$v0` for the `FUN_0017b860` call and loads it before narrowing the new HP/SP. No pragma combination moves it. |

## Floors measured in this batch (NONMATCHING, unchanged status)

- `001053F0` `H_Dbprt_DrawLog`: 7 edits (retail forms the draw-primitive slot address once in `$s1` and uses it for the first quad too; the `16.0f` constant is loaded after the `480.0f` add). No lifetimes / loop-invariants / propagation / dead-assignments combination, no `RwIm2DRenderPrimitive` macro spelling, no assignment position of `drawPrimitive` moves it.
- `001059B0` `H_Chrdsp_UpdateWork`: 622 -> **536** edits with `opt_lifetimes on` (not landed; the body is still guarded raw layout, 2 KB of structure left).
- `001C5980` `func_001c5980`: 85 -> **67** with scoped `opt_lifetimes` + `opt_loop_invariants` and `charId == requestedId` without the `(u16)` mask (landed). Retail keeps `valid` as `a2 = v1` (a copy of the hoisted constant 1) instead of folding it into the pointer tests.
- `003AEA50` (7), `003AEE20` (1), `001D5A90` (20), `00185980` (7), `001FCE20` (34): unchanged by every lifetimes / loop-invariants / propagation / dead-assignments combination (`build/s29_sweep.py FILE MARKER FUNC [knobs]` runs the 16 combinations).

## Levers (second batch)

- **Pragma sweep first.** `opt_lifetimes on` + `opt_loop_invariants on` (and propagation left on) is worth running before any restructuring: `H_Dbprt_DrawText3D` 165 -> 0, `func_0018a9f0` 153 -> 82, `func_00274590` 205 -> 95, `func_001c5980` 85 -> 70. `build/s29_sweep.py` does it.
- **Top-tested loop.** Retail `top: test; beqz END; body; b top` is `while (true) { if (!cond) break; body; }` (a `for` / `while (cond)` is bottom-tested here).
- **A jump table needs a dense case list.** An absent case that retail's table points at the default (`case 4:` falling into `default`) turns a compare chain into the `sltiu; lw; jr` table.
- **`(s32)RpRandom % n`** is `div` (the plain expression is `divu`); `RpRandom % 100U` stays `divu`.
- **Store the call result in the same statement** when retail forms the destination address before the call (`a->b[i].c = f(..., &a->b[i].d)`): a separate `r = f(...); a->b[i].c = r;` forms it after.
- **A second loop with its own counter** when retail colours the two loops' counters differently (`taskIndex`, `skillIndexB`, `mapIndexB`): the first web of a local gets its declaration number, later webs come after, so a re-used counter ends up with the wrong register.
- **`f32 opaque = 255.0f;` for an unfolded `(u8)` conversion**, see `00208F60`.

## Splice pitfall

`tools/fn_splice.py put FILE MARKER body.c` on a marker followed by a one-line `INCLUDE_ASM(...);` consumed the **following function** (`func_0018ce50`, then `func_0018b270` in a scratch run). Give the stub a body first
(`void f(...)
{
    return NULL;
}`), put, and check `git diff HEAD | rg '^[-+]// F'` for lost markers before every commit; `tools/verify.py` row counts (14,047) catch it only after a full run.
