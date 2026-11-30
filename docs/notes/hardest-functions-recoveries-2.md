# Hardest functions recoveries 2

Batch: the hardest remaining big functions : op_wait.c, h_perefect2.c, mdlManager.c, k_unit.c and
the rest of an earlier batch's files.

## Batch 1

| Function | File | Bytes | State | Shape of the fix |
|---|---|---|---|---|
| `func_00319970` | mdlManager.c | 4,448 | MATCH (42 -> 0) | The model stream reader. Three allocators written once and expanded inline (`mdlAllocBlendTrack`, `mdlAllocTrackTable`, `mdlAllocAnimResources`; the same header-plus-entries block appears in the 0x2B/0x80/E0/E1 cases and in func_0031aad0's collectors): their locals take retail's saved registers for the size and the new table (38 -> 12). The clone copies read the track entries through the `mdlTrackAt(entries, index)` accessor (E.5 accessor form, eight uses): retail scales the index before it loads `entries` (42 -> 38, opcode stream equal). The E0 case's effect payload is a case-block local (12 -> 0). |
| `mdlCopy` | mdlManager.c | 912 | MATCH (20 -> 0) | Per-use slot accessors `mdlAnimSlotAt` (dst writes) and `mdlAnimSlotAtConst` (src reads): retail forms `model + i * 0xAC` base-first at every slot access and folds the 0xEC slot offset into the displacements, as the file's `mdlAttachedWpnAt`. Function-scoped `opt_loop_invariants` (2 -> 0). `mdlAnim003185b0` takes `const Model*` (read-only; the `(Model*)src` cast is gone). |
| `opWait0026eed0` | op_wait.c | 9,056 | NONMATCHING, 67 -> 7 | Q7: retail's `beq mode, 1` to the next instruction (0x0026ff5c) is the sibling quads' fade switch emptied by dead-code removal; written as that switch, its result overwritten by Q7's own phase (project-approved). Q4 mode 0: `x = -370.0f; x *= 1.0f - ease` (and y) loads the constant first into its own register. Q4 mode 1 and Q8 scale about `centerX/centerY` locals declared before the scales, with explicit rect/translate/scale loops like Q3 (the `opWaitSetPoly` inline numbered its centre after the scale and swapped the colours); `grow = 2.0f * ramp; scaleX = 1.0f + grow` keeps retail's constant-first add. Unused raw-offset inlines removed. |
| `func_00117540` | h_perefect2.c | 7,296 | NONMATCHING, 57 -> 17 | Each case of the state switch owns its counters (case 1 i/j/k, case 2 i, case 5 i and the ring-vertex corner); `n` stays the function-scope readiness/ring/teardown integer. The shared function-scope `j` put the record scan and the ring loop in one web. |

## Measured residuals

- `opWait0026eed0` (7): Q3 mode 1 only. Retail colours the grow ramp $f3 and the hoisted x scale `1.0f + 4.5f * grow` $f4.
  ra_whatif: the ramp (the clamp's return temporary, merged with alpha's 1.0f) needs a number above the loop-invariant
  temporaries, or the x scale a declared local's number while staying hoisted after `k = 0`. A block local initialised before
  the loop gives the colours but computes the scales before `k = 0`; grow in `inv`/function scope, scales assigned in the body,
  an expression-assignment: no change.
- `func_00117540` (17): case 1's `task` and the two CSE'd rows (work + i * 0x2A, work + i * 4) are $s3/$s4/$s2 where retail has
  $s4/$s2/$s3. No pair renumbering of the counters or rows reaches it (ra_whatif pair search over 39/42/44/46/70/72); it is a
  push-order (degree) difference. A block-local `n` in case 1: 41.
- `func_0031aad0` (4): the same scale-before-load order as func_00319970's copies, but `mdlTrackAt` does not move it here (narrowed
  is `s16`; condition only 4, every use 30, `s32`/`u16` parameters 4). Lab finding: under `opt_loop_invariants` a tie between a
  loaded base and a one-shift index evaluates the base first; without the pragma the index goes first (the pragma changes the
  frontend's evaluation order, measured on a reduced copy of the clone case). The allocator inlines are in (status-identical).
- `func_00318b90` (1): unchanged; the earlier list of forms stands.
- `func_001d2a10` (36): spills, so ra_want refuses; three web groups (object pass b/cx/cz, Reaper pass i/count order,
  outside-dungeon count/i).

## Levers worth reusing

- **Repeated allocation blocks are inline helpers.** When the same allocate/clear/fill block appears in several cases and
  functions, write it once as a static inline: the helper's locals are numbered at expansion and take retail's saved registers
  where function-scope `size`/`count` locals could not (no declaration order reaches it).
- **opt_lifetimes web numbers do not follow declaration order** (moving a declaration left the web numbers unchanged); a
  case-block local is how to give one case's value its own number.
- **ra_want on reduced units:** rareduce substitutes the unit's file name into `__FILE__`; a short name moves the string to
  .sdata (gp-relative) and changes the instruction count. Replace it with the original path in build/rareduce/TAG.c and rerun
  tools/regalloc_order.py.
- Helper scripts: build/o4/t.py (whole-file candidate compile + register-masked opcode count), build/o4/hill.py (declaration
  hill climb within one function), build/o4/greedy.py (multi-move ra_whatif renumbering search).

## Gates (merge of p3fes-complete after)

Full verify against merged479.json: the only status change is `func_00319970` NONMATCHING -> MATCH (mdlCopy was already in
merged479); 10,240 MATCH. Plausibility + callcast + unions + puns + launder + pragmas 0, name gate clean, reloc 0 wrong targets,
literal 0 mismatches (3,968), def-use 0, configure + ninja both SHA-1 OK, link 26 demotions, protos_lint, nulscan 0.
`link_report --explain` clean for mdlManager.c. Includers of mdlManager.h that call mdlAnim003185b0 (mt_evtMenu.c,
mt_evtMain.c, mdlEffect.c) status-identical.

## Batch 2

| Function | File | Bytes | State | Shape of the fix |
|---|---|---|---|---|
| `func_003151d0` | mdlManager.c | 2,640 | MATCH (was assembly-only) | The planar shadow pass. The slerp toward the light rotation is the same hand-expanded RtQuatSlerp and sine polynomial as func_00311730 (coefficients as pooled literals; `0.707107f` is retail's pool word 0x3F3504F7, not 0.70710677f). The address-taken locals are declared in reverse frame order (color, fog, direction, the three matrices, cache, blended, target). The weapon pass's three explicit flags are zeroed up front and set with `addiu 1` (retail); `hasClip` declared before `hasTable` (2 -> 0 of the register pair); `table->count > id` loads the count first; `(flags & 8) ? 1 : 0` as the u16 argument (retail masks the 0/1; `!= 0` does not); the `mdlAnimEntryAt` per-use accessor (two uses, base-first add); `static const RwV3d sMdlShadowLightAxis` at 0x0069ab88. `mdlClumpApplyMatColorScale` takes `(RpClump*, const RwRGBA*, u16)` and passes the file's `MdlColorScale`; `mdlMatColorScaleCallback` reads it as such (pun removed, both still MATCH). |
| `mdlCopy` | mdlManager.c | 912 | MATCH (unchanged status) | Allocates its resource set through `mdlAllocAnimResources` (the allocators move above it). |

Measured, not closed this batch:
- `func_00271230` (46): retail negates `primaryClock` fresh at each use; mwcc CSEs `-a` across calls in every form tried (lab: plain locals,
  `r / K - a` gives `sub.s`; a `opWaitRipplePhase(clock, radius, wavelength)` inline is propagated and CSE'd too); no pragma moves it.
- `func_00313490` (38, 9 opcode): retail re-sign-extends the s16 clip index at each use; unchanged.
- k_unit `func_001cf940` (11) and `func_001d0e50` (14): `gFldUnitsPc + i` / `(&gFldUnitsPc[i])->charId` still fold onto `unit`.
- `opWait0026eed0` Q3: block or function-scope scale locals assigned in the loop body are propagated back to the LICM temporary (7).

Gates (p3fes-complete 566d5e26f, fast-forward): full verify against merged482.json, from this batch only `func_003151d0` NONMATCHING ->
MATCH (the other five moves are the merged tree's); 10,252 MATCH. Plausibility + callcast + unions + puns + launder + pragmas 0, name gate
clean, reloc 0, literal 0 mismatches (4,001), def-use 0, protos_lint, configure + ninja both SHA-1 OK, link 26, nulscan 0,
`link_report --explain` clean for mdlManager.c.

## Batch 3

| Function | File | Bytes | State | Shape of the fix |
|---|---|---|---|---|
| `func_00313490` | mdlManager.c | 1,104 | MATCH (was 38 edits) | The has-clip macro family (project ruling): `MDL_ANIM_CLIP` / `MDL_ANIM_HAS_CLIP` / `MDL_ANIM_IS_PLACEHOLDER` / `MDL_ANIM_IN_RANGE` in mdlManager.h narrow the held id to s16 inside (retail sign-extends it before each compare and subscript), used at every four-term clip test (00313090, 00313490, 003138e0, 00313ca0, mdlAnimSet, mdlAnim00318770, 00318b90's parent test); `s32 id`; no pragma needed. func_00313090 calls `mdlEffectListCallFlagged(effects, id)` by name (mdlFile.c's unused index is `s16`, one prototype in mdlFile.h; the three-argument K&R `func_0031dce0` call and the assignment-in-condition are gone). |
| `func_001d2a10` | k_unit.c | 2,192 | MATCH (was 36 edits) | Per-pass counters (unit pass `b, cx, cz`; object pass `cx, cz, b`; teleport `cx, cz`; each outside-dungeon loop `slot, filed`), the Reaper pass as `i = 0; count = 0; while (...)` like func_001d11b0, and the two two-level continues `goto nextUnit` / `goto nextObject` (retail 0x001D2CE8 -> 0x001D2D1C, 0x001D2ED4 -> 0x001D2F14; flag 49, break + re-test 27 / 38) listed in config/goto_allowlist.txt by project ruling. |

Gates (merge of p3fes-complete after): full verify against merged488.json, from this batch only `func_001d2a10` NONMATCHING ->
MATCH (00313490 was already in 488); 10,267 MATCH. Plausibility + callcast + unions + puns + launder + pragmas 0 (goto gate included;
tests/test_plausibility_audit.py 57 passed), name gate clean, reloc 0, literal 0 mismatches (4,017), def-use 0, protos_lint,
configure + ninja both SHA-1 OK, link 26, nulscan 0, `link_report --explain` clean for k_unit.c, mdlManager.c and mdlFile.c.

## Batch 4

| Function | File | Bytes | State | Shape of the fix |
|---|---|---|---|---|
| `func_002716d0` | op_wait.c | 1,344 | MATCH (draft, was 126 edits) | Sibling of func_00271230 with the texture coordinates at x / 640, y / 448. Retail still makes the sibling's three warp calls (0x002717DC, 0x00271834, 0x00271840) and drops the results, so the body keeps the sibling's wave / `if (wave > 0.0f)` / warpedRadius / transformedX / transformedY lines verbatim (project ruling, as the Q7 sibling switch). The IR dump (b210 `IRO_ExpressionPropagation`, build/o4/irdump.py) shows the dead `if` splitting the frontend flow graph, which keeps the final `x = 640 * u` where it is written; without it the store's multiply sinks past the alpha conversion (22 edits). Also: centerX / centerY locals (retail keeps `x - 0`), dx / dy from a multi-defined x / y, texU = x / 640 before x is reassigned (a single-definition texU is propagated to its store), and scoped opt_lifetimes on (25 -> 0). |
| `func_001d0e50` | k_unit.c | 848 | MATCH (was 14) | an earlier batch's recipe: direct `gFldUnitsPc[i]` subscripts with no record-pointer locals (the `unit` / `&unit->genusBase` / `&unit->mdl` / `&unit->resrc` locals folded the charId read onto `unit`); the else call is `func_00434f60(1)` (retail passes the compare constant already in `$a0`, as func_001ce960's twin call does). |
| `func_00271230` | op_wait.c | 1,180 | NONMATCHING 46 -> 26 | Phases inline in the sine arguments, `sqrtf(x * x + y * y)` (b210 squares the right operand first), opacity = 0.5 + 0.5 * wave then 0.2 + 0.8 * (1 - opacity) (loads 0.8 before 0.2 like retail), hill-climbed declaration order. Floor: IRO_CommonSubs keeps `-primaryClock` in a temp across the calls (one neg.s); a second clock local reading counters[8] closes the opcode stream (23 edits) but is unproven, and ra_whatif wants the clock numbered after the opt_lifetimes webs. |

Measured, unchanged: func_001cf940 (11; IRO_CommonSubs shares `unit->genusBase` between the count read and the level loop, retail reloads it per iteration; types, statement order, pragmas and `curr` spellings measured), func_00318b90 (1; addu operand order, codegen evaluates the entries load before the scale), func_0031aad0 (4; same tie).

Gates (tip after merging p3fes-complete 6e2b07508): full verify against merged489.json, from this batch 002716d0 and 001d0e50 NONMATCHING -> MATCH (mt_evtMessage 003a05b0 came with the merge); 10,276 MATCH. Plausibility + callcast + unions + puns + launder + pragmas 0, name gate clean, reloc 0, literal 0 mismatches (4,031), def-use 0, protos_lint, configure + ninja both SHA-1 OK, link 26, nulscan 0, `link_report --explain` clean for op_wait.c and k_unit.c.

## Batch 5

| Function | File | Bytes | State | Shape of the fix |
|---|---|---|---|---|
| `opWait0026eed0` | op_wait.c | 9,056 | MATCH (was 7 edits) | Q3 mode 1 holds its x scale `1 + 4.5 * grow` in `stretch` (quad 1's vertical stretch, the same role), assigned after the loop counter: `k = 0; stretch = ...; for (; k < 4; k++)`. Retail computes it after `k = 0` with the y scale a hoisted (LICM) temporary; inline (both LICM temporaries) the grow ramp's and the scale's colours swap (7), assigned before the block they swap the order instead (2). Pragma note measured (opt_loop_invariants on 261 -> 0). |

Also: mdlManager.c's two `decomp_lint` errors cleared (H003: mdlAnimLoopCallback's `opt_common_subs off` now carries its measurement, 14 -> 0; S005: a duplicate block-scope extern dropped). Re-measured and still open: sfl_ground func_00239170 (10; codegen emits `addu index, work` for `(work + K) + index` where retail has `addu work, index`, every subscript spelling folds to the same IR), h_perefect2 func_00117540 (17; direct `recordPointers[i]` subscripts 42), func_001cf940 under an earlier batch's F.13 level-1 lever (24, still CSE'd).

Gates (merge of p3fes-complete 731f20b57 after): full verify against merged490.json, only opWait0026eed0 NONMATCHING -> MATCH; 10,284 MATCH. Plausibility (all flags) 0, name gate clean, reloc 0, literal 0 mismatches (4,055), def-use 0, protos_lint 0, configure + ninja SHA-1 OK, link 28 (the two btlCamera demotions are other's), nulscan 0, `--explain` clean for op_wait.c.

## Batch 6: the Fcl unit (fclFacility.c, from 682 / 20)

| Function | Part | State | Shape |
|---|---|---|---|
| `FUN_003d7ac0`, `FUN_003d7da0` | fclCombineMisc.c | MATCH (7 each) | F.15: `fclCombineResultAllowed` / `fclCombineInParty` take the persona id as `s32`; retail shares the u16 counter's loop-test widening with those arguments and widens the table row index separately (with `u32` parameters the row index and the arguments shared one conversion). Other users of the inline unchanged. |
| `FUN_003d6f80` | fclCombineMisc.c | 18 -> 4 | the level window inline tests `level - 10 <= p && level + 1 >= p` and returns 1 first (retail's `slt $at` / `slt` order and materialised 1-then-0), `personaLevel` is the lbu value as `s32`. Left: retail re-narrows the pick id (`andi`) at the duplicate compare and reuses it for the zero test; `(u32)personaId` on both tests reproduces it (1 edit, beq operand order) but no cast-free form was found. |

Measured, not landed (all with the new levers):
- `FUN_003d5510` (23): the bit `one << (u32)j` gives the separate shift-count narrowing (8 edits) but it is a cast; a shared `u32` bit helper used by the 003d5a40 sibling as well costs both (111 / 10). The remaining 8 are the used/count colour pair (declaration and init order flat).
- `FUN_004064e0` (2): an `s16` FUN_003f1ba0 parameter costs FUN_003f1ba0 itself (its K&R func_00170ed0 call sign-extends) and 003f25e0 / 003f2940, and leaves 004064e0 at 2.
- `FUN_004044c0` (7): `s16 slot`, direct `gFclShopSlots[...]` subscripts, an `s16 index` local: 9-14.
- `FUN_003f4350` / `45e0` / `3fc0` (3): level 2 makes the slider y a temporary (sq spill, as retail) but costs the parameter copies (52); level 1 with each knob back on and an inline slider helper do not.
- `FUN_00412bc0` (6): compare and add operand orders flat; the reduced rareduce copy does not reproduce the unit's colours, so ra_whatif is not usable for Fcl functions as is.
- `FUN_003dd260` (49), `FUN_00403970` (21), `FUN_00405f70` (14), `FUN_003d74f0` (8): decl-order / implicit u8 / argument-cast variants flat.
- `FUN_00401de0` (181): rewritten from the retail listing (skill inline returning in `$v1` then `s16 skill`, `s16 id = item->id` narrowed once for both u16 table inlines, `s16` key into the rule search, `skillId` kept across func_00170d60, the date and price tail): opcode count 50 -> 42 but 182-229 edits; the open-card list loop needs retail's hoisted copy operands without hoisting the by-value copy (opt_loop_invariants hoists the copy itself). Draft kept in build/o4/de0_new.py, not landed.

Further Fcl measurements (not landed):
- `FUN_003f39a0` / `FUN_003f33d0` (catalogue cursor in memory): the cursor stays address-taken only while some use of `&index` survives inlining. `FUN_003f0350` auto-inlined keeps it in memory (date stamp at sp+0x70 and cursor at sp+0x7C exactly as retail, 30 edits) because its `K_ASSERT(cursor != NULL)` compares the pointer; the same step through a plain `static` function under `auto_inline`, a `static inline` wrapper, or with `opt_propagation off` is register-promoted (37). Retail has no assert code there, so the surviving address use is still unidentified.
- `FUN_00401a00` (45 -> 41 measured): `opt_loop_invariants on` beside its `opt_propagation off` hoists the by-value copy's operands like retail without hoisting the copy; `fclShopIdAt` as `if (index < 8) return list.id[index]; return 0;`; `u32 i = 0;` declared first in fclShopIsOpenCard (the counter is zeroed before the list initialiser as in retail); `fclShopFindKeyRule(s16 key)`. Not landed because the shared-inline changes move FUN_00401de0's current draft 181 -> 185; both should land together once 00401de0's rewrite (opcode-level 50 -> 26 with these inlines, LICM + propagation off) is also below its old edit count. Left in 00401a00: the item id's `andi` comes before `i = 0` in ours, the compare re-narrows the listed id, cards/slot stack order.

## Batch 7 and notes (session end)

| Function | Part | State | Shape |
|---|---|---|---|
| `FUN_003e5b00` | fclCombineList.c | MATCH (was 27) | per-use accessor `fclParticleAt(set, index)` written at every field access: retail re-forms `set + index * 16` at the start of each store group after the RpRandom calls (a slot pointer local held it once with the 0xC array offset folded in); `FUN_003e6130` takes its loop pointer from the same accessor (still MATCH); the redundant `(u32)` casts on RpRandom removed. |

Fcl unit now 685 / 17. Gates at tip (merged491 comparison): from this batch 003d7ac0, 003d7da0, 003e5b00 NONMATCHING -> MATCH (k_encount 001d7d40 and brp_param 00278550 came with merges); 10,294 MATCH; plausibility (all flags) 0, name gate clean, reloc 0, literal 0 mismatches, defuse 0, protos_lint 0, configure + ninja SHA-1 OK, link 27 (the +1 is an earlier batch's k_encount sEncountAxis, cleared at its merge), nulscan 0, `--explain fclFacility.c` clean.

### K_ASSERT lead (closed)
`include/Kosaka/k_assert.h` expands to `if (!(c)) K_Assert(__FILE__, line)` and is used 1,692 times; retail FUN_003f0350 itself contains the K_Assert call (0x003f0368), so the game's release assert emits code and a code-free `((void)(x))` form is not the game's. The catalogue cursor of 003f39a0 / 003f33d0 stays open: in retail it is memory-resident (003f39a0: date stamp at sp+0x70, cursor at sp+0x7C reused as the tier counter; 003f33d0: `first` at 0x138, catalogue cursor at 0x134, stock cursor at 0x13C), and in our build every inlined form of the step (static inline, plain static under auto_inline, a wrapper, opt_propagation off) register-promotes it; only an inlined global with a surviving pointer use (FUN_003f0350's assert) keeps it in memory (003f39a0 30 edits with the assert). A const-pointer alias local was ruled out.

### Open Fcl drafts (queue, biggest first) with the best measured form
- `FUN_00401de0` (181): rewrite in build/o4/de0_new.py (+ variant flags) from the retail listing: skill inline returning `u16` then `personaSkill`/`s16 skill`, `s16 id = item->id` narrowed once for both u16 table inlines, `s16` key into fclShopFindKeyRule, `skillId` kept across func_00170d60, date and price tail; with opt_propagation off + opt_loop_invariants on and the 00401a00 inline changes below the opcode-level diffs fall 50 -> 26 but edits stay ~266. Still to do: retail keeps `persona->id` in `$v0` from the skill loop into both arcana checks (ours reloads), `today` as s32 (one sext, not two), FUN_00401800 takes the id raw (lhu) and the flag test is a materialised 0/1 (an inline returning a bool; making FUN_00401890 auto-inline through FUN_00401800 breaks 00401890).
- `FUN_003f33d0` (64), `FUN_003f39a0` (37): the memory cursor above; everything else in 003f33d0 is the frame and the cursor.
- `FUN_003dd260` (49): register roles only (selected / y offset swapped; alpha kept in a temp and re-narrowed at the zero test); hill climb and implicit u8 conversions flat.
- `FUN_00401a00` (45 -> 41 measured, not landed): opt_loop_invariants on beside its opt_propagation off, `fclShopIdAt` as `if (index < 8) return list.id[index]; return 0;`, `u32 i = 0;` declared first in fclShopIsOpenCard, `fclShopFindKeyRule(s16 key)`. Land together with 00401de0 (those inline changes move 00401de0's old draft 181 -> 185). Left: the item id's andi precedes `i = 0`, the compare re-narrows the listed id, cards/slot stack order.
- `FUN_003d5510` (23; 8 with `one << (u32)j`, a cast, not landed; a shared u32 bit helper costs the 003d5a40 sibling).
- `FUN_00403970` (21), `FUN_00405f70` (14): per-call narrowing of the packed id / nested query evaluation order; F.15 type variants flat.
- `FUN_003d74f0` (8), `FUN_00412bc0` (6), `FUN_004044c0` (7), slider trio `003f3fc0/4350/45e0` (3), `FUN_004064e0` (2), `FUN_003d6f80` (4): register / conversion floors. Untried lever: other's F.19 (under opt_lifetimes a reused declared local's later webs are numbered after the CSE shadows; merge disjoint values into one declared local, then `tools/ra_want.py --search`). 003d74f0 already has opt_lifetimes on and its weight-loop index/node swap is exactly a "named local above a temp" case; 00412bc0's wrap/zero/load float colours and op_wait func_00271230's clock (ra_whatif wanted it numbered after the opt_lifetimes webs, v52.5) are the other candidates. Note: tools/rareduce.py on the Fcl unity file does not reproduce the unit's colours (00412bc0), so ra_whatif needs a reduction that keeps the pragmas.
- `FUN_0040d640`: ruled floor, untouched.

### Other open residuals of this batch (unchanged)
k_unit func_001cf940 (11; IRO_CommonSubs shares unit->genusBase between the count read and the loop), mdlManager func_0031aad0 (4) / func_00318b90 (1) (codegen addu operand order), sfl_ground func_00239170 (10; addu operand order of `(work + K) + index`, every subscript spelling gives the same IR), h_perefect2 func_00117540 (17), op_wait func_00271230 (26; the -primaryClock CSE).

### Scratch kept under build/o4 (gitignored)
`irdump`-style helpers are now `tools/irdump.py`; `t.py`, `wvar.py`, `prag.py`, `opdiff.py`, `hill.py` (HILL_MARK env for lowercase markers), `de0_new.py` (00401de0 rewrite), `oc_var.py` (open-card inline variants).
