# Recovery inventory 03

batch file the batch list (206 first-party `NONMATCHING` functions). Thirteen rows reached `MATCH` in the
owning unit's `tools/verify.py` with no other status changing; plausibility gate (`--gate --callcast`), name_audit, protos_lint, literal_audit,
defuse_check and `link_report` (26 demotions, none new) were clean after every commit.
The debugger-capture method behind most of them is written up in `docs/matching-levers.md` F.10 and `tools/regalloc_order.py`.

## Recovered

| Address | Function | Commit | Shape of the fix |
|---|---|---|---|
| 00320380 | `mdlMatAnimApplyScaled` | de8af7cf8 | Second row pointer `entry = &table[i]` assigned after the begin call (as the P4 twin `FUN_0047FBF0` writes it): CSE folds it into the earlier row, the surviving local is numbered below the later `collector` temporary, giving retail's `collector=$s0, dispatch=$s1` (nd 7 -> 0). |
| 00320640 | `mdlMatAnimApplyWithPivot` | de8af7cf8 | Same shape, `create` call (nd 7 -> 0). |
| 00320080 | `FUN_00320080` | c1928e37d | Same `entry` pointer in both branches plus one `work` local per branch (`blendWork`, `createWork`); disjoint nodes share `$s6` and the spill picks become `other`, `blendWork` (nd 13 -> 0). Also removes a stale "confirmed floor" note that this refutes. |
| 00115de0 | `func_00115de0` | fa6e2071e | The ignored first argument is overwritten with the new node, so the parameter copy is the lowest vreg and `$s0..$s5` = green, red, alpha, scale, node, blue (nd 16 -> 0). Function has no C callers. |
| 00361270 | `FUN_00361270` | fd09ae8bb | Child list re-sort of an event node. `FUN_00361140` made `static` (nd 170 without) so `$a0/$a1/$a3` survive its call; `FUN_00361200` expanded into the loop by a callee-scoped `#pragma auto_inline on`; compare written `cur->start > later->start` (loads in retail order). nd 95 -> 0. |
| 00360ed0 | `FUN_00360ed0` | 816f58759 | Availability test of an event child. `EvtShortQuad` (child area, only copied as a unit elsewhere) retyped in place to `s16 key, s16 expected, s8 source, u8 unk_05, u8 bank, u8 unk_07` (project approved; six includers status/nd identical). `case 0: bankOffset = 0;` reproduces the extra `b` stub block; the last arm is `if (call == 1) return 1; return 0;`. Registered as `FUN_00360ed0`, stale `scrComuGetCommunityFlag` name_sources line retired. |
| 00105800 | `H_Chrdsp_Init` | 08b51b769 | Index the work table directly at each access (`D_007E2680[workIndex].f`) instead of through a row pointer (nd 96 -> 0). |
| 001d7b70 | `func_001d7b70` | 39603cf49 | Nth unit of an encounter's party then active enemies. Scoped `opt_loop_invariants` (retail loads each count once), one signed counter per loop, `(s32)` count compare as in the existing `k_battle.c` loops (nd 144 -> 0). |
| 0020cda0 | `func_0020cda0` | 1cc7d4413 | Panel tile grid. The row step and offset are float literals `0.96f` and `3.84f` (the pooled values at `gp-0x7cc8` / `gp-0x7ce8`, read from `image.bin`) instead of the `fGpffff...` externs; `y` is computed once per row before the column loop; `column` declared before `row`, column loop a `while` (nd 32 -> 0). |
| 00181720 | `clndFindAndExecSiteibiEvents` | 88bdf9675 | Scoped `opt_loop_invariants` (index and table base hoisted as retail does), `enabled` declared before `i` (`$s3/$s4`), and a re-formed `event = &eventTable->events[i]` before each flag test so the month compare reads through the event pointer (`bne` operand order). nd 175 -> 0. |
| 00458bb0 | `FUN_00458bb0` | 75cf1fc10 | Field unit slot teardown. Scoped `opt_loop_invariants`; the active test takes the row expression `&rows[i]` and `row = &rows[i]` is formed once the test passes (retail zeroes the flag before forming the address). nd 132 -> 0. |
| 001a5320 | `func_001a5320` | 09948a180, c505ec601 | Arc mesh task. Scoped `opt_loop_invariants`; the render object's colour table typed `RwRGBA*` and written `colors[k + 1].r/g/b/a`; `geometry` held in a local across the bounds call (retail keeps it in `$s0`). nd 173 -> 0. The first commit read `gPI` for the arc step and `link_report` caught it (retail reads the pooled `pi/16` = 0.19634955f at `0x007cb130`); the second commit spells the literal. The verifier masks gp offsets, the link does not. |
| 0030bde0 | `FUN_0030bde0` | a32c61d81 | Persona slot selection. Everything retail narrows with `andi` is a typed `u16`/`u8` local (result, limit, totalWeight, cumulative, index, `roll`, `weightRoll`) and the return type is `u16`; the slot flag is passed to `FUN_0016f190(record->unk_32)`; one exit through `result` with a `break` out of the weighted scan; `totalWeight > 0` (retail `blez`); entries read as `record->entries[index]` in both loops. The 200/3 scale is an `f32` local: `(u16)(200.0f / 3.0f)` folds to 66 and drops the runtime `cvt.w.s` block (162 vs 184 insns). Declaration order (result, record, limit, totalWeight, cumulative, index, ...) picked from 360 permutations. nd 366 -> 0. `DatCalcSlotRecord.unk_34` retyped `u16`, unused `fGpffff8278` extern removed. |

## Levers that paid off here (generalisable)

1. Scoped `#pragma opt_loop_invariants on` is the single most productive knob in this batch (00181720, 00458bb0, 001a5320, 001d7b70, plus the retightened 0030c0c0 and 0031e310). Always combine it with a body restructure; the pragma sweep on the *unchanged* body often shows no gain.
2. Read the diff for which values retail keeps in a register across calls versus re-reads. Keeping a pointer in a local (`geometry`, `entry`) or indexing the global directly (`DAT[i].f`) changes the CSE and the saved-register set.
3. A pooled float that retail loads through `gp` is a *literal* in the source, not an `fGp...` extern; read its value from `image.bin` (file offset = vaddr - 0x100000). Only an unfoldable use needs a float local.
4. Where retail narrows a call result with `andi 0xff/0xffff` before comparing, declare a typed local of that width; where it passes an argument unextended the callee prototype is the wide one.
5. `link_report` is a required gate for literals: `verify.py` masks gp offsets, so a wrong pooled constant is byte-identical there and fails only at the link.

## Closest misses and measured dead ends

- `mdlFileSelectCacheSlot` 0031e310 (nd 86 -> 7, body retightened, still NONMATCHING): scoped `opt_loop_invariants`, table indexed directly, `++DAT_007ce528` fused. Only the second loop's counter and its compare copy take `$a3/$a2` where retail has `$a2/$a3` (copy coloured before the counter); 120 declaration orders and loop spellings give nd 7..48.
- `FUN_0030c0c0` 0030c0c0 (nd 234 -> 2, body retightened): scoped `opt_loop_invariants`, recipe table indexed directly, `datPersonaHeroPersonaValid(member) && ...` (a `!= 0` adds `andi 0xff`). Only the final `bne` takes `(partner, id)` where retail has `(id, partner)`: 120 declaration orders and the compare/continue/nested forms all produce the same pair.
- `FUN_0017c4e0` 0017c4e0 (nd 97 -> 26): `slot = &work->calendarSlots[i]` assigned first inside the inline finder gives base-first `addu`; retail then forms the slot
  address (`addiu $s1,$a0,0x4518`) only on the found path and keeps `value` in `$s0`; the slot assignment cannot be delayed by any spelling tried.
- `FUN_00320880` 00320880 (nd 10): the second `RwStreamRead` loads the length first (a conversion argument). Only `(s32)header.nameLength` at the call does it;
  an `s32` field alone, `0x80U` in the compare and a cast in the compare do not. SDK prototype is `RwUInt32`, so no honest spelling found.
- `func_00279940` 00279940 (nd 22): retail's alignment cursor is a temporary, not a declared local; per-phase locals and an `edAlign4` inline helper tie at nd 22.
- `func_001779a0` 001779a0 (asm only, nd 25 with `pcs = &gPcs[2]` and direct indexing, 39/39 insns): base lands in `$a1`, retail `$a0`; 360 declaration/scope variants give nd 25/30 only.
- `FUN_0039f950` 0039f950 (asm only): typed draft with `fieldE8` retyped to an entry array reaches nd 41 (112/112 insns); retail wants `work=$s0` (highest vreg), the
  draft gives `$s4`; an inline per-entry helper is worse (nd 237). Header retype reverted (`fieldE8` is read in off-limits `mt_evtCardEffect.c`).
- `func_00177c10/50/a0` (nd 2/4/4): retail folds `+0x110` into the base symbol (`D_00834120`); `&pcs[i].slotFlags[slot]`, pointer locals and flat views all keep the displacement. Needs a symbol at `0x834120`, not a spelling.
- `func_001126b0/12740` (nd 83): retail forms the override read as `(output + 0x74) + idx*0x80` separately from the record address; no typed spelling.
- `func_00112110` (nd 214): retail jumps from the end of case 2 over case 3 into case 4; only a goto into the switch gives it (not a shared exit).
- `func_00185980` (nd 26): retail re-reads `position.x` from the by-value struct after the first call instead of keeping it in `$f20`; dropping the `x` local, inlining all args, reordering the adds and operand order are all worse (nd 40-306). Same 50.0f constant reload as `func_00183be0` (nd 403, constant hoisted into `$f22` here).
- `effMiscRotateXVU/YVU` (nd 16): retail pins the quad and matrix address to `$a1/$a2`; only the P4 form naming `$2..$5` clobbers matches (banned).
- `FUN_00454d00` (nd 40): `position.x/z` instead of `localPosition` for the local x/z is the best form; other variants nd 326+.
- `FUN_0030af00` 0030af00 (nd 390): retail masks the raw `skillId` (`$s2`) at every use and keeps a separate masked copy in `$s0` for the assert; passing `skillId` to the inlined `FUN_003082f0`, `u16` parameter, no `id` local all land at nd 265-406 with 143 insns. Needs the attacker as a pointer and the inline element lookup to share the record base; not closed.
- `FUN_001C4700` 001c4700 (nd 174): retail tests `rcResCount` at the bottom of a one-pass loop-shaped block and never zeroes `hasOverlay`; a one-iteration loop is not an honest spelling.
- `func_0016dfb0` 0016dfb0 (nd 122): retail passes the unextended `s16` local to `FUN_00172200`, whose definition in this unit takes `s32` with `(s16)` casts inside; changing it would change the callee.
- `func_001bb090` (nd 296), `func_0017db40` (nd 268; retail inlines `clndGet*FromDaysSinceApr5` into the holiday test), `FUN_0017d450` (raw `DAT_00836200 + 0x4634` table), `FUN_0044ad20`, `FUN_003a5ca0`, `func_00170760`, `func_00170c00`, `func_0017ad90`, `func_0031be80`: read, not closed.
