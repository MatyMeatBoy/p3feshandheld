# Recovery inventory 24

branch a work branch (merged p3fes-complete 6e2b07508, already an ancestor). Base report: `python tools/verify.py --json build/verify.json`
-> 8,086 MATCH / 140 NONMATCHING / 1 SIZE_MISMATCH of 8,227 first-party; 14,047 rows.

## Candidate list (Residual says a banned form is needed)

Scan: `build/batch_scan.py` (every first-party NONMATCHING function; the comments around its marker are matched against
raw offset / byte offset / stride / pun / pointer arithmetic / u8* / flat / launder / "adds ... the other way round" / "base first" / "index first").
Most Residuals of the 140 are register colouring or load order (not an offset claim); the 5 largest of the rest are below.
Sizes are bytes, edits are `tools/fnalign.py` edit instructions (nd is the normalized diff of the verify report).

### Files I may edit

| rank | function | file | size | nd / edits | claim | first idea |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `btlUnit00286540` 0x00286540 | btlUnit.c | 3772 | 1 / 1 | the weapon loop (`unit->mdl->attachedWpns[i].wpnMdl`) adds scaled index and model pointer the other way round; array, pointer-arithmetic and local-pointer forms tried | an accessor and an element pointer both measure 4 (load moves behind the shift); needs another true shape of the weapon walk |
| 2 | `FUN_0016bee0` 0x0016bee0 | g_data.c | 156 | 2 / 3 | index-first `&groups[i]` and `&records[i]`; "only the `(uintptr_t)` spelling reproduces it" | u16 parameters (retail narrows with `andi` at use: the `& 0xffff` masks are the banned spelling of that) plus direct subscripts with no group/record locals: **0 edits** in the scratch probe |
| 3 | `FUN_0029ec00` 0x0029ec00 | btlMain.c | 76 | 47 / 4 | retail forms `table + 4` (addiu) and then adds the scaled index, loads at 0; "only a pointer into the byte table" | not yet looked at beyond the diff |

Not offset claims (listed so nobody re-reads them): `FUN_002d32b0`, `btlCameraFrameActionPersona`, `FUN_002a4c70` (btlCamera), `bppMain0020edf0`,
`FUN_00447f90` are register colouring or load order.

### Files with a live owner (finding only, not edited)

| function | file (owner) | size | nd | claim |
| --- | --- | --- | --- | --- |
| `func_002e58a0` | btlVoice.c (batch-1 queue) | 2176 | 1411 / 36 | `targetedActions[index]` address `addu idx4, base` here, `addu base, idx4` in retail |
| `func_002c0ac0` | btlEffect.c (batch-1 queue) | 864 | 526 / 2 | status words read as `(base + 0x1c) + offset`; "only the banned base-first integer sum" |
| `func_001d7d40` | k_encount.c (batch-1 queue) | 3172 | 2 / 1 | base-first `addu` of `K_FldUnit_Destroy(work->ec[ecIndex])` |
| `FUN_0036e2f0` | mt_evtMain.c (batch-1) | 924 | 357 / 11 | entry address `poll + i * 12` held in a register |
| `func_0031aad0`, `func_00318b90` | mdlManager.c (batch-1) | 1864, 372 | 16 / 4, 1 / 1 | entries pointer + narrowed index: scale before the load |
| `func_002ba0f0` | btlFormation.c (batch-1 queue) | 676 | 14 / 5 | `(type == 8) * 3` scaled to a byte offset before the model pointer load |
| `func_001abd20`, `FldFrame_SphereSweepWorld` | k_fldFrame.c (batch-1) | 2588, 692 | 475 / 10, 483 | `distances[i]` address formed at each use |
| `func_001d0e50` | k_unit.c (batch-1) | 828 | 222 | `&gFldUnitsPc[i]` re-formed for `charId` |

Many of these are the same two levers as the g_data finding: (1) the *parameter* is `u16` and the masks are the artefact; (2) a record pointer local
caches the address, retail re-derives it at each use (matching-levers E.7 / E.9).

## Results

| function | file | before | after | shape |
| --- | --- | --- | --- | --- |
| `FUN_0016bee0` | g_data.c | 3 edits | **MATCH** (339b57862) | `u16` parameters (the `& 0xffff` masks were the artefact) and direct subscripts `gCampDataBridge->groups[g].records[r]`, no group/record locals. One prototype pair in `include/Main/campDataBridge.h` (g_data.h and fclMisc.c include it; g_data.h cannot be included by the Fcl unity); `FUN_0016bf80` loses its masks the same way |
| `FUN_002b71e0` | btlFormation.c | 8 edits | **MATCH** (ab643d236) | `btlFormationEntryAt(u32 index)` accessor: the second `s16` narrowing is a different expression (unsigned) from the compare's, so `IRO_CommonSubs` no longer shares one temporary across `memset` (matching-levers F.15). The accessor is shared by `FUN_002b6f70`, the inline row search and `FUN_002b77c0` |
| `func_002ba0f0` | btlFormation.c | 5 edits (stride form) | 11 edits, honest typed body | `&unit->mdl->attachedWpns[type == 8]`; one real instruction (`addiu 0x3B8` first), ten branch-offset words. The 0-edit spelling `*(Model**)((s32)unit->mdl + 0x3B8 + offset)` is the banned raw form (project ruling: E.5a is not extended to a literal member offset) |
| `func_002c0ac0` | btlEffect.c | 2 edits | unchanged | Residual records the measured spellings; `*(u32*)((s32)gBtlSkillTable + 0x1c + skillOffset)` is 0 but raw |
| `FUN_0029ec00` | btlMain.c | 4 edits | unchanged | raw spellings measured 6 (retail computes the scaled index before it loads the global); typed 4 |
| `btlUnit00286540` | btlUnit.c | 1 edit | unchanged | element pointer and accessor 4, array/pointer-add forms 1 |

## Floors measured this session (no source change)

- `func_001d7d40` (k_encount.c, 1 edit): retail's destroy-line address is base first (`ecSlot`-style pointer value, then CSE'd for the store). Direct subscript is index first (the current 1 edit);
  `*ecSlot`, a reassigned `ecSlot`, an inner-block `removeSlot`, `destroySlot` all 22-86 (an extra saved register); E.7 / `&p[i]` / `*(p + i)` / `[0]` forms stay at 1.
- `func_002e58a0` (btlVoice.c, 36 edits): `irdump` shows one CSE temporary `@1516 = camera->action` assigned at two sites; retail loads `camera->action` into `$a0` and reloads it at the two arms
  (the same-type alias of the parameter, banned, is the only 1-edit form).
- `func_002f14a0` (btlVoice.c, 13 edits) and `func_002ba3a0` (btlFormation.c, 8 edits): `tools/ra_want.py --search` names the same single move in both (`count`/`counter` must be numbered just above the parameter copy); the
  local is single-definition, so it is a codegen temporary numbered at its creation and no declaration order or IR-level spelling changes that (`irdump` shows `count` alive as a named IR variable until the backend).
- `func_002ecc60` (btlVoice.c, 3 edits): retail loads `pair.first.z` into `$f2` before `pair.first.x`; local `firstX`/`firstZ` copies measure 3, writing y before x 7.
- `btlFormationUpdateStepPacket`: the empty then-arm floor is the project ruling.
- `func_001779a0` (g_data.c): pure caller-saved colouring of three nested loops plus two pointer temporaries (retail base `$a0`, row `$a2`, `i` `$t0`); `rareduce` cannot reproduce the unit's allocation of the hoisted base.

## Later in the session

| item | result |
| --- | --- |
| `func_001d7d40` (k_encount.c, 3,172 B) | **MATCH** (1dabe331f). `encounterEnemySlot(work, u32 index)` returns `&work->ec[index]`; used for the destroy argument and the store after the calls (one use alone: 86 edits, both: 0) and in place of the function's four element-pointer spellings. Registered `sEncountAxis = 0x00683b38` / `sEncountForward = 0x00683b48` (eb27a44ee): the local initialisers read from the image had no named address, so the link check demoted the function |
| `tools/infer_symbols.py` | bff82527e: the matched functions that load a pooled float (`lwc1 $fN, lit(gp)`) were silently dropped because the tool compared before `V.check_literal_relocs`; fixed, `size:` appended, `tests/test_infer_symbols.py`. Tree-wide: no other first-party name needs registering (the 8 skipped are the RenderWare per-unit statics) |
| stale Residuals | 611453bb4 removes four on MATCH functions (`FUN_002a3380`, `FUN_002a3820`, `func_002bb050`, `FUN_0029ec50`: "needs a raw byte offset form") |
| Camp data bridge family | `FUN_0016ba00`..`bdb0` cannot take `u16` parameters: y_misc.c's callers pass a `u32` and retail does not narrow, so a `(u16, u16)` prototype makes `FUN_00419790` / `FUN_004198f0` MISMATCH (measured). `FUN_0016bee0` / `FUN_0016bf80` stay `u16` (fclMisc's callers already narrow; evidence in 339b57862) |
| `bppMain0020edf0` | a getter at the one `selectedId` compare is 0 but one-off; at the three reads 4; an `IsSelectedUnit(work, action)` helper 9-12 |
| `FUN_002d32b0` (btlTarget.c, 29 edits) | `ra_want.py`: the address of `obstacle->corners[i]` (a CSE shadow) is coloured first, retail colours it last; a named `cornerNode` local passed to `FUN_002d2c10` (copy use) survives but changes the structure (683 instructions vs 687), 48-51 edits with declaration-order moves |
| `FUN_004044c0` (Fcl, parked) | `s16` / `u16` slot parameter: 9 / 8 edits (7 today); retail narrows at entry and forms `slot * 0x40` before the first call |
| `func_002eba50` | a `first` / `second` assignment before the formation call: 20-81 edits (the single-definition `formation` is numbered at its call) |

## Open list at the close of the batch (handed to other: btlVoice.c, btlFormation.c, btlEffect.c, k_encount.c)

| function | file | edits | what is measured |
| --- | --- | --- | --- |
| `func_002e58a0` | btlVoice.c | 36 | `irdump`: one CSE temporary `@1516 = camera->action` assigned at two sites; retail reloads `camera->action` at both arms and keeps it in `$a0`. Only a same-type alias of the parameter (banned) gets near: alias after the first block 36, alias from the top 12 (the 1-edit form in the Residual also changes the `targetedActions[index]` address); `btlActionTargetUnit(action, index)` accessor 36 |
| `func_002f2b90` | btlVoice.c | 32 | `ra_want.py`: the parameter copy `action` (v32) must be numbered above a packet local (v36) and v38 below it; `decl_order` 40 steps flat. Not tried with F.19 (merge the packet locals into one reused declared local under `opt_lifetimes on`) |
| `func_002eba50` | btlVoice.c | 10 | `first` / `second` / `formation` swap; `first` / `second` assigned before the formation call 20-81 edits; `decl_order` 40 steps flat |
| `func_002f14a0` | btlVoice.c | 13-14 | `ra_want`: the single-definition `count` is a backend temporary numbered after the index; one merged index under `opt_lifetimes on`: 14 (unchanged); `decl_order` 25 steps flat |
| `func_002ecc60` | btlVoice.c | 3 | retail loads `pair.first.z` into `$f2` before `.x`; `firstX`/`firstZ` locals 3, y-before-x 7 |
| `func_002c0070` | btlEffect.c | 20 | `decl_order` 250 steps flat; `irdump` shows `last` and `swapped` alive as named IR variables (`last = count - 1` single definition, `j < last`); the hoisted bound and flag as locals/inline measured without effect |
| `func_002c0ac0` | btlEffect.c | 2 | ruled: `*(u32*)((s32)gBtlSkillTable + 0x1c + skillOffset)` is 0 but raw (E.5a is not extended to a literal member offset) |
| `func_002ba3a0` | btlFormation.c | 8 | `ra_want`: `counter` (single definition) must be numbered just above the parameter copy; `decl_order` 40 steps flat. F.19 (a reused declared local) not tried |
| `btlFormationUpdateStepPacket` | btlFormation.c | 11 | project ruling (the empty then-arm placeholder is not used) |
| `func_002ba0f0` | btlFormation.c | 11 (1 real) | honest typed body; the 0-edit raw form is banned (ruling) |
| `FUN_0029ec00` | btlMain.c | 4 | raw spellings 6; typed 4 |
| `btlUnit00286540` | btlUnit.c | 1 | element pointer / accessor 4; array / pointer-add forms 1 |

Tools used: `python tools/irdump.py UNIT --func F --after IRO_CommonSubs|IRO_ExpressionPropagation`, `python tools/rareduce.py FILE FUNC --tag T [--pcode]` then `python tools/ra_want.py FILE FUNC T --search`, `python tools/decl_order.py FILE FUN_XXXXXXXX --steps N`, and `build/s35/probe.py FILE FUNC SPEC.json` (applies text replacements in place, runs fnalign, restores the file; spec = {name: [[old, new], ...]}).
