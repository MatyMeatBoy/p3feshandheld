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
| `FUN_0041f370` | `mc.c` | 57 | 1 | retail's `lb` of `ids[selected]` (s8 argument; the shared prototype cannot be s8) |
| `FUN_00420a20` | `mc.c` | 36 | 6 | four `lb` of the same kind, one `i = 0` placement |

`FUN_0040d5e0` now takes `(x, y, depth, ...)` (F.34).

## Floors re-checked

A scoped-pragma sweep (13 single knobs, about 70 pairs) on `campD8SetSprite`, `FUN_00422ce0`, `FUN_00423790`, `FUN_00421770`, `func_0010c5f0`, `func_001f1c90`, `FUN_003aea50`, `func_00185980`, `func_0017fd30`, `func_0017fe10`, `func_0010cdd0`, `FUN_00389b50`, `FUN_003bb620` and `FUN_0036e2f0` moved none of them.
- `FUN_00423790`: 24 spellings of the back-cell test and address (`work->cellBack[i]`, `*(work->cellBack + i)`, `work->cellFront[i + 6]`, `&`/pointer-arithmetic handles, with and without the call argument read through the handle) give 14 to 37; the 8-edit form stays. Retail forms `&cellBack[i]` fresh in the branch after testing through the shared `work + i*4` temporary; every typed spelling either shares the temporary or tests index-first.
- `FUN_00421770`: retail's `lhu` of `fileSize` for `RwCalloc` and `memcpy` needs a `(u16)` cast at each use (7 -> 3); not honest. The remaining one is the `daddu $a0` placement before the `gYScrCmdState` loads.
- `campD8SetSprite`: the alpha-loss product evaluates the factor before the `u8` conversion (8 spellings of the expression, all 8; two statements 13); the raster read forms `blob + 0x104` first (pointer local, table local, `*(base + i)`, `u32` index: all fold).
- `FUN_00422ce0`: `ra_want --search` still names one pair (`v33` above `v110`, `v95` below it); merging `targetY` into `limit`, a separate `cellY` local for the state-3 loop and a 300-step declaration climb leave 15.
