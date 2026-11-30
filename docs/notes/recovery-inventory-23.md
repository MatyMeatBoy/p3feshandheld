# Recovery inventory 23

Targets in the order the task file gave them. Tools used throughout: `tools/fnalign.py --candidate` (0.7 s a probe), `tools/frameslots.py`, `build/batch-capture.py` + `build/batch-whatif.py` (GPR/FPR declaration-order search from a captured colouring), and a loose variant of `tools/ra_want.py` that tolerates a spill round and a one-instruction structural gap (kept in scratch).

## Recoveries

| Address | Source | Bytes | Result |
|---|---|---|---|
| `func_0019b2b0` | `k_spipe.c` | 2,616 | **MATCH** (was `INCLUDE_ASM`). Render-texture shadow task update (state 0 prepares by mode, state 1 draws, state 2 ends). Typed `FldShadowRenderTex` (`ring`, `boundsCenter`, `boundsRadius`), `RpIntersection` box/sphere, the ring shadow's 34-vertex fan geometry. |
| `opRoot00265030` | `op_root.c` | 2,812 | **MATCH** (was `INCLUDE_ASM`). Opening root state machine: 19 modes through a jump table, two menu lists with idle timers and pad reads. |
| `FUN_003c33c0` | `comuEventExec.c` | 2,752 | **MATCH** (was `INCLUDE_ASM`). Community event record step. |
| `FUN_003be2a0` | `mt_sceneFunc.c` | 1,592 | **MATCH** (was 22 edits). |
| `FUN_003bd280` | `mt_sceneFunc.c` | 1,512 | **MATCH** (was 2 edits). |
| `func_001abd20` | `k_fldFrame.c` | 2,592 | Typed NONMATCHING draft, 10 edits of 648 (was `INCLUDE_ASM`): frame, registers and FPRs match; one site left (below). |

MATCH bytes gained: 11,284 B; one typed draft of 2,592 B landed.

## Data ownership: one type per record

- **`ComuSasoiCandidate` is the community event record.** `FUN_003c33c0`'s record was described by four overlapping partial types (`ComuEventRecord` with `answers[]` at 0x20, `ComuEventState`/`ComuEventEntry`, `ComuScriptState`, `DatSocialLinkSnapshot`) and `DatSocialEventRecord`'s three 6-byte sub-records at +0x24/+0x2a/+0x30. They were all views of the 0x38-byte candidate (`prompts[4]` at 0x1e): the "answers" are `prompts[k]` (`eventId` u16 at +2, `arg`, `flag`) and the sub-records are `prompts[1..3]`. `DatSocialLinkBlock` keeps one at 0x1e4 and one at 0x248 (the old union of two views is gone). The four mirrors are deleted and every user follows (still MATCH).
- **RenderWare world-plugin structs**: `include/rw/rpworldTypes.h` is now the one declaration of `RpAtomic`/`RpGeometry`/`RpMorphTarget`/`RpTriangle`/`RpMaterial`/`RpIntersection` for the shadow units (the SDK headers in `include/rw/world/*.h` cannot be included: angle-bracket includes and an undefined `RWFORCEENUMSIZEINT`). Older unit-local mirrors remain in `mdlManager.c`, `k_clump.c`, `effect_mesh_internal.h`, `k_fldrcTwinTypes.h` and `k_fldFrame.c` (its `RpIntersection` holds `FldFrameLine`).

## Levers (all measured)

- **`switch` case order sets the compare chain.** The compares run in the reverse of the case *bodies'* source order: `case 0: ... case 1: ... case 2: ... case 3:` gives `3,2,1,0`; `case 4: case 3:` (stacked labels) gives `3` then `4`; `case 0: ... case 1: ... case 2: break; case 4: ... case 3:` gives `3,4,2,1,0`. A jump table (`sltiu` + `jr`) appears from five cases.
- **`beqz X; nop; b Y` with the body first is a one-case switch with a default** (`switch (x) { case 0: A; break; default: B; break; }`), not an `if`/`else` (`opRoot00265030` mode 0x11, `FUN_003c33c0` kind 7).
- **A `u8` local is re-masked at every compare**; a plain `s32 step = record->step;` loads with `lbu` and compares without `andi`.
- **Operand order of a call in a compare**: `func(link) > table[link]` evaluates the call first; `table[link] < func(link)` loads the table first.
- **A callee's return width shows in the caller**: no `dsll32/dsra32` after `jal` means the retail prototype returned a word (`func_0016e850` is `s16` in `g_data.h`, `s32` as retail's caller sees it), so a unit that includes the header needs its own declaration.
- **Timeout arms `break` out of the switch**: `if (idle < N) idle++; else { ...; break; }` followed by the rest of the arm gives retail's stub layout; nesting the rest inside the `if` does not.
- **A local shared by two switch arms drags the other arm's register**: `handled` in modes 9 and 0x11 of `opRoot00265030` needs a block-scoped variable per arm (one function-scope local lands in a saved register because mode 0x11 sets it before a call, and mode 9 follows).
- **`i <= N` where `i < N + 1` was written**: a table of 0x8f slots walked with `<= 0x8f` gives `slti $at,i,0x90`; `< 0x90` gives `slti $v1`. The retail off-by-one is the source (`FUN_003bd280`).
- **An inlined early-return helper puts the NULL assignment after the loop** (`return &x[i]` in the loop, `return NULL` at the end): retail never pre-sets the result (`FUN_003be2a0` kind 2). Reading the table at each use (no local) lands the hoisted load after `i = 0` under `opt_loop_invariants`.
- **`RwRGBA* color = &colors[k]; color[1].r = 0;`** forms the base-first `addu` (E.7); `colors[k + 1].r` is index-first.
- **`x + x` for a reflected coordinate**: `2.0f * z - p.z` emits `mul.s` with a constant, retail's is `add.s z,z`.
- **Block-scoped locals set the frame order**: later-declared locals sit lower, nested blocks allocate in source order, so a `RwV3d position` declared in the `case 3` block lands below the `case 4` block's locals. Objects of 16 bytes and more are 16-aligned; a 12-byte `RwV3d` is not (the `zero` vector after the collector sits at +0xB38).
- **`tools/batch-whatif.py` closes FPR colouring too** (`cls = 1`): `func_001abd20` went 60 -> 26 -> 10 through three single declaration-order moves of the `f32` locals (`sideDot`, `adjustX/Y/Z`), and a local `zero` (`zero = 0.0f; x == zero`) puts the value first in `c.eq.s`.
- **A shared inline loop pointer is `$s0` only with `opt_loop_invariants on`**; `opt_lifetimes on` splits the counter shared by the loops (`func_001abd20`: 234 -> 114 -> 60).
- **An unreferenced aggregate initialiser is a retail clear loop** (`RwV3d clearedOrigin = {0}`, 12 bytes cleared by a byte loop at 0x0019b948): evidence-backed, same as `FUN_00373700`.
- **A `u8*` local holding `(u8*)gComuTable.file` keeps `byte_offset` quiet** when the offset is a runtime value from the file's directory (`/* runtime-sized blobs: ... */`); the load per iteration is unchanged.

## Measured residuals

- **`func_001abd20`** (10 edits, one site): the contact loop reads `collector.distances[i]` twice, around a call. Retail forms the address afresh the second time (`sll; addu $sp; addiu 0xE0; lwc1 0x600`) while the first read and `flags[i]` share `$s0`; b210 shares one `&distances[i]` pointer between both reads (`addiu $s3,$s0,0x600`) and the front end already does at codegen entry. Measured: local pointers, a pointer to the collector, an inlined getter, `j = i`, `i` signed against `u32`, an `opt_common_subs off`/`opt_lifetimes`/`opt_dead_assignments` sweep. The `(u32)i` spellings break the sharing but fold the offset (`0x6E0`) and are steering casts. P4's twin matches it with two byte-cursor records (signed and unsigned scale chains); no plausible spelling found. The same shape is `FldFrame_SphereSweepWorld`'s residual.
- **`func_0019ab80`** (56 edits, k_spipe.c): 14 vregs recoloured; the param copies `raster` (`v33`) and `fadeWithDepth` (`v36`) swap `$s6`/`$s7`; `ra_want --search` finds one renumbering (`v245` above `v246`) and 11 mismatches remain; 200 declaration-order trials move nothing.
- **`FUN_003bb620`** (14 edits): `matrixCopy = matrix` is four `lq/sq` pairs (`RwMatrixCopy(&a, &b)` folds to the same); retail copies eight 8-byte halves. Measured: mwcc emits the 8-byte loop only when the copy's *source* is not a plain local (a pointer deref as in `func_003b7ac0`'s `local = *matrix`, an array element, a struct member); retail's destination is a plain local (`ld/sd` on its `.right`). Landing it would take a one-use alias pointer (rejected) or an invented container.
- **`func_002eba50`** (10 edits): formation `$s5`/second unit `$s6` exchange; the first-assignment numbering would need `second` assigned before the formation call.
- **`bppMain0020edf0`** (2 edits): `work->selectedId` is loaded before the `action->unit->id` chain in retail; every statement form was measured by earlier contributors (a one-use getter gives 0 but is a steering helper).
- **`FUN_003c5490`** (4 edits): retail jumps from the zero-timer test straight into the remove block (b210 never threads: a `goto` per loop is the form, needs an allowlist ruling), then loads `delayedNode->id` before `&ctx->list`.
- **`func_0010ec50`/`func_0010f6c0`** (155/159): the captured colouring (`build/batch-capture.py`) shows the offset temporaries (`recordIndex * 0x12`) kept in `$s6` where retail spills them, with `tail`, `anyDrawn`, `lastX` coloured first; `batch-whatif` over the 18 declared locals reaches `tail` -> `$fp` at best (target `$s6`).

## Gates (tip with the three MATCHes of batch 1 and `FUN_003c33c0`)

Full verify 14,047 rows; the only status changes against the previous full report are the targets. Reloc 0, literals 0 mismatches (2,848 functions), defuse 0, plausibility/callcast/unions/puns/launder/pragmas 0, protos_lint exit 0, name_audit clean, both checksums OK, link_report 26 demotions.


## Batch 4 (K_FldShadow_CreateRenderTexTask, FUN_003a05b0, FUN_003a0220, func_001f2080)

- **`func_001f2080`** (br_root.c, MATCH): the card task creator. `BrCardWork` now names the embedded sub-system work areas the creator initialises (`SflScriptWork` at 0xbf10, `SflResultWork` at 0x1fd60, `SflPselOverlayWork` at 0x29320, the `u32` work arrays of the ground, cursor, psel, count and persona systems, byte arrays for the camera and pose managers). The sub-system initialisers' stale `void*` externs in sfl_result.c, sfl_root.c, br_friend.c and brp_birth.c are gone; `sflCursor0025a110` and `func_00239170` have header prototypes.
- **`FUN_003a05b0`** (mt_evtMessage.c, MATCH): card-effect scene-effect placement. Levers: block-local variable order = reverse stack order; a one-case `switch` for the `beq; nop; b` layout (`kind == 3`, `kind == 6`); `u16* ids = work->resIds; &ids[kind]` (not `&work->resIds[kind]`) gives retail's index-first `addu`.
- **`FUN_003a0220`** (mt_evtMessage.c, 1 edit): the card draw task. Local aggregate initialisers (`RwRGBA c = {...}`, `RwV2d v = {640.0f, 448.0f}`) are `.sdata` template copies (`lwc1/swc1`, `ld/sd`) and execute at the declaration, so the declaration order *is* the instruction order (work, card, color first; the fade colour and sizes inside the `shown` block). A float constant that retail converts with `fptodp` at run time is a float local (`f32 cardWidth = 127.0f`), not a literal. Residual: the first `flipFrame[i]` address is `i * 4 + turn`, retail `turn + i * 4`.
- **`K_FldShadow_CreateRenderTexTask`** (k_shadow.c, 64 edits): `opt_loop_invariants on` hoists the marker loop's constants (1.0f, 4, 1) as retail does; a local for the camera and a local for the raster (`daddu` copies) matter; retail keeps the member addresses it reuses (`&shadow->mode`, `->texture`, `->raster`, `->camera`, `&camera->parent`) in registers, this body does not (one extra saved register, 0x90-byte frame). The camera setup's three failure tests share one destroy exit in retail; without a goto the chain tests the camera twice. `func_0019b2b0` returns the task update type (`void*`, `KWLNTASK_CONTINUE`/`STOP`).
- **Struct copy alignment**: a copy between two plain stack locals of a 16-byte-aligned type is `lq/sq`; with a pointer-deref, array-element or struct-member operand it is the 8-byte `lw/lw/sw/sw` loop (`mini` test, `RwMatrix m[2]; m[1] = m[0]`).
