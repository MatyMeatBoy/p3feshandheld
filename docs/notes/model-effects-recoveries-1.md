# Model effects recoveries 1

the batch list assigns 101 functions in `src/Graphics/Model/mdlEffect.c`, including 81 assembly-only at the start. Recovered **7 of 101** so far. The per-function results below are from `tools/verify.py`, not the linked-image checksum.

| Address | Function | Status | Recovery |
|---|---|---|---|
| `003234f0` | `FUN_003234f0` | MATCH | Build a typed PTank block and access the private PTank extension via RenderWare's registered plugin offset. Use the SDK atomic creator and the exact constant UV pair (retail `0069be10`: `(0, 0), (1, 1)`). No pragma. |
| `00332b60` | `TrackUpdateSlots` | MATCH | Walk typed track samples, separate released vs inactive slots, and copy the VU0-modulated color to a real `RwRGBA` view. The two inactive cases share a reset: the direct OR has nd 211 and the active-first branch nd 199; the negated active condition retains both comparisons and the shared fall-through (nd 0). No pragma or jump. |
| `00345f00` | `WindCreateKindEntryAlt` | MATCH | `FUN_00345cf0` takes the actual parameter source pointer, as shown by the constructor's `memcpy`; passing the member directly preserves both retail field loads without an integer overlay. Both call sites verified. |
| `00348340` | `mdlEffectProjectBillboardQuad` | MATCH | Project into a typed screen-vertex array, keep clipping and UV extent checks, and use the real camera getter. Scoped loop invariants hoist channel conversions (nd 647 → 0). |
| `00337fd0` | `RingRebuildCircle` | MATCH | Rebuild typed geometry rows from the expanding/decelerating circle, using native VU0 transfers with compiler-owned registers. Stage the negative speed before the stop-time division and preserve the fused average-speed calculation with scoped propagation off (nd 517 → 0). |
| `00338ea0` | `RingRebuildCircleScaled` | MATCH | Center-filled variant of the same circle, with separately typed motion fields and a zero first vertex. The same staged deceleration and scoped propagation setting reproduce retail (nd 482 → 0). Both use the full-turn float at `007cae90` (`0x40c90fdb`). |
| `00322010` | `FUN_00322010` | MATCH | Load the effect archive and its 22 textures through `RwTextureRead`, publish both light tints, set the quaternion and identity matrices through SDK macros, and register the nine typed callbacks. No pragma. All 13 data references (two aligned initializers and 11 strings) passed the literal audit. |

## Measured residuals

| Address or family | Result |
|---|---|
| `00341f10` / `00345cf0` | Typed NONMATCHING, nd 5 / 5 edits each. Flash and wind vector-instance allocators copy the size-selected payload and initialize the VU transform in a real 0x50-byte record. Scoped propagation off preserves the address-first quad load. The four quad-address/data uses take `$v1` rather than `$v0`; the final payload load still uses the allocation-result register rather than its saved copy. The four updated wrappers preserve MATCH. |
| `0034c390` | Scratch nd 57 / 15 edits. Typed model, tint and tracks isolate the differences to VU color transfers and packed-color staging (`build/batch_model_draw.log`). |
| `003387c0` | Scratch nd 492 / 118 edits. Typed ring strip vertices and wrap-around; the compiler's loop-register allocation and address expression still differ (`build/batch_ring_strip_first.log`). |
| `00325e40` | Typed NONMATCHING, nd 2 / 2 edits: follow node and primitive layouts to the scalar/vector scale and position callbacks. The height input to the VU uses `$v1` rather than `$v0`. Scoped lifetime optimization separates the scalar and vector scale FPRs (nd 5 → 2); the adjacent scalar setter stays MATCH with the corrected slot signature. |
| `00325c10` | nd 2 / 2 edits: scoped scratch declaration, early-clobber and propagation/lifetime probes leave only the first FPU-to-VU transfer register (`build/batch_near_00325c10.log`). Compiler-generated transfer removes the required separation and changes the surrounding loop. |
| `0034d150` | nd 5 / 5 edits: vector input address and length transfer exchange `$v0`/`$v1`. Named length, pointer local, input constraint and split sqrt/result transfer do not change the pair (`build/batch_near_0034d150*.log`). |
| `0034f910` | nd 11 / 10 edits: true read/write color transfer input and scoped color/address lifetime leave the same packing and byte-mode branch registers; declaring a byte mode argument did not solve it (`build/batch_near_fix_0034f910*.log`). |
| `0034ac70` | Typed flagged rectangle configuration, shared color kernel operations and an explicit memory-output packed result reach nd 57 / 18 edits. The sampler result is not copied to `$v1` across the first unpack as retail does, and the normalization reload and address order remain different (`build/batch_flagged.log`). |
| `00329ed0` | Typed NONMATCHING: index the rotation rows/batches directly; nd 187 → 5 (5 edits). Plain staged roots, identity copies, and scoped optimization probes do not stop the compiler assigning different FPRs to the second square root and unity value. The caller's matrix-row typing is status-identical (`build/batch_pending_typed.log`). |
| `00326030` | Typed NONMATCHING: walk the real node and record types, use VU tint modulate, and pass the callback's third argument. nd 17 / 14 edits, remaining differences are the unpack transfer register and folded callback-table offset. Updated wrapper keeps MATCH (`build/batch_pending_typed.log`). |

Status-neutral prerequisite: registered `RpPTankAtomicCreate` at `00474210` with the SDK prototype. The vendor wrapper now returns the atomic and `bpe_main` passes an integer platform flag. Four vendor and three Yajima source files drop 14 unused declarations. All 1,686 affected rows preserve status (the vendor wrapper remains NONMATCHING at nd 71).

Status-neutral prerequisite for `00322010`: its nine task callbacks now have the `KwlnTaskUpdateFunc` signature and return `NULL`. `00324a90` calls its scalar scale slot as `void (u32, f32)`. Removed one unused, conflicting `00325e40` declaration from each of `btlEffect.c`, `btlEfficacy.c` and `btlSupport.c`. All 929 rows in the four affected units preserve status (825 MATCH, 104 NONMATCHING).

## Texture ABI

`003210a0` indexes the 22-entry texture array at `00957a20` and returns the single loaded `RwTexture *`. The array is named `gEffectTextures` with one declaration in `mdlEffect.h`. Of the 13 direct calls, two read `texture->raster`, eight assign a default texture, two set a material texture directly, and `0034bbc0` stores a reference-counted texture. Its kind 1 branch uses `003210c0` to create an owned texture; kind 4 borrows from the table. `0034bc80` only destroys owned textures. Both kinds use the same pointer field. `003210c0` consumes a TMX header and calls `RwTextureCreate` (retail `004d0e40`). The three touched units contain 701 functions; only `00322010` changed status (`build/batch-tex-after.json`).

## Gates

- Batch 1: `a21735361`, merged `p3fes-complete` at `7faab4064`. `build/batch-batch1.json`: 14,047 rows; 9,525 MATCH, 4,519 NONMATCHING, 2 STUB, and the existing CRI `FUN_00780a20` size mismatch (`verify.py` exits 1 for that pre-existing row). 7,336 first-party MATCH. Relative to `merged318.json`, the four batch recoveries above and 28 upstream functions were the only status changes, all to MATCH.
- Plausibility/callcast and unions: zero new findings. Name and prototype gates passed. Reloc: 29,937 resolved, 25 known skips, 0 mismatches. Literals: 2,375 distinct literals, zero mismatches. Def-use: zero conflicts. Both retail checksums OK, 8,650 functions linked from C, 26 unchanged link demotions.
- Batch 2: `350e8f7f9`, merged `p3fes-complete` at `aca59ea4d`. `build/batch-batch2.json`: 14,047 rows; 9,551 MATCH, 4,493 NONMATCHING, 2 STUB, same existing CRI size mismatch. 7,362 first-party MATCH. Both ring recoveries are the only batch status changes; the other 27 changes are upstream.
- Plausibility/callcast, union, name and prototype gates passed. `ninja reloc literals defuse` passed: 30,139 resolved calls (25 skips), 2,395 literal values, zero mismatches and zero call-shape conflicts. Both retail checksums OK, 8,676 functions linked from C, 26 unchanged link demotions.
- Callback and scale prerequisite: merged `p3fes-complete` at `43b6e5219`. `build/batch-batch3.json`: 14,047 rows; 9,560 MATCH, 4,484 NONMATCHING, 2 STUB, same existing CRI size mismatch. 7,371 first-party MATCH. No status changes in the four edited units; nine upstream promotions.
- Plausibility/callcast, union, name and prototype gates passed. `ninja reloc literals defuse` passed: 30,239 resolved calls (25 skips), 2,409 literal values, zero mismatches and zero call-shape conflicts. Both retail checksums OK, 8,685 functions linked from C, 26 unchanged link demotions.
- Typed constructor pair: merged `p3fes-complete` at `75e6d54f5`. `build/batch-ctor-merged.json`: 14,047 rows; 9,594 MATCH, 4,450 NONMATCHING, 2 STUB, same existing CRI size mismatch. 7,405 first-party MATCH. All 614 effect rows retained status; only two gained typed bodies.
- Plausibility/callcast, unions, names and prototypes passed. `ninja reloc literals defuse` passed: 30,834 resolved calls (25 skips), 2,493 literal values, zero mismatches and call-shape conflicts. Both checksums OK, 8,719 functions linked from C, 26 unchanged link demotions.
- Texture ABI and startup batch: merged `p3fes-complete` at `cf1ad51fe`. `build/batch-tex-batch.json`: 14,047 rows; 9,604 MATCH, 4,440 NONMATCHING, 2 STUB, same existing CRI size mismatch. 7,415 first-party MATCH. `00322010` is the only changed status in the three touched units; nine other promotions are upstream.
- Plausibility/callcast, unions, names and prototypes passed. `ninja reloc literals defuse` passed: 31,015 resolved calls (25 skips), 2,516 literal values, zero mismatches or call-shape conflicts. Both checksums OK, 8,729 functions linked from C, 26 unchanged link demotions.

## an earlier batch

the batch list starts at 94 remaining functions. Batches 1–6 recover **23 of 94** (543 MATCH / 71 NONMATCHING in `mdlEffect.c`).

| Address | Function | Status | Recovery |
|---|---|---|---|
| `00334390` | `FUN_00334390` | MATCH | Allocate the simple thunder bolt list, then write typed five-vertex prelight rows. Split packed RGB and alpha before the mesh loops. Declaring the row counter before the row cursor resolves the `$t1`/`$t2` exchange (nd 31 → 0); scoped loop invariants hoist the fade and alpha conversion setup (nd 665 → 0). |
| `00335540` | `FUN_00335540` | MATCH | Same prelight profile on the orbit geometry, with the 0x30-byte bolt stride and the owned-allocation header. Scope and counter order as above; loop invariants nd 657 → 0. |
| `00336920` | `FUN_00336920` | MATCH | Paired geometry enforces odd segment count and shares the odd row's fade with the next even row. Retail converts the unsigned fade-out row distance, unlike the signed historical draft (nd 447 → 0). Loop invariants nd 683 → 0. |

All three use the 24 indices at retail `0069bd20` (four quads, two triangles each). `ThunderPrelightRow` models the three directly packed words and the two mirrored `RwRGBA` copies, rather than a byte cursor over vertex data.

Status-neutral prerequisite `af04e430c`: use the canonical SDK `RwTextureDestroy` in `00322a20`, `00322f20`, `00323b90`, `00324510`, `00326e50`, `0034bc80`, and `0034e610`; type the texture list elements and distortion instance member as `RwTexture *`. Upload `0034e7c0` now assigns the typed constructor result. The stale local declaration is gone; all 614 verifier rows retained status (520 MATCH, 94 NONMATCHING).

### Batch 2

| Address | Function | Status | Recovery |
|---|---|---|---|
| `00325920` | `FUN_00325920` | MATCH | Clone the live effect tree using typed 0x90-byte roots, linked nodes, and the existing primitive record template. Stage allocator-slot, dispatch and link loads; scoped `opt_propagation off` gives nd 385 → 0. All five callers retained status. `5c60d707d` |
| `00356c70` | `FUN_00356c70` | MATCH | Restore selected living units to their grid pose at the final frame, or place them at the animated model joint with scale removed from the orientation. Use `joint.pos` and the canonical signed-halfword ID for `btlUnitAnimate` (`8136f9e45`), which resolves nd 8 → 0 without a pragma or alias. `003571c0` stays MATCH with the shared debug flag predicate. `3e1045dd8` |

Status-neutral prerequisite `063178ffe`: use the SDK `RpGeometryLock` and
`RpGeometryUnlock` declarations, and replace the shadow geometry/atomic types
with `RpGeometry` and `RpAtomic`. All 614 unit rows retain status and nd.

### Measurements still open

- `00324bd0`: nd 165 / 90 edits (1744 bytes). The typed scratch separates live root list links from file-relative node and primitive offsets; the live and binary phases still choose different saved registers and stage the same loads differently (`build/batch-24bd0-registers.log`). Left assembly-only.
- `00347d60`: nd 53 / 29 edits. Typed camera shake uses the retail threshold pair, the aligned translation vector and the SDK frame call. The frame size matches; the threshold copies interleave instead of preloading, and the two axis arrays generate different index lifetimes and FP/GPR assignments (`build/batch-shake.log`). Left assembly-only.
- `00325c10`: still nd 2 / 2 edits. Sharing the transfer local or splitting the FPU-to-GPR and GPR-to-VU blocks does not resolve the first transfer's register (`build/batch-25c10.log`). Left untouched.
- `00326280`: historical draft nd 4 / 4 edits, both post-aim VU transfer sequences choose `$v1` rather than retail `$v0`. Early clobber, address vs memory operands, float-to-GPR and height-load split, and scoped propagation/lifetimes all hold this floor or worsen it (`build/batch-26280{,b,c}.log`). Left assembly-only.
- `00329ed0`: retained nd 5 / 5 edits; rolling the real sum/root scalar, reordering declarations, and swapping zero/root comparison do not repair the unity and sqrt FPRs (`build/batch-29ed0-probe.log`). Left untouched.
- `00325500`: nd 132 / 23 edits. The typed tree update preserves the existing callback walk, but the root spills instead of using retail's `$s4` (`build/batch-25500-reg.log`). Left assembly-only.
- `0033a220`: nd 143 / 24 edits, 452 bytes in a 448-byte window. Typed flash tint and VU modulation reproduce the high-level draw, but the sampled color and scale pass through different registers and an extra scale reload; do not port this scratch to its siblings as exact (`build/batch-flash-tint.log`). Left assembly-only.
- `0034cc00`: nd 380 / 24 edits. The typed animated draw matches the instruction count; paired outputs and the material/geometry loops still choose different lifetimes (`build/batch-4cc00-finish.log`). Left assembly-only.
- `0034d3a0`: nd 56 / 46 edits. Typed palette blend has the retail channel operations but different FPR assignments and conversion scheduling (`build/batch-4d3a0-finish.log`). Left assembly-only.

### Batch 1 gates

- Merged `p3fes-complete` at `cbdf56e05`. `build/batch-batch1.json`: 14,047 rows; 9,616 MATCH, 4,428 NONMATCHING, 2 STUB and the existing CRI `FUN_00780a20` size mismatch (verify exit 1). 7,427 first-party MATCH. Relative to `batch-tex-batch.json`, the three batch promotions and nine upstream promotions are the only changes.
- Plausibility/callcast, unions, name and prototype gates passed. `ninja reloc literals defuse` passed: 31,160 resolved calls (25 known skips), 2,544 distinct literals, zero mismatches and call-shape conflicts. Both checksums OK, 8,741 functions linked from C, 26 unchanged link demotions.

### Batch 2 gates

- Merged `p3fes-complete` at `8136f9e45`. `build/batch-batch2.json`: 14,047 rows; 9,636 MATCH, 4,408 NONMATCHING, 2 STUB, and the existing CRI `FUN_00780a20` size mismatch (verify exit 1). 7,447 first-party MATCH. Compared with batch 1, the two batch recoveries and 18 upstream promotions are the only status changes.
- Plausibility/callcast, unions, name and prototype gates passed with no new findings. `ninja reloc literals defuse` passed: 31,339 resolved calls (25 known skips), 2,553 distinct literals, zero mismatches and call-shape conflicts. Both checksums OK, 8,761 functions linked from C, 26 unchanged link demotions.

### Batch 3

| Address | Function | Status | Recovery |
|---|---|---|---|
| `00332070` | `FUN_00332070` | MATCH | Allocate a typed emitter header and flexible sample array, followed by two runtime-sized parameter blobs and per-kind work. The descriptor columns at `0069C518` and `0069C51C` supply work and parameter lengths. Separate initialization and live views resolve the two-word residual with scoped propagation off. The callers retain status under the pointer prototype; both sample-array readers retain status with `EffTrackSample *`. `363da8edd`, `1fdf38f9d`, `4ffb57201` |
| `003398c0`, `0033a4d0`, `0033b1c0` | Rotating, radial, and evolving radial flash allocators | MATCH | Use the 0x18-, 0x1c-, and 0x2c-byte particle types from the matching simulation siblings. Each allocation contains a typed state and a flexible array of its particles; the state records the owner and SDK geometry pointer. Scoped propagation off gives nd 3 → 0 each. `b69bc01b1` |
| `0033bfa0`, `0033c0a0` | Directional flash construction and clone | MATCH | Use the six-field directional particle array and its owning state. Keep the fresh geometry/default texture path separate from geometry cloning; both set the actual period minimum and run the reset callback. Scoped propagation off gives nd 3/2 → 0. `64061d625` |

These recoveries supersede the flat-header alias floor in matching levers M.1. No chained assignments, fixed CPU registers, fake record strides or byte cursors over typed parts were needed.

### Batch 3 residuals

- `0034ac70`: nd 31 / 19 edits at 304 bytes. Typed flagged blur rectangle and packed VU tint match the phase and size, but the compiler retains the sampler return in `$v0`, reloads normalization and assigns the transfers differently (`build/batch-blur-flagged2.log`). Still assembly-only.
- `00325500`: nd 129 / 22 edits after expressing the end-of-frame flag clear independently of the loop's conditional bit. The root still spills instead of using `$s4` (`build/batch-25500-more.log`). Still assembly-only.

### Batch 3 gates

- Merged `p3fes-complete` at `1f33363e4`. `build/batch-batch3.json`: 14,047 rows; 9,659 MATCH, 4,385 NONMATCHING, 2 STUB, and the existing CRI `FUN_00780a20` size mismatch (verify exit 1). 7,470 first-party MATCH. Six batch and 17 upstream promotions are the only status changes.
- Plausibility/callcast, union and prototype gates passed. The two emitter descriptor names now have provenance in `config/name_sources.txt`; the rerun of the name gate passed. `ninja reloc literals defuse` passed: 31,667 resolved calls (25 skips), 2,616 distinct literals, zero mismatches or call-shape conflicts. Both checksums OK; 8,784 functions linked from C, 26 unchanged link demotions.

### Batch 4

| Address | Function | Status | Recovery |
|---|---|---|---|
| `00337a60` | `FUN_00337a60` | MATCH | Allocate the thunder header and variable-size parameter blob, reset the VU transforms, and call the create/setup columns at `0069C5D4`/`0069C5D0`. The three bolt constructors share the actual mutable parameter and opaque work-return ABI, preserving their MATCH status. Declaring the live instance before the index fixes the saved-register exchange (nd 10 → 0, no pragma). `21c19352e` |
| `0033cd20`, `0033ce10` | Textured directional construction and clone | MATCH | Model the six-field particle array and clone or build its RenderWare geometry, using the actual color/texture reset path. Both use scoped propagation to preserve the enclosing allocation and live state views (nd 2 → 0). `ccff3e6b7` |
| `0033da90`, `0033db80` | Centered strip construction and clone | MATCH | Same allocation pattern, with the actual 0x28-byte records for angular motion, length, radius, inclination, and width. Scoped propagation nd 2 → 0 both. `ccff3e6b7` |
| `0033e7f0` | `FUN_0033e7f0` | MATCH | Allocate typed 0x2c-byte box particles with separate base and tip widths, then build the five-vertex geometry rows. Scoped propagation nd 3 → 0. `fef15da91` |

Status-neutral `1fe1edabc`: `TnTaskUpdate` now calls the SDK `RpLightSetColor` for both light slots. Use the existing `RpLight *` getters, `RwRGBAReal` tints, and typed matrix and dirty flag. All 614 unit rows preserve status and nd.

### Batch 4 residuals

- `003393d0`: nd 24 / 8 edits. Real ring header and typed dispatch columns close the prologue and saved-register exchange; inline copy of the aligned scale still folds its address, and copies of the kind and payload pointers use different lifetimes (`build/batch-ring-factory-rerun.log`). Left assembly-only.
- `003542a0`: typed fade state and making the unit selector file-local in scratch recover the 0x20-byte frame. A 2100-byte candidate has 212 instruction edits; phase narrowing, blend hoisting, and byte-to-float scheduling still differ (`build/batch-unit-tint-finish.log`). Left assembly-only; the selector is unchanged.

### Batch 4 gates

- Merged `p3fes-complete` at `1f25cf024`. `build/batch-batch4-merged.json`: 14,047 rows; 9,685 MATCH, 4,359 NONMATCHING, 2 STUB, and the existing CRI `FUN_00780a20` size mismatch (verify exit 1). 7,496 first-party MATCH. Six batch and 20 upstream promotions are the only status changes.
- Plausibility/callcast, union, name and prototype gates passed. `ninja reloc literals defuse` passed: 32,034 resolved calls (25 known skips), 2,623 distinct literals, zero mismatches or call-shape conflicts. Both checksums OK; 8,810 functions linked from C and 26 unchanged link demotions. The build rerun (`build/batch-batch4-finish-*.log`) avoided a race with a transient scratch probe file; no source change was needed.

### Batch 5

| Address | Function | Status | Recovery |
|---|---|---|---|
| `0033f6a0`, `0033f780` | Aged-box construction and clone | MATCH | Use the actual 0x20-byte records for age, angular motion, length, evolving radius, inclination and width. Both preserve the enclosing allocation and live header views with scoped propagation off (nd 2 → 0). `3c433be3b` |
| `00340600`, `003406f0` | Extended strip construction and clone | MATCH | Reuse the centered strip's 0x28-byte particle type, while keeping the eight-vertex geometry and distinct reset callback for this variant. Scoped propagation nd 2 → 0 both. `3c433be3b` |
| `00351d20` | `FUN_00351d20` | MATCH | Allocate the same typed 8-byte particles as the random-row update and write six packed colors per prelight row. Both edge pairs clear alpha; the two centers retain RGBA. Scoped propagation fixes the two allocation-view edits (nd 3); common-subexpression optimization off preserves the separate RGB bit extractions (nd 19). `4817d6a4b` |

### Batch 5 residual

- `00324bd0`: nd 10 / 3 edits, down from nd 165 / 90. Separate file and live views, a stable source reference, descriptor calls at their typed index, and declaration order resolve both loops' saved registers. The remaining edits are the root/identifier argument setup order and operand order for one typed table index (`build/batch-loader-rotate.log`). Still assembly-only.

### Batch 5 gates

- Merged `p3fes-complete` at `75155577e`. `build/batch-batch5.json`: 14,047 rows; 9,691 MATCH, 4,353 NONMATCHING, 2 STUB and the existing CRI `FUN_00780a20` size mismatch (verify exit 1). 7,502 first-party MATCH. Five batch promotions and one upstream promotion are the only status changes.
- Plausibility/callcast, unions, names and prototypes passed. `ninja reloc literals defuse` passed: 32,060 resolved calls (25 skips), 2,624 distinct literals, zero mismatches or call-shape conflicts. Both checksums OK; 8,816 functions linked from C and 26 unchanged link demotions.

### Batch 6

| Address | Function | Status | Recovery |
|---|---|---|---|
| `00324bd0` | `FUN_00324bd0` | MATCH | Load either the linked source tree or the serialized root and 0xc0-byte node table. Use the relative fields when resolving file references, and compare primitive pointer identity when resolving live references. Temporarily expose a referenced source payload to the new primitive's constructor, clear that reference after the call, and link each typed child into the new root. The table-address staging removes one instruction edit; using the true pointer key in `mdlEffectFindNodeById` removes the last two argument-order edits (nd 8 → 0). The lookup and the three loader wrappers keep MATCH. `3f6afdb8f` |

### Batch 6 verification

- Merged `p3fes-complete` at `5b1513e06` in `d65257259`. `python tools/verify.py src/Graphics/Model/mdlEffect.c` (`build/batch-batch6-unit.json`): 543 MATCH / 71 NONMATCHING. `00324bd0` is the only status or normalized-diff change across 614 rows compared with Batch 5.
- The full gate run (`build/batch_batch6.sh`) was stopped at the notes after its verifier had compiled about one-third of the translation units (exit 143; no global report). Batch 6 still needs whole-tree verification and the other merge gates on the integration checkout. Batch 5 remains the last full batch gate run.

### Batch 6 residual

- `00325500`: nd 3 / 3 edits (`build/batch_update_gpr_best.c`, `build/batch-update-gpr.log`, `build/batch-update-restore.log`). Unreferenced `m` operands on the VU root loads gave the parameter a stack home at codegen entry (`build/batch-update-regalloc-base.log`). An address operand and memory clobber recover retail's saved root register; the final typed orientation restore still uses `$v1` instead of `$v0` in its address, load and store. Typed snapshots, local aggregate copy, and pragma variations tied the floor. Left assembly-only.

### Sonnet notes: remaining work

The original assignment is in the batch list in the main repository (also see `build/offlimits_batch.txt` there). The 71 remaining batch functions are NONMATCHING; prefer the assembly-only functions with matching typed siblings. `build/batch-lanescan.log` is the original ranked inventory. `build/batch_hist_*.c` are historical leads, not landable source; some use unions, raw accesses or pinned CPU registers. `build/batch_probe_common.py` supports full-TU scratch comparisons with relocation-masked scores; rebase any winning body onto current source and verify the actual unit. Do not copy the entire scratch TU. `m2c_decompile.py` could not run because m2c was unavailable. All values below are measured scratch floors, not promotions.

| Address | Scratch candidate in this worktree | nd / edits | Remaining issue |
|---|---|---|---|
| `00325c10` | `build/batch_25c10_best.c` | 2 / 2 | VU transfer GPR choice. |
| `00326280` | `build/batch_26280c_best.c` | 4 / 4 | VU transfer GPR choice; typed shape already matches. |
| `00329ed0` | `build/batch_29ed0b_best.c` | 5 / 5 | Unity and sqrt FPR allocation; no bound registers. |
| `00326030` | `build/batch_tree_color_best.c` | 16 / 13 | Staged typed dispatch fixes one edit; combined and separate unpack asm operand variants do not fix the two transfer GPRs. Compare `build/batch-tree-color-native.log`. |
| `003393d0` | `build/batch_ring_factory_final_best.c` | 24 / 8 | Kind load/copy, scale quad initialization, payload pointer. Review closely related `00337a60`. |
| `0034ac70` | `build/batch_blur_flagged2_best.c` | 31 / 19 | Exact size, flags and packed-credit path residual. Packed-local variant `build/batch-blur-flagged-packed.log` was worse (60 / 20). |
| `00347d60` | `build/batch_shake_best.c` | 53 / 29 | Axis stack layout, FPR allocation and offset addressing. Separate local arrays tested in `build/batch-shake-arrays.log` made size and allocation worse. |
| `0034d3a0` | `build/batch_4d3a0_finish_best.c` | 56 / 46 | Palette blend. |
| `0033a220` | `build/batch_flash_tint_best.c` | 143 / 24 | Flash tint, 452 bytes in a 448-byte window. |
| `0034cc00` | `build/batch_4cc00_finish_best.c` | 380 / 24 | Animated draw; sampled/packed color transfer and scheduling. |
| `00321360` | `build/batch_21360_best.c` | 1079 / 161 | Render queue; size and register flow. |
| `003542a0` | `build/batch_unit_tint_finish_best.c` | 1235 / 212 | Unit tint, 2,100 bytes in a 2,176-byte window. `build/batch_unit_tint_static_best.c` shows the static selector experiment; it recovered retail's frame but did not improve instruction edits overall. Do not change selector linkage without auditing external references including assembly. |

`RwTextureDestroy`, `RpGeometryLock`/`Unlock`, signed-halfword `btlUnitAnimate`, and `RpLightSetColor` are already canonical in this batch. The latest merged upstream `5b1513e06` also provides SDK `RpWorldAddCamera`/`RemoveCamera`/`AddLight`/`RemoveLight` and the shared battle affinity APIs. No outstanding prototype dependency for the tree loader. For future SDK cleanup, `RwFrameTransform` is already declared canonically in `include/rw/rwcore.h`; two `FUN_004cb7f0` calls remain in `mdlEffect.c` outside this batch. Keep any such migration independently verified and coordinate shared ABI edits with an earlier batch.

## an earlier batch

the batch list continued the batch from 71 remaining functions (63 assembly-only). `src/Graphics/Model/mdlEffect.c` went from 543 MATCH / 71 NONMATCHING to **585 MATCH / 29 NONMATCHING** of 614 rows (`tools/verify.py` per unit, `build/batch/unit_t5.json`): **42 of 71 recovered**, no previous MATCH lost. The colour-modulate callbacks are written under the user-approved fixed-register idiom rule: each named scratch GPR lives only in a noted macro or `static __inline` helper in `include/effect_vu0_internal.h` (`/* fixed-register idiom: <retail pattern, example address; measured floor> */`); no C body names a GPR, `$sp`, `$gp`, `$fp`, `$ra` or a stack offset. The helper that stores to a slot names its own local by symbol (`sw $2, packedSlot`) and carries the note on why `"=m"` is not used (it prints an extra `addiu $v1,$sp,N`). Every C-operand spelling of the unpack chain floors at nd 66-143 because retail's `daddu $v1,$v0,$zero` copy and its `$2`/`$3` use come from hand-written asm.

| Address | Function | Status | Recovery |
|---|---|---|---|
| `00324bd0` | `FUN_00324bd0` | MATCH (plausibility) | Already MATCH; made plausible without changing a byte. `FUN_00324b50` takes a typed `MdlEffectState *`; `FUN_00326200`/`FUN_00326240` take `const MdlEffectRoot *`; a `const u8 *blob` view carries the runtime-offset notes. The double `memset(node, ...)` (0xC0 then 0x90) is real retail. |
| `0033a220`, `0033af10`, `0033bbe0`, `0033c960`, `0033d6d0`, `0033e540`, `0033f2e0`, `00340100` | flash tint callbacks | MATCH | Typed `FlashParameters` headed by the shared `EffectTintKeys`; sampler, two colour unpacks (`EFFECT_VU_UNPACK_SCALED_V0`), multiply, `effectVuPackColorViaSlotV0`, then the typed row writers. |
| `00338360`, `00339200`, `00338ac0` | ring tint callbacks, `RingUpdateLineSegment` | MATCH | Same family with the `$3` scale transfer (`EFFECT_VU_UNPACK_SCALED_V0_SCALE_V1`, `effectVuPackColorViaSlotV1`); ring instance and source pointers are typed (`EffRingRandomBlock.sourceInstance` is `MdlEffectVectorInstance *`). |
| `00349870`, `00349af0`, `00349fd0`, `0034a370`, `0034a650`, `0034a9c0`, `0034ac70`, `0034ae30` | blur filter tint callbacks | MATCH | `BlurFilterConfiguration` is a typed block (tint keys, three scalar tracks, duration, screen-space flag, `BlurFilterParameters` at +0xC0). Declaration order puts `elapsed` before `duration`. |
| `00335180`, `00336630`, `003377f0` | thunder row writers | MATCH | `EffThunderList *list` local and a `while` loop; the scale is loaded as the first unpack's own operand (`EFFECT_VU_UNPACK_SCALED_V0_LOADING`). |
| `00343410`, `00344720`, `00345970` | wind tint callbacks | MATCH | Shared `static __inline windModulateParticleColor`; declaration order block, combined, entry, params, index, lifetime, count, instance. |
| `00341ba0`, `0034c390` | model-effect update and draw | MATCH | `MdlEffectInstance` carries a typed `MdlEffectModelParameters` block at +0x2C (tint, size track, duration, draw flags). The debug block uses the real strings at `0069c780` and `H_Dbprt_FmtAt`, gated by `iGpffff9d4c`. |
| `00326030` | model-tint callback | MATCH | Walks the typed node and record; `opt_propagation off`; the packed word is staged before the record load (`EFFECT_VU_UNPACK_SCALED_V0_SCALE_V1_LOADING`). |
| `00325e40`, `00325c10` | child scale and placement | MATCH | `EFFECT_VU_SET_Y10_V0` for the height batch; `MdlEffectState` position, rotation and offset are `EffectVuVector`. `00325c10` stores the offset with `sqc2 $vf10` into `root->state.offset` and declares matrix, origin, placement in that order. |
| `00325500`, `003252a0` | tree update and tree start | MATCH | `EFFECT_VU_COPY_QUAD_V0` for the orientation snapshot through an `EffectVuVector *`; `opt_propagation off`. `003252a0` keeps a deliberately unassigned `scale` local (retail saves `$f21` and reads it undefined) and a `payload` local. |
| `00326280` | offset resolver | MATCH | `EFFECT_VU_SET_Y10_WORD_V0` and `EFFECT_VU_LENGTH3_BITS_V0`; returns `u_long128` with the early-out value copy; `values[4]` keeps its fourth word unwritten. |
| `0034d150` | direction initialiser | MATCH | `EFFECT_VU_LENGTH3_V0`; a `length` local; the face index divides the entry offset by the 0x18 stride as retail does. |
| `00341f10`, `00345cf0`, `003393d0` | flash, wind and ring vector-instance allocators | MATCH | Real 0x50-byte `MdlEffectVectorInstance`. The raw allocation is kept in a separate `raw` local from the returned view; the scale quad copies through `EFFECT_VU_COPY_QUAD_V0` and the transform clears with a `sqc2 $vf0` asm with `"=m"(raw->position), "=m"(raw->rotation)`; `opt_propagation off`. `003393d0` also calls the type's create/destroy columns at `0069c650`, indexing with the unwidened `(u16)kind`. |
| `0034f910` | particle-stream colour draw | MATCH | `EFFECT_VU_UNPACK_BITS_V0`: the scale is the float's integer word loaded between the address and the first `lw` (the same slot as `fGpffff8218`, read as `DAT_007caf08`). |
| `003387c0` | ring strip rebuild | MATCH | `RingRandomParameters` fields `outer.duration`, `skipVertices` (+0xC4); `D_0069c4d0[0]`-style scratch batches; `bias = -6 * sizeof(RwV3d)` with a `const u8 *wrapBytes` cursor for the wrap vertex; `opt_loop_invariants on`. The prototype changes (`RingInstanceAdvance`, `UpdateIfActive` taking `MdlEffectVectorInstance *`) are in the same unit. |
| `0034d3a0` | palette blend callback | MATCH | New `MdlEffectPaletteParameters`; `EFFECT_VU_UNPACK_SCALED_V0_TO11`, `EFFECT_VU_UNPACK_BITS_V0_TO11`, `EFFECT_VU_BLEND_TAIL_V1` (both scale transfers in `$3`) and `vmove vf12, vf10` as a plain VU clobber asm. |
| `0034cc00` | model child transform propagation | MATCH | `MdlEffectSpriteInstance` is now typed through +0xA0: `f32 position[4]`, `f32 rotation[4]`, `EffectTintKeys tint` (+0x30), `MdlEffectScalarKeys size` (+0x64), `f32 animationSpeed`, `u8 **children`, `Model *model`. Scale local assigned before the three `vec` stores; the sampler result is a separate local from the unpack slot (retail's `daddu $v1,$v0,$zero`). |
| `00333970` | ribbon advance (`FUN_00333970`) | MATCH | The P4 twin `00494740` is `goto`/byte-cursor code; retyped as `RwV3d` rows (three vertices per 0x24-byte row) with `while` loops: the centre-history shift, the peeled head row, the tapered-row loop, the collapsed tail and the seven cap vertices. `EffTrackRibbons` is now `{EffectVuVector origin; MdlEffectMultipartGeometry *ribbon, *cap; u16 *counts;}` and the function takes it as its first parameter, with no cast at any call site or inside the body (see the geometry-block unification below). The cap geometry's `vertexCount` is read before its model chain. The last cap radius is the integer word `DAT_007cad94` and its asm template carries the load-use `nop`. Scoped `opt_loop_invariants on` (nd 62 -> 0). A local `set` pointer next to the `ribbons` parameter swaps `$s4`/`$s5` (nd 15); using the parameter directly is exact. |

### Measured residuals (29 left, `mdlEffect.c`)

- `00329ed0` (`effMiscMatrixToQuatVU`): typed NONMATCHING at nd 5 / 5 edits, unchanged from an earlier batch. The second square root and the unity constant take `$f1`/`$f3` where retail has `$f2`/`$f1`. Measured and ruled out (`build/batch_q4..q9.py`): `opt_common_subs`/`opt_propagation`/`opt_lifetimes` off (alone and combined: nd 391-549), `root = 2.0f * sqrtf(sum)` / staged / `*=` spellings (nd 5-6), the unity as `one` or a literal, typed row pointers `ri/rj/rk` plus element pointers (nd 44, the integer registers get worse), and the 24 declaration orders of `sum, root, identity, zero` (all nd 5). The P4 sibling's nd 0 needs byte-offset pointer arithmetic (`(u8 *)matrix + j * 16`) and nine single-use pointer temporaries; neither is landed.
- Open, no draft landed: `00321360`, `003275d0`, `0032a890`, `0032c340`, `0032ce10`, `0032eb40`, `0032f910`, `00330190`, `00330c40`, `00333420`, `003348b0`, `00335a70`, `003407e0`, `00342a90`, `00343d60`, `003450d0`, `003473b0`, `00347d60`, `0034dc00`, `0034eae0`, `003520a0`, `00352f70`, `003542a0`.

### Dead ends

- Compiler-allocated operands for the packed-colour unpack and the pack tail (every spelling: `"=r"`, `"+r"`, `"=&r"`, split asm, early clobber): nd 66-143, `$v1`/`$v0` swapped for the whole chain.
- `"=m"(slot)` for the pack tail: prints `addiu $v1,$sp,N` first, one instruction too many.
- Plain scale assignment before the unpack: puts `lwc1` ahead of the address (nd 6 on `00335180`); the `*_LOADING` macros take the source as the asm's own operand.
- `00341f10`/`00345cf0`: the `effect` view and the allocation result as one variable (nd 5, quad address and data in `$v1`); the `raw` split plus `opt_propagation off` is exact.
- Declaration-order sweep of the seven locals of `00329ed0` as all 5,040 permutations at once was killed for memory (every variant was a full copy of `mdlEffect.c` held in a dict). Rerun bounded: 24 permutations of four locals, scored one at a time, 47 MB RSS, no change (all nd 5).

### Gates (cumulative, `build/batch-b3.json`)

- at `4f990fe4d` (merged `p3fes-complete` earlier at `1ec6dcb72`). 14,047 rows: 9,786 MATCH, 4,258 NONMATCHING, 2 STUB, and the existing CRI `FUN_00780a20` size mismatch (`verify.py` exits 1 for that one row). 7,597 first-party MATCH. Compared with the previous batch report the only status changes are seven mdlEffect promotions to MATCH.
- `plausibility_audit --gate --callcast --unions`, name and prototype gates: 0 findings. `ninja reloc literals defuse`: 33,098 relocations resolved (25 skips), 0 mismatches; 2,665 distinct literals, 0 mismatches; 0 call-shape conflicts. `python configure.py && ninja`: both checksums OK. Link report: 8,911 functions from C, 26 unchanged demotions.

### Gates after `00333970` (`build/batch-b4.json`)

- Full gate chain on the committed tree: 14,047 rows, 9,787 MATCH, 4,257 NONMATCHING, 2 STUB, the existing CRI size mismatch (`verify.py` exit 1); 7,598 first-party MATCH. The only status change against the previous report is `00333970`. Plausibility/callcast/unions, names and prototypes: 0 findings. `ninja reloc literals defuse`: 33,100 relocations resolved (25 skips), 0 mismatches; 2,665 literals, 0 mismatches; 0 conflicts. Both checksums OK; link report 8,912 functions from C, 26 unchanged demotions.

### Typed NONMATCHING bodies on big functions (priority: code bytes)

| Address | Function | Bytes | Residual | Notes |
|---|---|---|---|---|
| `003282e0` | `FUN_003282e0` (type-7 particle billboards) | 4,208 | nd 20 / 4 edits | Ported from the P4 twin `00488d70` (similarity 0.979) with its typed locals kept: `EffParticleInstance`, `WaveSpawnEmitter`, `SpawnParticle`, `MdlEffectScreenVertex`, `RwV3dTransformPoint`, `RwRenderStateSet` and `RwIm2DRenderPrimitive` replace the P4 pointer tables and raw offsets; the colour unpack/pack use `EFFECT_VU_UNPACK_SCALED_V0(_LOADING)` and the slot-named pack asm. `FUN_00322fd0` now takes `MdlEffectFrameResult *` (status unchanged). `rwGlobals.device.zBufferNear/Far` are read directly (`RwIm2DGetFarScreenZ` is an external call here: nd 3084). The only difference is the order of the third `RwV3dTransformPoint` argument at both call sites (`camera + 0x20` is set before the two stack addresses; retail sets it last). Not changed by a camera local, an integer-typed accessor, `MdlEffectCamera` array decay, call-result temporaries, or scheduling, propagation and lifetime pragmas (`build/batch_b2.py`, `_b3.py`). The second path re-reads the particle age through a `const SpawnParticle *` view (nd 1309 without it); its preloaded float constants stay locals (literals: nd 3106; `opt_loop_invariants on`: nd 1523). |
| `0033f860` | `FlashAgedBoxEmitQuads` | 2,208 | nd 68 / 62 edits | Written from the asm in the idiom of the matched `FlashTexturedEmitDirectionalQuads` and `FlashBoxEmitQuads`, with the typed `FlashAgedBoxParticle` / `FlashAgedBoxState` / `FlashParameters`. New VU helpers `effectVuSetY10`, `effectVuSetZ10FromFloat` (`mfc1` transfer form) and `effectVuLoad12`. All 62 edits are FPR numbering (retail: acceleration f30, distance f29, angle f28, inclination f27, then fullTurn, unit, zero, half, byteScale in f26-f22, radius f21, cosine f20). Splitting the spawn and update temporaries, the Box and Textured declaration lists and 125 name assignments (`build/batch_c4.py`) do not change it. |
| `00346530` | `EffSpriteUpdate` (sprite quad update) | 3,024 | nd 481 (756 vs 756 instructions) | Written from the asm with m2c as a guide. `MdlEffectSpriteWork` is typed (position and rotation vectors, `packedColor`, `age`, `MdlEffectSpriteParameters` = tint keys, size keys with the repeat flag at +0x10, rotation track, duration, size scale, geometry flag) plus `MdlEffectSpriteQuad` for the 0x70-0x97 stack block (bounds, texture size, eight `u16` UVs); `tlp` (+0xCC) is the frame animation and `tracks` (+0xD0) the track player. `EffSpriteUpdate` takes `u8 *instance`; `mdlEffectEvalSubPose` takes `MdlEffectTrackOutput *`. The eight UV conversions are direct `(u16)` float casts: unlike `(u16)(u32)` mwcc does not fold them (micro-tests `build/batch_s5.py`; the Persona 4 twin of the glow update spells them this way), which took the function from 672/2005 to 756/481 with no pragma. Residual: float registers (rotation f25, retail f21; bounds f21-f24, retail f22-f25), saved integer registers for the vertex and UV pointers, the order of the zero bounds in the frame-animation branch. |
| `003505d0` | `FUN_003505d0` (glow quad update) | 3,200 | nd 1369 (805 vs 800 instructions) | The sprite update's sampling and quad rebuild in two dimensions (bounds are not divided by 16; UV corner order 2,3,0,1,6,7,4,5), then the four corners are projected through the main camera (`viewWindow`, near and far planes; `depth = (-65535 * near * far) / (-65535 * far + 31 * (far - near))`) and the block is drawn on layer 5. Ported from the Persona 4 twin `004b1ad0`. `MdlEffectGlowWork` replaces three views of the same instance (`MdlEffectGlowWork`, `MdlEffectScreenSprite`, `MdlEffectHelperInstance`); the creator, destroy, clone, copy-references, reset and increment callbacks and `FUN_00351250` use it. `MdlEffectQuadModel` gained its `frame`. Residual: saved integer and float register numbering, and five extra instructions in the frame-animation branch. |
| `00336e80` | `ThunderPairedUpdateStrip` | 2,416 | nd 784 (602 vs 602 instructions) | Ported from the P4 function of the same name (`effPolygonThunder.c`, found by name). `RwV3d` rows (five vertices a side, ten per loop pass) replace P4's byte offsets, the two quad copies use `EFFECT_VU_COPY_QUAD_V0`, and the unit-direction length and the dot product use two new fixed-register macros (`EFFECT_VU_LENGTH_NORMALIZE_V0`, `EFFECT_VU_DOT3_V0`; compiler-allocated bridges took `$v1`, nd 829). The retail frame compare is unsigned (`u32` locals), and the sine step is computed before the vector loads (a function-level `rise`, nd 821 -> 784). Residual: the stack-address registers of the row loop sit one register lower than retail and two branch distances differ by one. `effMiscAxisAngleVU` now takes `(f32 angle, const EffectVuVector *axis)` (project-approved; effMisc.c status identical), so `&up` is passed without a cast. Residual note direction: the left column of `fndiff` is ours, the right is retail, so ours sits one register lower. |

Bytes (updated after the emitter ports below: 51 functions MATCH, **46,832 bytes** (35,856 + Helix, Orbit, Bezier, Swirl: 10,976); typed NONMATCHING 19,680 bytes over seven bodies (the five earlier bodies, 15,056, plus Floor 2,032 and Bounded 2,592); 13 assembly-only functions remain; `mdlEffect.c` is 594 MATCH / 20 NONMATCHING): 42 mdlEffect functions MATCH, **23,456 bytes** (sum of the retail windows of the functions recovered since the batch started, excluding `00324bd0`, which was already MATCH); plus 15,056 bytes (`003282e0`, `0033f860`, `00346530`, `003505d0`, `00336e80`) as typed NONMATCHING bodies with measured residuals. The remaining 24 assembly-only or draft functions total 56,064 bytes (`003407e0` 5,056 is the largest).

### Gates after `003282e0` / `0033f860` (`build/batch-b5.json`, `p3fes-complete` merged at `740354790`)

- 14,047 rows, 9,814 MATCH, 4,230 NONMATCHING, 2 STUB, the existing CRI size mismatch (`verify.py` exit 1); 7,625 first-party MATCH. In `mdlEffect.c` the only status or nd changes against the previous report are the two bodies above (NONMATCHING with nd 20 / 68 instead of assembly-only); the other 38 changed rows are upstream. Plausibility/callcast/unions, names and prototypes: 0 findings. `ninja reloc literals defuse`: 33,505 relocations resolved (25 skips), 0 mismatches; 2,715 literals, 0 mismatches; 0 conflicts. Both checksums OK; link report 8,939 functions from C, 26 unchanged demotions.


### Geometry-block unification (status-identical prep, all 614 mdlEffect rows unchanged)

The track ribbon set was one handle viewed through `MdlEffectSlotTable`, `MdlEffectTintEffect`, `MdlEffectRibbonBlock` and `EffTrackRibbons`, and its two blocks through `EffGeometryBlock`, `MdlEffectQuadModel`, `MdlEffectMultipartRecords`, `MdlEffectMultipartGeometry`, `MdlEffectSpriteSet` and `MdlEffectMultipartClone`. All of those are gone. The real layouts:

- **`EffMultipartBlock`** (the old `MdlEffectMultipartClone`, completed from `FUN_00323c20`): `u16 kind` (5; bit 2 is the lock-flag the strip code clears and `Unlock` tests), `flags`, per-part `vertexCount` and `trianglesPerPart`, `frame`, `RpAtomic *atomic`, `partCount`, `indexCount`, `triangleCount`, `tint[4]`, and `RpMaterial **materials` (+0x28). It shares its first 0x1C bytes with `EffGeometryBlock`; the single-part block has an owner pointer where this one has the material array. `FUN_00323c20` and `FUN_00324160` return and take it; the three block helpers (`FUN_00324310` destroy, `FUN_003243f0` and `FUN_00324510` set texture) and the two matrix setters (`FUN_00324470`, `FUN_003244c0`) take it.
- **`EffTrackRibbons`** (`polygon_track_internal.h`): `EffectVuVector origin`, `ribbon` and `cap` blocks, `s16 *slots` (live row count per slot, -1 when free) and its `slotTable[]` storage at +0x1C. `EffTrackInstance.ribbons` has this type; `FUN_003330e0` returns it; `FUN_00333300`, `FUN_003338b0`, `mdlEffectSlotIsFree/Release/SetZero`, `mdlEffectCopyOriginAndLockGeometry`, `mdlEffectUnlockGeometryPair`, `FUN_003342c0`, `FUN_00333420` and `FUN_00333970` take it. `FUN_00333970` reads the live count as `(u16)*countSlot` (retail `lhu`) from the `s16` slot.
- **Material entries** are `RpMaterial`: `MdlEffectColorEntry` is gone, `gEffectTint(2)` and `FUN_00333300`'s colour are `EffMeshColor` (`.c[3]` for alpha), and the wind tint callbacks use an `EffMeshColor` local.
- **Wind chain**: `MdlEffectMultipartBlock.geometry` is an `EffMultipartBlock *`; `WindEffect.block` is the chain (the `WindBlock` view is gone), so the three create, three clone, three init, three reset, three destroy and three tint callbacks drop their `int` and `EffGeometryBlock` casts. `MdlEffectFlareInstance.geometry` and `MdlEffectBeamWork.model` are `EffMultipartBlock *`; `mdlEffectDestroyGridObject` and `FUN_00347170` follow.
- `MdlEffectSlotTable` (the delay object's two pointers) became `MdlEffectDelayedObject`.

Measured: `FUN_00323c20` needs `clone` declared before `frame` (nd 31 with it after); `FUN_003330e0` and the three reset callbacks keep their reload of the block each iteration (nd 166 / 81 without); the slot header is 0x1C bytes although `sizeof(EffTrackRibbons)` is 0x20 (the aligned origin), so the slots live in a flexible `slotTable[]` member.


### Thunder and wind strip updates ported from the P4 twins (`build/batch-b10.json`)

Five MATCH, **12,400 bytes**, all from the P4 function of the same name (found by name, ported in the typed `effectVu*` style with `RwV3d` rows in place of byte offsets, `goto` replaced by `if`/`else`):

| Address | Function | Size | Measured |
|---|---|---|---|
| `003348b0` | `ThunderBoltUpdateStrip` | 2,256 | `opt_loop_invariants on` takes nd 946 -> 12 (retail hoists the scratch-quad and vertex addresses out of the row loops); `effMiscAxisAngleVU` taking the angle first (retail sets `$f12` before `$a0`) and the next heading summed as running additions take 12 -> 0. The pooled pi (gp-0x7E98) is a `3.1415927f` literal, loaded twice because the phase step is computed after the first use (the extern spelling keeps it in a register: nd 946). |
| `00335a70` | `ThunderOrbitBoltUpdateStrip` | 3,008 | nd 0 on the first compile with loop invariants on. New `EFFECT_VU_SUB_LENGTH3_V0` (`vsub; vmul; vaddy; vaddz; vsqrt; vwaitq; cfc2.ni $2,$vi22; mtc1 $2`, bridge `$v0`, noted). `atanf` is the slope. |
| `00342a90` | `FunnelWindUpdateStrip` | 2,432 | nd 0 on the first compile, no pragma. New `MdlEffectFunnelParameters` and `MdlEffectFunnelParticle`; `WindEffect.config` is `void *`. The part's vertex count is read as `(s16)` (the field is `u16`; two matched functions read it unsigned). |
| `00343d60` | `FallingFunnelWindUpdateStrip` | 2,496 | `opt_loop_invariants on` takes nd 331 -> 75 (retail hoists the scratch address and twelve `lui` halves and spills one); summing the next radius before the swell term takes 75 -> 2; a variable of its own for the next radius takes 2 -> 0 (retail holds the two radii in different registers). New `MdlEffectFallingFunnelParameters` / `...Particle`. |
| `003450d0` | `SpiralWindUpdateStrip` | 2,208 | nd 0 on the first compile, no pragma. New `MdlEffectSpiralParameters` / `...Particle`. |

Shared changes: `effMiscAxisAngleVU(f32 angle, const EffectVuVector *axis)` and `effMiscAxisAngleMatrix(f32, const EffectVuVector *, RwMatrix *)` take the VU quad (project-approved; effMisc.c 14/14 MATCH before and after). `FUN_0052ea00` (the asin-style wrapper in `sf_tan.c`) is declared locally.

### Emitter updates ported from the P4 twins (`build/batch-b11.json`)

The emitter update functions sit at a constant offset from their P4 twins (P3 + 0x160AB0 = P4), so each P4 file `mdlEffect_inferred_<P4 address>.c` is the twin of the P3 function 0x160AB0 lower: Helix 0032c340 / 0048cdf0, Orbit 0032ce10 / 0048d8c0, Bezier 0032eb40 / 0048f5f0, Floor 0032f910 / 004903c0, Bounded 00330190 / 00490c40, Swirl 00330c40 / 004916f0, particle trail 0032a890 / 0048b340. All five ported so far share the skeleton of the matched `EffMotionEmitterUpdate` (preamble, `while` loop, trail clear, spawn and live branches) with `opt_propagation off` + `opt_loop_invariants on`.

| Address | Function | Size | Status |
|---|---|---|---|
| `0032c340` | `mdlEffectUpdateHelixEmitter` | 2,608 | MATCH |
| `0032ce10` | `mdlEffectUpdateOrbitEmitter` | 2,480 | MATCH |
| `0032eb40` | `EffBezierEmitterUpdate` | 3,440 | MATCH |
| `00330c40` | `mdlEffectUpdateSwirlEmitter` | 2,448 | MATCH |
| `0032f910` | `mdlEffectUpdateFloorEmitter` | 2,032 | NONMATCHING nd 36 |
| `00330190` | `mdlEffectUpdateBoundedEmitter` | 2,592 | NONMATCHING (47 edits, 649 vs 648 instructions: retail spills the hoisted sway constant and keeps the dot product in `$f28`; ours spills the dot product; nd 1457 because the extra instruction shifts the tail) |

What decided the matches, measured:

- **The declaration order of the integer locals is the saved-register order.** With the P4 order, `emitter` takes `$s4` and the parameters/state/particle pointers `$s1`..`$s3` (retail: `emitter` `$s1`, `parameters` `$s2`, `state` `$s3`, `particle` `$s4`), whatever the preamble statement order, the loop form (`while` or the P4 `goto` skeleton), typed or `u8 *` pointers, `const` or not. The matched `EffMotionEmitterUpdate` is insensitive to the same changes, so the sensitivity is in the loop body. A bounded random search over the declaration order of the 21-22 integer locals (`build/batch_shuf.py`, one compile at a time, 36-62 trials) found the exact order for Helix, Bezier and Swirl (Swirl after a single-move hill climb, `build/batch_hill.py`, 262 evaluations) and for Orbit once a stale global `#pragma opt_lifetimes on` / `opt_loop_invariants on` pair around the old stub was removed (Orbit sat at nd 11 under it, nd 0 without). The orders are not related by a simple rule (Helix: emitter declared 17th of 22; Bezier: 3rd of 21).
- The origin and orientation copies are `EFFECT_VU_COPY_QUAD_V0` into a pointer (`EffectVuVector *capture = &origin`), which forms the destination address in `$v1` as retail does (nd 1793 -> 54 on Helix); a plain struct assignment is a four-instruction `lq`/`sq` through `$v1`.
- Bezier: `effMiscAxisAngleVU(angle, axis)` (angle first) and new macros `EFFECT_VU_LENGTH3_STORE_V0` (the `vsqrt` length stored as raw bits from the bridge register) and `effectVuBlend10With11`. Floor: `EFFECT_VU_GET_Y10_V0` (`qmfc2.ni $2,$vf10; prot3w; mtc1`). Orbit: `EFFECT_VU_SUB_LENGTH3_V0` was added for the thunder orbit strip.
- New types: `MdlEffectBezierState`, `MdlEffectSwirlParameters`, `MdlEffectSwirlState`.
- Floor residual (nd 36 / 36 edits, 506 of 506 instructions): `particle` and `spawnBudget` take `$s0`/`$s4` where retail has `$s4`/`$s0`, and the trail-clear counters swap `$a1`/`$a3`; 100 shuffles and 486 single moves did not clear it.
- Bounded (`00330190`): ported with `EFFECT_VU_SUB_LENGTH3_V0`, `EFFECT_VU_DOT3_V0`, `effectVuScale12` and the global origin quad `D_00957a80`; `s64 preroll` as in the twin. `opt_lifetimes on` (the P4 setting) is worse here (78 edits vs 47). Not yet started: the particle trail `0032a890`.

### Single-part block family (status identical, all 614 rows)

`GeometryBlockDestroy`, `GeometryBlockGetTextureInfo` (now `EffTextureInfo *`), `GeometryBlockSetTextureFromHandle`, `GeometryBlockSetFrameMatrix`, `FUN_003238d0`, `GeometryCloneBlock` and `FUN_003234f0` take and return `EffGeometryBlock *`. `EffGeometryBlock.frame/atomic/material` are typed pointers (`RwFrame`, `RpAtomic`, `RpMaterial`); `MdlEffectQuadModel` and `EffectPTankBlock` are folded into it. The `geometry` fields of the sprite, glow, flash, ring, thunder, particle and emitter structs are `EffGeometryBlock *`, the flash clone source is a `FlashBlock *` (`MdlEffectFlashOwner`), and about 150 `(int)`, `(u8 *)`, `(u32)` and `(EffGeometryBlock *)` casts are gone. `FldBootChain_Start`, `FUN_003243d0` and `FUN_00321140` take the block as `void *` (the family shares no struct).

### Particle, distort, flare and trail functions ported from the P4 twins (`build/batch-b13.json`)

| Address | Function | Size | Status |
|---|---|---|---|
| `00333420` | `mdlEffectInterpolateRibbonColors` | 1,168 | MATCH (`opt_loop_invariants on` + `opt_pulloutconstants off`) |
| `0034dc00` | `ObjectParticleDraw` | 1,936 | MATCH (first compile nd 0, new `effectVuStoreBasis` / `effectVuLoadBasis` / `effectVuLoad31` helpers, `spawnVuTransformW10`, `ObjectParticleRecord`; the `RwMatrixRotate` shim macro is gone) |
| `003473b0` | `mdlEffectRenderFlares` | 2,304 | MATCH (decl order from a 150-trial shuffle, then a hand fix; `numerator` as its own statement flips the `mul.s` operand order) |
| `0034eae0` | `DistortParticleDrawSky` | 3,024 | NONMATCHING nd 238 / 58 edits, 754 of 754 instructions |
| `0032a890` | `mdlEffectUpdateParticleTrail` | 1,696 | NONMATCHING nd 1170 / 75 edits (420 vs 422 instructions) |
| `00347d60` | `mdlEffectUpdateShakeFrame` | 544 | NONMATCHING nd 372 / 37 edits |

What decided them, measured:

- **Flares:** the P4 body is the retail body once typed (opcode sequence identical on the first honest compile; only the register allocation differs). The 12 hoisted `lui` bases and the 12 reloads in the hidden-element branch come from `extern RwV3d D_00957a90` and four struct copies (`vertex[k] = D_00957a90`); three separate `f32` externs load once. `MdlEffectFlareInstance` now holds `EffectTintKeys tint` at +0x18 (the opacity keys' `resourceId.half[0]` is the draw-layer slot the old `scene` field named) and `MdlEffectFlareEntry`. Stack slots of the address-taken colour words follow declaration order (`color`, `sampledColor`, `baseColor`, `flareColor`, `entryColor`), so the block-scope declarations moved to function scope. The saved-register order came from `batch_shuf.py` (trial 100: 20 edits), the rest by hand.
- **Distort sky quad:** `FUN_0034f910` (its only caller, MATCH) now takes `DistortParticleInstance *`; `DistortParticleHeader` moved into `effect_instance_internal.h` and is the instance's first 0x5C bytes; `DistortParticleInstance.list` is a `WaveSpawnEmitter *`; `WaveSpawnParameters` names `alphaDivisor` (+0x50). Residuals: retail loads the alpha divisor chain before the alpha conversion (no spelling, temporary, pragma or pointer moved it), and retail reloads the size scale across the byte store of the alpha, which only a store through `((u8 *)&packed)[3]` reproduces (the cast is not landed; with it 48 edits remain, all the divisor order).
- **Particle trail:** see the Persona 4 twin at `0048b340`; retail keeps `1.0f` and the stride `trailWidth*32` in saved registers and loads the colour word before the alpha multiply; `opt_propagation off` and a shuffle search did not help (nd 1235 / 113 at best).
- **Shake frame:** retail keeps the byte offset `idx*4` in a third saved register and uses a 0x70 frame (ours 0x60).

Bytes: 56 functions MATCH, about 52,400 bytes recovered since the batch started (46,832 at b12 + 1,168 + 1,936 + 2,304); typed NONMATCHING bodies add `0034eae0` 3,024, `0032a890` 1,696 and `00347d60` 544 to the 19,680 earlier figure; six assembly-only functions remain (`00321360` 1,792, `003275d0` 3,344, `003407e0` 5,056, `00352f70` 2,544, `003520a0` 1,888, `003542a0` 2,176; 16,800 bytes). `mdlEffect.c` is 597 MATCH / 17 NONMATCHING of 614.

### P4 twins (P4 functions found by name and callees, not by instruction shape)

The structural sibling search missed these because the retail code differs by more than it shares. P4 checkout `build/DecompUpstream2/src`:

| P3 | Size | P4 function | File | Notes |
|---|---|---|---|---|
| `0032eb40` `EffBezierEmitterUpdate` | 3,440 | `EffBezierEmitterUpdate` (`0048f5f0`) | `Graphics/Model/mdlEffect_inferred_0048f5f0.c` | Needs `opt_propagation off` + `opt_loop_invariants on`; goto and raw-asm heavy, restructure before porting. P3 uses `fGpffff8168`-style gp slots, not P4's. |
| `00336e80` `ThunderPairedUpdateStrip` | 2,416 | `ThunderPairedUpdateStrip` | `Graphics/Effect/effPolygonThunder.c` (lines 1492-1909) | Already in the typed `effectVu*` helper style; P4 has two `effMiscBuildRotationVU`/`AxisAngleVU`/`CopyCameraOrigin` calls where P3 has one of each, so it is a related version, not a copy. |
| `003348b0` | 2,256 | `ThunderBoltUpdateStrip` | same file, line 188 | |
| `00335a70` | 3,008 | `ThunderOrbitBoltUpdateStrip` | same file, line 795 | |
| `00342a90` | 2,432 | `FunnelWindUpdateStrip` | `Graphics/Effect/effPolygonWind.c`, line 252 | |
| `00343d60` | 2,496 | `FallingFunnelWindUpdateStrip` | same file, line 862 | |
| `003450d0` | 2,208 | `SpiralWindUpdateStrip` | same file, line 1484 | |
| `0032a890` `mdlEffectUpdateParticleTrail` | 1,696 | `mdlEffectUpdateParticleTrail` | `mdlEffect_inferred_0048a980.c`, line 460 | same name |
| `0032c340`, `0032ce10`, `0032f910`, `00330190`, `00330c40` | 2,032-2,608 | the orbit, helix, floor, bounded and swirl emitters (`0048d8c0`, `0048cdf0`, `004903c0`, `00490c40`, `004916f0`) and the sway particle update (`00492100`) | `Graphics/Model/mdlEffect_inferred_<addr>.c` | pair by callee sets: both sides call `effMiscRandFloat`, `effMiscRand`, `sinf`/`cosf` and the VU axis-angle helper; the emitter kind numbering differs (P4 has one more kind between Motion and Cone). |
