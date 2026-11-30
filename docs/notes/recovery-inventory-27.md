# Recovery inventory 27

Levers are in `docs/matching-levers.md` F.32 to F.37.

## Recovered (verify.py `MATCH`)

| Function | File | Was | Fix |
|---|---|---|---|
| `FUN_0041eb50` | `mc.c` | 5 edits | `if (work->fadeAlpha)` (F.35) |
| `FUN_0041eca0` | `mc.c` | 2 edits | one `NmNode* edge` assigned head then tail, compared as `cursor == edge` (F.35) |
| `H_Chrdsp_UpdateWork` | `h_dbprt.c` | 157 edits | middle layer in an `if` that falls through to the top-layer test, `shiftY` (F.33), `alphaIndex > 5`, vertex/quad declaration order, scoped `opt_lifetimes on` + `opt_pulloutconstants off` (F.32); guard removed, file 28/28 |
| `FUN_0038cc10` | `mt_evtMisc.c` | 214 edits | `npc` arm pointer and `pitch`/`yaw` locals ahead of the matrix helper (F.36) |

## Improved, still `NONMATCHING`

| Function | File | Was | Now | Residual |
|---|---|---|---|---|
| `FUN_0041f370` | `mc.c` | 57 | 1 | retail's `lb` of `ids[selected]` (s8 argument; the shared prototype cannot be s8); MATCH later with `(s8)ids[i]` under the ruling |
| `FUN_00420a20` | `mc.c` | 36 | 6 | four `lb` of the same kind, one `i = 0` placement; MATCH later with `(s8)ids[i]` under the ruling |

`FUN_0040d5e0` now takes `(x, y, depth, ...)` (F.34).

## Floors re-checked

A scoped-pragma sweep (13 single knobs, about 70 pairs) on `campD8SetSprite`, `FUN_00422ce0`, `FUN_00423790`, `FUN_00421770`, `func_0010c5f0`, `func_001f1c90`, `FUN_003aea50`, `func_00185980`, `func_0017fd30`, `func_0017fe10`, `func_0010cdd0`, `FUN_00389b50`, `FUN_003bb620` and `FUN_0036e2f0` moved none of them.
- `FUN_00423790`: 24 spellings of the back-cell test and address (`work->cellBack[i]`, `*(work->cellBack + i)`, `work->cellFront[i + 6]`, `&`/pointer-arithmetic handles, with and without the call argument read through the handle) give 14 to 37; the 8-edit form stays. Retail forms `&cellBack[i]` fresh in the branch after testing through the shared `work + i*4` temporary; every typed spelling either shares the temporary or tests index-first.
- `FUN_00421770`: MATCH under the value-converting-cast ruling (see "Narrowing sweep" below); before it the two `(u16)` casts at the `RwCalloc` and `memcpy` uses were refused (7 -> 3) and the last edit was the `daddu $a0` placement before the `gYScrCmdState` loads.
- `campD8SetSprite`: the alpha-loss product evaluates the factor before the `u8` conversion (8 spellings of the expression, all 8; two statements 13); the raster read forms `blob + 0x104` first (pointer local, table local, `*(base + i)`, `u32` index: all fold).
- `FUN_00422ce0`: `ra_want --search` still names one pair (`v33` above `v110`, `v95` below it); merging `targetY` into `limit`, a separate `cellY` local for the state-3 loop and a 300-step declaration climb leave 15.

## Narrowing sweep (value-converting casts)

The ruling (AGENTS.md, CONTRIBUTING.md): a value-converting integer cast is not a steering cast when retail performs that conversion at that site. All 62 first-party `NONMATCHING` rows of the report were read against it (their diffs for `lb`/`lbu`/`lh`/`lhu`/`andi`/`dsll32`+`dsra32` words, their Residual notes and the batch notes for a refused `(u8)`/`(s8)`/`(u16)`/`(s16)` cast).

| Function | Before | After | Cast and the retail word at the site |
|---|---:|---:|---|
| `FUN_00421770` (`y_lmap.c`) | 7 | 0 MATCH | `(u16)work->scriptRequest->fileSize` for the `RwCalloc` size and the `memcpy` length: retail `lhu $a1,0x118($v0)` at 0x00421834 and `lhu $a2,0x118($v0)` at 0x00421864, while the stored `scriptSize` is a word (`lw`). `YScrCmdState.param` is `s8` (retail reads the six script parameters with `lb`, 0x00421aa0..0x00421ab4), which is a field type, not a cast; it closed the last edit. |

Cast tried and not landed (measured on the same tip):

- `FUN_003d6f80` (4): `(u32)personaId` of the `u16` local in the duplicate-id compare and the zero test, with the compare operands swapped, reaches 0 and reproduces retail's second `andi $v1,$s0,0xFFFF`; but the value of a `u16` is already its zero extension, so the cast converts nothing and the genuine narrowings (`u32`/`s32` local with `(u16)` at the compare and the zero test, 6-7) do not reach it. Left `NONMATCHING` for a ruling on the widening form.
- `FUN_00403970` (19): `(u16)packed` at `func_00171250`, at `func_00170760`, and at the `fclShopOwnsEnoughItems` call: 19, 20, 20, 62 (the structure around the item-count case differs, not only the narrowing).
- `FUN_004044c0` (7): `(s16)slot` at the table index and at the first call: 9.
- `fclCombineList003dd260` (32): `s32 alpha` with `(s16)`/`(u16)` at the zero test: 83-85.
- `campD8SetSprite` (8): retail narrows the alpha in place before the loss factor; `(u8)alpha` is an identity cast on a `u8` local and measured the same 8.
- Retail performs no narrowing at all in `K_FldShadow_CreateRenderTexTask` (bare `sh $s5,0xA($s3)`; ours adds `andi 0xFF`), so the ruling does not reach it.
- No narrowing is involved in the remaining rows: the diffs are register colouring, load order, `$gp` addressing or the stack frame.
