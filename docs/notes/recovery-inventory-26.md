# Recovery inventory 26



## Recovered (verify.py `MATCH`, honest bodies)

| Address | Source | Bytes | Was | Fix |
|---|---|---|---|---|
| `mtMiscAppendEntry` | `mt_misc.c` | 64 | 1 edit, raw-offset Residual | `s32 count = table->count;` then `table->entries[count].field = ...` direct subscripts and `table->count = table->count + 1;` (the reload after the stores is retail's). The element pointer the old body used made the sum base-first (E.5), the direct subscript is scaled-first as retail. |
| `FUN_001FFC60`, `FUN_00204AF0` | `bcm_main.c` | 724, 232 | 4 edits each (an untagged `union { u32; s16 }` was the 0-edit spelling) | `BcmActionEntry.id` is `u16` (`include/Main/Battle/Cmd/bcm_main.h`). With a `u16` id and the `s16` parameter of `datSetAiTactic` both arguments are converting loads and come out id-first, as retail; with an `s16` id only the tactic needs a conversion and mwcc loads the converted argument first (the arguments are evaluated heaviest first). `FUN_00204760`/`FUN_00205000` call `func_00177790(action->id)` directly (the `s16` inline `bcmCharacterName` made them load through a temporary); the wrapper is gone, its four constant callers call `func_00177790(4/6)`. `actionId = (u16)action->id` lost its cast. |
| `FUN_00403800`, `FUN_00403830` | `fclShopMisc.c` | 48, 48 | `long` shift spelling (nd 10) | `availability->end.month` / `->end.day`, the `FclShopDateBits` bitfield members the header already had; mwcc emits the `lh; dsll32; dsra32` extraction itself and the `s32` return adds nothing. |
| `FUN_003f0d60` | `fclShopMisc.c` | 344 | `long amount/socialLink/selected`, `(s64)amount` (nd 23) | the real cause was `func_0016e2b0` being implicitly declared in the Fcl unity: a K&R call takes no argument conversion, which is why the `(s16)`/`(s64)` casts were needed. With `void func_0016e2b0(s16 socialLink, s32 amount);` (the signature the other four files declare) the locals are `s32`, the casts go and the function returns `amount`. |
| `FUN_0040b910` | `fclShopMisc.c` | 2,116 | 16 edits (`long closingSide = 1`, left from the u64 callee) | `if (locked == 1) { FUN_004072d0(owner, 11, 1); ...`: the literal needs no local once the callee takes `s32 side`. |

## Measured, not landed

- **`FUN_00173040` (`g_data.c`)**: two single-use element pointers (`&record->entryIds[i]`, `&record->entryValues[i]`) give 0 edits, ruled a steering temporary (project): the typed subscripts stay, 2 edits, the Residual records the pointer form.
- **`func_001a9500` (`k_fldFrame.c`)**: the task is read straight from the call result, `K_Field_Get->battleEffectTasks[work->values[0]]`, which is 0 edits for that expression (the call result is a physical `$v0` base, so the field sum is base-first, E.5 trace); a `field` local gives 1. The array shift loop is typed (`work->values[i - 1] = work->values[i]`, four arrays) and stays at 2 edits: the vreg base `work` makes the values/sounds/flags sum and the positions sum scaled-first where retail adds base-first. The flat `(u32 *)work + 4 + i` cursors are 0 edits and banned. 24 statement orders and per-array element pointers: 2 to 26.
- **`FUN_004064e0` (`fclShopMisc.c`)**: the retail `lh` of `reward->value.item.id` comes from an `s16` param on `FUN_003f1ba0`; `item.id` is `u16` and the call passes `(s16)`. Changing the param to `s16` costs `FUN_003f1ba0` its entry narrowing plus `FUN_003f25e0`/`FUN_003f2940` (3 functions, not the 25 an older note says) and does not close the function.
- **`func_002ba3a0` (`btlFormation.c`, 8 edits)**: `ra_want` says `v58` (the single-definition `counter`, a temporary numbered after the declared locals) must be coloured with the declared locals; every declaration order and type gives 8. Unchanged.
- **`H_Chrdsp_UpdateWork` (`h_dbprt.c`, 602 edits)**: not one register exchange. `rareduce` + `ra_sim`: the work pointer (`v32`, a parameter copy, lowest vreg) is pushed before the two hoisted `rwGlobals` slot temporaries (`v196`, `v202`) and takes `$s2`; retail needs it coloured first (`$s0`), so it would have to be a *later web* of the parameter. `ra_want` refuses (620 opcode shifts: the scheduler also moves the float stores). Unchanged.
- **`func_001779a0`, `func_0016ddd0`, `FUN_001729d0`**: unchanged floors (`gPcs[i + 2]`/`DatPc *` forms 19 to 25 edits against 21; the two `gGlobalWork` byte members need a second object at the member address).
- **`func_001f1c90` (`br_root.c`, 1 edit)**: retail `move $v0,$zero; ori $v0,$v0,1` for the `params[0] |= 1` the earlier stored zero feeds; a `setupFlags` local gives 4 to 5.
- **`FUN_003aea50` (`frTagTable.c`)**: the return is now `u32` (it was `u64`; `return 0`, no user, same 7 edits); the fifth decoded halfword inline in the call is 22.
- **`FUN_0029ea60` / `FUN_0029ec80` / `FUN_0029ec00`**, **`func_0017fd30` / `func_0017fe10`**, **`FUN_00141660`**, **`func_0010cdd0`**: the raw 0-edit spellings are flat cursors or `(u8 *)` sums (retail forms `table + 8` / `pcId * 0x30 - 0x60` as its own `addiu`/displacement); no typed form measured below the recorded counts.

## Levers (matching-levers F.30, F.31)

See the two new entries in `docs/matching-levers.md`.
