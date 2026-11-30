# Facility unity recoveries 2

Start: 680 MATCH / 22 NONMATCHING. Now 682 / 20. Every asm-only function on the batch list now has a typed draft.

## Recovered (MATCH)

| function | bytes | shape |
|---|---|---|
| `FUN_003ff630` | 1,000 | equipment row sprite draw: nine local initialiser tables (base ids `s16[9][2]`, column map `u8[9][14]`, seven flat `s16` id tables behind an `s16 *tables[9]` with two NULL slots); `variant = (flags & 1) ? 1 : 0`; **the column-map element is written in full inside both id index expressions** (`ids[variant * 2 + columns[sprite][row] * 4]`, `... + 1 + ...`): a named `column` local folds the 0x1d0 frame offset into the load, the repeated expression is CSE'd as an address held in a register (retail's unfolded `addiu`) |
| `FUN_003ffe60` | 1,336 | shop main-menu constructor: `switch (mode)` of per-case `FclShopMenuPreset preset[1] = {{{...}}}; items = preset[0];` (**a struct local gets one ld/sd from the template, only an array object gets retail's byte-pair copy loop; accepted**), assignments before the preset block, flags switch for mode 4, entry loop reads `items.kinds[i]` twice (`s32 kind = items.kinds[i]` then `->kind = items.kinds[i]`: the repeated element address stays unfolded) |

## Drafts (NONMATCHING, residual measured)

| function | edits | residual |
|---|---|---|
| `FUN_003d74f0` | 8 | skill inheritance (1,344 B). Registers only: weight-sum loop keeps the node in `$s2`/index `$s3`, ours the reverse. Needs `NmNode.key` and `FUN_003c4bf0`'s key `s32`, `DatPersonaTableEntry.unk_0a` `u16`, `opt_lifetimes on` beside `opt_loop_invariants on`, `fclCombineInheritCount` written `D[i].minSkills <= total` (the `slt $at` form) |
| `FUN_00405f70` | 14 | persona slot row draw: pulse (`0.2f + 0.8f * sinf`), two local colour tables, availability window inline (`switch (end.kind)` with early `return 3`), `FUN_00403130` + `FUN_00403760` expanded through scoped `auto_inline`; only the position of the nested slot-query load differs |
| `FUN_003dd260` | 49 | combine list row draw callback: `s16 selected/alternate` initialised first, y offset read once, flag-set loop for case 8 with `list`/`preview` locals, case 3 tests `record->flags & 2` directly. Residual: retail keeps alpha in a temp and re-narrows it at the zero test into the register the draws use |
| `FUN_003e5b00` | 27 | particle spawn: named slot pointer plus `u16 *timer` (the extra live value is what pushes retail's allocator to recompute the slot base per group) |
| `FUN_00401de0` | 181 | skill-card source builder. `FUN_00401c90/cf0/d90` read the *persona* (`level`, `id`), not an item: parameters retyped. Order of the three table loops and the register assignment still differ |

## Later measurements

| function | edits | note |
|---|---|---|
| `FUN_00403970` | 24 -> 21 | `func_00171250` gets its true `u32 func_00171250(s16 id)` prototype in fclFacility.c (no other Fcl status changes); `func_00170760` keeps its implicit declaration: with the true `(s16, s16)` prototype six MATCH callers (003f1910, 003f2dc0, 003f7390, 003f9b20, 003fe2b0, 003feb30) regress. The packed id is passed directly (no `id` local). |
| `FUN_004044c0` | 9 -> 7 | wide `slot` parameter (`s32`; `u32` equal, `u16` worse): retail's narrowing of the first call's argument appears. |
| `FUN_004064e0` | 2 | with `FclShopSlotItem.id` s16 and no `(s16)` cast only `FUN_00403f20` and `FUN_00404120` regress (2, not 25), but `FUN_004064e0` itself stays at 2: it needs the s16 `FUN_003f1ba0` parameter too, which regresses the callers. |
| `FUN_00412bc0`, `FUN_003d6f80` | 6, 18 | float-register exchange (wrap local removed, comparison swapped, hoist order, add order) and `personaId` type (u16/u32/s32/s16) measured, no change. |

## Levers measured

1. **A `u16` local passed to a `u32` parameter after a call gets an `andi` copy; an `s32` parameter and `s32` field do not.** Micro-compiles (`build/s32/mi2*.py`...). `datPersonaFindSkillIdx(u16)` is the true prototype (the definition with `u32` MISMATCHes), `FUN_003c4bf0`'s key is `s32` in the MATCH definition too; retyping `NmNode.key` to `s32` removed the narrowing from `FUN_003d74f0` with every other status unchanged.
2. **A struct local initialised from a brace list is one `ld/sd` from the pooled template; an array local is the element-wise copy loop.** A struct copy between stack slots is `ld/sd`, a pun gives unrolled `lb/sb`, `memcpy` a `jal`. `T a[1] = {...}; x = a[0];` gives both (retail `FUN_003ffe60`).
3. **An element expression used twice is CSE'd as an *address* (unfolded `addu`, `addiu`, load 0(reg))**; a named local or a single use folds the frame offset into the load displacement (`FUN_003ff630`, `FUN_003ffe60`).
4. **The extra live value changes the colouring:** adding `u16 *timer` to `FUN_003e5b00` moved the object from 189 to 192 instructions (retail 196) without any other change.
5. **`slt $at; bnez` against `slt $v0; bnez`:** an inline `if (D[i].min <= total) return ...` gives `slt $at`; `total >= D[i].min` materialised the result.
6. **Both `FUN_00403130` and the query it calls are expanded only when each has its own scoped `#pragma auto_inline on` at its definition**; with only the outer one the nested query stays a `jal`, with both the nested lookup is evaluated in argument order (retail evaluates it first).
7. **`alpha *= 0.8f` against `alpha = (s32)((f32)alpha * 0.8f)`:** the compound form swaps the operand order of the `mul.s` (`FUN_00405f70`).
8. **Dead ends (all measured, none moved the residual):** `FUN_003d7ac0`/`7da0` (7 edits): inline `personaId` parameter `u16`/`s16`/`s32`, loop counter `s16`/`u32`/`s32`, `while` for `for`, an entry pointer local, a `(u16)` cast on the argument (an `s32` parameter shares the loop test's widening like retail, then the index widening takes a saved register); `FUN_003e5b00`: re-fetching the slot pointer (dropped as a copy), an inline accessor (CSE'd), `opt_common_subs off`, all full expressions (203 instructions); `FUN_003dd260`: alpha through an inline with an `s16` parameter (the compiler propagates the parameter), `opt_propagation off`.

## Gates (full tree, tip after the merge of p3fes-complete 264cfeaa9)

verify 10,233 MATCH / 8,044 of 8,227 first-party; plausibility gate (callcast, unions, puns, launder, pragmas) 0; reloc audit 0 wrong call targets; literal audit 0 mismatches; defuse 0; name gate clean; `ninja` both checksums OK; link_report 26 demotions.

## Small-files batch (an earlier batch's share)

| function | result | note |
|---|---|---|
| `func_0023dac0` (sfl_panel.c, 3,760 B) | MATCH | was asm-only. Panel intro/outro: base and secondary quads, two key-framed effect layers (tables at 0x0068E800), three glow quads. The base quad's scale loop is empty in retail, which only a literal `*= 1.0f` (`SFL_PANEL_BASE_SCALE`) reproduces; the secondary quad's loops are pointer based (`point = layout[k]`); scoped `opt_loop_invariants` 297 -> 157; the declaration order and a shared `ramp` variable (the case-1 scale, the glow-0 scale and the glow-1/2 alpha) 157 -> 0; `t` locals for the ratios fix the operand evaluation order. `sSflPanel` is a `SflPanelWork*`. |
| `func_003b7ac0` (mt_scene.c, 1,872 B) | MATCH | was asm-only. Euler angles of a placement matrix. The identity setup is `RwMatrixSetIdentity` (its chained assignments give retail's at.z, up.y, right.x store order); `RwV3dNormalize` is called on a copy kept in one shared temporary; the vector locals sit in reverse stack order (first declared highest); the dot products are written x, y, z (any other order is 8-27 edits). |
| `func_001bc630` (k_dungeon.c, 1,168 B) | MATCH | 162 -> 0. Two phases (search, then check) with two reviewed forward gotos (`blocked`, `found`; structured forms measured 19 / 33 / 43), `while` loops with `ix++; startX--` in that order, separate loop variables for the two phases, scoped `opt_loop_invariants` 152 -> 0. |
| `H_Pad_UpdateRumble` (h_pad.c) | MATCH | 23 -> 0. A signed byte local read from an s16 and stored through `(u8)`: retail's `lbu $v1; daddu $a0,$v1` copy; the `{u16 h; u8 b;}` union is gone. |
| `func_002c0070` (btlEffect.c, 2,064 B) | 20 edits | was asm-only; the opcode sequence is identical, only the register numbers of the two sorts' index/bound pair differ. 598 -> 262 with `opt_loop_invariants` + `opt_lifetimes`, -> 20 with the declaration order (aggregates in reverse stack order), `t`-style evaluation fixes, `idx` as the swap temporary of the rank sort. |
| `FUN_003c5490` (nmSequence.c) | 4 edits | step callbacks return the next step, shared `nmListInsertSorted`, one cursor per loop. Direct-jump form (2 forward gotos into the following `if (timer == 0)` bodies) is 2 edits and recorded in the Residual with the addresses; not applied (no allowlist entry for a NONMATCHING body). |
| `FUN_003c5fa0` (nmCmdList.c) | 6 edits | 21 -> 16 -> 6 with the declaration order; the copy of the call result into the loop cursor stays before the `moved` test. |
| `H_Snd_00109180` (h_snd.c) | 168 edits | typed draft, opcode sequence matches except 4 address rebuilds (retail never reuses the `.flags` address for the `func_0054d030` control argument). Local control pointer 279/283, `+` for `&[]`, inline tail 168, all opt_* knobs 168. |
| `bppMain0020edf0` | 2 edits | unchanged; declaration-order search 80 steps no change. |
| `func_002c0ac0` | 17 edits | unchanged (banned integer sum). |

Levers learned this batch (all measured): declaration order is a real lever for register and stack layout (aggregates in reverse stack order; hill-climb scalars with `build/s32/decl_hc.py`); a ratio kept in a `t` local changes operand evaluation order (`1.0f - t` loads the constant after `t`); `sum of products` order in source can be reversed or not by the compiler (try x,y,z, 8-27 edits otherwise); `RwMatrixSetIdentity` and RW macros explain chained-assignment store orders; a literal `*= 1.0f` folds only when written literally (variable, `const`, inline argument do not); `!(0.0f < dot)` gives `c.lt.s; bc1t` where `dot <= 0.0f` gives `c.le.s; bc1f`; mwcc narrows `u16` index sums late (`k + 1 == n` then `entries[k + 1]` through a u16 temp).

Tooling note: `ninja reloc` / `ninja literals` read `build/verify.json`, which only `python tools/verify.py --json build/verify.json` rewrites; a plain `python tools/verify.py` leaves it stale (`literals` then reports unrelated STALE rows).

## Second share (ownerless files by unmatched bytes in merged488): floors

| file / function | edits | note |
|---|---|---|
| `k_fldFilter.c` `K_FldFilter_Main` (2,736 B) | **MATCH** (183 -> 0) | the file is a typed `SFilterRecord*` indexed directly (`sFilterFile[currentIndex].colors[i][j]`, no record pointer locals: retail keeps the record offsets as integers and re-reads the file pointer per cell, a local record pointer caches it) 183 -> 92; `bytes` zero-initialised in an inner block after the colour maths (retail's fill sits there) 92 -> 69; the declaration order 69 -> 44; `k = 0` before the quad address 44 -> 0. The "needs raw offsets" Residual was wrong: the true type did it. |
| `k_encount.c` `func_001d7d40` (3,184 B) | 1 | the `scrCreateTaskFromScriptMemory` call is inside the `unk_28 != NULL` block (it was outside: a semantic bug, 2 -> 1). Left: base-first `addu` of `K_FldUnit_Destroy(work->ec[ecIndex])`; a pointer local formed first is base first but renumbers the saved registers (21-86 edits, 150 declaration-order steps stay at 22). |
| `btlFormation.c` `func_002ba0f0` / `FUN_002b71e0` / `func_002ba3a0` / `btlFormationUpdateStepPacket` | 5 / 8 / 8 / 11 | an earlier batch's floors stand. `func_002ba0f0`: `slots[offset]` and `attachedWpns[type == 8]` index forms 13-19; the 12-byte `MdlAttachedWpn` explains the `* 3` scaling but not retail's scale-before-load order. |
| `btlVoice.c` `func_002ecc60` / `func_002eba50` / `func_002f14a0` / `func_002f2b90` / `func_002e58a0` | 3 / 10 / 14 / 32 / 36 | floors stand (`func_002ecc60`: temporaries, copy-then-subtract, order swaps all 3 or worse; `func_002f2b90`: 100 hill-climb steps flat). |
| `sfl_card.c` `bpTexShuffleNodes` / `bpTexApplyActions` | 26 / 116 | register colouring only; `decl_order` 60 steps flat. |
| `mt_evtMisc.c` `FUN_00389b50` / `FUN_0038cc10` | 27 / 214 | `decl_order` flat. `FUN_0038cc10`: ours hoists `resource + 0x12C` / `+ 0x13C` (the `found == -1` copies and the reload copies are one expression to the global CSE) where retail reads `0x12C($s3)` after the light calls; the three-type light block is not a single tagged field (the Fld resource keeps its block at 0x100/0x110/0x120), so a kind-tagged union is not a cheap try. |
| `bpo_main.c` `FUN_00252340` / `bpe_main.c` `func_00249c10` | 28 / 11 | `decl_order` flat; the three squares in all six orders and a `dz` local are 11 or worse. |

Lever (new, measured): **a global pointer to an array of records is a typed pointer, not a `void*` cast per use.** Writing the base as `Record* file` and every access as `file[index].field[i][j]` (no local record pointer) makes b210 re-read the global and keep `index * sizeof(Record)` as an integer, which is what "integer row offsets spilled across the loop" in a Residual usually means. Check this before calling an offset form raw. Also: `u8 buf[N] = {0}` declared in an inner block places its zero-fill where the block opens; `k = 0;` before the pointer that the loop uses moves the init like a hoisted constant.

Tool: `tools/decl_order.py` (bounded declaration-order hill-climb, `docs/matching-levers.md` F.3).

