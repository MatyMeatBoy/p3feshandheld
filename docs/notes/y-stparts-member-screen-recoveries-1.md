# Y stparts member screen recoveries 1

Scope: the function plus two prototypes in `y_stparts.c` and one field type in `y_misc_internal.h`. Starting point (batch/batch/batch):
all 49 states typed, 4,088 edit instructions (nd ~33.7k, which is dominated by positional shift once the frame/instruction count differ).
Now: **1,122 edit instructions** (verified by compile; was 2,327 at milestone 2). Tools in `tools/arm_search/` (run from the repo root; `P3_SRC` defaults to
`src/Yajima/y_stparts.c`; scratch files go to `build/batch/`).

## Tools

- `arms.py ADDR FN CAND.c` per-arm table: arm (switch states) start/size in retail, edit instructions, hunks, `oursSizeDelta` (instructions ours has more/fewer
  than retail in that arm). Arm boundaries come from the retail jump table at `0x7BC480` (49 words). `nd` is useless here until the instruction count and frame
  agree, so this is the objective.
- `diff.py ADDR FN CAND.c LO HI` retail-left/ours-right differing rows inside a retail offset range; `hunks.py` the biggest hunks of a range;
  `calls.py` callee-sequence diff of a range (normalises `func_`/`FUN_`); `slots.py`/`cmp.py` the stack-slot map of retail vs ours (address-taken slots by code
  offset); `retail.py`/`ours.py` dump a decoded stream; `ex.py`/`land.py` extract/replace the function in `src/Yajima/y_stparts.c` (CRLF kept).
- `search.py BASE.c ITERS SEED JOBS OUT.c [STATE.json]` coordinate descent over **per-arm local declarations**: each arm keeps an ordered list of the
  function-scope helpers (`i k j alpha stepStart stepEnd count done cell sprite raster position visible last`) it redeclares as arm-local variables; a
  round mutates disjoint arm subsets in `JOBS` parallel compiles (use 2), merges, recompiles the merge and accepts only if the true total drops. ~15 s per compile.
  Streams state to `OUT.c.json`; nothing accumulates in memory.

## What the retail frame and colouring say (levers, all measured here)

1. **Struct-return temporaries sit at the bottom of the frame.** Retail's four lowest 8-byte slots (`0x110..0x128`) are anonymous temporaries of struct-returning
   calls (`work->cursorPos = FUN_00447f90(task, slot)` x3, `work->pos[i] = func_00423fe0(1, 0x280, ...)`), allocated after every named local. Both callees are
   `INCLUDE_ASM` stubs, so their prototypes now return `RwV2d`/`YajimaVec2` (the NON_MATCHING body of `FUN_00447f90` returns `position`; the one other caller in
   y_stparts.c uses the same form). Named out-parameter locals (what the arms had) land in code order in the named region instead.
2. **Block-scope locals get their own slots when their address is taken**: the 13 async-texture arms each have their own `u32 ready` (`0x1b8..0x1e8`, 4 bytes each),
   `fileSize` stays function-scope. A float out-parameter local that retail keeps as an 8-byte object is a `YajimaVec2` (`&baseV.x`), not an `f32` (retail frame
   0x1f0, ours 0x1e0: the missing 0x10 is the quad spill of case 35's `fade` plus case 44's 16-byte `point`/`label` pair).
3. **Register colouring is per-arm**: retail's `done` is `$s0` in every arm, `i` `$s2`, the cell pointer `$s1`, and in case 5 the two loops use different counters
   (`$s2` then `$s0`). With one function-scope `done`/`i`/`cell` each is a single vreg of degree ~2,700 (`ra_sim`: v34 `i` deg 2594, v41 `done` deg 2779) coloured by
   cost/degree, so `done` can never get `$s0`. Re-declaring the helpers in each arm (block scope, in the right order) gave 4,075 -> 2,648 edits in 12 minutes of search
   (arm 31: 607 -> 92, arm 33: 683 -> 37). The ordering is arm specific, so it is searched, not derived.
4. **`x++` / `x--` instead of `x = x + 1`**: retail forms the field address once for read-modify-write (`addiu $v1,$v0,0x7E ... sh $v0,0($v1)`); the long form recomputes it.
   67 replacements: 2,648 -> 2,388 and the arm sizes in instructions fell into line (arm 40 +3 -> 0).
5. A field's signedness shows as `lh` vs `lhu` (`YMapMemberWork.unk_256` is `s16`).
6. In arm 44 retail keeps the label origin as `point.x/point.y` in memory (`swc1 $f2,0x130($sp)` ... reloaded at every use); `labelX/labelY` as `f32` locals live in FPRs.
   Case 35 keeps its `f32` pair (different arm, different shape).
7. Block order matters to the alignment: case 35 retail evaluates `selected = entry[...].id - 1`, then the `cell 33` sprite block (depth 3.0, alpha 0, x, y), *then* the
   `for (i...) { if (i == selected) ... }` loop; the typed arm has the loop first and different cell indices (30/29). Those two misplaced blocks are 486 of the arm's 711 edits.

## Levers added after milestone 2 (2,327 -> 1,122)

8. **Chained slot stores**: `work->sprite[i] = sprite = campD8MakeSprite(...)` evaluates the left address first, so it is formed before the call and kept in a saved register
   (retail `addiu $s0,$v0,8 ... sw $v0,0($s0)`); the two-statement form (`sprite = ...; work->sprite[i] = sprite;`) forms it after. 11 sites (arm 5: 37 -> 19).
   For the 2-D slot arrays (`icon[r][i]`, `grid[i][j][k]`) retail takes the *whole* element address up front (`addiu $s2,$s0,0x4D8`), which a displacement-folding store
   does not give; an explicit `slot = &work->icon[2][i]; *slot = sprite = call(...)` does (arm 29: 66 -> 42, 8 instructions short -> 1).
9. **`cell` pointer vs direct `D_006B46D0[k].field`** is a per-site property (retail takes the pointer when the entry is used 2-3 times across a call or in a loop, direct
   otherwise); `tools/arm_search/sites.py` toggles the sites and accepts by total edits (2,600 -> 1,470 together with the case 35 fixes).
10. **One counter variable per loop**: a call-free loop whose counter is the shared `i` gets a saved register; retail's call-free loops use caller-saved registers
    (`$a0..$a2, $v1, $t..`), i.e. they have their own variable. `loopvars.py`/`loopsearch.py` rename call-free loops (1,374 -> 1,311); `loopsearch2.py` searches the counter
    name of every loop among `{i,j,k,m,n}` (nested loops must differ), accept by total (1,213 -> 1,123).
11. **Statement order inside an arm** is part of the typed source: case 35's `prevId` is read first (before the scroll update) in the L1/R1 handlers, `selected = ...id - 1` is
    loaded before the cell-33 block, and the cell-33 block used `unk_253`, not `slotCount` (2,327 -> 1,896 for case 35 alone).
12. Field signedness: `YSmapCfg.unk_ac/unk_af` are `s8` (`lb`), `YMapMemberWork.unk_256` is `s16` (`lh`).

Per-arm status after these: 5 (18), 26 (47, +2 insns), 27 (49, +4), 29 (39), 34 (120), 35 (114, -9), 37 (132), 39 (149), 40 (44), 41 (102, +3), 44 (237, -1); the other arms are exact in isolation.

## Per-arm status at milestone 2 (edit instructions, retail bytes; `oursSizeDelta` = ours - retail instructions)

| arm | bytes | edits | note |
|---|---|---|---|
| 5 | 328 | 37 | first loop slot pointer is `&work->sprite[i]` taken before the call (chained store `work->sprite[i] = sprite = campD8MakeSprite(...)` order) |
| 26, 27, 29 | 1192/852/1520 | 50/53/124 | small structural differences; 29 is 9 instructions short |
| 31, 32, 33 | 2276/2288/1604 | 59/60/24 | colours + frame offsets only (`mov.s $f13,$f12` scheduled before `daddu $a0,$s4` in two calls) |
| 34 | 3996 | 288 | +6 instructions |
| 35 | 5740 | 711 | source order differs (item 7); 19 instructions short; needs the retail walk |
| 37, 38, 39, 41, 42 | | 153/33/169/122/22 | colours, loop counters for call-free loops (retail uses `$a0`, ours `$s0`: separate counter per loop) |
| 40 | 2068 | 57 | register naming only (`i`/`done` exchanged) |
| 44 | 4476 | 297 | 4 instructions short; the `entry[i + scroll]` address is CSE'd into a saved register in ours, recomputed in retail |
| 36, 43, 46-48 | | 0 | exact |

## Next steps

- Rewrite case 35 from the retail asm (items 7 and the `fade` spill) - it also supplies the missing quad spill, i.e. frame parity.
- Per-loop counters (separate variables for call-free loops) and the same arm-local search for struct locals and arm-local pointer temps (extend `search.py`'s mutation set).
- Re-run `search.py` after every structural change (the colour order depends on it); 2 contributors, ~15 s/compile.
