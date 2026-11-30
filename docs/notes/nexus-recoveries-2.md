# Nexus recoveries 2

started from `p3fes-complete` `d68f54fd9`; merged `p3fes-complete` twice since (467d32235).

## Recovered

| Function | File | Bytes | Shape of the fix |
|---|---|---|---|
| `FUN_00317a20` | mdlManager.c | 2,224 | The four render-state calls go through the SDK `RwRenderStateSet` macro with `(flags & bit) ? 1 : 0` truth values. A held local `setRenderState` pointer was hoisted by the compiler before the first argument; with the macro the shared `&rwGlobals.device.setRenderState` is formed after the first `andi/sltu`, as retail has it. Mixed `!= 0` and `? 1 : 0` forms did not change it, so all three truth values use the ternary like the neighbouring cull-mode argument. |
| `func_001a1550` | k_sceneDraw.c | 3,096 | State 5 stores `(u8)alphaStep` into the function's shared scratch int (`i`) before the compare. A distinct new `s32`/`u8` local left the `lbu colorB.a` hoisted into the first block (scheduled above the float to u8 conversion); the shared int keeps it after the conversion as retail does (8 edit instructions to 0, with `opt_lifetimes on` already in force). |
| `func_001a2a80` | k_sceneDraw.c | 4,064 | Clean typed redraft of the list-box manager task (the old draft used `volatile` hacks). 175 edits at the first compile of the m2c-shaped body; levers: the jump table needs the explicit `case 4:` (retail's table has a stub entry for state 4), `RwRect rect = { x, y, w, h }` built from four locals loaded right to left (`height, width, y, x`: retail loads `$a3..$a0` before the 16-byte clear), RwRGBA struct copies from gp presets compile to `lwc1/swc1` (no pun; the presets must be named in retail's address order, link --explain), visible rows as `(rows > count) ? count : rows`, `first + visible > count` operand order. `KWindowManagerWork.cursor/firstVisible` renamed by use and the struct folded into k_lbox.h (one definition for k_lbox.c and k_sceneDraw.c). |
| `sflPselDrawFrame` | sfl_psel2.c | 4,704 | Twin of br_item `FUN_0025da30`: typed body, 5 edits (one `$f7/$f8` exchange) until the roots became the SDK `rwSqrt` macro (an earlier batch's lever), then 0. The uninitialised `sqrtTwo` cites the `$f22` reads (0x261C40-84, 0x261D94-E4); `frame` is `s32`; no pragma needed. |
| `func_001ce960` | k_unit.c | 4,064 | Party model load tick, typed redraft: 578 -> 223 with `opt_loop_invariants on` (the unit address is formed once, member offsets follow), 223 -> 5 with `opt_lifetimes on`; struct copies for the RwV3d/RwMatrix moves (`dir = camera->right`, not per component), `RwFrame*` args for `func_004cb420` (it was `u64` + `func_00318b70`; now `mdlGetClumpFrame`), `FldUnitData.unk_10c` is `f32 facing`, `resourceId` as a `u16` local (retail masks the call result), `150.0f` for the settled case 3, frame locals declared in retail's stack order; the last edits: `(s32)` on the RwCalloc/memcpy sizes (retail evaluates the size argument first when it is signed: ruled acceptable, `HCdvd.fileSize` stays `u32`, flipping it breaks k_data 001b7dc0/001b7e60 and k_unit 001d4290) and the shadow flag as `u8` (`daddiu $a1,$zero,1`): `K_FldShadow_CreateRenderTexTask(.., u8)`, `MT_Scene_CreateResModelChar/Npc(.., u8 shadowParam, ..)` (mt_scene.c definitions status-identical). |

Type-pun cleanup (an earlier batch's list, status-identical, `verify.py mdlManager.c` 108 MATCH, no change vs `merged435.json`): `00312e80`, `00312f90`,
`00314650`, `00316360`, `00318b10`, plus `mdlEnsureAtomicMatColors` and `mdlMatColorScaleCallback` (same shape). `MdlMaterial.pipeline`/`RpAtomic.pipeline` take
`func_0046a890`'s result (declared `void*`), geometry is read as `(MdlGeometry*)atomic->geometry`, `mdlSetupMatFXMaterial` takes `MdlMaterial*`, and
`mdlInitIdentityMatrix(RwMatrix*)` stores `1.0f`/`0.0f` (same `lui $v1,0x3f80; sw` bytes, the integer-pattern puns were never needed).

## func_00319970 (mdlManager.c, 4,448 B): 237 -> 45 edit instructions, still NONMATCHING (not retried since)

Typed chunk reader (an earlier batch's draft). Levers measured here, each with the edit count it produced:

- `#pragma opt_loop_invariants on` + `opt_lifetimes on` (function-scoped): 237 -> 174 (the first alone 190, the second alone 219).
- `if (chunk.type == 0) { break; }` before the switch: retail's leading `beqz $v0` jumps to the shared `return 1` after the loop. `case 0: return 1;` (any position) adds a private return stub (+5 instructions).
- The default stream capacity as a literal (`MDL_STREAM_DEFAULT_CAPACITY` 0x20) in the `capacities[i]` loop: with `opt_loop_invariants` the constant stays in `$v1` for both the `capacity` store and the loop; storing the address-taken `capacity` reloads it every iteration (`lhu`). 174 -> 142 together with the next two.
- A `position` local for `stream->rws->source.memory.position` (loaded once, `rws` first), 174 -> 159.
- Clone block (`0xF0F00003`, synchronous): `from = sourceIndex; index = stream->index;` right after `RwStreamRead` (retail loads both before the slot pointer), `index = stream->index` reassigned inside the tracks and blend copies (retail reloads it there, one `sll v1,v0,3` shared by the store and the flag update), fresh `src`/`dst` locals in the resources copy (retail holds both in `$s3/$s2` across the two calls), the tracks and blend compares as `track->count > sourceIndex` (count loaded before the index): 159 -> 103 -> 45.
- Resource sets: `count = capacity; size = sizeof(MdlAnimResourceSet); size += count * 4; size += count * 4;` reproduces retail's unfolded `addiu 0x34; sll; addu; addu` (the one-expression form folds to `count << 3`).
- A metric worth having: edit count with register names and branch offsets masked (`build/an earlier batch/noreg.py`, `fnalign` + `lever_lib.align` on masked strings) is 8; the remaining 37 edits are register names.

Residual (also in the source): the tracks and blend copies load `tracks->entries` before `sll v0,v0,3` (retail after; a lab function with the same expression
and pragmas gives retail's order); the `lw $a2,0xB4($sp)` / `lw $a1,0x94($sp)` argument loads of `FUN_0031d7e0` / `FUN_0031dff0` follow the register moves
(retail before them); the `size`/`blendTrack` (blend allocation) and `size`/`data`/`resources` (E0/E1 resource blocks) saved registers are in the opposite
order. Declaration order of the locals changes nothing (every single move and 120 random permutations of the movable ones score 45 or worse), so the roles
differ, not the numbering; `tools/ra_want.py` refuses to search until the 8 opcode differences are closed.

## Dead ends measured

- `FUN_00317a20`: a callee-assignment form `(*(p = &...))(...)`, a direct first call plus pointer, and every pragma pair: no change (11 / 13 / 1,588).
- `func_001a1550`: swapped / casted / `u32` compares and a branch swap move the whole case (62 -> 235..563); only the shared scratch int closes it.
- `func_00319970`: `section.start = position + memory` (commutes to the same code), `case 0` forms, `u16* slot` capacity loop (reload stays), `(from + tracks->entries)->track`, a `track` value local for the tracks/blend copies (canonicalised to the same code).

## func_0023f540 (bi_main.c, 9,168 B): asm -> typed body, 22 edit instructions (4 at opcode level), NONMATCHING

Battle-information panel draw (tick of the 16 slots, then per-mode sprites and the two digit rows). 232 edit instructions at the first compile of an earlier batch's typed draft with the
signed `age`, 0 with one dead store (rejected, see below). Levers, with the counts they moved:

- Struct: `BiSlot.age/leftValue/rightValue` are `s32` (the unsigned ages cost +88 B per fade); `BI_SLOT_RANGE = 0x20` named; `btlTargetFindInRange(&anchor, screen)` takes `f32 screen[2]`
  (the old `RwV2d` copy in `func_00242b80` followed); the quad scratch is one `BpTexGeometry` (rect and corner array share `sp+0x100`).
- `x += c` compound statements in the corner loops: retail is variable-first (`add.s $f0,$f0,$f2`), `a = a + c` emits constant-first. Only the `y` half had it at first (the regex missed the
  `x` half); 33 -> 0 once both halves were compound.
- Each corner loop needs its own counter: unifying the counters of four loops costs +56 edit instructions each (one shared vreg changes the simplify order); block-scoped `s32 corner;` per loop is free.
- The compare chains: `else if (age < 0x1E) 1.0; else if (age < 0x22) 1.0; else 1.0` keeps the first compare only if the chain has a third identical arm (`tb` mini test); the duplicate `age < 8` arms stay as retail has them.
- The mode-0/1 ease uses `t = age / 12.0f; amplitude = 1.0f; drag = amplitude * t; scale = 2.0f * t - t * drag` (an earlier batch's finding; ruled acceptable: a constant-valued tuning local in a real product, a literal `1.0f * t` folds and drops retail's `mul.s`).
- `D_007CB0D4` is the literal `3.1415927f / 9.0f` (0x3EB2B8C3), not a global.
- The second digit row's `yShift = 0.0f; ... yShift + (y + drop)` keeps the add of a variable that is zero (a literal folds the `0.0f +`).
- Register colouring: found with `tools/rareduce.py` + `tools/ra_want.py --search` and `tools/ra_whatif.py --moves`; the model says the simplify pass pushes the nodes with degree < K in ascending vreg number, so
  the declaration order of {atlas, holdEnd, j (outer slot index), digit, fadeEnd} decides `$s2/$s3/$s4` (atlas below holdEnd below j below digit), and the f32 pairs `slideX/travel` below `digitAlpha/digitDrop`, `x`/`y` last.
  Unifying locals that are separate webs in retail costs edits (glyph pointers of modes 2 and the second digit row: 23; the four ease scales: 112; the counters: 56 per loop); frames, alpha, widths/heights, slot/unit, stage/elapsed, x/y unify for free.
- Pragma: `opt_loop_invariants on` (723 -> 22; the corner-loop constants and the unit address are formed once).

Residual, in the source: the mode-2 slide-in `travel = 50.0f * (1.0f - (f32)stage / 6.0f)` keeps the quotient in `$f2` and loads 50.0f before 1.0f in retail (`div.s $f2; lui 50; lui 1; sub.s $f0,$f0,$f2; mul.s $f22,$f1,$f0`), ours folds the quotient into the expression
(`div.s $f1,$f1,$f0; lui 1; sub.s; lui 50; mul.s`): the quotient has a second use in retail. A `distance = 50.0f` local, a `remaining = 1.0f - progress` local and a named `progress` all keep the folded form; only a second read of the quotient
(`slideY = progress;` two lines before `slideY` is overwritten) gives 0 edit instructions. That is a source-only dead store (ruled out); a real second use (a field, a debug path, a later read) closes the function.

## func_00319970 / func_00311730 / func_0031aad0 (mdlManager.c)

- `func_00319970`: 45 -> 42 edit instructions (4 at opcode level) with `s32 size` on `FUN_0031dff0` and `FUN_0031d7e0` (a signed conversion of the `u32` chunk length evaluates the argument first, as in k_unit `001ce960`; `mdlFile.c` status-identical).
  Open: the tracks/blend copies load `entries` before `sll`; a `(s32)`/`(u32)` cast on the subscript, `(sourceIndex + tracks->entries)->track` on the condition and/or the store do not move it.
- `func_0031aad0` (4 edits): the same `sll` before `lw entries` residual in its track and blend copies. Measured: `mdl->trackTable->...` / `mdl->trackAnim.blendTrack->...` at every use instead of the locals (+16 / +24 edits), `s16 map` (no change).
- `func_00311730` (5 edits): the `RwMatrix* parentMatrix` spill slot is a size-4 align-16 object (the SDK's `RWALIGN(RwMatrix, rwMATRIXALIGNMENT)`); a one-off `RwMatrixSDK` typedef was refused, a global alignment breaks FUN_00347170 / FUN_0041b5c0, and `tools/tu_pools.py 0x311000 0x31c000` shows no provable unit boundary
  (no pooled literal in 0x311310..0x315c20, `per3modelMatColor` 0x69aba0 is first used at 0x315f50, the `mdlManager.c` file-name literal at 0x319970, `datScript.c`'s pool ends at 0x311250): it cannot move into an SDK-side unit.

## op_wait.c `opWait0026eed0` (9,056 B): findings, still assembly only

A full translation of the m2c output (no helper guesses) reaches ~590 edit instructions (2263 / 2215 instrs, 104 opcode-level edits after the first fixes) and was not landed; the draft is `build/an earlier batch/ow/best_soup.c` (ignored). What the retail code shows:

- `opWaitClamp01(timer, begin, end)` is an inlined helper: `Q4` mode 1 contains `ramp(10, 10)` whose dead arm divides by `0.0f` (`(f32)(timer - 10) / 0.0f`), and the chains with begin 0 test `bgez`. The mode switch is `case 0` / `case 1` only; alpha stays unwritten for other modes (`alpha` is read uninitialised, `$f29`).
- `opWaitSetPoly` (already in the file) is what the Q4 mode 1 and Q8 quads inline (`centerX = x + width * 0.5f` folds to `x + 116.0f`, 320/224); its `width`/`height` parameters leave dead `cvt.s.w $f23/$f22` loads (643/419 for Q1, 232/416 for Q4): the dead loads are the retail evidence of inlined parameter copies. Q1 is the same shape stretched in y only (pivot `y + height` = 448, scale a variable 1.0f).
- Q2's position is `(0.0f + 210.0f) + t * -188.0f` / `(0.0f + 69.0f) + t * -93.0f` with `-24.0f` loaded into `$f24` and never read: a start/end triple whose end z (or y) is dead.
- Every loop-invariant (the scale expressions `(0.0f + 1.0f) + 4.5f * g`) is written inside the loop body (retail forms `daddu $v1,$zero,$zero` first, then the constants), with `opt_loop_invariants on`; geometry scratch is one `BpTexGeometry` at `sp+0x100` with `color` at `0x12C` and the mesh callback at `0x120`; the part loop spills its part pointer with `sq`/`lq`.
- The part loop keeps all of `$s0..$s7,$fp` live (the part pointer spills), uses five `switch (i)` blocks with identical arms (start/hold/end frames 100/160/200|100|200, start/end positions, 256x128/256x256), a rotation about the centre with `sinf`/`cosf` called per vertex and component (left-to-right operand order `x * cosf - y * sinf`), and the pooled `-pi/6` / `+pi/6` floats (0x7cb160/0x7cb10c).
- Uninitialised variable in the Q3 mode 1 growth ramp (`phase` with no else arm keeps `1.0f` from the shared constant): `f32 grow = 1.0f;` reproduces it; `opt_lifetimes on` function-wide re-colours everything (+640 edits).

## Data ownership: gGlobalWork 0x83679c..0x836ba8 and the party array (g_data.c / g_data_2.c)

`tools`-free map: `tools/data_access_map.py LO HI` decodes the retail text (lui/addiu/ori constants, gp-relative accesses and loads/stores through a base known to be constant) and lists every access to an address range
(it found the datCalendar accessors 0x16ef24..0x16f184, the save writer 0x178270..0x1783fc, the loader 0x179c04..0x179cc8, `FUN_0017ad90`'s clear at 0x8367a3 and `0x836ba3`). The save writer's chunk table settles the layout:

- chunks 8..0xD write `0x83679c` (2), `0x83679e` (1), `0x8367a0` (4), `0x8367a4` (2), `0x8367a6` (1) and **`0x8367a7` (0x400 bytes)**: the 256 four-byte social link dates start at `0x8367a7`, right after
  `timeSkipTarget` (+0xa), and fill 0x8367a7..0x836ba7. An aligned `CalendarWork` (0xc bytes) followed by an array puts the array at +0xc, so the list lives in the same struct: `include/Main/datCalendarWork.h`
  (`CalendarWork` is now 0x40c bytes, `dates[256]` of `DatSocialLinkDate` u8 members at +0xb, both asserted; `DatSocialLinkDate` moved there; `DatGlobal.unkData3[0x400]` and `DatUnitStatusView` are gone; k_misc.c's mirror struct became the include).
  `FUN_0017ad90` is "pop the last date": scan for the first entry with month 0 and clear the month of the entry before it (`sb $zero, 0x8367a3 + 4 * i`). `calendarWork.time` is `u8` (the save header copy and the getter read `lbu`).
- the party records (pcId 2..11, ten 0x364-byte `DatPc`) are an array at **0x834010** (`D_00834010`): the loader (`FUN_00179360` window) and the writer address `D_00834010 + (group - 1) * 0x364 + member`, with the unfolded base. `gPcs` (0x833948) is the same array biased by two
  entries (the accessors fold `pcId - 2` into the base). `D_00834010` is now `extern DatPc D_00834010[10]` in g_data.c; the twelve loader `memcpy` calls and `FUN_0017b500/b5b0/be10` use `D_00834010[i].member` / `&D_00834010[player - 2].unit` (status-identical;
  `FUN_0017d1a0` flipped NONMATCHING -> MATCH with the typing). `func_0016f490` keeps its raw `u8*` arithmetic through `(u8*)(D_00834010 + pcValue)` (the typed `record[-0x102].altEquipments[index]` form is 2 edits: base-first `addu`).
- `gGlobalWork` starts with the two 0x12-character names (`heroName[0x24]`, `s8`); the other save sources are `gGlobalWork` members plus `D_00833C20` (0x258) / `D_00833E80` (0x190) (two arrays inside the old `gPcs[0..1]` range, so those two records are not `DatPc`),
  `D_0083A8C4` (0x2c) and `D_0083A8F0` (0x1a8) after the struct.

`FUN_00177db0` (4,736 B, the save writer): MATCH. Levers measured here:
- the chunk is a macro (`chunkId = id; memcpy(cursor, &chunkId, 4); chunkSize = size; memcpy(cursor + 4, &chunkSize, 4); memcpy(cursor + 8, data, size); cursor += 8 + size; offset += 8 + size`) with the **literal** size in the data copy and
  in both advances: reading `chunkSize` back (an address-taken local) stops the constant folding (576 -> 255);
- `cursor = buffer; offset = 0` at the start (retail's `daddu $s4,$zero,$zero` and the single `addiu 0x63A9` at the loop entry), the header and the save type word written through the same cursor, `body = cursor` after the header;
- the party chunks write `D_00834010[i].member` at every use (no record local): the first use forms the shared address (`gPcs[i + 2]` and `(&gPcs[2])[i]` both add the bias first or leave a 0x6c8 displacement);
- `opt_loop_invariants on` hoists the name copies' base; every byte loop has its own `u32` counter (name copies, header sum, body sum) because retail keeps them in temporaries and the party counter in `$s3`; the header sum is a `u8` local over a `u8*` view of the header (`lbu`, `andi`);
- `datGetLevelFromExp_impl` (the unit already has it) gives the level loop; `FUN_0017d7b0` takes no argument; `gMtScene->fldMajorId/fldMinorId` and `K_FldDungeon_GetCurrentFloor` (still K&R, `$a0` is `gMtScene`) fill the saved ids.

`FUN_0017ad90`: typed NONMATCHING, 15 edits: retail keeps `i << 2` in `$a1` for both the flag test and the clear (base `$a0`, index `$a2`), ours recomputes the shift for the clear.

## Dead ends measured (this batch)

- k_unit `001d1910/19d0/1b60/1c20` (boolean-normalisation twins): the neighbours' `valid`/`predicate` form is 11-13 edits (down from 95); recomputing the body's `&gFldUnits[i]` through a second pointer local makes it worse (15-20, the compiler CSEs the pointer with the validity test, retail recomputes it). Not landed.
- mdlManager `func_0031aad0`: see above.

## Not started / open

`00271230` / `002716d0` (op_wait mesh callbacks, 1,184 / 1,344 B): batch/batch drafts only (nd 157 / 322), not retried.

## HANDOFF (an earlier batch batch, last updated at the hand-over to a fresh contributor)

Tooling that worked, in the order to use it: `tools/fnalign.py FILE FUNC --quiet --dump x.json` (dump retail/object instruction lists, print rows side by side); `build/an earlier batch/noreg.py FILE FUNC --show N` (opcode-level edit count, env `MASKSP=1` masks `$sp` offsets,
`MASKGEO=1` masks small displacements and gp offsets; build/ is ignored, copy it from this worktree if needed); once the opcode-level count is 0: `tools/rareduce.py FILE FUNC --tag T` then `tools/ra_want.py FILE FUNC T --search`
(declaration-order moves; nodes with degree < K are pushed in ascending vreg number, so the declaration order of the long-lived locals decides the saved registers) and `tools/ra_whatif.py SNAPDIR --class gpr|fpr --moves --want ...`;
`tools/probe_subs.py FILE 0xADDR --pragmas` for pragma levers; `tools/data_access_map.py LO HI` for who touches an address range; `tools/tu_pools.py LO HI` for unit boundaries. Always run `tools/link_report.py --explain FILE` the moment a function closes.

| Function | File | State | Next idea |
|---|---|---|---|
| `func_00319970` (4,448 B) | mdlManager.c | NONMATCHING, 42 edits (4 opcode-level, rest register names) | In the tracks and blend copies retail does `sll $v0,$v0,3` before loading `tracks->entries` (ours loads first). Untried: a small inline `mdlCopyTrackEntry(table, from, to)` shared with `func_0031aad0` (both functions have the same two copies; an inlined helper numbers its parameter temporaries differently); `index[array]` forms; `opt_propagation` default is ON (reset == on). After the opcodes close, use ra_want (blend allocation `size/blendTrack` and E0/E1 `size/data/resources` saved registers are in the opposite order). |
| `func_0031aad0` (1,872 B) | mdlManager.c | NONMATCHING, 4 edits | Same `sll` before `lw entries` residual in its track and blend copies; `mdl->trackTable->...` at every use is +16..+24, `s16 map` no change. Closing it with the helper idea above would close both. |
| `func_00311730` (5,440 B) | mdlManager.c | NONMATCHING, 5 edits | Only the spill slot of `RwMatrix* parentMatrix` (0x110 vs 0x118; retail's pointee is size-4 align-16, the SDK's RWALIGN RwMatrix). A local typedef was refused; no TU boundary is provable (tu_pools 0x311000..0x31c000). Needs a ruling: an SDK-side aligned `RwMatrix` declaration in a header used only by SDK-derived units, or leave it a floor. |
| `mdlCopy` 003170c0 (912 B), `func_00313490` (1,104 B), `func_003151d0` (2,640 B, asm only) | mdlManager.c | untouched this session (nd 563 / 625 / asm) | Start with m2c + the retail asm; both typed drafts exist in the file. |
| `func_001d1910/19d0/1b60/1c20` (192 B each) | k_unit.c | NONMATCHING (asm stubs in the tree; typed form measured at 11-13 edits) | Body with the neighbours' `valid`/`predicate` form is 11-13 edits (`/build/an earlier batch/k_*.c` forms were not kept: valid = (genusBase != NULL && resrc != NULL); predicate = valid > 0; if (predicate == 1) { gFldUnitsPc[i].unk_17c = 0; func_001a60d0(0, gFldUnitsPc[i].mdl, 0xff, 1); }). Retail recomputes `&gFldUnitsPc[i]` in the body with ONE shared base for both members (`sw 0x17c($v0)`, `lw 0x50($v0)`), ours folds the member offset into two separate bases; an earlier batch's lever: write the member twice with no record local only gives the folded form, so try a record pointer assigned in the body from a different index expression than the test (CSE merges identical ones). The boolean-normalisation evidence (`sltu`, `bne ...,1`) is retail structure, but audit the form before landing. Other k_unit floors: 001cf940 (107), 001d0e50 (222), 001d32a0 (390), 001d3ce0 (580), asm-only 001cfdd0/03f0/0880, 001d2610, 001d2a10, 001d4180. |
| `func_0023f540` (9,168 B) | bi_main.c | NONMATCHING, 22 edits (4 opcode-level, every register matches) | Floor = the slide-in `travel = 50.0f * (1.0f - (f32)stage / 6.0f)`: retail keeps the quotient in `$f2` and loads 50.0f first, i.e. the quotient has a second use. The only spelling that closes it (0 edits) is a dead `slideY = progress;` (ruled out). Find a real second read of that quotient (an alpha or position of the sprite drawn right after, a field of the slot, a debug path); read the retail code after the `func_0021d8e0(&sprite[2])` call and compare the alpha chain for the same sprite. Everything else is closed. |
| `opWait0026eed0` (9,056 B) | op_wait.c | NONMATCHING draft, 578 edits (104 opcode-level in 42 hunks, 2263/2215 instrs) | Structure recorded above ("op_wait.c opWait0026eed0"): inlined opWaitClamp01 (ramp(10,10) dead `/ 0.0f` arm), opWaitSetPoly for quads 4/8, y-only stretch for quad 1, dead width/height loads, loop-invariant expressions inside loop bodies, part loop spills `$s` registers. Open items in the function's Residual: the 3 `nop`s after an else-less ramp `div.s` (retail pads inside the arm), unfused `2.0f*p - p*p`, the dead 643/419/232/416 and -24.0f loads (inlined parameter copies of `opWaitSetPoly` / a start-end triple), Q4 mode 1 pivot arithmetic order, the empty `if (work->mode != 1) {}` that leaves a `beq` over nothing, colour byte `0xFF` formed once per quad. Work top-down with `MASKSP=1 MASKGEO=1 noreg.py --show` and fix one hunk at a time; the first 1000 instructions are already close. |
| `func_00271230` (1,184 B) | op_wait.c | NONMATCHING draft, 46 edits (295/295 instrs, 8 opcode-level in 6 hunks) | `opt_lifetimes on` (measured) and the `opTitle00269c80/ca0` prototypes in op_title.h are in. Retail computes `-primaryClock` fresh at each of three uses (`neg.s $f1,$f21`), ours CSEs it into a callee-saved register and shifts every later colour by one; retail loads pi after `2.0f * phase` and fuses `0.0f + theta` with the product. Try the clock as `(f32)work->counters[8] / 180.0f` recomputed at the second/third use, or a negated clock variable per use; then ra_want. |
| `func_002716d0` (1,344 B) | op_wait.c | NONMATCHING draft, 126 edits (335/300 instrs) | The draft (an earlier batch 1751.c with literal pooled floats) has ~35 extra instructions: retail converts the colour channels from one shared `255.0f * opacity` and the alpha byte once (u32 byte-to-float conversions use the `bltz`/srl/andi idiom each); close that block first, then the same `-clock`/pi items as func_00271230. |
| `FUN_0017ad90` | g_data_2.c | NONMATCHING, 15 edits | Retail keeps `i << 2` in `$a1` shared by the flag test (`lbu 0x5A7(base + a1)`) and the clear at the folded `0x8367a3 + a1`; ours recomputes the shift for the clear and takes `$a0/$a1` for index/base. Try a form where both addresses derive from one value (e.g. the clear through the same `dates[i]` expression family: `dates[i].month` tested, then the entry before it through a pointer stepped from the same element), mind that raw byte offsets are banned. |
| `func_0016f490` | g_data.c | NONMATCHING, 2 edits | `record = gPartyPcs + pcValue; record[-0x102].altEquipments[index].id` / `record[-2].equipments[index].id` takes the scaled index before the record in the `addu` (retail: record first). The raw `u8*` arithmetic that matched is a flat byte cursor and was removed; `gPcs[...]` and equipment-pointer locals are 24..63. |

Closed this session (for reference): FUN_00317a20, func_001a1550, func_001a2a80, sflPselDrawFrame, func_001ce960, FUN_00177db0 (save writer), g_data_2 00177c10/c50/ca0 and FUN_0017d1a0, plus the typing: `CalendarWork` owns the 256 dates (datCalendarWork.h), `gPartyPcs` (0x834010) is the real party array, `heroName`, `OpTitleMesh*` types in op_title.h.
