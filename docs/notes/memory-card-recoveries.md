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
- `FUN_00422ce0`: one exchange of the `work` and loop-counter registers carries most of the 164 edits (`ra_want` needs the structure closed first).
