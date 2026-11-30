# Nexus recoveries 1

started from green `2b65b6d2f`. The Nexus contributor's unfinished draft
(<worktree>) of `func_00311730` was the start point; the rw vendor files it touched stay
status-identical.

## func_00311730 (mdlManager.c, 5,440 B): typed body, NONMATCHING at 5 edit instructions

`RpHAnimHierarchyUpdateMatrices` with the look-at controller of node `MDL_HANIM_NODE_ID_LOOKAT` (0x1389) spliced in: aim at
`lookAt->targetPos` inside the pitch/yaw limits, then slerp `lookAt->rot` toward it. Typed end to end from the SDK:
`RpHAnimKeyFrameToMatrixMacro` / `RtQuatUnitConvertToMatrix` (new SDK macros in `rphanim.h` / `rtquat.h`), `rtANIMGETINTERPFRAME`,
`RpHAnimHierarchyFlag`, `rpHANIMPUSH/POPPARENTMATRIX`, `RtQuatSlerpCache` (`func_004be310` creator), `RwFrameDirty` (SDK name registered
at `004cae30`, rwcore.c status-identical), `atan2f` (`0052ea18`, registered), `RwFrameGetParent`. The key frame cursor is a `void*` stepped
by the runtime stride (`/* runtime-sized blobs */`). counted it MATCH on the one-off `RwMatrixAligned` typedef; that typedef is
removed and the function is `NONMATCHING` again (guarded body, Residual note).

### Residual and why the global fix is wrong

Only the spill slot of the matrix parameter differs: `sw $a3, 0x118($sp)` against retail's `0x110` (five instructions: the store, four
reloads). Measured with a gdb trace of the compiler: frame objects are bump-allocated by `0x4b0060`
(`cur = ((cur + size) + align - 1) & ~(align - 1)`), spill homes by `0x55deb0` in ascending vreg order after the locals; retail's `$a3`
home is a size-4, align-16 object, which is what a pointer parameter whose pointee typedef carries `aligned(16)` gets (the SDK's
`typedef struct RwMatrixTag RWALIGN(RwMatrix, rwMATRIXALIGNMENT)`): `typedef RwMatrix X __attribute__((aligned(16)))` on the parameter
gives `0x110` and nd 0. Not alignment of the parameter by other means: `u64` lands at `0x110` but spills with `sd`; arrays, `const`,
attributes on the declarator, pointer typedefs with the attribute and by-value structs do nothing or change the code.

Aligning `RwMatrix` itself in `include/rw/rwplcore.h` (SDK form: struct tag plus aligned typedef; `k_sceneDraw.h` also needs its duplicate
forward typedef dropped) was measured on the full tree: everything compiles except the size assert of `FldrcFieldConfig` (its `RwMatrix` sits
at 0x3c in the field-pack record, so retail cannot have it aligned), and the only status changes are two MATCH -> MISMATCH:

- `FUN_00347170` (mdlEffect.c): retail `RwMalloc(0x5c)` with the matrix copied to `+0x18`; aligned, `MdlEffectBeamWork` becomes 0x70 with the
  matrix at 0x20.
- `FUN_0041b5c0` (y_misc.c): retail `FUN_003c4910(pool->cmds, n, 0x8c)`; aligned, `FclCmbEffCmdNode` becomes 0x90.

So the game translation units see an unaligned `RwMatrix`, while this function (the SDK rphanim code) was built against the aligned one.
Open option for a ruling: a per-unit opt-in (`rwMATRIXALIGNMENT`-style define before the includes, `include/rw/rwplcore.h` choosing the SDK aligned
typedef) for `mdlManager.c` only. `Model`'s own matrices are at 0x00/0x40/0x90 (consistent with 16-alignment) and the whole mdlManager unit
keeps its 103 MATCH with `RwMatrix` aligned; nothing else in retail contradicts it for that unit.

## Batch 2 (after)

- `func_001a8140` (k_clump.c, 438 instrs, field clump render passes): **MATCH**. Plain C from the m2c draft plus the callback lists of
  `func_001a7b50`/`func_001a7fc0`; the whole difference was register colouring (nd 63) and `#pragma opt_lifetimes on` closes it
  (retail colours the state `$s0`, the list cursor `$s1`, the mode `$s2`). A `pragma_sweep` over all single pragmas is cheap and worth running
  on any register-allocation-only residual; the others in this batch (`FUN_001d5a90`, the `k_unit` validity tests, `func_001cd9a0`,
  `func_001cf940`, `func_001d0e50`, `func_001d32a0`, `func_001d3ce0`) did not respond to any single pragma.
- `func_0031aad0` (mdlManager.c, 1,872 B, model stream poll): lifted from `INCLUDE_ASM` to typed C, 466/466 instructions, **4 edit
  instructions** left, parked NONMATCHING. New types in `mdlManager.h`: `MdlStream` now names its async requests (`textureRequest`,
  `blendRequest`, `trackRequests`, `clumpRequest`, `clumpSource`), the pending `MdlStreamMaterial` list, `capacities[4]` and `cloneSlots[4]`;
  `MdlTrackEntry` has a flag byte; `MdlBlendTrack.entries` is typed. Levers: `opt_loop_invariants on` (309 -> 189 edit instructions: it is
  what hoists `&animSlots[slot]`, `&capacities[slot]` and `&cloneSlots[slot]` out of the copy loops); `opt_propagation off` plus a real
  `s16* slots` local (7 -> 4); a `u32` chunk tag in the callee prototype fixes the argument load order; `s32 map` with a per-block
  `s16 narrowed = map` gives retail's `dsll32/dsra32 16` pair and an `slt` (an `s16` local compared directly does not); a blend dictionary
  variable separate from the texture dictionary and one counter shared by the track request loop and the slot loop reproduce the saved
  registers (bounded declaration-order descent, ~150 compiles). Residual: in the track and blend copies retail scales the narrowed index
  before loading the entries pointer, ours loads first.
- `func_00311730`: Residual note now records the global `RwMatrix` alignment measurement.

## Batch 3 (after ..)

MATCH: `k_unit` `func_001cd9a0` (3,808 B), `mdlManager` `mdl00317730` (752 B), `func_00316970` (464 B). `func_0031b220` (nd 0 with a backward goto and a `case 3:` label
inside an else arm) was demoted again by ruling: both are hidden-loop constructs; it stays the nd 1 `continue` floor. Parked: `mdlCopy` (nd 34 -> 20), `func_001a1550` (typed C, nd 217,
register colouring only).

- **A shared result variable and per-arm assignments beat an inline helper with a return value** (`func_001cd9a0`). With an `static inline void* LoadPcModel(...)` called as
  `return helper(...)` in seven cases, every join carries the inline's return temporary: a `daddu $v0,$sN` per arm, a model register coloured last, no jump threading (nd 6 to 300+).
  With one function-level `Model* result`, `u16 type; u16 id;` assigned in every arm (no `= 1 / = charId` initialisers, the default arm passes the literal `1`) and the block expanded
  by a statement macro `FLDUNIT_LOAD_PC_MODEL(model, entry, wantType, wantId)` (retail repeats the block seven times) the function is nd 0 and neither of the old pragmas is needed.
  Order of the five locals mattered there (120 permutations: 41 .. 300+); the `u16` locals use `andi`/`daddiu` as in B.2.
- **Per-loop counters** (`mdl00317730`): three loops sharing one `u32 i` coloured the counter and the carried `previous` pointer the wrong way round (22 edit instructions);
  separate `i`, `j`, `k` made it 6. Declaration order made no difference there at all.
- **Accessor that re-forms the element address at every use** (matching-levers E.5, accessor form): `static inline MdlAttachedWpn* mdlAttachedWpnAt(Model*, u32)` used for every access
  in the weapon loop gives retail's base-first `addu` after each call (and no saved register for a held pointer); the subscript form is 6 edit instructions, a local `wpn` pointer 50+.
  The first access of another loop (`slot = &mdl->animSlots[j]`) stays an element pointer.
- **Store-and-pass** (`func_00316970`, `mdlCopy`): `RpClumpForAllAtomics(clump, cb, mdl->animSlots[0].anim.hierarchy = hierarchy)` loads the address-taken local once and stores from the
  argument register (`lw $a2; sw $a2`); separate statements reload it (11 edit instructions). Ruled an ordinary store-and-pass idiom; comment: "retail stores the field and passes the value at the call".
  Also in that function: a `u16` loop counter (`daddiu`, `andi`/`slti`), a pointer field (`&clump->object.parent`, retail keeps `clump + 4` in a saved register) and
  `u32 flags` in the `func_00466480` prototype (it moves the flags load ahead of the constant arguments).
- `func_001a1550` (ksk window task): the C body is complete and aligned instruction for instruction except colouring. Details that were needed: the tile colour is an `f32` global
  (`*(f32*)&color = gp0xffff945c`, address `gp-0x6BA4`, copied through `$f0`), colour records are struct assignments (`colorDataA->color = colorA`: four loads then four stores), the
  vertices are addressed as `f32* + i * 12`, `RwRenderStateSetFunc` through a held pointer, and the draw hook at render object `+0x48` is a single-level callback taking the object
  (the old `void (**)(void)` declaration was wrong; the only other user is an unused inline). State 7's final test reads `colorB.a` twice (retail). Residual: retail colours the
  task parameter `$s0`, work `$s1`, counter `$s2`; ours work/counter/task. The replayed colouring (`tools/ra_whatif.py`) pushes the lowest vreg number last, and no declaration
  order, block-scoped locals or initialiser moved it.
- `k_unit` had a restart casualty (file zero-filled) restored from HEAD; `python <worktree> <worktree>` scans for NUL-filled files.

## Batch 4 (the `entries + 0x40` family ..)

MATCH: `mdlManager` `func_003138e0` (768 B), `func_00313090` (416 B), `func_00313ca0` (448 B), `func_00313490` (1,104 B). Parked: `func_00318b90` at nd 1 (was 213).

- **The E.5 "rtAnim + 0x40" floor was a source-form problem, not a compiler floor.** Retail's `lw $v0,0($a2); addiu $v0,$v0,0x40; addu ..., $v1; lw 0($v0)` is a *shared*
  `entries + 0x40`: when the same clip is read through two or more textually repeated subscripts (`table->entries[id].rtAnim` in the null test, the sentinel test and the use, or
  `entries[id]` and `entries[oldId]` in one condition chain) the compiler CSEs the sum `entries + 0x40` and adds each scaled index to it. A held `clip = table->entries[id].rtAnim`
  local reads once and folds the 0x40 into the load (nd 8 / 20 / 139 / 213 in the four functions); drop the local and repeat the subscript and they close (nd 0). The m2c output shows
  the shape: `temp_6 = &entries->rtAnim` used for two indices. Where the clip is read once more through a child's table with a held local (`func_00318b90`, child side) the
  folded form is what retail has, so keep the local there.
- **`func_00313490`**: needs `#pragma opt_pulloutconstants off` (nd 108 -> 31: each `1.0f` is loaded at its use, not once at the top) and a narrowed clip index. Retail sign-extends the s16
  index (`dsll32/dsra32 16`) at every comparison and shares that value between the compare and the subscript, the second index (`oldId`, read straight from the field) is not extended.
  An `s16` local compiles without the extension; an `s32` local narrowed with `(s16)id` at each use gives it, and the count as the left operand (`table->count > (s16)id`) puts the
  extension before the `lhu` as retail does (the other operand order is nd 2). A value-returning inline helper with an `s16` parameter normalises `oldId` too and materialises booleans (317 instrs).
  The function now takes and returns `MdlAnimSlot*`; `func_003138e0` takes the slot (it clears a lookAt flag halfword past the `MdlAnim`).
- Negative results worth knowing: `opt_rotateloops on` on `mdlCopy` drops the entry `b` retail keeps (edit count 20 -> 15 but a worse alignment); the `k_unit` validity tests
  (`func_001d1910` family) are nd 13-17 with the neighbours' `valid`/`predicate` shape, retail recomputes `&gFldUnitsPc[i]` in the body and no spelling (second pointer, subscripts,
  inline helper) separates the two address computations; `FUN_001d5a90` and `func_001a1550` are pure colouring and `tools/ra_want.py`/`ra_whatif.py` show the colour order is reversed
  against retail's (work/task/slots coloured last-to-first), which no single renumbering of declared locals fixes.

## Batch 5 (rulings and the lifetimes lever)

- `func_00313490` is **parked at nd 38** with the honest `s16 id`: the narrowing `(s16)id` on an `s32` copy of the s16 `anim.id` field reaches nd 0 but only steers (ruling: a cast is semantic only when the
  value really is wider than 16 bits; here it is an `lh` of an s16 field and no caller passes it). The Residual records both numbers and that value-returning inline helpers with an `s16` parameter do not
  reproduce retail. `opt_pulloutconstants off` (nd 108 -> 31) stays.
- `func_001a1550`: `#pragma opt_lifetimes on` (function-scoped push/pop, measured 217 -> 16 edit instructions) and one `quadIndex = i * 4` shared by the colour and vertex addressing (16 -> 8). Only the state 5
  compare's operand load order is left (retail loads `colorB.a` after the `(u8)alphaStep` conversion). Lesson (also an earlier batch's F.11): a colouring-only residual in a function with several live ranges around a loop is
  often `opt_lifetimes on`; sweep it before hunting declaration orders. The sweep rows to read are the *edit* column, not the byte `nd` (this one is nd 1,921 bytes but 16 edit instructions).
- Negative: `func_001cf940`, `func_001d0e50` (nd 14 edits, one `&gFldUnitsPc[i]` site where retail forms the address afresh; a per-use accessor does not separate it from `unit`) and `FUN_001d5a90`
  (`ra_want.py` colour order reversed against retail) do not respond to any pragma pair, level or extra.

## Batch 6 (the two big mdlManager bodies, parked as typed C)

- `FUN_00317a20` (model draw, 2,224 B): typed C, 555/555 instructions, **4 edit instructions** (was asm only). Levers: separate `uncolored` flags for the motion-data walk and the weapon walk; a held `clump` local at each
  `RpClumpForAllAtomics` (retail loads the clump before building the context struct: 101 -> 9 with the two flags, -> 5 with a held clump for the scale walk); `MdlAnimSlot* slot` element pointer in the slot loop (base-first `addu`);
  `MdlAnimResourceSet*` local for the effects/attachment pushes; `MdlTrackPlayer*` for the weapon's track; `func_00320640(track, 0.0f, 1.0f)` takes two floats. `MdlAnimResourceSet.color` is now the RwRGBA it is.
  The colour maths is the quantise-multiply-quantise already matched in `mdlMatColorScaleCallback`. Residual: retail loads `&rwGlobals.device.setRenderState` after the first call's argument (no pragma, wrapper or placement moves it).
- `func_00319970` (chunk reader, 4,448 B): typed C over `MdlStream` (`layer`/`index` cursor named, `rmd.memory` as `u8*`), 1108/1107 instructions, 237 edit instructions. Closed: the frame layout (declare the address-taken locals
  capacity, sourceIndex, matrixCount, section, effect, chunk: retail's frame is chunk 0x90 .. u16s 0xDA..0xDE) and the case order (the compare chain is the reverse of the source order: 0x16, 0x23, 0x1B, 0x2B, 0x10, an empty 0x1E, F0F00001, 05, 04, 02, 03,
  80, 81, 83, 82, 70, 06, F0, E0, E1). Open: register/operand scheduling (capacity and the stream index cached across the allocation calls, position-before-base evaluation, a leading `type == 0` branch to the shared return).
- `RwStreamRead` now has its prototype in `rwResourceStream.h` (protos_lint 346 -> kept).

## Levers worth reusing

1. **Quaternion dot product, source order.** `dot = x*x + y*y + z*z; dot += w*w;` (the positive test) and, in the flip, a single
   `x*nx + y*ny + z*nz + w*nw` over a `negatedRotation` struct written `real, x, y, z` (P4's order). The compiler evaluates the first two
   products of a left-associated chain swapped, so the source order x, y, z is what makes retail's y, x, z loads; the `negatedRotation`
   members are forwarded (no stack traffic). The draft's y-first order gave nd 54. Store order of the negated members never mattered
   (24 permutations); the order of terms in the expression sets both the chain and the temporaries' vreg numbers.
2. **Flag tests are expressions, not locals.** With `opt_loop_invariants on` the per-loop `hierarchyFlags & 0x1000/0x2000/0x4000` tests
   hoist into `sq` spills by themselves; named locals for them turned into `sw` spills and moved every later slot.
3. **Three scoped pragmas, all needed:** `opt_loop_invariants on` + `opt_propagation off` + `opt_pulloutconstants off` (any one removed:
   492 / 40 / 751 edit instructions).
4. **A spilled parameter's slot offset that is off by 8 is the parameter's alignment**, not declaration order (see above).
5. `extern RwLinkList DAT_0096012c __attribute__((section(".bss")))` keeps `lui/addiu` addressing (a plain extern of an 8-byte object
   becomes `$gp`-relative); the list-head pointer is a real local used five times (`dirtyList`).
6. Search hygiene: pool drivers from stdin heredocs recurse under Windows spawn; run them from a file with a `__main__` guard, 2 contributors.

## Gates (tip after the `p3fes-complete` merge)

Full `verify.py` differs from `merged420.json` only by `00311730` MATCH -> NONMATCHING (7,824 first-party MATCH); plausibility/callcast/unions 0;
`name_audit` clean; `reloc_audit` 0 wrong targets; `literal_audit` 2,583 functions / 0 mismatches; `defuse_check` 0; `protos_lint` 354;
`name_dupes` gate clean; `configure.py && ninja`: both checksums OK; `link_report`: 26 demotions, none new.

## Gates (tip after the `p3fes-complete` merge)

Full `verify.py` differs from `merged421.json` only by `001a8140` NONMATCHING -> MATCH (7,829 first-party MATCH); plausibility/callcast/unions 0;
`name_audit` clean; `reloc_audit` 0 wrong targets; `literal_audit` 2,587 functions / 0 mismatches; `defuse_check` 0; `protos_lint` 353;
`name_dupes` gate clean; `configure.py && ninja`: both checksums OK, 9,143 functions from C; `link_report`: 26 demotions, none new.

## Gates (tip after the `p3fes-complete` merge)

Full `verify.py` differs from `merged425.json` by `00316970` NONMATCHING -> MATCH (plus three `h_camp` functions merged from other batches after that report); 7,849 first-party MATCH;
plausibility/callcast/unions 0; `name_audit` clean; `reloc_audit` 0 wrong targets; `literal_audit` 2,596 functions / 0 mismatches; `defuse_check` 0; `protos_lint` 347; `name_dupes` gate clean;
`configure.py && ninja`: both checksums OK, 9,163 functions from C; `link_report`: 26 demotions, none new.

## Gates (tip after the `p3fes-complete` merge)

Full `verify.py` differs from `merged427.json` by `00313490` NONMATCHING -> MATCH (plus four functions other batches landed after that report: `h_camp` 00139660 and `k_battle` 001d9310/001d94d0/001d96a0);
7,858 first-party MATCH; plausibility/callcast/unions 0; `name_audit` clean; `reloc_audit` 0 wrong targets; `literal_audit` 2,602 functions / 0 mismatches; `defuse_check` 0; `protos_lint` 346;
`name_dupes` gate clean; `configure.py && ninja`: both checksums OK, 9,172 functions from C; `link_report`: 26 demotions, none new.

## Gates (tip after the `p3fes-complete` merge)

Full `verify.py` differs from `merged428.json` by `00313490` MATCH -> NONMATCHING (ruling) plus four functions other batches landed after that report (btlAIScript 002c59d0, btlOrder 0029a750, btlUnit 0027f940, h_camp 00156240);
7,862 first-party MATCH; plausibility/callcast/unions 0; `name_audit` clean; `reloc_audit` 0; `literal_audit` 2,602 functions / 0 mismatches; `defuse_check` 0; `protos_lint` 346; `name_dupes` clean;
`configure.py && ninja`: both checksums OK, 9,176 functions from C; `link_report`: 26 demotions, none new.

## Gates (tip after the `p3fes-complete` merge)

Full `verify.py` differs from `merged430.json` only by functions other batches landed after that report (h_cursor 00100230, y_misc 00426590 MATCH; h_camp 001618a0 and y_stparts 00455e00 STALE_NONMATCHING); no status change on my side;
plausibility/callcast/unions 0; `name_audit` clean; `reloc_audit` 0; `literal_audit` 2,602 functions / 0 mismatches; `defuse_check` 0; `protos_lint` 345; `name_dupes` clean; `configure.py && ninja`: both checksums OK, 9,178 functions from C;
`link_report`: 26 demotions, none new.
