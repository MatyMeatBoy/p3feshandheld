# Memory card recoveries

`src/mc.c` (the memory-card window, `"mcProc"` / `"mcProcDraw"`, `facility/mc.pak`, the `MEMCARD_*`
log lines) and `src/Yajima/y_lmap.c` (the lmap menu and its screen-sprite helpers) were `INCLUDE_ASM` functions; every one now has typed C.

## Result

| File | MATCH | Typed NONMATCHING drafts |
|---|---|---|
| `mc.c` | 29 of 33 | `FUN_0041eca0` (2 edits), `FUN_0041eb50` (5), `FUN_00420a20` (36), `FUN_0041f370` (57) |
| `y_lmap.c` | 26 of 29 | `FUN_00423790` (8), `FUN_00421770` (7), `FUN_00422ce0` (164, register colouring) |

The first-party asm-only list is exhausted: what remains in `build/verify.json` with "assembly only" is vendor (RenderWare) and the libgcc
64-bit division routines `src/_divdi3.c` / `src/_moddi3.c` (ee-gcc `libgcc2.c`: `sd` register saves, DImode as word pairs), which `tools/verify.py`
now counts as third-party together with `src/lib/`.

## Levers (all measured, each reproduces retail at 0 edits unless noted)

- **One checked accessor per assert line.** Retail's `K_Assert("mc.c", 0x131/0x136/0x13b/0x140)` over the 29-row message table are four tiny
 `static inline` readers (labels, count, kind, flag), each expanded at every use: `rows = gMcMenuRows; count = gMcMenuRowCount; K_ASSERT(index < count, N);
 return rows[index].field;`. A u16 return of the packed word gives `lhu`, `>> 16` the `lw; sra`. (`FUN_00420520`, `FUN_00420fe0`.)
- **The pose-template macro idiom** (`FCL_BANK_APPLY_MOTION`): the 6 templates at 006B42C0 are a local `FclAnimationResultRecord presets[6] = {...}`
 with runtime `value` and `delay`; one block-scoped copy per use gives retail's six stack arrays (`FUN_00420520`).
- **`switch (status = f)`** compares the raw return in `$v0` while the logged copy lives in a saved register (`FUN_0041cea0`, `FUN_0041db20`,
 `FUN_0041d330`). Tests of a switch run in the reverse of the written order, and groups of empty cases are written last
 (retail tested `-9 -5 -4 -1`: source `case -1: case -4: case -5: case -9:`). A one-case `switch` with `case -2: case 3:` gives
 `beq; beq; b` where `if (a == 3 || a == -2)` gives `bne`.
- **`x > 88` gives `slti $at` where `x >= 89` gives `slti $v0`** (`FUN_0041ef40`); the `> 10` spelling is also what `FUN_00422ce0` wants.
- **A switch label list needs the labels retail's jump table has:** `case 7: case 8: ... case 11:` (empty) made a table where nine sparse
 labels compiled to a compare chain (`FUN_00422ce0`).
- **`#pragma dont_inline on` on the caller plus a macro** when retail expands a block (the backdrop sprite) in every state but calls the
 auto-inline candidate (`FUN_00421fe0`) from the same function. The candidate keeps `#pragma auto_inline on` at its own definition, so the
 earlier-defined caller (`FUN_004222d0`) expands it twice.
- **A static inline helper expanded at several sites** is retail's repeated block (`mcFindOpenNode`, `mcStepOperation`); it is not used where
 retail has a single expansion.
- **Early load of an address-taken size:** `f(3, &size); imageSize = size;` and then only `imageSize` (retail's single `lw` before the
 allocation; 12 edits without the copy).
- **Struct result + struct copy** (`YajimaVec2 result; ...; *position = result;`) for the `lwc1/lwc1/swc1/swc1` copy, and
 `RwIm2DVertex vertex[4]` for the boxfill update (`FUN_00422670` with `opt_loop_invariants on`, as `H_Cursor_UpdateTask`).
- **A prototype recovered from the call site.** `s8` parameters (`lb` at the call), a by-value `YajimaVec2` return, `FUN_0040ec20(x, y, depth, ...)`
 (depth after x and y: the `mtc1` schedule), `FUN_00179030(type, data, size)` (retail passes the size) and `FUN_003efef0` returning the
 tenth sprite pack file (`gMcSpritePackFile`).

## Floors

- `FUN_0041eca0`: the cursor tests `head == cursor` / `cursor == head` give either retail's load order or retail's `bne` operand order, never both.
- `FUN_0041eb50`: retail sign-extends the halfword fade alpha a second time before the `& 0xff` (no local, cast or helper reproduces it).
- `FUN_00421770`: retail reads `HCdvd::fileSize` as a halfword (`lhu`) for the allocation and the `memcpy` length and as a word for `scriptSize`.
- `FUN_00420a20`, `FUN_0041f370`: retail passes the id table to `FUN_003b2cb0` with `lb` (an `s8` argument); making the shared prototype `s8`
 regresses 95 other MATCH functions, so it is not the prototype for the other callers. Both also have colouring/CSE differences.
- `FUN_00423790`: the back cell's address is formed after the null test in retail, before it in every spelling tried.
- `FUN_00422ce0`: 15 edits left, all one state-6 register exchange (cell index/frame, selected y/own y); `ra_want` calls it a single vreg-order swap that no declaration or statement order reached.

## Second pass (near-miss drafts)

Levers that moved earlier drafts a long way, in order of payoff:

- **Look at the structural (register-masked) diff before the register diff.** `fnalign --dump` then a SequenceMatcher over the instructions with
  registers, offsets and displacements normalised shows the handful of real shape differences; the hundreds of "edits" around them are colouring
  that follows once the shape is closed (`FUN_00422ce0` 164 -> 15, `H_Chrdsp_UpdateWork` 602 -> 157).
- **`opt_loop_invariants on`** closes "retail forms the loop constants ahead of the loop" (`FUN_00422ce0` 164 -> 35 in one line).
- **An early `return` where the draft `break`s to a shared exit** (`FUN_00422ce0` 35 -> 26): retail's `daddu $v0,$zero,$zero; b epilogue` is a
  `return NULL` in the arm.
- **Declare the struct temporary once per loop that uses it** (`YajimaVec2 result` in each ease loop): retail's frame has a slot for each.
- **Positions first, then UVs** in every extension/quad block (`campD8SetSprite` 83 -> 13, `H_Chrdsp_UpdateWork` quads): interleaving each
  vertex's x, y, u, v makes the scheduler hold the UV loads across the corner stores.
- **Never hand-write a compiler lowering.** The `(x >> 1) | (x & 1)` unsigned-int-to-float diamond in `H_Chrdsp_UpdateWork` matched only by
  instruction count; the plain `(f32)work->color.r` is what mwcc turns into retail's `lbu; bltz; srl/andi/or; add.s`.
- **A switch that retail compiles to a jump table has an explicit `case` for every value, no `default`** (six-step alphaTimer: `default:` -> `case 5:`).
  A char-id chain that retail tests `bne`-by-`bne` is an `if`/`else if` chain, repeated tests included (`characterId == 9` twice).
- **`s16` loop counters change the register colouring** (the work pointer then lands in `$s0`): retail's `dsll32/dsra32` after each increment is the tell.
- **A `static inline` boolean predicate shared by every wrap loop** (`kwlnDegreesWithinHalfTurn`, Kernel/Kwln/kwln.h): retail's `xori` on
  `(f32)a > 180.0f` appears in `datCalendar` `func_001875f0` (both loops) and `campD8SetSprite`; a stored flag local was ruled out as boolean
  normalisation, the shared inline reproduces it (`func_001875f0` MATCH).

Floors found: `func_00185980` (retail reads `position.x` from its stack home at each of two sums, ours CSEs it into `$f20` under every pragma
and spelling), `func_0010c5f0` (one `b` where the do-while gives `bnez`: for/while/do and the case-3 tail spellings all give 1 or 13), `func_001f1c90`
(the stored zero is reloaded under `opt_common_subs off`; propagation on changes the loop instead), `FUN_003aea50` (the fifth halfword's two
temporaries colour opposite ways), `H_Chrdsp_UpdateWork` (retail adds a non-folded `0.0f` to the y of the main quads and the middle overlay,
`mtc1 $zero` hoisted ahead of the quad loop; a literal `+ 0.0f` is folded away by the compiler and only a dummy variable reproduces it), `FUN_0041f370`
(the location search is `for` with the fallback after the loop in retail; every one-site spelling is 49-77 edits).
