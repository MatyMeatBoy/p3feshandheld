# Recovery inventory 18

batch file the batch list (89 functions). Base `afc98b162`,
merged with `p3fes-complete` 1464d2988 (, 10,017 MATCH).

## Recoveries (batch 1)

| Address | Source | Bytes | Reconstruction |
|---|---|---|---|
| `002D8F70` `FUN_002d8f70` | `btlEfficacy.c` | 2,864 | Assembly-only (m2c draft). Battle voice id picker for `BtlAction`: `switch (unit->charId)` over 1-5, 7-10; each arm reads `action->unk_28` (level) and maps the remaining count of the `FUN_002d4e10(2, 0x80000)` result to `BASE - count`. The nested level switch is an **if chain** (`level == 2`, `== 3`, ...; a nested `switch` gave descending `beq` chains and 774 instead of 713 instructions), `count` is an `s32` masked with `& 0xffff` at the call (`u16` re-masks at every compare), and the `unk_1a & 0x40` state is read *before* the `|= 0x40` store into a real value `wasSet = (action->unk_1a & 0x40) != 0` (retail computes `andi; sltu` before the `ori/sh`; a flags copy tested later keeps the `andi` in the arm). `level <= 1 || !wasSet` is the exact spelling (`level < 2` puts the compare in `$v1`, retail in `$at`). |
| `002D9D70` `FUN_002d9d70` | `btlEfficacy.c` | 2,720 | Assembly-only. Idle party voice picker: scans the party (dead / `flags & 0x20` filter, low HP, bad statuses, persona refresh, physical condition, `charId == 3` down), the absent party members (`gBtl->startInfo` party / extra units, HP below 31%), the enemy flag 0x40, the skill flags on the head action's unit, then picks `list[datCalcRand(count)]` and adds the character offset (`voice += n` per arm). New `BtlVoiceCandidate {s16 voiceId; s16 charId}`, `list[64]` (frame 0x160). Levers: function-scoped `opt_loop_invariants on` (nd 1,845 -> 0: the `gBtl` load is hoisted ahead of the scans); pushes written as `list[count].voiceId/.charId` (an `entry` pointer adds `addiu 0x60`); `entry` only in the physical-condition block (it must survive the `datGetPhysicalCondition` call); **compound `voice += n`** (`voice = voice + n` pre-extends the s16 operand in every arm: 693 -> 677 instructions); the enemy scan uses its own `enemy` pointer (a shared `unit` is a saved register), declared after `hasFlag`; `slot < 4` and `extra < 3` stay signed once `datGetTotalBtl` is signed; the tail reads the id through `entry = &list[pick]` but the char id through `list[pick]` (all-`entry` is 10 edits, all-index 6). `datGetTotalBtl` now returns `s32` (retail compares with `slti`; definition in `g_data_2.c`, status identical). |
| `003877C0` `FUN_003877c0` | `mt_evtMisc.c` | 2,112 | Assembly-only. Textured quad with four corners and four uv pairs: six `RwIm2DVertex` (triangles 0-1-2 and 1-2-3), colour channels as `(f32)color.x` (the u8 -> f32 fixup is retail's), `RwIm2DGetNearScreenZ - depth`, `1.0f / camera->scale`, render state block ending in `RpSkyRenderStateSet(2, 0x44)` / `(3, 0x717fb)` and `RwIm2DRenderPrimitive(3, vertices, 6)`. Per-vertex store order x, y, z, r, g, b, a, u, v, recipZ. **The prologue copy order proves the parameter order**: retail copies `$a2` (texture) before `$f12` (depth), so the floats come after the pointers: `FUN_003877c0(positions, uv, texture, color, depth, scale)` (the header listed them first, as Ghidra prints float parameters first); the two callers in `mt_evtMessage.c` keep their status. |
| `00388000` `FUN_00388000` | `mt_evtMisc.c` | 2,624 | Assembly-only. The same quad rotated about its centre: `RwMatrixSetIdentity` (the SDK macro's chained assignment is retail's store order at.z, up.y, right.x, ...), `RwMatrixRotate(&matrix, &gMtSceneZAxis, angle, rwCOMBINEPRECONCAT)`, four corner offsets in separate `RwV3d` locals transformed with `RwV3dTransformPoint` and shifted back by the centre, then the same six vertices; `mode` 0/1 selects `RpSkyRenderStateSet` constants (0x44/0x717fb or 0x48/0x71801). Parameter order again from the prologue copies (texture, depth, mode): `(position, size, uv0, uv1, texture, color, depth, angle, mode)`; the six `mt_evtCustomEvent.c` / `mt_evtMessage.c` calls are reordered with unchanged statuses. |

MATCH bytes gained: 2,864 + 2,720 + 2,112 + 2,624 = 10,320 B. Stale declarations removed: `FUN_003877c0` from `mt_evtMenu.c`,
`mt_evtMain.c`, `mt_evtCardEffect.c`, `scrTraceCode.c`, `scrComuCommand.c`.

## Levers worth keeping

- **Prologue copy order shows parameter order across register classes.** Persistent parameters are copied in declaration order
  (`daddu $s1,$a2` before `mov.s $f20,$f12` means the pointer parameter is declared before the float). Moving the floats after
  the pointers closed 2 edits in two functions and cost the callers nothing (their statuses were unchanged).
- **A flag state that is read before it is stored and used later is a real value**: `wasSet = (x & 0x40) != 0; x |= 0x40;` yields
  `andi; sltu` before the `ori`. It is not a normalising dummy; plain `if (flags & 0x40)` later keeps the `andi` in the arm.
- **`x <= 1` vs `x < 2` changes the compare register** (`slti $at` vs `$v1`) when the compare feeds a branch inside an `||`.
- **s16 locals: `v += n` vs `v = v + n`**: the compound form does not pre-extend the operand (the plain form re-extends `$a1`
  in every arm of the switch).
- **Two pointers to one element: ids through the element pointer, the rest through the index** (see `FUN_002d9d70` tail).
- Typed spellings of `sSmapFloors[major - 31]` (typed, pointer arithmetic, `(&p[major] - 31)`) all compile to the same base-first
  order in a standalone unit; index-first only appears under `opt_loop_invariants on` or with a pointer local (see below).

## Measured residuals (typed drafts, kept in scratch, not landed; `y_misc.c` was reverted to wait for an earlier batch's FldObject prep)

- `FUN_0042aa40` (y_misc, 544 B, asm-only): typed body at 64 edits (variants in `build/s21/aa40_v4.txt`, `s8_E1_S1`). Shape:
  `mapIndex = id - 0x1f` before the slot clear loop, E.5a `(YSmapFloor*)(offset + (s32)sSmapFloors)` at every floor use,
  `if (selected != -1) { s8 category = (s8)...; } else { return 0; }` reproduces the block layout (retail's `lb` goes to `$v0` and is
  extended into `$s5` after the join; ours loads straight into `$s5`, the extension lands at the compare). Three loop variables
  (`i`, `j`, `k`), `count` is `s32` (return narrows to `s8`), `char* path` for the clear loop.
- `FUN_0042ba50` (y_misc, 448 B, asm-only): typed body at 49 edits (`build/s21/ba50_v4.txt`, `plain_entryptr`). Floor fields are
  `sSmapFloors[gMtScene->fldMajorId - 31].entry[work->slot[i]]` (the `-31 * 0x3c4` folds into the displacement -0x74A8...);
  retail forms the floor pointer index-first in the two tile-offset statements and base-first in the call, we get the reverse;
  retail keeps `work + i*8` in `$s0` across the call (shared by `tileOffset[i]` and `tile[0][i]`), we recompute it.
  `opt_loop_invariants on` gives the right order but hoists the four constant colour stores out of the loop.
- `FldFrame_SphereSweepWorld` (k_fldFrame.c): the P4 twin is written with a byte cursor; no plausible spelling.
- `FUN_0041c180` (y_misc.c, 2 edits): `sh $zero` on the pose node storage needs a halfword view of `FclNodeValueStorage` (Fcl header,
  untagged pun); not touched.
- `FUN_0038e860`: `bnez $v0` vs `$s1` is unchanged (nothing new tried).

## Gates (tip with the four recoveries, merged with `p3fes-complete` 1464d2988)

14,047 rows, 10,021 MATCH; the only status changes against `merged421.json` are the four targets. Plausibility / callcast / union /
offset-view 0, name_audit and name_dupes exit 0, reloc 0, literals 0 mismatches (2,589 functions), defuse 0, protos_lint exit 0 (353
calls), both checksums OK, link_report 26 demotions (none new).

## Batch 2

| Address | Source | Bytes | Result |
|---|---|---|---|
| `002EB2C0` `func_002eb2c0` | `btlVoice.c` | 1,824 | MATCH (was 11 register edits). `tools/ra_whatif.py --moves --want` said `formPacket` had to be numbered between `formation` and `statePacket`: declaration order `formation`, `formPacket`, `groupPacket`, `statePacket` last. Pragmas (`opt_loop_invariants` + `opt_lifetimes`) kept with a measured note. |

Typed NONMATCHING drafts landed (each an asm-only function before):

| Address | Source | Bytes | Edits | Residual |
|---|---|---|---|---|
| `002C59D0` `func_002c59d0` | `btlAIScript.c` | 1,520 | 29 | one `$s1`/`$s2` exchange (`state` vs the persona id): ra_want says the case-1 counter would have to be numbered above the hoisted `(s16)` copy of the id; 700 declaration orders, block scopes, shared counters do not move it |
| `0025AAD0` `FUN_0025aad0` | `sfl_cursor.c` | 2,096 | 7 | one `$f3`/`$f4` exchange in the move arm (the quotient and `sqrt(0.51)`); `tools/ra_want.py --search` finds no single renumbering |
| `0038CC10` `FUN_0038cc10` | `mt_evtMisc.c` | 2,384 | 214 (595/595 instructions) | resource/flag registers swapped, node-colour copy addresses CSE'd into saved registers |
| `002EBA50` `func_002eba50` | `btlVoice.c` | 1,136 | 28 -> 15 | action parameter copy is always the lowest vreg; ra_whatif needs it above the formation |
| `0042AA40` `FUN_0042aa40`, `0042BA50` `FUN_0042ba50` | `y_misc.c` | 544 / 448 | 39 / 49 | registers/scheduling, see Residual notes in the bodies |

### New levers

- **`tools/ra_whatif.py --moves` / `tools/ra_want.py --search` turn a saved-register exchange into a declaration order.** The numbering
  they print is a hypothesis; `func_002eb2c0` closed with the declaration order they suggested (no other change). When the move needs a
  *parameter copy* numbered above a local (`func_002eba50`, `func_002f2b90`) or a declared local above a loop-invariant temporary
  (`func_002c59d0`, `func_002f14a0`), no source order reaches it.
- **Block-scoped locals do not change numbering** in this compiler (10+ scope variants over four functions were byte-identical).
- **A load that retail hoists above a call is a pointer-versus-scalar parameter**: `FUN_0038cc10` loads the slot pitch into `$f20` before the first
  rotation of its inlined matrix builder, which a `(RwMatrix*, const RwV3d*)` helper does not do; an inline `(RwMatrix*, f32 pitch, f32 yaw)` does.
- **Single-case switch = `beq` over `b`** (`switch (type) { case 3: call; break; }`): retail's `beq .+4; nop; b` around a call.
- **`a + b * c` always emits `mtc1 $zero,$f0; adda.s $f0, a; madd.s`** (no explicit zero in the source), and a repeated `1.0f` shares one register with a
  variable that holds 1.0.

### Gates (tip merged with `p3fes-complete` 7b18ecb35)

Full verify 14,047 rows; the only status changes against merged426 are mine (three NONMATCHING drafts) plus other batches' merges. Plausibility /
callcast / union / offset-view 0, name_audit and name_dupes exit 0, reloc 0, literals 0 mismatches (2,597 functions), defuse 0, protos_lint exit 0
(346 calls), both checksums OK, link_report 26 demotions (none new).

## Batch 3 (near-miss closing)

| Address | Source | Bytes | Result |
|---|---|---|---|
| `002C59D0` `func_002c59d0` | `btlAIScript.c` | 1,520 | MATCH (was 29 edits, `$s1`/`$s2` exchange). The three slot loops now share **one** counter (`slot`) under `opt_lifetimes on` (batch-1's F.11 lever): every declared local is numbered before the hoisted loop invariants, so retail's later colouring is a live range split off by opt_lifetimes. |
| `00426590` `FUN_00426590` | `y_misc.c` | 4,272 | MATCH (was 10 edits). `RwIm2DGetNearScreenZ - work->depth` with the engine-global accessors routed through `RWSRCGLOBAL` (below); the `nearZ` local is gone. |
| `00100230` `H_Cursor_UpdateTask` | `h_cursor.c` | 832 | MATCH (was 3 edits), same header change. |
| `004281f0` `FUN_004281f0` | `y_misc.c` | 6,768 | NONMATCHING 36 -> 6 edits. The frame layout (36 -> 17) follows the declaration order of the *blocks* (`offset`/`tilePos`/`mark` in the case 14 block, `there` in case 13, `probe` in the debug block); `FUN_00431110` takes `s8 arg` (12 -> 6); `rowOffset` a block value. Left: the `row * 16` for the `DAT_0095c110` index is formed after the `unk_150` store instead of before. |
| `002EBA50` `func_002eba50` | `btlVoice.c` | 1,136 | 15 -> 10 edits (`opt_propagation off` + `opt_pulloutconstants off`) |

Open (measured, not closed): `func_002f14a0` (14 edits, shared counter + opt_lifetimes does not move the `$s0`/`$s1` pair: ra_want says the second loop counter v33 would have to be above the loop's count v42), `FUN_0042aa40` (39; shared `j`/`k` counters worse), `FUN_0042ba50` (49; floor-pointer locals 51), `FUN_004339d0` (4: the inlined `Y_NpcCellBlocked` switch emits `beq` where retail has `bne`; 14 spellings of the two-arm switch / if / break measured, `case 4` first gives 4 but with a 20-edit layout change), `FUN_0025aad0` (7, `$f3`/`$f4`; reg_webs 2 roles).

### New lever: the SDK's engine-global accessor shape (`RWSRCGLOBAL`)

`RwIm2DGetNearScreenZ - x` loaded `x` before the near-Z slot (the two float registers swapped) in `H_Cursor_UpdateTask`, `FUN_00426590` (five
loops), `FUN_00455e00`. `(rwGlobals.device.zBufferNear)` is an lvalue of a global struct; the RenderWare macro is
`(((RwGlobals *)RwEngineInstance)->member)`, a member of a *pointer*, and that evaluates (loads) first. `include/rw/rwplcore.h` now defines
`RwEngineInstance` as `((void*)&rwGlobals)` (retail addresses 0x00960000 directly; no pointer is loaded) and `RWSRCGLOBAL(v)` with the SDK shape, and
`RwMalloc/RwFree/RwRealloc/RwCalloc`, `RwRenderStateSet/Get`, `RWSTDFUNC`, `RwIm2DGetNearScreenZ`, `RwIm2DRenderPrimitive` and
`RwIm2DRenderIndexedPrimitive` all go through it. Full verify: no MATCH lost anywhere. Status flips: `H_Cursor_UpdateTask`, `FUN_00426590` NONMATCHING
-> MATCH, `FUN_00455e00` (y_stparts.c, batch-1) NONMATCHING -> STALE_NONMATCHING (it now matches; its marker should go). Edit-count moves in other
NONMATCHING functions: `K_FldFilter_Main` 195 -> 183, `campD8SetSprite` 976 -> 919, `H_Chrdsp_UpdateWork` 621 -> 622, `K_FldShadow_UpdateShadowMapTask` 545 -> 548.

## Batch 4

| Address | Source | Bytes | Result |
|---|---|---|---|
| `004281F0` `FUN_004281f0` | `y_misc.c` | 6,768 | MATCH (was 6 edits): `opt_propagation off` + `opt_pulloutconstants off` keep `rowOffset = row * 0x10U` where it is assigned (before the `unk_150` store, as retail forms `row * 16`), and the index is spelled `column + rowOffset` so the column is added to the table base first. |
| `0025DA30` `FUN_0025da30` | `br_item.c` | 4,880 | Assembly-only before; typed draft, **5 edits of 1,219** (one `$f7`/`$f8` exchange in the wedge arm). |
| `0024C110` `FUN_0024c110` | `bai_main.c` | 2,960 | Assembly-only before; typed draft, **2 edits of 738** (one load position). `BaiEffectWork` now has `mode`, `timer`, `RwIm2DVertex slot3[4]`; `FUN_0024cf00`/`FUN_0024cca0` stay MATCH. |

### New levers (all measured)

- **An uninitialised local reproduces a callee-saved float that retail reads before writing (M.6 for FPRs)** (`FUN_0025da30`, 1,000+ nd -> 27). The wedge reads
  `-(640 / s) / s` in its two else arms from `$f22`, which nothing writes; the then arms compute `sqrt.s` into temporaries. One `f32 sqrtTwo` assigned in every then arm and
  read, never assigned, in the else arms, under `#pragma opt_lifetimes on`, gives exactly that (the then webs get temporaries, the unassigned web gets the saved register).
- **A named local holding a constant decides the operand order of a commutative op**: `t * 150.0f` always issues the constant first (`mul.s f1, f0(150), f2(t)`); with
  `f32 slide = 150.0f;` assigned before `t`, `t * slide` issues `mul.s f1, f2(t), f0` as retail does (`FUN_0025da30`, three sites).
- **A call result held in a variable loads the other constant first**: `109.0f + (f32)call` converts the result first, `refHeight = call; 109.0f + (f32)refHeight` loads the constant first (as retail).
- **`x *= t` (compound) issues (expression, t); `x = expr * t` issues (t, expression)** when `t` is an older web (`FUN_0024c110`).
- **Loop invariants + `i = 0` order**: with `#pragma opt_loop_invariants on`, an expression written *inline* in the loops (`corners[i].x -= rect[0] + rect[2] / 2.0f`) is hoisted
  after the counter's initialisation and shared by the later loops; a named `centerX` local puts `i = 0` after it (`FUN_0024c110`, 108 edits without the pragma).
- **`fade = 1.0f - x` reuses the register that still holds 1.0** (`sub.s $f21, $f21, ...`): write the full-value assignment in every arm (an empty `else if` arm is folded to a bare
  branch and loses retail's `beqz; nop; b`), and put a computed `t` in a variable before `1.0f - t` so the constant loads after the divide.
- **FUN_0042ba50 (y_misc)**: `opt_loop_invariants on` takes it from 49 to 23 edits but rotates the loop (extra guard); recorded as a near draft.

### Not closed

`FUN_0025da30` (5): retail colours the progress `t` `$f7` and the sqrt `$f8`; ra_whatif needs `t` numbered above the sqrt web (v261 -> 263.5). Sqrt-first source order gets the
registers but issues the sqrt before the divide (32 edits). `FUN_0024c110` (2): the global scale `fGpffff8070` is loaded one product earlier than retail (the shared load is scheduled into the divide slot).
`btlCamera.c` showed 128 COMPILE_ERROR in `merged433` (`btlTargetGetUnitIndex` redeclared `u32` vs the header's `u16`); `3f6b21acd` fixed it on `p3fes-complete`.

## Batch 5

| Address | Source | Bytes | Result |
|---|---|---|---|
| `0025AAD0` `FUN_0025aad0` | `sfl_cursor.c` | 2,096 | MATCH (was 7): `rwSqrt(&ease, g)` / `rwSqrt(&root, ..)`; the pi at +0x4a8 is `gPI2` (007caf38), found by `link_report --explain` |
| `0025DA30` `FUN_0025da30` | `br_item.c` | 4,880 | MATCH (was 5): the sqrt of 2 is `rwSqrt(&sqrtTwo, 2.0f)` (+ the uninitialised read of `$f22` in the else arms, cited in the declaration) |
| `00236390` `brPanel00236390` | `br_panel.c` | 9,704 | MATCH (was 7): wedge sqrts are `rwSqrt`; the function-level `sqrtTwo` stays libm `sqrtf` (retail `c1 0x604`, measured). The redundant `alpha = 1.0f;` arm is evidenced by retail's stub block (`b` at 0x002364a4) |
| `00329ED0` `effMiscMatrixToQuatVU` | `mdlEffect.c` | 584 | MATCH (was 5): `rwSqrt(&sqrtSum, sum); root = 2.0f * sqrtSum;` |
| `0039C440` `FUN_0039c440` | `mt_evtCustomEvent.c` | 2,336 | MATCH (was 4): `EvtCustomWorkCD60.resourceId` is `u16`; `FUN_003b91c0` takes its real `(resId, slot, anim, blend, loop, start, speed)` order (the file had the float first); literals are retail's `event/sys/agerupre.pak/.bmd` |
| `004344F0` `FUN_004344f0` | `y_misc.c` | 632 | pun cleanup: `DAT_007ce6e7` is `s8[4]` (a sized declaration keeps it gp-relative); MATCH kept. `FUN_004177e0` / `FUN_0041c140` demoted (no typed form of the word-copy / raw float bits) |

### New levers

- **Retail's square roots in game code are the RenderWare SDK macro** (`rwSqrt(&root, x)` = a `sqrt.s` asm operand pair, defined in `include/rw/rwplcore.h` after P4's sky2 header):
  symptom is `c1 0x..4` (sqrt.s) whose result register is exchanged with the neighbouring quotient/step (`$f3/$f4`, `$f7/$f8`) while every instruction matches; the libm
  `sqrtf` colours the other way round. Use it only where retail shows that exchange. Counter-evidence: `brPanel00236390`'s function-level `sqrtTwo` (a web live across the
  whole function) stays `sqrtf`.
- **Retail's argument evaluation order follows the callee's real parameter types**: an `s16` field passed to a `u16` parameter is a conversion node and is evaluated first;
  with a `u16` field it is a plain leaf and loads last (`FUN_0039c440`: s16 -> u16 0 edits). A wrong declared parameter order (float first) hides this.
- **`link_report --explain <file>` after every new MATCH**: `verify` masks relocation targets; a constant read through the wrong twin global (`gPI` vs `gPI2`, same value) is
  invisible to it. `literal_audit` likewise for strings.
- **Redundant-store arms**: `else if (c) { v = known; }` is folded to nothing but leaves retail's separate stub block (`beqz; nop; b`); cite the stub address.

### Batch 5 addendum

- `FUN_0024c110` (`bai_main.c`, 2,960 B) is MATCH: its `fGpffff8070` / `fGpffff82fc` were merged float-literal pool slots (1.2f, 0.2f), written as literals (the load position residual was the extern-vs-literal difference).
  `sfl_cursor.c` (`0.2f`, `0.4f`, `0.51f`, `-0.7f`, `1.4f`, `3.1415927f`) and `br_item.c` (`172.5f`) took the same change; `link_report --explain` is clean for all three.
- Check every `fGpffff....` / `DAT_007cXXXX` float extern against `rd.py` (retail bytes): a non-zero low half, a value shared by unrelated units, only `lwc1` readers = a literal.
- Open drafts after this batch: `FUN_00438010` (7), `bpTexApplyActions` (116), `FUN_0041c180` (2, banned form), `K_FldFilter_Main` (183), `bpTexUpdateNode` (20), `FUN_0038cc10` (214),
  `func_0010cdd0` (29), `func_001ee2e0` (16), `func_002e58a0` (36), `func_001b02c0` (17), `FUN_0036e2f0` (11), `FUN_0042ba50` (49; `opt_loop_invariants on` 23 but rotates the loop), `FUN_004339d0` (4).
  Asm-only left: `func_0024dc90`, `func_001f3270`, `func_001ae580`, `FUN_00398530`, `H_SfdPlay_UpdateTask`, `FUN_00373700`, `FUN_0039a8a0`, `FUN_003a0e90`, `func_001f4a00` (printf-heavy), `FUN_001d5220` (k_fldFilter; work struct already typed, `rwSqrt`-suspect `c1 0x84`).
