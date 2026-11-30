# Recovery inventory 05

Baseline: the baseline report, 222 assigned first-party functions. Counts below exclude other contributors' changes and mechanical prototype fixes.

## Verified recoveries

| Address | Source | Commit | Matching change |
| --- | --- | --- | --- |
| `003bc0e0` | `src/Scene/mt_sceneFunc.c` | `c0b92e2a1` | Convert the step to `f32`, then apply the retail step factor (`cd cc 4c 3d`). Scoped loop-invariant hoisting measured `nd 190 -> 0`. |
| `002831c0` | `src/Battle/btlUnit.c` | `6a9ed22f1` | Keep the logical animation ID full-width and compare against the signed halfword stored by the unit. Canonical shared ABI in `576ebdf4b`; 1,147 affected functions were status-identical for that ABI commit. |
| `003bea20` | `src/Scene/mt_sceneFunc.c` | `2e1308d17` | The caller passes a typed `ComuSasoiRequest` record, whose prompt records are four triples of halfwords at `0x1e`; return the low message-ID byte as a word. 406 affected functions verified. |
| `00192e70` | `src/Kernel/h_fileSetup.c` | `42b19353f` | Retail flag table, typed social stats and persona-edit work. |
| `00193020` | `src/Kernel/h_fileSetup.c` | `179622304` | Typed controller mode dispatch, actual callback ABI, shared release/clear, and RenderWare's allocator table. Owning unit reached 17/17 MATCH. |
| `003bb7a0` | `src/Scene/mt_sceneFunc.c` | `4c36549ee` | `MT_Scene_ApplyCameraResource` uses `ResrcType07`, typed RenderWare frame/matrix operations, axis snapshots and a word-sized `MT_Scene_GetShakeOffset(RwV2d*)`. Scoped propagation preserved XYZ load order (`nd 6 -> 0`). |
| `001b32f0` | `src/Kosaka/Field/k_fldrc.c` | `7b61f87c3` | Use typed clump integer user data (shared interface in `51ec170ad`) and the retail assertion/property strings. Scoped loop-invariant hoisting retained the common indexed entry (`nd 268 -> 0`). The documented shared exit remains exact: early return stops at `nd 2` (loads `$v0` instead of `$s6` and skips the shared return move); double break and flags scored 81 and 283. ABI commit alone preserved all 288 statuses. |
| `0018e5c0` | `src/h_permixefc.c` | `f9106b68b` | Copy the location label with `strcpy` and animate the typed initial, outgoing and incoming screen pairs. Retail prepares `$f12` after the eighth integer-register argument in all three calls. `b203727cb` moves depth after `tile` in the canonical transition API and all 84 calls, and makes the setter's task/text ABI explicit. Full verification preserved all 14,048 rows' status and normalized diff before the recovery. |
| `003bac40` | `src/Scene/mt_sceneFunc.c` | `2943d0270` | Use the canonical effect creation/reset/release wrappers, real char/NPC slot pointers and a shared delayed-release task. `aff2553bf` retypes the resource slots and moves the timer/callback interface (2,215 rows across 38 affected units unchanged in status and nd); `003bd1c0` now returns the typed cache pointer and remains MATCH. The cache path table at `006a3130` has 25 entries plus a null. No matching pragma is needed. |
| `001b2860` | `src/Kosaka/Field/k_fldrc.c` | `92b55b275` | Use typed resource/payload allocations (`0xa4c`/`0x124`), the signed area IDs used by clone `001b5380`, the retail character-class table, and the named CDVD archive sentinel. Scoped loop-invariant hoisting preserves the separator in the path scan (`nd 365 -> 0`). The layout-only `93e66ec4d` preserved statuses and nd across all 474 functions in the 11 dependent units. |
| `001b39e0` | `src/Kosaka/Field/k_fldrc.c` | `6b5a7a7ef` | Check both model and disc reads first, then initialize the typed model/effect records and release the temporary texture list. Use different paths for an `HCdvd` request and effect bytes already loaded from an archive. Scoped loop-invariant hoisting keeps the indexed record across calls (`nd 444 -> 0`). Shared model and scene-list interfaces in `971d3ed02` preserved status and nd across all 2,950 functions in 42 dependent units. |

The existing MATCH resolver `00283510` also got its real forwarded `(BtlUnit*, s32)` ABI in `0bc40feb4`; 2,336 functions across 23 users retained their status. No match claimed for this mechanical change. The remaining adjacent `00282d40` call spelling in `00357550` is deferred in `docs/recovery_playbook.md` (`d1688a55d`): the shared spelling measured `nd 11` because the retail call prepares mode/unit before ID.

## Closest measured misses (no MATCH or source change)

- `00239170` — flattened typed halfword indices improved `nd 172 -> 16`. The first indexed address plus the next glyph are held in opposite registers; staging adjacent/diagonal values and trying typed pointers, scopes, accesses and loop forms did not remove the residual.
- `0023ca10` — cached typed strip base `nd 90 -> 19`, exact size. Retail keeps `work + strip stride` across the call, then folds the strip offset into both stores. C either saves the shifted index and re-adds it or keeps the typed `strip` pointer with its displacement already included. `0023cda0` has the same strip-loop shape.
- `0025b690` — declaration/scope sweep `nd 25 -> 19`; width/height and opacity register allocation remains different.
- `001f1c90` — corrected root/panel layouts, arm-local typed pointers and cached flags improved `nd 158 -> 38`.
- `003bdbd0` — `nd 41` after 216 argument staging/pragma trials. `FUN_00171960(s32, s32)` must keep its actual prototype; the signed halfword argument is loaded directly to `$a1` instead of via `$v0`.
- `00283a70` — original width/pragma sweep `nd 78 -> 74`; explicit resolver plus later table experiments did not beat the floor. The other inlined resolvers also vary in result normalization and the join layout.
- `003bc940` — scene shake `nd 307` in the 688-byte window; a `nd 290` spelling was eight bytes too large.
- `001b5380` — isolated clone draft reached `nd 0` without pragmas after the resource-layout work. Not landed: `0034fd50` returns an effect object (retail stores `$v0` at `001b558c`) but its owner still declares `void`. The draft also needs the canonical `RpClumpClone` at `00491cc0`. Scratch candidate: `build/an earlier batch-fld-clone-base-direct-base-.c`.
- `001b4e00` — using typed `RwFrame`/`RwMatrix`/vector operations gave `nd 295` (8 bytes short of retail); direct indexed model records reached `nd 278` but overflowed the window. Both were scratch probes.
- `002d4040` / `002d3e00` — residual is argument preparation order at `002d2340`; no narrower ABI spelling measured exact.
- `00202830` — restored the real `FUN_003083f0(DatUnit*, u32)` in scratch, then staged the typed command row and data-unit pointer with propagation off. The remaining `nd 3` is two `addu` operand swaps; typed spelling and index-first probes did not improve it. The caller family still needs ABI unification before landing; treating the `DatUnit*` as an integer is not a solution.

The `mdlEffect.c` call `FUN_001a14c0(initialized)` is deferred: `func_001a13b0` writes a list head to this holder, but the local `FUN_004d0dc0` declaration types its callback context as `int*`. Retail forwards the `$a2` context unchanged to the callback at `004d0e00`. Retyping the holder requires fixing that iterator's shared ABI first.

## Gates

Batch 5 (`build/an earlier batch-g5.json`, `build/an earlier batch-g5.log`): `tools/verify.py` 9,302 MATCH (7,113 first-party), 4,743 NONMATCHING, 2 STUB, and the unchanged vendor timer `SIZE_MISMATCH` at `00780a20` (exit 1). No regressions against `merged273.json`; gains outside the table are upstream work. Plausibility, name, relocation, literal and def-use gates exited 0; `ninja reloc literals defuse` exited 0. `python configure.py && ninja` reproduced both SHA-1s (`9203646d9aa48ff24eb4ba4b328b02df468a9483`, `3929cd7c02be944f25ec6b924e5f1eab9bc5e9cb`); 26 unchanged link demotions.

Batch 6 (`build/an earlier batch-g6.json`, `build/an earlier batch-g6.log`): 9,303 MATCH (7,114 first-party), 4,742 NONMATCHING, 2 STUB, one unchanged vendor `SIZE_MISMATCH`. `001b2860` was the only addition over batch 5. All audit gates and both checksums passed; 26 unchanged link demotions.

Batch 7 (`build/an earlier batch-g7.json`, `build/an earlier batch-g7.log`): `tools/verify.py` reports 9,310 MATCH (7,121 first-party), 4,735 NONMATCHING, 2 STUB, and the same vendor size mismatch. All 11 batch recoveries pass, with no baseline status regressions. Plausibility, names, relocation, literals, def-use, both checksums, and the corresponding Ninja gates passed; 26 unchanged link demotions. The new prototype ratchet run at this checkout reported one upstream undeclared `printf` in `src/Script/scrComuCommand.c`; no batch edit contributed an undeclared call. The status-neutral fix is `d9ecc1575` on a work branch.
