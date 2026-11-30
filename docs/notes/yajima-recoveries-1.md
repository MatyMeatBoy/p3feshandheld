# Yajima recoveries 1

Batch file: 126 first-party functions across ~37 files, mostly assembly-only (mt_evtMain, k_vpad,
btlAction, k_support, k_event, sfl_card, k_fldFrame, bpp_panel and more). This page records what
batch 1 recovered, the levers that closed each function, and the residuals measured on the ones that
stayed open.

## Recoveries

| Address | Source | Reconstruction |
|---|---|---|
| `003AEC20` | `frTagTable.c` | The byte-copy loop was the compiler's own initializer copy of a 19-byte local table (`{0,1,..,9,10 x9}` at `006a26f0`). A block-scoped `char table[19] = {...}` after the glyph call puts the copy count's vreg above the glyph's, which is retail's `$a2`/`$v1` order (nd 7 -> 0). Dropped the unused `frTagAddOffset` helper and the `DAT_006a26f0` extern. |
| `003C23F0` | `comuTimerSequence.c` | Five-byte blackout table at `ComuSasoiData+0x628` (`comuId`, start month/day, end month/day; an end month of `0xff` makes the start a single date or calendar condition). Retail re-tests the end month in an `else if` before the range check, so the end month is a local and the two single-date arms are separate. Scoped `opt_loop_invariants on` stops the index multiply from being cached across the arms (nd 144 -> 0). |
| `0036F000` | `mt_evtMain.c` | `FUN_00361c30` has exactly one retail caller (this function), so it is `static`; mwcc then knows `$a0` survives the call (nd 98 -> 0). Removed its non-static declaration from `mt_evtMenu.h`. |
| `00361FE0` | `mt_evtMain.c` | The short-name lookup is an inlined helper: its `K_Assert` line (`0x571`) precedes the caller's (`0x58b`), the hit leaves through the inlined return, and the new slot index is the old count. `evtFindShortName` is the helper (nd 104 -> 0). |
| `003B01D0` | `_frFont.c` (unit `frTagTable.c`) | Glyph metrics from the font's left/right edge table. The pair table is read as `(block + 1)[offset]` through its own pointer (scoped `opt_propagation off`, nd 205 -> 0), the two shifted glyphs are a stacked `switch` (`0x31`, `0x21`), and `block0_size` is `s32` (retail compares with `slt`). The two scale words `007ce638`/`007ce63c` shrink width/advance and height. |
| `003655F0` | `mt_evtMain.c` | Exact once `FUN_003b87f0`'s last parameter is `s8`: the caller's `lb` (signed) and the argument order only fit a signed byte (`003b8b30` keeps `u8`: `lbu`). Narrow prototype fix in `mt_scene.c` (definition and declaration), the shared declaration moved to `mt_scene.h`, `resrcManager.c`'s stale `u64` declaration dropped. |
| `003698A0` | `mt_evtMain.c` | Timing-field commit of the event editor: the selected child's start frame (kind table `0069e1a2`, 12-byte rows indexed by `childCursor158`), end frame or alternate end frame. Needs `FUN_00361270` as a same-TU static (below). |
| `003625E0` | `mt_evtMain.c` | Free-fly step of the event camera preview: three `RwV3d` axes initialized as locals (retail copies them from the pool at `0069d5c8`..), an identity matrix, stick thresholds `< 0x3c` / `> 0xbb`. `>= 0xbc` materializes the compare in `$v1`; `> 0xbb` leaves it in `$at` as retail does. |
| `00361140`, `00361200`, `00361270` | moved `scrComuCommand.c` -> `mt_evtMain.c` | All MATCH before and after. Evidence in `docs/tu_census.md`: `FUN_003698a0` keeps its work pointer in `$t0` across `jal func_00361270`, which only happens for a callee compiled earlier in the same TU (nd 0 with a static, 17 edits with a non-static). `FUN_00361140` and `FUN_00361200` have callers only in the `mt_evtMain` span. The unlink is the shared `evtNodeUnlinkChild` inline (expanded into the sort loop of `00361270`, plus the out-of-line copy `00361200` that `00361980` calls); it replaces the earlier `auto_inline` bracket. |
| `0036CC30` | `mt_evtMain.c` | The menu title strings (`s_FRAME_SET_OK_`, `s_FIELD_EDIT_GO_`, ...) were declared `extern char *`, which makes mwcc load a gp-relative pointer variable for every title store. Declared as `const char[]` they form the address (nd 575 -> 0, no body change). |
| `003AF7A0` | `frTagTable.c` | Font manager set-up. `FrFontManagerData` gets its glyph-cache fields (counters, pools, `cacheSize/Shift/Stride`, line heads), so the clear loops address `gFrFontManager.<field>[i]` and hoist its base. The three bit-index computations are one inline with an early return (the `if (x == 0) {} else` / `(u8)` / dead-store spellings all measured 6-20 edits); each clear loop has its own counter; scoped `opt_loop_invariants on` (26 edits -> 0). |
| `003B0430` | `_frFont.c` | Glyph raster cache fill. `FrFontRasterEntry::references` is a `FrFontRasterRef *`; `FUN_003b1a10/1a40` return a full word (no `andi`); `FUN_003b03a0` takes a data pointer and returns the ref. Retail passes the (unwritten) buffer register on the hit-without-ref path; the body keeps that read with the retail address in a comment. Declaration order `width, ref, buffer, entry, slot` gives retail's `$s0..$s4` (found with `regalloc_order`), and `entry` is assigned in the lookup condition (`beqz $v0`). |
| `002DC180` | `btlSupport.c` | Ailment application roll (24 bad-status bits, a `switch (bit)` that fills chance/turns/two flags). `(s32)datCalcRand(100)` as in `btlAction.c`, `> 1` rather than `>= 2`, scoped `opt_loop_invariants on` (nd 2 -> 0). |
| `002DBB00` | `btlSupport.c` | Encounter formation picker. The table rows are read in place (`table->rows[i]...`, no row pointer locals), single-case `switch` on the encounter id (`beq` + `b` layout), separate counters for the early and late scans, scoped `opt_loop_invariants on` (nd 55 -> 0). |
| `001C6720`, `001C6A20` | `k_event.c` | Nearest visible unit with a ray test. `D_0086B180` is a 4x4 grid of 0xc4-byte `FldEventCell`s (24 unit slots, then 25 collision slots), which was the real reason the old drafts never lined up; `cell[i]` is read in place (6720) or loaded in the loop condition (6A20). No pragmas. |
| `001C6F50` | `k_event.c` | Nearest visible party unit, written like the matched sibling `func_001c6dd0` (pointer-to-member and per-axis temporaries); needs `opt_propagation off` and `opt_common_subs off` together. |
| `001C7270` | `k_event.c` | Nearest collision object in the hero's cell; all cell reads in place, scoped `opt_loop_invariants on`. |
| `001C7830` | `k_event.c` | Party scan around the hero (members in range / out of range with distance). `FldEventPartyScan` output struct; scoped `opt_loop_invariants on` plus a function-level declaration order found by a 400-permutation sample. |
| `001EDF10` | `k_vpad.c` | Render pass with temporary render state; scoped `opt_loop_invariants on` (found by `probe_subs --pragmas`). |
| `001A7710` | `k_clump.c` | Free the material lists; scoped `opt_common_subs off` (found by `probe_subs --pragmas`). |
| `001EDA90` | `k_vpad.c` | Selection-list refresh. The list entries are read in place (the old draft held an entry pointer) and scoped `opt_loop_invariants on` forms the scaled index once (nd 8 -> 0). |
| `00297A60` | `btlAction.c` | All-out attack message setup. One typed local per packet, the sibling `StartHome` move-speed block, and the "formation change pending" test as a `static inline` shared with `btlActionInitStateStart` (early returns give retail's materialized 0/1 result, which the comma-operator spelling only imitated); scoped `opt_lifetimes on` plus a function-level declaration order from `probe_variants --decl-orders` (nd 95 -> 0). |
| `00294D40` | `btlAction.c` | Reinforce update (an earlier batch's typed draft). The last difference was the missing `#include "Scene/mt_scene.h"`: without the prototype the call to `MT_Scene_003b6000` was an implicit K&R declaration and the `u16` argument got an `andi`. |
| `0028AA20` | `btlAction.c` | Special-skill start. The shared formation helper, per-packet locals, a typed `BtlSkillCallArgs` for the effect argument block (no raw offset store), `func_002d1a10` taking no argument (retail does not reload `gBtl` before it), and **no** pragmas: the old `opt_common_subs off` + `opt_lifetimes on` pair cost 30 edits (nd 32 -> 0 with a declaration order from the probe). |
| `00295160` | `btlAction.c` | Summon cast and enemy spawn packets. `animUid`/`parentUID` and `lastMove` are reused as in the retail locals, `specific` is an `s32` loaded as `(s16)action->target.specificId` and indexed as `iGpffffb710[(s16)specific]` (a `u16`/`s16` local loads `lhu`/`lh` the wrong way), the final `switch (commandId)` with identical arms is kept; scoped `opt_loop_invariants on` (nd 107 -> 0). |
| `0021E170` | `bp_tex.c` | Rotated quad vertices. The old draft needed a comma operator; the plain statements match with `opt_propagation off` and `opt_pulloutconstants off` together (neither alone), found by a two-pragma search over every draft (`build/auto_pragma.py`). |
| `001EBA80` | `k_vpad.c` | Path command interpreter (`effAfterRunCommands`). With `opt_propagation off` already in force, adding `opt_loop_invariants on` + `opt_pulloutconstants off` takes it from 4 edits to 0. |
| `0027EE00` | `btlPacket.c` | `btlPacketUpdate`, from the P4 sibling `btlPacketStep` (`tools/p4_siblings.py`, similarity 1.0). Two `static inline` helpers: `btlPacketWaitsMet` (the two wait conditions as a loop) and `btlPacketTeardown`; the free goes through `DAT_00960178[0].free`. The delay and update arms are positive guards (`if (x <= 0) {advance} else {decrement; return}`), which took nd 61 -> 0. |
| `001E8E80` | `k_vpad.c` | Ribbon geometry builder (2,720 bytes), from the P4 sibling `effAfterCreateRibbon`. The queue is `RuntimeInterpolation` (mode at `0x48`), its config `RuntimeInterpConfig` (typed material and section count), the geometry mirror gets `texCoords`/`RuntimeTriangle`. The decisive details: separate per-case triangle cursors (`idx`, `firstStripTriangle`, `secondStripTriangle`) and a `cfg` local assigned before the texture test, the two case-2 locals declared `k, q, u, step, h`, `uv[lastIndex - 3]` indexing instead of a `last` pointer, the P3 assert lines (`0x229`, `0x237`), and the flags test written through `work` while everything else reads the `queue` alias (nd 284 -> 219 with scoped `opt_loop_invariants on`, then 0). |
| `001EBD80` | `k_vpad.c` | Ribbon section offsets (4,112 bytes), P4 sibling `effAfterQueueSectionOffsets`. First compile was 24 edits at equal size; the only differences were the P3 assert lines (`0x151`, `0x13a`). `RuntimeSurfaceQueue::config` is typed, its offset rings are `offsets[2][2]`, `func_001e8360` takes `void*` like its sibling `func_001ecd90`. |
| `001EDBE0` | `k_vpad.c` | Field runtime node update, P4 sibling `Vpad_UpdateRenderEntries`. `RuntimeListNode` (k_vpad.c's own definition) is typed end to end; the transformed pair is a `RuntimeSelectedPair world` local (it makes the two vectors adjacent on the stack), the colour override is an `RwRGBA` struct copy, and the render slot is read through a `slot` pointer for the colour store only (nd 2 -> 0). |
| `001EEB90` | `eff_afpack.c` | Render node set-up, P4 sibling `AfPackCreateInstance`. `effAfpackRenderTypes.h` now models the node as laid out (`RuntimeRenderNode`, typed record arrays, `RuntimeRenderConfig`'s texture descriptor, `RwRGBA` material colour); the earlier "resource pair" was the ribbon texture descriptor. Allocation goes through `DAT_00960178[0].alloc` instead of the address-cast macro. Scoped `opt_loop_invariants on` (nd 4 -> 0). |
| `001E6EA0` | `k_vpad.c` | HBN light/point spawner, P4 sibling `FldHbnSpawnLights`. `HbnHeader`/`HbnLight`/`HbnPoint`; the colour is passed as an `RwRGBA` by value (retail's `lwr`/`lwl` pair), the extended-light resource is `ResrcFldHit::materialId`, version tests are `> 0x10000` etc. (`$at` form), each loop increments its counter before the cursor (`for (;; )` body order, 21 -> 6 edits) and the resource is a local assigned before the store (the right-hand side was otherwise read before the call); scoped `opt_lifetimes on` (89 -> 21). |
| `002DCC40` | `btlSupport.c` | Battle sound slot aging, P4 sibling `btlSoundAdvanceSlotQueue`. The loop-body copy of `gBtl` is a local (`battle = gBtl;` first in the body) and scoped `opt_propagation off` makes the single-definition local a real register, which is what the old residual described (nd 8 -> 0). |
| `00191AF0` | `h_malloc.c` | `H_Malloc`, P4 sibling `poolAlloc`. The overlap walk is the inline helper `hHeapFindOverlap` (early returns), the slot claim is a second inline helper `hHeapClaim` with its own `K_Assert` line (157) and an early return, so the failing assert falls into the lock release without a goto. Retail keeps a second copy of `"h_malloc.c"` / `"malloc error
"` for the claim, so those two are `static const char[]` (the link check `no single address for a static` demoted the function until then; `docs/linking.md`). |

## Measured residuals

- `0029A690` (`btlOrder.c`, nd 5, 48/48): `i` and the masked genus swap `$t1`/`$t3`. Comparison
  spellings, `for` form, declaration order and block-scoped `i` all measured nd 5-9; the scoped
  `opt_loop_invariants on` is already in force. The hoisted `andi` temporary is numbered below `i`;
  no plausible spelling found.
- `001EDA90` (`Vpad_RefreshSelection`, nd 8, two edits): retail loads the list pointer before the
  scaled index; `+ i`, direct subscripts, a `list` local (kept across the calls, nd 172), `for`
  and every scoped pragma tie or lose.
- `0020EDF0` (`bppMain0020edf0`, nd 10, two edits): the second `if` loads `work->selectedId`
  before the unit chain. Dropping the `actionId` local (nd 490), reversing the compare, `s32`/`s16`/`u8`
  types for the local (nd 10-505) do not move it.
- `003AEA50` (`frTagTable.c`, nd 26): `ITF_MES_CMD_ARG`-style inline decode measured nd 318 (118 vs 116
  insns); sharing the fifth halfword's locals with the first four keeps nd 26.
- `00365F80` (nd 64): `s32 value` (callee's `s32` parameter) removes the `lw`-before-`addiu` row of the
  `FUN_0039f750` call (14 -> 12 edits) but needs `FUN_0038a4b0` to take `s32 *` (`mt_evtMisc.c`,
  off-limits). Retail also re-tests the `FUN_0039f750` result with a second `beqz` before reading the
  kind; a stored result (`else if (result != 0)` nd 24, a second `if` nd 15) does not reproduce it.
- `00366660` (`FUN_00366660`, nd 435): typed motion-slot playback. Needs `EvtPayloadMotion`
  (`slotPlay`), `EvtNode::motionChild[4]`, a real `EvtEventWork *` first parameter for
  `FUN_00366540`/`FUN_003976f0`. Retail keeps the animation id in `$fp` and spills the loop flag and the
  blend frames to `0xac`/`0xb0`; our allocation keeps the loop flag in `$fp` and folds the two constant
  assignments into `xor`/`sltiu`. 150 declaration orders tie (nd 435-462). Stays NONMATCHING (clean typed
  body, uninitialized `animation`/`blendFrames` read when `mode` is neither 0 nor 1 as retail does).
- `001D9310`, `001D94D0`, `001D96A0` (`k_battle.c`): retail converts `datGetMaxHp`/`datGetHp`
  results with the full `u32` -> `f32` sequence (`bltz`, `srl`/`andi`/`or`), i.e. the callee returns
  a full-width value to these callers while `g_data.h` declares `u16`. With `u32` declarations the
  body gets within 25 edits (a two-way `genusBase && resrc` flag, a `&gFldUnitsPc[i].charId` pointer
  kept across the calls, `hp / maxHp` evaluated max first) but the element address is still shared
  across the call where retail recomputes it. Same deferred ABI family as `y_misc.c FUN_0043c910`
  (`docs/recovery_playbook.md`, `datGetMaxHp`); not landed.
- `003B0430` (`_frFont.c`): glyph raster cache fill. Needs typed `fmGslCont` declarations (`fmGslContSetupSubBlocks`,
  `fmGslContDecodeRun` live only in `fmGslCont.c`), `frFontRasterLookup` returning a pointer and
  `FrFontRasterEntry::references` as a `FrFontRasterRef *`, and an uninitialized read of the slot id on
  the cache-hit path (`$s3`). Not attempted yet.

- `003AEE20` (`frTagTable.c`, nd 4, one word): stat-check tag with two local flag tables (initializers
  copied by the compiler's own loop), jump table extended to case 25. Retail copies the compare constant
  `$v1` into the pass flag in the `datGetFlag == 1` arm; `opt_common_subs off`, which the retail cursor
  reloads need, builds a fresh constant. Storing the flag and assigning it (`passed = flag`) moves the word
  to `move $s1,$v0`.
- `001EDF10` (`k_vpad.c`, 3 edits): render pass with temporary render state through
  `rwGlobals.device.{get,set}RenderState`; `RuntimeListNode` gets typed render-object slots and reset
  entries. Retail loads `node->renderObjects` before scaling the index in the final render callback.
- `001DD8E0` (`k_support.c`): party level-up check. Retail tests the loaded flag through a materialized
  compare (`sltu`), which `ready = ready != false` reproduces (a banned normalising statement; inline
  helpers give `sltu` on the individual loads instead) and compares the two level words unsigned; an
  unsigned `unk_184/unk_188` breaks the matched `func_001c65e0` (nd 1), so it stays NONMATCHING.
- `0036E2F0` (`mt_evtMain.c`, 99 edits at 230/230): poll state machine with a typed `EvtPollState`
  (node table, index, model handle); retail keeps work and a separate poll pointer in saved registers.
- `0029A690` / `0029A750` (`btlOrder.c`): the weight/loop scan colouring is a vreg numbering floor
  (`regalloc_order` shows the hoisted genus mask numbered above `i` and `actions`); `0029A750` is
  nd 120 with `opt_loop_invariants on` kept across it (it was lost to a misplaced pragma, nd 774).
- Static candidates: `build/static_pairs.py`-style scan (callee with all callers inside its unit)
  found the `mt_evtMain` statics (`FUN_00361b60`, `FUN_00366540`, `FUN_00361c30`). A static callee only
  helps when it is defined before its caller in the file.

- **Do not hold an array element in a local pointer when retail recomputes it.** mwcc's CSE is block-local:
  an address expression such as `&cell[i]` or `&table->rows[i]` is formed again after every conditional
  branch. A local `candidate`/`row` pointer keeps one value live across the branches and so changes the
  allocation; writing `cell[i]->mdl`, `table->rows[i].earlyCount` in place reproduces retail's recompute
  (`002DBB00`, `001C6720`, `001C7270`). Where retail keeps a variable across the whole body (`entry`,
  `candidate` in `001C6A20`), assign it in the loop condition (`while ((candidate = cell[i]) != NULL)`) so the
  load lands in the test block after the increment.
- Run `tools/probe_subs.py FILE FUNC --pragmas` over every NONMATCHING draft before reading a diff: it found
  exact `opt_loop_invariants on` (`001EDF10`) and `opt_common_subs off` (`001A7710`) in one pass
  (`build/batch_pragmas.py` runs it over the whole batch list).
- `tools/probe_variants.py FILE FUNC --decl-orders N` only permutes the leading uninitialised declarations of
  the function (no comment between the brace and the first declaration, no `#ifdef NON_MATCHING` guard around
  the body), and it takes the pragma state already in the file. For a function with inner-block locals, generate
  permutations of all of them at function level and score the set with `tools/fn_splice.py score`.
- `tools/regalloc_order.py --pcode` (via `build/ra_full.py`) shows which virtual register is a declared local
  and which a temporary; a pointer local that is propagated away becomes a temporary with a high number and so
  takes a low saved register. Re-insert the `#pragma` lines into the preprocessed text first (`-E` drops them).
- A byte compared in a branch: `> 1` keeps `slti $at` / `bnez $at`; `>= 2` and `< 2` give `slti $v0`.
  `datCalcRand` returns `u32`, so a signed compare with it needs `(s32)datCalcRand(n)` (precedent in
  `btlAction.c`).
- A one-case `switch` on a loaded halfword is what produces `beq $x, $y, then; b else` (retail's
  `encountId == 0x1a1` tests); an `if (== )` / `else` gives `bne`.

- **A missing header is a K&R call.** `btlActionUpdateStateReinforce` was one `andi` away from a match until
  `#include "Scene/mt_scene.h"` put `u16 MT_Scene_003b6000(u16, Model*)` in scope; an undeclared callee gets default
  promotions (`andi $a0, $s1, 0xffff` for a `u16`). Run `tools/protos_lint.py --list FILE` before reading a diff.
- **Large packet functions (500+ instructions)**: write the m2c output with one named local per packet, copy the
  sibling's block for repeated shapes (the move-speed block in `btlActionInitStateStartHome`), then run
  `tools/probe_subs.py FILE FUNC --pragmas` (or `build/pragma_grid.py`, all combinations of up to three pragmas) and
  `tools/probe_variants.py FILE FUNC --decl-orders 500`. The old per-function pragma pairs recorded by earlier contributors
  were measured against asm-only bodies and can be wrong for a real body (`0028AA20`).
- When the same condition appears in two functions with a materialized result (`addiu 1; b; daddu 0`), it is an
  inlined helper with early returns; a comma operator inside an `&&` chain is only an imitation of it.
- A `u16`/`s16` local fixes the load width (`lhu`/`lh`); to get `lh` and a re-extension at the use, hold the value in
  an `s32` and write the cast at the load and at the use (`00295160`).
- `u16` argument parameters take the register unmasked only when the argument expression is already a `u16`; a
  plain `s32` local passed to a `u16` parameter gets `andi` (`00295160`: `skillId` is `u16`).

- **Search pragma pairs and triples, not just singles.** `func_0021e170` (propagation off + pulloutconstants off),
  `effAfterRunCommands` (loop invariants on + pulloutconstants off), `func_001c6f50` (propagation off + common_subs
  off) and `func_001a7710` all closed only with a combination. `build/auto_pragma.py` wraps every NONMATCHING draft
  that has a C body with each combination of up to three of seven pragmas and prints the best edit count;
  `tools/guard_nonmatching.py`-style `#ifdef NON_MATCHING` guards must be removed first (`build/unguard.py` does it for
  the batch list: bodies stay, the `INCLUDE_ASM` fallback goes, status unchanged, because a NONMATCHING function links
  from retail's bytes anyway).
- A drafted body that uses the return value of a function the repository defines as `void` trips `defuse_check`
  (`void_used`). Retail uses `$v0`, so the definition needs the return-only fix (`func_002e3c80` now returns the packet).
- `func_001EE2E0` (`eff_afpack.c`, 16 edits, 555/555): the pack binder from the P4 twin `AfPackBindResource`. Everything
  but register colouring matches (the parameter-record and material-record counters swap `$s3`/`$s4`, and the
  `i*4` temporary that reuses the dead one); declaration permutations (6,000 of them, plus every position of the two
  counters), counter sharing and every pragma pair leave 16. `commandBytes` must be `u32` (an `s32` loads it before the
  `memcpy` source). The shared ribbon types are in `effAfpackRenderTypes.h` (`RuntimePack`, `RuntimeRibbon*`).
- `func_0019AB80` (`k_spipe.c`, 56 edits, 459/459): field shadow projection from the P4 sibling; colouring only
  (`raster`/`fadeWithDepth` swap saved registers). Needs P4's parameter aliases to be dummy temporaries, so left as is.
- `func_001B02C0` (`k_fldFrame.c`, 24 edits, 270/274): pad heading; retail recomputes `padIndex * 0x36` at each of four reads.
- `func_0010CDD0` (`h_sndcom.c`, 29 edits, 581/581): SFD decode slot update from the P4 twin `sdkSndUpdateDecodeSlots`. The exact form needs
  `(u32*)&size` (retail's size is signed; `H_Cdvd_CacheFindFile` takes `u32*`) and `(u8*)slotBase + slotIndex * sizeof`, both gate-banned. The
  structure is otherwise exact (0x1000 vs 0x10000 chunk sizes, `func_0051dbc0` variadic).

## Levers worth reusing

- `extern char *` for a string symbol makes mwcc read a gp pointer variable; use `const char[]`
  (`0036CC30`). Check data declarations before reading a register-order residual.
- `tools/regalloc_order.py` (needs the debugger checkout) turns a coloring residual into a vreg-order
  problem; run it on a reduced copy and try declaration orders in one invocation (`003B0430`).
- A function with a single retail caller in its own TU is `static`: the caller then keeps `$a`/`$t`
  registers across the `jal` (`0036F000`, `003698A0`). Check the caller list in `asm/` first.
- A local aggregate initializer is how the compiler copies pooled constants to the stack (`003AEC20`,
  `003625E0`): a byte-copy loop or three `RwV3d` loads from `DAT_` symbols in a draft are usually an
  initializer.
- A second inlined body with its own `__LINE__` assert is a `static inline` helper (`00361FE0`).
- `tools/probe_subs.py --pragmas` found `opt_loop_invariants on` (`003C23F0`) and `opt_propagation off`
  (`003B01D0`) in one run each; run it before hand-trying shapes.
- `x >= 0xbc` and `x > 0xbb` differ for a byte compared in an `else if` chain: only the second keeps the
  `slti $at` / `bnez $at` branch form (`003625E0`).
- `tools/p4_siblings.py` (project's tool, `--min 0.35` lists the low-similarity ones) pairs unmatched P3 functions with
  matched P4 bodies; at similarity >= 0.85 four of five were recovered in a day (`001E8E80`, `001EBD80`, `001EDBE0`,
  `001EEB90`, plus `0027EE00`). Port the body with P3 names, then fix the deltas in this order: assert `__LINE__`
  constants, struct roles (a `cfg` local, separate cursors), `u32` vs `s32` fields, scoped pragmas from
  `tools/pragma_search.py`. P4's `MEMBER`/cast spellings become typed fields of one shared header.
- mwcc's CSE crosses the join after an `if`: a config pointer loaded for an early flag test is reused for the later
  `sectionCount` reads (`lw $v1, 0xC($a0)`), where retail reloads. Reading the flag through the other name of the pointer
  (`work` vs the `queue` alias) breaks it without any steering.
- A pair of 12-byte locals that retail lays out adjacently (`0x60`, `0x6c`) is one `RuntimeSelectedPair`-style struct
  (`001EDBE0`); two separate `RwV3d` locals leave a 4-byte gap.
- `u8 colors[2][4]` explains `(k >> 1) * 8 + (k & 1) * 4` indexing (`001EE2E0`): index the colour pair table instead of
  doing stride arithmetic.
- A single-definition local is not a register until propagation is off: `battle = gBtl;` copies a global into a local that later
  statements do not use, so mwcc folds it away; scoped `opt_propagation off` keeps it (`002DCC40`). Look for "retail keeps a
  copy of X in a scratch register" in old residual notes.
- Two copies of one string in retail (the same text at two retail addresses) are two statics in the source; the link report's "no
  single address for a static" is the symptom (`00191AF0`). An inline helper with its own `K_Assert` line and an early return replaces a
  goto into a shared tail.
- Keep searches bounded: `probe_variants --jobs 4`, one verify at a time per worktree (shared 32 GB machine).

## Gates

- Batch 1 (through `fef90ec7b`, merged with `p3fes-complete` `6dc4ec1fb`): 9,529 MATCH, 4,515 NONMATCHING,
  2 STUB, 1 existing CRI SIZE_MISMATCH; first-party 7,340 MATCH. Plausibility/callcast/unions 0, names,
  reloc (0 wrong call targets), literals (2,331 functions, 0 mismatches), defuse, protos exit 0; both
  checksums OK; 247/247 eligible units, 26 demotions.
- Batch 2 (through the protos commit after `68ac49c91`, merged with the `p3fes-complete` of the 667ef2bbb
  cherry-pick): 9,570 MATCH, 4,474 NONMATCHING, 2 STUB, the same CRI SIZE_MISMATCH; first-party 7,381
  MATCH. No MATCH lost against `merged318`; my 11 recoveries all MATCH. Plausibility/callcast/unions 0,
  names clean, reloc 0, literals (2,352 functions, 2,416 distinct literals, 0 mismatches), defuse 0,
  protos exit 0 (the new typed bodies needed prototypes for `FUN_00397450`, `MT_Scene_CreateResModelNpc`,
  `FUN_0038f8c0`, `func_0018bee0`, `func_004cb930`, `FUN_003b35e0`), both checksums OK, 247/247 eligible
  units, 26 demotions, none new.
- Batch 3 (through `a932616a0`, merged with `p3fes-complete` `cbdf56e05`): 9,622 MATCH, 4,422 NONMATCHING,
  2 STUB, the same CRI SIZE_MISMATCH; first-party 7,433 MATCH (90.3%). No MATCH lost against `merged318`;
  20 of the 126 batch functions are MATCH. Plausibility/callcast/unions 0, names clean, reloc 0, literals (2,386
  functions, 2,542 distinct literals, 0 mismatches), defuse 0, protos exit 0, both checksums OK, 247/247
  eligible units, 26 demotions, none new.
- Batch 4 (through `b11e3d27d` plus the merge of `p3fes-complete`): 9,658 MATCH, 4,386 NONMATCHING, 2 STUB, the same
  CRI SIZE_MISMATCH; first-party 7,469 MATCH (90.8%). No MATCH lost against `merged318`; 25 of the 126 batch
  functions are MATCH. Plausibility/callcast/unions 0, names clean, reloc 0, literals (2,409 functions, 2,616 distinct
  literals, 0 mismatches), defuse 0, protos exit 0, both checksums OK, 247/247 eligible units, 26 demotions, none new.
- Batch 5 (through `bd815a921`, merged with `p3fes-complete` `5b1513e06`): 9,693 MATCH, 4,351 NONMATCHING, 2 STUB, the
  same CRI SIZE_MISMATCH; first-party 7,504 MATCH (91.2%). No MATCH lost against `merged318`; 27 of the 126 batch
  functions are MATCH. Plausibility/callcast/unions 0, names clean, reloc 0, literals (2,419 functions, 2,626
  distinct literals, 0 mismatches), defuse 0 (after the `func_002e3c80` return fix), protos exit 0, both checksums OK,
  247/247 eligible units, 26 demotions, none new.
- Batch 6 (through `42938c976`, merged with `p3fes-complete` `d35520ae1`): 9,772 MATCH, first-party 7,583 MATCH (92.2%),
  643 NONMATCHING, the same CRI SIZE_MISMATCH. No MATCH lost against `merged318` (the seven missing keys are
  functions other batches renamed or I moved to `mt_evtMain.c`); 32 of the 126 batch functions are MATCH. Plausibility/
  callcast/unions 0, names clean, reloc 0, literals (2,439 functions, 2,649 distinct literals, 0 mismatches), defuse 0,
  protos exit 0, both checksums OK, 247/247 eligible units, 26 demotions, none new.
- Batch 7 (through `639a48c64`, merged with `p3fes-complete`): 7,599 first-party MATCH (92.4%), 627 NONMATCHING, the same CRI
  SIZE_MISMATCH; 35 of the 126 batch functions are MATCH. No MATCH lost against `merged318` (only the three functions I moved to
  `mt_evtMain.c`, which are MATCH there). Plausibility/callcast/unions 0, names clean, reloc 0, literals (2,443 functions, 2,671
  distinct literals, 0 mismatches), defuse 0, protos exit 0, both checksums OK, 247/247 eligible units, 26 demotions, none new.

## an earlier batch (batch 14, continuing batch 13)

Batch file: 92 first-party functions (62 assembly-only), re-sorted biggest first after the priority change to code bytes. Work
order: the P4 sibling of the largest function that has one, then the near-misses, then mid-size assembly-only functions whose
m2c draft is already close to typed. Levers used: `tools/probe_variants.py --subs` sweeps (one-edit spellings and declaration
orders in one run), `tools/pragma_search.py`, and typing the draft's stack aggregates first.

### Recoveries (batch 1)

| Address | Source | Bytes | Result | Reconstruction |
|---|---|---|---|---|
| `001E2430` | `k_vpad.c` | 992 | MATCH | Field resource snapshot (NPC list into `FieldRuntimeResourceNode`, position-task list into `FieldRuntimeTaskNode`). `ResrcModelNpc` gets its field-runtime bytes (`fieldType` u16, `sourceType` u8, `fieldValue`). The three axis `RwV3d` initializers sit in a nested block after `func_001e2a20` (retail copies them there), `tolerance` is declared after them (stack order x, y, z, tolerance), the flag word is a temporary (`flags = ...->flags | 0x20003` then a second `K_Draw_GetPositionMatrix` for the store) and the position copy is a struct assignment; scoped `opt_propagation off` (14 -> 6 edits, the struct copy closed the last six). |
| `00254B90` | `sfl_card.c` | 640 | MATCH | Visible card node distance sort: leaves collected per node, distance to the camera (`RwFrameGetLTM(camera frame)->pos`), bubble sort over distance/leaf/node arrays, then each node's panels are drawn. Locals declared `panelCount, leafCount, delta, distance[6], panels[8], leaves[8], ordered[8]` give retail's stack layout; `count - 1` is written in both loop conditions (a `last` variable cost 20 edits), scoped `opt_loop_invariants on`, and a `leaf` pointer local (`leaf = leaves[i]`) closes the last 12 edits. |

### Typed bodies landed with a measured residual (assembly-only before)

| Address | Source | Bytes | Residual |
|---|---|---|---|
| `001E9AF0` | `k_vpad.c` | 7,728 | (batch 1 state; MATCH in batch 2, below) 1930/1930 instructions, 67 edits. Port of the P4 sibling `effAfterRebuildTrailMesh` (sim 1.0) with `RuntimeInterpolation` typed through its ring fields (`vectors[2]`, `offsets[2][2]`, `count`, `writeIndex`) and `RuntimeQuadRender` (`vertexCount`, `lockedSinceLastInst`). Scoped `opt_lifetimes on` + `opt_loop_invariants on` (pragma_search, 890 -> 67). Colour calls need `func_001ed0f0(work, channel, amount, output)` (P4's parameter order; the old `amount`-first order costs 12 edits). What is left is scheduling: retail loads the ring base before scaling the ring index at the three control-point reads and scales the final index first in mode 2; statement order, declaration order and the P4 byte-offset spelling all measure 67. |
| `001E58D0` | `k_vpad.c` | 1,840 | 451/456 instructions, 24 edits. Field placement editor (stick move/rotate of the marker, L1/R2 raise/lower, commit into `FieldRuntimeTaskNode`). The block-scoped `RwV3d` locals (`direction`, `stick = {0}`, `axis`, two position pairs, `rotation`) give retail's 0x100 frame. Open: retail tests the window result as `beq +4; b exit`, and copies the marker position with three loads then three stores. |
| `00110650` | `uttmx.c` | 384 | 95/95 instructions, 28 edits of float colouring (`MaestroBrush`/`MaestroBounds`; scoped `opt_propagation off`). 270 statement and declaration orders leave 28. |
| `00298610` | `btlAction.c` | 2,784 | 9 -> 1 edit. The result entry is read in place (`&targetAction->results[k]` at the three uses) instead of through a `result` local: that moved the three spill slots. The last edit is the command id (`$s3`, masked in place) that retail passes to `btlFormationFormatName`; 96 type/cast/use combinations measure 1 or worse. |

### Measured residuals and dead ends

- `00296890` (`btlActionUpdateStateEscape`, 20 edits at 763/763): the swap of `$s0`/`$s2` between the party-scan cursor and `allDown`
  does not move with 600 declaration orders, with a second scan variable, or with the cursor renamed; the vreg numbering follows first
  mention, not declaration.
- `func_001ed0f0` parameter order: retail's argument evaluation order for the colour call is `(work, channel, amount, output)`;
  `func_001e8e80` (MATCH) is unaffected by the swap.
- A `RuntimeWork` -> `RuntimeInterpolation` retyping of `func_001e8e80`'s parameter breaks the match: its `queue = (cast)work` alias is a
  second register in retail, so the cast is not removable.
- `001E9AF0` pragma search: `opt_dead_assignments off` and `opt_pulloutconstants off` from the P4 sibling are not needed in P3 (67 edits
  with only `opt_lifetimes on` + `opt_loop_invariants on`).
- Shapes worth remembering: an in-place `andi $sN,$sN,0xffff` before a `u16` argument means the source variable is passed straight
  into the call; a local pointer kept across a load (`leaf = leaves[i]`) fixes an `addiu` + zero-displacement load; block-scoped aggregate
  initializers copy at the start of their block (after earlier statements), function-scope ones at entry.

### Gates (an earlier batch batch 1, merged with `p3fes-complete` `4c361e5bd`)

7,636 first-party MATCH (92.8%), 590 NONMATCHING, 1 SIZE_MISMATCH (CRI); 9,825 MATCH overall. No MATCH lost against `merged318`
except the three functions moved to `mt_evtMain.c` earlier. Plausibility/callcast/unions 0, names clean, reloc 0, literals (2,458
functions, 2,884 distinct literals, 0 mismatches), defuse 0, protos lint at baseline (the new `kwlnGetMainCamera` call in
`sfl_card.c` needed `Kernel/Kwln/kwln.h`), both checksums OK, 247/247 eligible units, 26 demotions, none new.
Bytes recovered to MATCH this batch: 1,632 (2 functions); typed C bodies landed for 9,952 bytes of previously assembly-only
or untyped code (`001E9AF0`, `001E58D0`, `00110650`).

### Batch 2

| Address | Source | Bytes | Result | Reconstruction |
|---|---|---|---|---|
| `001E9AF0` | `k_vpad.c` | 7,728 | MATCH | Batch 1's 67 edits closed in two moves. (1) The ring base is read into a `ring` local after the two section indices are formed and before the first scaled access (`ring = queue->vectors[side]; pa = &ring[ia]; ... pb = &ring[ib]`): retail loads the base before scaling the index, and the register split of `ia`/`ring` follows from that order (67 -> 31). (2) Case 1's colour-tail row copy is written through `vertexBase[countOrAddress - 3] = queue->vectors[0][index]` instead of a `row` pointer (the P4 sibling's dead `srcOff` index multiply is what that order reproduces), and the colour average is `colors[index - 1].r = (colors[index - 3].r + colors[index - 2].r) >> 1` with no byte cursor (31 -> 0). The colour parts are typed as `RwRGBA` records: `RuntimeQuadRender::colors` is `RwRGBA*`, `func_001ed0f0` writes an `RwRGBA*`, and the stride-4 cursor (`colorCursor++` in the call) needs no cast; `func_001e8e80` and `func_001ed8a0` follow (both stay MATCH). |

| Address | Source | Bytes | Residual |
|---|---|---|---|
| `00253A40` | `sfl_card.c` | 4,432 | 1108/1108 instructions, 21 edits (assembly-only before): card game controller update. `SflCardWork` gets `frameCounter`, `fadeAlpha` (s32), `shuffleDelay`, s32 `timer` and node `alpha` (retail converts them with the signed `cvt.s.w`/`cvt.w.s`). What took it from 511 to 21 edits: the `axis` initializer in a block after the work load (copied there), declaration order `panelCount, position, screen, panels, nodes` (stack layout), an empty `case 0:` so the five-case `switch (work->state)` becomes a jump table, `!(~flags & 0x40)` spelling, a `fade` local before `256.0f * (1.0f - fade)`, scoped `opt_loop_invariants on` (hoists the loop-invariant alpha), `gcPose00250ef0(pose, scale)` argument order. Open: retail loads the fourth argument of `bpTexBuildPosition(position, i, panels[0], work->nodeCount)` after the panel pointer at all three call sites; casts, a source local and `u32` spellings all measure the same. |

Name/role lookup tip (from an earlier batch): P4's `mtMiscBuildScene` (`Event/mt_misc_inferred_002962f0.c`, 0x00296850) is the sibling of `003912f0` (structural similarity only 0.43: the P3 middle section adds the social-link and calendar variable set-up); the first and last thirds line up call for call.

Other measured notes: `bpTexBuildPosition`'s declaration lives in `bp_tex.h`, so the file-local externs were stale; `gcPose00250b90` takes one argument (the m2c context guessed two; `defuse_check` caught it).

Gates (batch 2, merged with `p3fes-complete`): 7,643 first-party MATCH (92.9%), 583 NONMATCHING, 1 SIZE_MISMATCH (CRI). No MATCH lost against `merged318` except the three `mt_evtMain` moves. Plausibility/callcast/unions 0, names clean, reloc 0, literals (2,464 functions, 2,920 distinct literals, 0 mismatches), defuse 0 (after the `gcPose00250b90` arity fix), protos lint at baseline, both checksums OK, 247/247 eligible units, 26 demotions, none new. Bytes to MATCH this batch: 7,728; cumulative an earlier batch MATCH bytes 9,360 (3 functions).

### Batch 3 (name/role lookup)

| Address | Source | Bytes | Residual |
|---|---|---|---|
| `001D4610` | `k_fldFilter.c` | 2,736 | 682/682 instructions, 195 edits (assembly-only before). `K_FldFilter_Main` is the P3 twin of P4's `FldColorCrossfadeStep` (found by role: same cross-fade of two filter records over a 7x8 cell grid, P4 draws through a prim queue, P3 through `rwGlobals.device`). `SFilterRecord` becomes `{ type; u32 colors[8][9]; }` (0x124 bytes), the brightness bias is a new registered `sFilterBrightness` (0x007ce29c), the sixteen-byte colour scratch is a block-scoped `u8 bytes[16] = {0}` (the guarded zero loop is the aggregate initializer), scoped `opt_loop_invariants on` (501 -> 195). Open: retail keeps `index * 0x124 + row * 0x24` for the current and previous records as integers spilled across the cell loop and re-adds the reloaded file base per cell, hoists the `setRenderState` address into `$s0` for the five state calls, and computes both record offsets before the loops; the typed `record->colors[i][j]` form hoists neither. The byte-offset form that matches P4 is the stride arithmetic the gate bans. |

Measured but not attempted: `FUN_001d5220` (field camera follow/point switch, 1,984 B) mixes a point-to-line projection (`mula/madda/madd` dot products) with three debug `printf`s of the fractions; `003912f0` needs a hybrid port (P4 `mtMiscBuildScene` for the head and the per-type record loops, m2c for the social-link/calendar variable block, 0x88..0x11e of `s16` stack arrays).

### Batch 4 (large functions, byte priority)

| Address | Source | Bytes | Result | Reconstruction |
|---|---|---|---|---|
| `003912F0` | `mt_evtLoadSave.c` | 11,072 | MATCH (assembly-only before) | Scene event loader: one typed loop per node kind (0x31, 0x22, 0x26 ... 0x32, 0xA with the three slots, 4, 5, 0x13, 6, 7, 0x1C, 0x1D), the message-window social-link block, and the final `FUN_0038d6b0(i, -1)` reset. Types: `EvtSceneInfo` (0x24-byte frame range and menu settings stored in the scene file, copied whole into `EvtEventWork.sceneInfo`; the loose `word3c`/`word40`/`byte46`/`half48`/`flags4c` fields moved into it with names `fieldMajor`/`fieldMinor`/`fieldArg2`/`fieldArg3`/`options`, 12 + 7 pure renames in `mt_evtMain.c` / `mt_evtMenu.c`), `EvtSceneSource` gained `names`, `nameRefs`, `nameCount`, `times`, `altRecords`/`altRecordCount` (the format >= 6 record table of kinds 5 and 0x13), `pathBlocks`; `EvtSceneRecord::value` and the packed `value` are `s16`; new `EvtChildPayload` views for kinds 4, 5 and 0xA. Mixed-width copies go through block-scoped `EvtShortQuad` locals with scoped `opt_propagation off`; scoped `opt_lifetimes on` + `opt_loop_invariants on`. What closed it, in order: (1) the seven stack quads of the later kinds are function-scope locals (declared before the block-scoped ones they sit above in retail), which fixes all 18 stack slots (842 -> 716 edits); (2) `opt_lifetimes on` splits the webs (716 -> 258); (3) per-section index/node variable identity (`j`/`node` for the 0x22..0x32 loops, `i`/`parent` for 0x31 and kind 5) decides which s-register each loop gets (258 -> 102); (4) a `duration` local joined before the store, an `s32 socialLink`, an `s8 arcana`, an `s32 eventIndex` loaded before the first lookup call (102 -> 51); (5) `source->altRecords[i].x` spelled in full instead of through a `record` pointer (51 -> 12); (6) an `s16 last = value - 1` computed before the branch of kind 6 (12 -> 0). Prototypes: `FUN_00172c50` returns `u8*` (matching datSocial.c), `FUN_00361fe0`, `FUN_0039eef0`, `evtMessageWindowRecordCount` (signed here). |
| `0028EB50` | `btlAction.c` | 8,320 | NONMATCHING, 573 edits of 2,080 (was assembly-only; object 8,188 B) | `btlActionUpdateStateAttack`: typed port from the m2c draft (the P4 sibling `btlActionAttackUpdate` is a different program, similarity 0.57 but raw-offset code). Per-hit animation selection, the three `switch`es, the camera/formation/cue packet chains and the voice block use `BtlAction`, `BtlTargetResult`, `BtlPacket` and `gBtl->effectFormations[n]` (0xC4C = 10, 0xC54 = 12, 0xC58 = 13, 0xC8C = 26, 0xC90 = 27, 0xCF0/4/8 = 51/52/53). `BtlTargetResult::callbackResult` is `s8` (retail loads it signed; drops an `(s8)` cast in `btlActionUpdateStateSummon`'s neighbour), `FUN_0028a540` writes `s16*`. New typed tables `iGpffffb7d4`/`iGpffffb7d8` (per-weapon / per-character hit timing, `BtlAttackTiming`), `iGpffffb794` (weapon animation ids), `iGpffff9838` (enemy timing). Shapes: `opt_lifetimes on` 956 -> 675; no `result` pointer (retail keeps `targetAction + resultIndex * 0x1c` as a 128-bit spill, the CSE of `targetAction->results[resultIndex]`); a float accumulator `damageAcc` (`add.s $f21`) passed as `(s16)damageAcc`; a small `switch` with ascending cases (`case 4: case 5: case 6:`) compiles to retail's descending `beq 6 / beq 5 / beq 4; b default` chain (the `||` and `!=`/`&&` spellings do not); `default:` first in a switch whose default is tested first. Open: retail holds `hitDuration` in `$fp` and `animPacket` in its stack slot (`0x28C`), ours the reverse; the s16 locals are spilled to their own halfword slots in retail (`sh`/`lh` at 0x1C0, 0x1D0, 0x1E0, 0x190, 0x180) but kept in registers here; `pulloutconstants off` + `propagation off` would take it to 564. |

Gates after batch 4 (merged tree, tip `e1f7876e6`): 7,644 first-party MATCH (92.9%), 582 NONMATCHING, 1 SIZE_MISMATCH (CRI); no per-function status change besides `003912F0` NONMATCHING -> MATCH. Plausibility/callcast/unions 0, reloc 0, literals 0 mismatches, defuse 0, protos lint at baseline (70 units / 440 calls), both checksums OK, 26 demotions (none new). Bytes to MATCH this batch: 11,072; cumulative an earlier batch MATCH bytes 20,432 (4 functions); typed NONMATCHING bodies landed: 10,320 + 8,320 = 18,640 B.

| `00290BE0` | `btlAction.c` | 16,688 | NONMATCHING, 1,413 edits of 4,170 (was assembly-only; object 16,588 B) | `btlActionUpdateStateSkill`: typed port from the m2c draft, same conventions as the attack state (named packet locals, `gBtl->effectFormations[n]`: 0xC94 = 28, 0xC98 = 29, 0xC9C = 30, 0xCA8 = 33, 0xCB0 = 35, 0xCEC = 50, 0xCF8/CFC/D00/D04 = 53/54/55/56, 0xD0C = 58). Three branches on the cast kind (`isMagic`, `isPersona`, `skillClass`) plus the weapon variant, the per-target packet chains with the contact/formation packets, the result loop, and the voice/revive tail; ~45 new file-local externs (`btlUnit002843e0`, `func_002b8900`, ... from the m2c draft) and two gp tables (`iGpffffb728[charId].flags18`, `iGpffffb714[charId].flags`). Scoped `opt_lifetimes on` takes it from 2,815 to 1,430 edits (object 4,278 -> 4,152 instructions against 4,170); `actorKind` is `s8` (retail `lb`), the u16 `mode` is separate from the `s32` temporaries the m2c draft merged into it. Open: the same halfword-slot spills as the attack state, `chainUID` held in its stack slot, and the `beq +4; b` chains over `charId` that retail has (switch statements) and ours folds to a single `bne`. |

Gates after the skill state (tip `03b8927fa`): 7,644 MATCH / 582 NONMATCHING / 1 SIZE_MISMATCH, no per-function status change from the batch 4 tip; plausibility/callcast/unions 0, protos lint at baseline, reloc 0, literals 0 mismatches, defuse 0, both checksums OK, 26 demotions (none new). Typed NONMATCHING bytes landed this batch: 8,320 + 16,688 = 25,008; cumulative typed NONMATCHING bodies 10,320 + 25,008 = 35,328 B, cumulative MATCH bytes 20,432.

### Batch 5 (merged with `p3fes-complete` `139810af5`)

| Address | Source | Bytes | Result | Reconstruction |
|---|---|---|---|---|
| `001DA020` | `k_support.c` | 9,936 | MATCH (assembly-only before) | `K_Footstep_Update`: floor-material lookup (`D_0067EF00` page table, then the field-hit resource triangles through `K_FldFrame_IsPointInTriangle`), then `switch (charId)` with a per-character `if (type == 9) ... else if (type == 1)` chain. The per-kind `switch (id & 0xff)` arms and 35 leaf sound plays call the existing `K_Footstep_Play(resTypeId, material, variant)` helper, now `static inline`. Closed by: the type test is an `if`/`else if` pair (a two-case `switch` gives `beq/beq/b`); `(material << 2) + *counter` (the `material * 4 + *counter` spelling swaps the `addu` operands in all 35 leaves); the helper's `count = *counter + 1` as an `s32`. A frame-window inline helper was measured and is worse (851 edits), so the float windows are spelled out. Dead `FootstepAnimSelector`/`K_Footstep_IsFrameWindow` and the stale W419/W422 notes are gone. |
| `0028EB50` | `btlAction.c` | 8,320 | NONMATCHING, 448 edits of 2,078 (was 467) | scoped `opt_propagation off` + `opt_pulloutconstants off` (measured `pragma_search`, 467 -> 448); two further 250-order and one 400-random declaration-order searches found nothing better |
| `00290BE0` | `btlAction.c` | 16,688 | NONMATCHING, 1,000 edits of 4,170 (was 1,013) | two single-case-set `charId` tests are one-arm `switch` statements, matching retail's `beq` chain |

Gates after batch 5 (merged tree, tip after `a90ce42e1`): 7,676 first-party MATCH (93.3%), 550 NONMATCHING, 1 SIZE_MISMATCH (CRI); against `merged375.json` (9,864 whole-repo MATCH) the full verify reports 9,865 MATCH, 0 lost, +1 gained (`001DA020`). Plausibility/callcast/unions 0 new flagged (4,483 tagged-union findings), protos lint at baseline (69 units / 424 calls), `ninja reloc` 0, `ninja defuse` 0, literals 0 mismatches (0 stale after `build/verify.json` is refreshed), both checksums OK, 247 C objects linked, 26 demotions.

Byte tally (an earlier batch): cumulative MATCH 30,368 B (992 + 640 + 7,728 + 11,072 + 9,936); typed NONMATCHING bodies 44,528 B (Attack 8,320, Skill 16,688, `FUN_00369a20` 9,200, `001D4610` and earlier batches 10,320).

### Batch 6 (merged with `p3fes-complete` `e666a00f5`)

| Address | Source | Bytes | Result | Reconstruction |
|---|---|---|---|---|
| `001C8620` | `k_event.c` | 20,304 | NONMATCHING, 945 edits of 5,073 (was assembly-only; object 5,070 instructions) | `K_FldEvent_UpdateFldEventTask`: the field event state machine (idle checks, field hits, object/npc scripts, attack swing, battle start and return, camp menu, time limit). New types: `FldEvent` (0x120: `BtlStartInfo startInfo`, `FldEventCameraState camera` (the 0x60-byte record `func_001d68e0` saves), `FldEventWeaponTiming*` into the gp table at 0x7ce294, prompt/animation/swing members), `FldHitRecord` (0x2c, `Field.tableData`), `ResrcNpcTalkA/B` with `talkKind/talkA/talkB` on `ResrcModelNpc`, `Field` task members (`unk_1c`, `unk_20`, `bgmStreamTask`, `unk_10d4[4]`, `unk_10e4[0x18]`). `BtlStartInfo` moved to `Battle/btlStartInfo.h` (extra unit slot `f32 distance`); `func_001c7830` fills it (status-identical). Residual: `fldEventTask`/`work` colouring swap ($s7 holds attackPending in retail), stack slot order, one pointer less in the grid scan, the 8-byte by-value map name copy; the comma in the npc prompt condition and six `goto` joins are documented in the function comment. Closing shapes found: `> -1` (not `>= 0`) for the s16 enemy-slot tests, `j = 0` in the empty then-arm, `s32` returns for the two id getters, separate effect-position locals (frame 0x320 -> 0x340 of 0x360), decl-order search 1,016 -> 945. |
| `001DA020` | `k_support.c` | 9,936 | MATCH | see batch 5; the `K_Footstep_Play` inline helper now carries its evidence note |

Gates (merged tree, tip after `b979e7dae`): full verify against `merged375`: 0 lost; plausibility/callcast/unions 0 new flagged, protos lint at baseline (`k_event.c` 3 -> 0 undeclared calls: the gate reports one unit below baseline; `--write-baseline` would ratchet it), reloc 0, defuse 0, literals 0 mismatches, both checksums OK.

Measured and left alone (small closes): `FUN_00369a20` (8 edits: `$a1`/`$a3` node register, two argument load orders; a 150-order declaration search and two `node` respellings did not move it), `FUN_003aee20` (1 edit: needs `opt_common_subs` on for the constant copy and off for the cursor reloads; with the pragma removed it is 7 edits), `00298610` (1 edit, 96 variants already measured). `003628f0`/`003638e0`/`0036be60` in `mt_evtMain.c` and the `bpp_panel`/`br_item`/`sfl_root` bodies use PS2 `adda.s`/`madd.s` multiply-accumulate pairs that m2c cannot decode.

Byte tally (an earlier batch): cumulative MATCH 30,368 B (5 functions); typed NONMATCHING bodies 64,832 B (Attack 8,320, Skill 16,688, `FUN_00369a20` 9,200, `K_FldEvent_UpdateFldEventTask` 20,304, `001D4610` and earlier batches 10,320).

### Batch 6 addendum (`mt_evtMain.c` event-player functions)

| Address | Source | Bytes | Result | Reconstruction |
|---|---|---|---|---|
| `0036E690` | `mt_evtMain.c` | 1,696 | **MATCH** (assembly-only before) | `FUN_0036e690`, the per-frame state of the event player: pause/skip/step buttons, the `gPads` justPressed/pressed tests, the frame advance with the loop/end rules, the fade-out and return of the next state function. Closed by `work->frame > 0x1e` (`>= 0x1f` gives `slti $v0` instead of retail's `slti $at`), `EvtEventWork.limitMax` as `s32` (the frame tests are signed), and `MT_Scene_GetResManager` for the manager test. |
| `003628F0` | `mt_evtMain.c` | 1,584 | NONMATCHING, 21 edits of 395 | event debug camera (stick moves resource 0x1e59 along its own axes, three stored viewpoints on the select combination). `pos += 10.0f * axis` writes the `mtc1 $zero; adda.s; madd.s` accumulator chain by itself (docs/matching-levers.md H.4/H.5); the pad words are `gPads[HPAD_PORT_1]` fields (`pressed`, `justReleased`, `lstickX/Y`, `rstickX/Y`), and `> 0xbb` replaces `>= 0xbc` (46 -> 21 edits). `opt_pulloutconstants off` scoped. |
| `00363030` | `mt_evtMain.c` | 2,224 | NONMATCHING, 48 edits of 553 | one-shot node player: C-EVENT, ADX_SE, SPU_SE, ADX_BGM, QUAKE, PADACT, MOVIE and the four jump kinds. The retail dispatch is a beq chain over every kind, so the unhandled kinds are explicit empty cases written in source order. Two retail call shapes are old-style declarations with the retail addresses cited in the file (`FUN_0039e1b0` at 0x3631e8, `FUN_003952b0` at 0x3633d8). |

Measured and left: the commit/transfer handlers `FUN_0036be60`, `FUN_00368f20`, `FUN_00369320`, `FUN_003674b0` write child payload bytes at (field kind, node kind)-dependent offsets (several at `child + menu->word114`), which needs payload members for kinds that only exist as opaque padding so far; `FUN_003638e0` and `FUN_0036d5f0` are loop/goto heavy.

Gates (tip `c243658a2`, merged with `p3fes-complete` `814892957`): 7,703 first-party MATCH (93.6%), 523 NONMATCHING, 1 SIZE_MISMATCH; full verify 0 lost against `merged375`; plausibility/callcast/unions 0 new flagged; protos lint 69 units / 421 calls (gate passes, one unit below its baseline); `ninja reloc literals defuse` clean (defuse conflicts 0); both checksums OK.

Byte tally (an earlier batch): cumulative MATCH 32,064 B (6 functions: 992 + 640 + 7,728 + 11,072 + 9,936 + 1,696); typed NONMATCHING bodies 69,000 B (Attack 8,320, Skill 16,688, `FUN_00369a20` 9,200, `K_FldEvent_UpdateFldEventTask` 20,304, `00363030` 2,224, `003628F0` 1,584, `001D4610` and earlier batches 10,320).
