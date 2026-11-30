# Recovery inventory

Continues after an earlier batch's notes (`yajima-recoveries-5.md`); `kfldevent-and-btlaction-recoveries.md` holds the history
of `K_FldEvent_UpdateFldEventTask` up to 24 edits.

## Batch 1

| Address | Unit | Bytes | Before | What closed it |
|---|---|---|---|---|
| `001C8620` | k_event | 20,304 | 24 edits (two "floor items") | `K_FldEvent_UpdateFldEventTask`. Both items are literal jumps of the source: `goto swing` from the attack test's target check (a second label, reviewed in `config/goto_allowlist.txt`), and `if (flagIndex < flagCount) goto noFldHit;` after the required-flag loop (retail's never-taken second `bnez`). `k_event.c` is 33/33. |

### The two items, as retail has them

1. **Attack test**, `0x001C8DB4..0x001C8DD4`: `andi v0,pad,0x40; beqz v0,L; lw v0,target; bnez v0,0x001CA5A8; addiu s7,1; L:`. One
   pad test, the `attackPending` store *after* the target test, no test where the event checks begin: `if (pad & 0x40) { if
   (work->target != NULL) <jump into the swing>; attackPending = 1; }`.
2. **Required-flag loop**, `0x001C9DC4..0x001C9DF4`: the body leaves through `beqz` `0x001C9DD8 -> 0x001CA404`; after the back
   edge (`bnez v0,.-9` at `0x001C9DE8`) retail has a second `bnez v0` on the same `sltu` result, `0x001C9DF0 -> 0x001CA404`,
   which can never be taken. It is a forward branch, not a back edge. The area test leaves to the same place (`0x001CA0A4`).

### Lever: b210 does not thread a jump through a test (matching-levers D.12, `tools/jump_thread_lab.py`)

b210 chains a branch to an unconditional branch and nothing more. Measured with pairs of functions (structured form / the
same flow with the direct jump), unit flags of k_event.c:

| Structured form | Result | Cost |
|---|---|---|
| a state value assigned per arm, tested at the join (`pending = 2; ... if (pending != 2)`) | store and test kept | +6 instructions |
| a flag of the block set in one arm | store and test kept | +6 |
| an inline predicate with an early `return 0` | the result is materialised and tested at the call | +6 |
| a second test of the guarding condition (`if (!(pad & 0x40) \|\| !target) { if (pad & 0x40) ...`) | a second branch on the shared `andi` | +2 |
| a `break` followed by a re-test of the loop condition | the break lands on a recomputed `sltu` | +1 |

A jump out of the loop body plus the re-test gives `sltu; bnez back; bnez forward` on one compare, which is retail. Retail's own
`K_FldEvent_IsPcNearSceneModel` shows the same thing: its `near = 0` arms branch to the `near == 1` test
(`0x001C8F64 -> 0x001C9048`), not past it.

Consequence: every direct jump in retail is a jump the source wrote. Before writing a `goto`, rule out the three structured
sources of one, each visible in the binary: a backward branch enclosing the site (a loop and a `break`/`continue`), a
jump-table entry at the target (a fallthrough), an inline's `return` (it jumps to the statement after the call; a returned
value is tested there). For K_FldEvent none applies: the six backward branches of case 1 are its inner loops, the state table
has no entry at the swing, and an inline cannot own either region because the handled exits inside both are literal branches
to the end of the switch (`0x001CD48C`) and `fldHit`/`flagIds`/`areaCenter` are the caller's first frame slots
(`0x35C/0x350/0x340`).

Measured on the matching body (edit instructions, `tools/fnalign.py`): the `||` block with a second pad test 17, a state
value 648 (the colouring moves), a per-arm flag 22, an inline predicate 20; loop `break` 27, no re-test 28, `!=` re-test 1
(`bne`), a visibility flag for the area guard 34. A pragma sweep on the `break` form (optimization_level 2/3/4, propagation,
common_subs, dead_code, dead_assignments, rebuildconditionals, peephole, strength reduction, unroll, vectorize,
optimize_for_size) never gives the direct exit.

### Project rulings recorded

- The never-taken `bnez` at `0x001C9DF0` is structural evidence of a source re-test: written plainly, address cited.
- A second label is a **reasoned exception**, not a new rule: the one-label rule exists to stop gotos that imitate structure,
  and here the goto is the original construct. Conditions: forward only, never into a loop or into a case body from outside;
  each goto carries `/* direct jump: retail <from> -> <to>; b210 does not thread (tools/jump_thread_lab.py); structured forms
  measured: ... */`; the facts are in the function's comment block; the micro-test is committed; the exception is recorded
  per site, not by weakening the gate. The assignment-in-condition form (`target == NULL && (attackPending = 1)`) is not used.
- Gate mechanism: `config/goto_allowlist.txt` (`file | FUN address | label | reason`). `tools/plausibility_audit.py` takes a
  `goto L;` off the count only when the same line carries the `direct jump:` note **and** (file, function, L) is listed.
  The three `noFldHit` jumps keep the documented `shared exit:` form (one label, three guards), so the only listed label is
  `swing`. Tests: `tests/test_plausibility_audit.py` `DirectJumpGoto` (listed passes; unlisted function, file or label, a
  missing or misplaced note and an unmarked helper fail; a stale entry fails).

### Also in this batch

- Two stale sentences of the function comment are gone (`K_Fldrc_IsFldPacLoaded` returns `u32` now; retail masks the weapon
  index for `func_003196f0`/`mdl00319770`, `andi $a1,$s0,0xFFFF`, as the `u16` prototype gives).
- The brief asked whether any K_FldEvent residual was a narrow-parameter issue: none was; `FUN_00453470` no longer differs.

## Gates (batch 1, on top of the merge with `p3fes-complete` `264cfeaa9`)

Full verify 14,047 rows, 10,234 MATCH: one status difference against `merged477.json`, `K_FldEvent_UpdateFldEventTask`
NONMATCHING -> MATCH; plausibility `--gate --callcast --unions --puns --launder --pragmas` 0 new, 0 grandfathered; name gate and
name_dupes clean; reloc exit 0; literals 0 mismatches (3,962 distinct); defuse 0; protos_lint exit 0 (311 calls); nulscan 0;
`python configure.py && ninja` both checksums OK, 9,359 functions from C, 26 demotions; `link_report --explain
src/Kosaka/Field/k_event.c` clean; `tools/jump_thread_lab.py` exit 0; `tests/test_plausibility_audit.py` 56 passed.

## Batch 2: the re-examinable floors (no status change)

| Address | Unit | Bytes | Before | After | Outcome |
|---|---|---|---|---|---|
| `001355C0` | Camp `_h_camp_comu.c` (an earlier batch) | 4,080 | 8 edits, "no spelling keeps the second read" | 8 edits, cause known | Floor by ruling. Residual rewritten (comment only). |
| `002B7C50` | `btlFormation.c` (an earlier batch) | 3,240 | 22 edits | 11 edits | R1 landed (the genus-1 actor in the enemy-unit local); the emptied then-arm is a floor by ruling. |
| `00447F90` | y_stparts | 208 | 2 edits | untouched | Ruled out before (a guessed deleted body). |

### Camp `FUN_001355c0`: which reads the global CSE temp serves (matching-levers E.3a)

Retail's L1 handler of case 11: the `== 1` test loads `selected` fresh (`lw a0,4(s1)` at `0x00136184`), the `== 0` test uses the
value loaded at `0x00136110` for `current`, and the final `selected--` is `addiu v0,a0,-1; sw v0,4(s1)`.

- **G**, the global common-subexpression temp: serves plain reads only, never the read of a read-modify-write (`x--`,
  `x = x - 1`), flow-sensitive over if/else, ended by any store (`flag = 1` moved ahead of the test makes every later read
  fresh: variant X2).
- **L**, local load forwarding by base+offset in the backend: serves read-modify-writes too (the final decrement reusing
  `a0`; the R1 arm's `addiu v0,a1,1`).
- A plain read at the first test is always served by G: field, snapshot local at the top (`sel = work->selected`, the
  h_campUpdatePagedCursor shape), `*&x`, `(&x)[0]`, `work[0].selected`, `work->linkIds[-7]`, a typed second pointer, a typed
  inline getter, `(u32)` on the value, `1 == x`: all 8 edits. No store or call lies between the two loads.
- **A cast node on the base pointer takes a read out of G**: `((CampCommuRootWork*)work)->selected == 1` (same type) is 0
  edits, as are `((s32*)work)[1]`, a `void*` copy cast at the use, an inline taking `void*`, another struct's member at +4.
  Two casted reads common with each other (variant q1), a casted and a plain one never (q2). `const`/`volatile` views differ
  again (24 edits).
- Ruling: every 0-edit form is a cast or a second view on a single read and retail shows no materialised pointer to give it
  a role: floor. The alias-pointer probe (`s32* selected = &work->selected`, 2 edits away) is the same thing.

Probe tables: `build/f4/cspec1.py`..`cspec8.py`, `l1view.py` (prints our L1 handler for a variant).

### btlFormation `btlFormationUpdateStepPacket`: two residuals

1. **A case's variable in another case's register (F.12).** Retail has the genus-1 actor in `$s1` and `moved` in `$s2`; with the
   actor in `unit` (case 0's party actor, `$s2`) they come out exchanged. `$s1` is the enemy-list cursor of case 0's second arm
   (`lw $s1,0x15C($v0)` at `0x002B83A4`). Holding case 1's actor in that local closes it (11 of 22 edits): the local is "the
   enemy unit" in both uses, renamed `enemyUnit`. Measured: `unit` 11, `targetUnit`/`persona` 119, `partyUnit` 34, reusing
   `first`/`category` for `moved` 17..48, a new variable worse (an earlier batch).
2. **The emptied then-arm (I.4).** `c.lt.s; bc1f .+4; nop; b 0x002B81D0` at `0x002B80D8`: an arm with its own `b` stub and no
   executed copy. The arm survives only when it assigns a variable the else arm also assigns and the copy is coalesced away:
   `distance = distance;`, `actorRadius = actorRadius;`, `extraDistance = extraDistance;` each give 0 edits; self-assignments
   of `margin`, `shouldMove`, `category` fold (11), as do an empty arm, `;`, `(void)distance;`, a dead block local and an empty
   inline. `extraDistance = 0.0f;` (the sibling arm's statement, and true there) leaves the stub but is a definition: retail keeps
   the initial zero live in `$f22` through the arm (`mov.s $f0,$f22` at `0x002B7F8C`), 291 edits. Ruling: a self-assignment
   retail does not execute is a self-cancelling placeholder (unlike `0022c8a0`'s meaningful store or bpTexUpdateNode's executed
   copies); the function rests at 11 edits with the measurements in its Residual. `opt_propagation off` stays (19 without).

### Gates (batch 2, `c8864c239` on top of `p3fes-complete` `d9cdd9a7d`, after)

Full verify 14,047 rows, 10,239 MATCH, 0 status differences against `merged479.json`; plausibility with all six switches 0;
name gates clean; reloc exit 0; literals 0 mismatches (3,967 distinct); defuse 0; protos_lint exit 0 (311 calls); nulscan 0;
both checksums OK, 9,364 functions from C, 26 demotions.

## Batch 3: the sweep over other batches' recorded residuals (running table)

Method: every NONMATCHING first-party function's Residual and retail diff read for this batch's signatures (a direct jump or
repeated test; a fresh load next to a served one; registers exchanged inside one case; retail-only `b` stubs) plus an earlier batch's
narrow-parameter pattern. `build/f4/sweep.py` (one line per function: instruction counts, edits, opcode-level differences) and
`build/f4/digest.py` (the opcode-level hunks of every near miss) made the list; `build/f4/dshow.py FILE FUNC` shows one.

| Address | Unit | Bytes | Before | Signature | What closed it |
|---|---|---|---|---|---|
| `00288DA0` | btlUnit | 480 | nd 43 | retail-only `b` stub (`beqz BODY; b END`), read as "a one-case switch on a pointer" | `special = func_002fc410(unit); if (special != NULL) { result = special; } else { result = ...; }`: the lookup in its own variable, each arm assigns the result (I.4 recipe). |
| `0037B5D0` | mt_evtMenu | 1,200 | 18 edits | three `b END` where nested ifs give one | `next = resource->next;` and `resource = next;` in both else arms: one arm exit plus one stub per coalesced copy. |
| `0031B220` | mdlManager | 592 | nd 1 | a backward direct jump into a block | `retry:` at the state-1 wait and `goto retry;`: the back edge of an irreducible loop (case 2's table target lies inside it). Reviewed entry in `config/goto_allowlist.txt` (project ruling: only for a provably irreducible flow graph). |
| `0037A790`, `0037E460`, `00380A30` | mt_evtMenu | 1,088 + 1,648 + 832 | nd 7 each ("two gp floats copied into an RwV2d") | `lwc1 A(gp); lwc1 A+4(gp); swc1; swc1` at entry | The words are string pointers and the copy is a two-word local initialiser: `const char* choices[2] = { "FALSE", "TRUE" };` (`{ "DIRECT", "REF" }`, `{ "ATTACH", "DETACH" }`), `u32 style = 0;` as an initialised declaration ahead of it. `0037A790`'s hand-written 17-word copy loop is `const char* labels[0x11] = { ... }`. |
| `0031F870`, `0031F9D0` | mdlFile | 352 + 288 | nd 142 / 90 ("pun demotions") | the same block in three functions; a callee that is a `jal` there and absent inside the standalone function | An auto-inlined family: `mdlSampleTrackScalar` calls `mdlFindTrackKeyIndex` (`auto_inline on` at the search), both blends call the sampler (`auto_inline on` + `inline_max_auto_size(16)` at the sampler; 14 keeps the jal). The sampler is the `begin` slot of row 0 of the material-animation dispatch table (`MdlMatAnimBeginFn`, 0x0069BB10), so it returns the slot's generic pointer and kind 0's blends convert it: `first = *(MdlScalarSample *)mdlSampleTrackScalar(...)` is the member-by-member copy retail has (a typed pointer gives `ld/sd`, 11 / 17 edits). |
| `0016DFB0` | g_data | 336 | 21 edits | narrow parameter, the other way round | The unit had five case-twin second declarations (`FUN_001723A0(s16 ...)` beside `FUN_001723a0(s32 ...)`) and s16 copies to keep the argument unextended; retail converts the s16 link for these setters. Real prototypes, `socialLink` passed directly, `opt_loop_invariants on` (the loop's conversion is hoisted). `func_0016e410` keeps MATCH with `s32 socialLinkValue`. |
| `003A8350` | itfMesManager | 240 | nd 156 | `ld A(gp); sd slot` at entry, then member stores into the slot | `RwV2d position = { 1.0f, 3.0f };` (a local initialiser), then set from the placement and read in the call. |
| `001FCE20` | pb_main | 1,320 | 34 edits | `lh v0; daddu a0,v0; daddu a1,a0`; a plain load ahead of another argument's narrowing | `PbPersonaEvent.pcId` is `u16`: every `s16` parameter gets a conversion (`lh`), a double use shares one. The new HP/SP as its own statement; `skill = other[i]` ahead of the call; `opt_propagation off` + the `bestSkill` pointer as in the twin `func_001fd350`. `func_00170710` takes `s16 value` (both callers sign-extend), one prototype in `Main/g_data.h`. |

MATCH gained by the sweep: 11 functions, 8,376 B (an earlier version of this line said 12 / 9,376: it counted K_FldEvent's
row and mis-added).

### Levers added by the sweep

- **I.4 recipe**: retail-only `b END` stubs = a copy between two real variables that the allocator coalesced; give the looked-up
  value its own variable and assign the result variable in every arm.
- **A two-word `lwc1/lwc1/swc1/swc1` at function entry is a local initialiser of two words** (pointers, ints or floats), not
  two float globals; a word-copy loop from a table is a larger one. Read the image: the "floats" were string pointers.
- **`ld image; sd slot` followed by stores into the slot is an initialised local that is assigned afterwards**; it only
  disappears when the draft assigns from an extern and never reads the local.
- **An auto-inlined family**: when two functions contain the body of a third that also exists standalone, and a callee is a
  `jal` in the copies but absent from the standalone function, write the calls and put function-scoped `auto_inline on` (and
  `inline_max_auto_size(n)`, measured threshold) on the callee definitions. b210 expands one level here: the nested callee
  stays a call inside the expanded copy.
- **A struct copy through a pointer converted from an untyped one is member by member** (`lwc1` pairs for two floats, with
  the just-stored member forwarded); a copy through a typed pointer or of a typed global is `ld/sd`. The untyped pointer must
  be real: here the dispatch slot's return type.
- **A `u16` field passed to `s16` parameters**: each use is a conversion (`lh`), evaluated in argument order with the other
  conversions, and a double use shares one conversion through a temporary (`lh v0; daddu a0,v0; daddu a1,a0`). An `s16` field
  gives plain late loads (`lh a0; daddu a1,a0`), which earlier drafts patched with `s32`/`u16` copies and `(u16)` casts.
- **Case-twin names** (`FUN_001723A0` / `FUN_001723a0`) are second declarations no gate sees.
- **A conversion inside a loop that retail does once before it** is `opt_loop_invariants on`.
- **`#pragma pop` does not close `opt_loop_invariants on`**: end the block with the knob's own `reset` before the pop (the
  pragma-scope gate reports the leak 20 functions later).

### Measured, not closed (for the owners)

- `0010C5F0` (h_sfdply): `HSfdAsyncEntry.requestFlags` is `u32` (H_Cdvd_Request's parameter): 15 -> 13 edits, unit unchanged
  (not landed). The `beqz exit; b top` after the dead re-test stays: for(;;), `while`, `for` with a condition and every
  break/continue order fold to `bnez top`.
- `00313490` (mdlManager): the per-use `dsll32/dsra32` of the clip id is an untrusted s16 at each "has a clip" test; an
  inline predicate materialises its result (317 instructions), the direct-branch form is textual: a predicate macro with the
  narrowing inside (ruled to the owner).
- `003AEE20` (frTagTable): with common subexpressions ON and the second argument's cursor read through a cast of the context
  it is 0 edits (the handlers are `FrFontTagHandler(u32, void*)` entries), but the five-argument `003AEA50` re-reads the
  cursor for every argument, which only `opt_common_subs off` gives (same-shaped casted reads common with each other). The
  family is not uniform; left at 1 / 7 edits.

### Gates (batch 3, tip of this commit, on `p3fes-complete` after)

Full verify 14,047 rows, 10,260 MATCH, no MATCH lost against `merged485.json` (+1 `func_001fce20`; the other two gains are
upstream's); plausibility with all six switches 0 new / 0 grandfathered; name gates clean; reloc exit 0; literals 0
mismatches (4,007 distinct); defuse 0; protos_lint exit 0 (308 calls, baseline ratcheted); nulscan 0; both checksums OK,
9,385 functions from C, 26 demotions; `tests/test_plausibility_audit.py` 57 passed.

## Batch 4: an earlier batch's list and batch-1's notes (unowned files), plus findings for owners

| Address | Unit | Bytes | Before | What closed it |
|---|---|---|---|---|
| `003AEE20` | frTagTable | 752 | 1 edit | The handler takes the table slot's untyped context (`FrFontTagHandler(u32, void*)`); a typed local for the first argument, `ITF_MES_CMD_CTX(context)` (one macro, comment naming `gFrFontTagHandlers`) for the second: retail reloads the cursor with CSE on. The `opt_common_subs off` block is gone. |
| `001C5980` | k_command | 944 | 67 edits | The party scan is the shared inline `K_FldUnit_IsPcActive(slot)`; `gFldUnitsPc[slot].mdl` at each use (no unit / model locals); `gMtScene->fld*Id` read per term; `slot` declared ahead of `requestedId`, `weapon` ahead of `valid`; `opt_lifetimes on` (27 without) + `opt_loop_invariants on` (65 without). |
| `001053F0` | h_dbprt | 1,040 | 7 edits | `RwRenderStateSet` / `RwIm2DRenderPrimitive` / `RwIm2DGetNearScreenZ` instead of pointer locals to `rwGlobals` slots and the `D_009600A0_abs` second name: retail's one saved register per device slot comes out by itself. The box edge is a two-definition local (`edge = 480.0f + x; ... 16.0f + edge`), so 16.0 is loaded after the add. |
| `001D5A90` | k_fldCamera | 356 | 20 edits | **Project ruling**: `push / optimization_level 1 / opt_common_subs on / ... / opt_common_subs reset / pop`. Retail keeps the two field-address locals at their declared vregs, which b210 only does below level 2 (matching-levers F.13); 31 documented knobs, 26 subsets, 35 undocumented names at level 2 do not; file scope breaks 9 of 19; the neighbours get worse. |
| `00269690` | op_title | 784 | 59 edits | The column offsets are hoisted invariants, not locals: `value + (columns + N)` at each use + `opt_loop_invariants on` (G.3). |
| `003C5490` | nmSequence | 720 | 4 edits | `if (obj->argB == 0 || obj->argB-- == 0)` in both countdown loops (D.13: retail's direct jump and old-value retest, no goto); `s32 id` local before the insert (C.10); the lookup result in its own block local. |
| `003C5FA0` | nmCmdList | 288 | 6 edits | The function returns the node that followed the removed one: `$v0` is never written after the `FUN_003c49e0` call (C.9). `NmNode*` return, separate `cursor`, top / walker / remaining in retail's statement order. Prototype in `include/nmCmdList.h`. |
| `00252340` | bpo_main | 2,848 | 43 edits | One shared ratio local `t` before the three eased sums (H.11), `k = 0` ahead of the angle conversion, rotated y as `x*sin + y*cos`. |

MATCH gained in batch 4: 8 functions, 7,732 B. Not closed: `00249C10` (bpe_main) 11 -> 9, Residual rewritten from the IR dump.

### Findings passed to owners (landed by them or open)

- **btlCamera `002A4C70`** (other; landed upstream in): 26 -> 0. A named local for the 0.5 factor declared before `extent`
  and assigned in both arms of the size test (H.12), `reach = RwV3dLength(&dir); reach *= half;`, `side *= 0.21875f;` (H.11).
- **btlCamera `002A8150`**: `reach = distance1; reach *= 1.75f;` (12 -> 11). The rest needs `distance2` numbered above the second pair
  of midpoint re-reads (IRO shadows v55/v56; it is declared v45). Dead ends: `opt_lifetimes on`, sharing a variable with
  startOffset / viewDistance / half / offset / distance / dot (18-68).
- **btlTarget `002D32B0` / `002D41C0`**: level 1 is not it (330+).
- **mt_evtMain `0036E2F0`** (batch-1): with CSE on the creation loop's `&poll->node[i]` is always shared and costs a saved register
  (85-89, 14 spellings); without a `poll` local 42-77. `opt_common_subs off` stays; left are the two index-first `addu`.
- **Level sweep** (`build/f4/lvsweep.py`: every NONMATCHING C body under `optimization_level 1` with and without `opt_common_subs`,
  `opt_loop_invariants`, `opt_lifetimes`): no other function reaches 0 as written. Moves: mdlEffect `003542A0` 412 -> 244,
  itfMesManager `003A5CA0` 112 -> 68, mt_evtMisc `0038CC10` 214 -> 177, k_fldFrame `001AB390` 80 -> 68. op_title's 59 -> 43 was
  a false lead: retail's `mult1` there is level 2.

### Levers added in batch 4 (all in `docs/matching-levers.md`)

- **F.13** the optimisation level is a lever (single-definition GPR locals keep their declared vregs only below level 2).
- **C.9** `$v0` untouched from a call to the `jr` is a return value. **C.10** an argument loaded early has a conversion: a typed local.
- **D.13** `x == 0 || x-- == 0` gives the direct jump and the old-value retest without a goto.
- **G.3** a pre-loop "local" coloured among the body's temporaries is a hoisted invariant written at its uses.
- **H.11** float operand order by statement shape (`x = a; x *= K`; a shared ratio local; locals read before a sum; which call a
  `cos`/`sin` pair makes first). **H.12** a float constant coloured after a declared local is a declared local with two reaching
  definitions.
- SDK macros before pointer locals: three functions of one unit had `RwRenderStateSetFunc* setRenderState = &rwGlobals.device...`
  locals; the macro form matches and needs no second name for the device slot.
- The reloc-masked edit count hides swapped call targets (`sinf`/`cosf`): `tools/verify.py` is the check, `try.py --side` marks `J`.

### Tools and cautions

- `tools/rareduce.py FILE FUNC [--pcode]` then `tools/ra_sim.py <debugger build dir>/variants/<tag>/snapshots --class fpr` for float
  colours (the default report is GPR only). batch-1's `irdump.py` shows which `@N` temporaries the frontend shares
  (`be_ir` on bpe_main: `@277 = i * 12`, `@279 = icon + @277`).
- `build/f4/lvsweep.py [--jobs N] [FILE ...]`: level sweep; units built from `#include`d parts (Fcl, Camp, g_data) are not covered
  (their markers are in the parts). Keep `--jobs` at 2.
  kills other batches' compiles (done once here, reported).

## Batch 5: the device-slot macros, shared counters under opt_lifetimes, and the notes (batch closed here)

| Address | Unit | Bytes | Before | What closed it |
|---|---|---|---|---|
| `00278550` | brp_param | 3,024 | 99 edits | `RwRenderStateSet` / `RwIm2DRenderTriangle` instead of seven pointer locals to `rwGlobals.device` slots (99 -> 46); the entry loop on `i` with its digit loop on `j` (-> 10); `work->draw[i]` passed directly in the plain digit loop (-> 1); an element pointer in the font loop (retail's base-first `addu`, E.5). `RwIm2DRenderLine` / `RwIm2DRenderTriangle` added to `include/rw/rwplcore.h`. |
| `002350F0` | br_panel (proposal for yajima-handlers, by project decision) | 3,648 | 22 edits | Nothing but the macro rewrite: four state and eight triangle pointer locals gone. |
| `0019AB80` | k_spipe (proposal for yajima-handlers) | 1,840 | 56 edits | The macro (-> 19); dungeon ranges as `>= 0x33 && <= 0x3a` read from `gMtScene` per term (D.8, k_fldrc's spelling); `FldShadowField::clumps` is an array in the record; `FldShadowProjectionWork::vertexCount` is `u32` (C.10); `cameraMatrix = &frame->modelling;` ahead of the at-vector copy. |
| `00255B20` | sfl_card | 1,040 | 26 edits | The draft's swap was not the function: retail exchanges `(first, pick + 1)` for `pick >= first`, else `(pick, first)`. One counter for the fill, swap and scan loops. |
| `00257130` | sfl_card | 3,024 | 116 edits | `opt_lifetimes on` + one counter for the two passes; `i++, action++` in the `for` headers; `abs(firstIndex - secondIndex)` at each use (no `distance` local); `SflCardWork::rootCount` is `s32`; `func_002505b0` / `func_002508c0` take the frame count unsigned in this file's externs. sfl_card.c is 62/62. |
| `0011BBB0` | h_camp | 2,464 | 97 edits | The weekday's frame is held in `i`, the entry loop's counter (both `$s2` in retail); the calendar rows are stepped from `y` in a `rowY` local with compound operators (`y` first in retail's `add.s`). |

MATCH gained in batch 5: 6 functions, 15,040 B. Batch total: 26 functions, 51,452 B (K_FldEvent 20,304; batch 3: 11 / 8,376; batch 4:
8 / 7,732; batch 5: 6 / 15,040), plus btlCamera `002A4C70` (1,972 B) landed by other from this batch's finding.

### The two patterns behind batch 5

1. **Pointer locals to `rwGlobals` slots are the decompiler's reading of a saved register.** Drafts carried
   `setState = &rwGlobals.device.setRenderState; (*setState)(...)` and one triangle pointer per block, then fought the colours of those
   locals. With the SDK macros the slot address is a compiler temporary: it is kept in a saved register and re-formed per block
   exactly as retail has it. `tools/plausibility_audit.py --rwslots` (report only, added by project decision) lists what is left:
   **361 sites in 135 functions (128 claimed MATCH) of 67 units**, and the second names of rwGlobals slots (`D_009600A0_abs`,
   `DAT_0096017c_abs`, ...): **10 names, 75 occurrences, 39 files**. an earlier batch has the cleanup of the MATCH functions.
   Not covered by the report: pointer locals to `rwGlobals.memFuncs` (`allocate = &rwGlobals.memFuncs.RwCalloc`, seven sites in
   mt_evtMisc.c, one behind the `EVT_SAVE_RES` macro). Extending `RWSLOT_SITE` from `device\.` to any member is a one-line change.
2. **Under `opt_lifetimes on` the variable a value lives in decides its colour, not the declaration order** (other's F.19 states the
   rule: the first web of a declared local keeps its number, later webs are numbered after the temporaries). Seen here before the
   rule had a name: one counter for all the loops of a function (sfl_card `00255B20`, `00257130`), the outer loop on `i` and the
   inner on `j` rather than the reverse (brp_param), a switch result stored in the loop counter (h_camp). Permuting declarations
   moved nothing in any of them (24 to 182 orders each). `build/f4/posdiff.py WORK.c SRC FUNC[@ADDR] [--all]` prints the
   position-by-position register substitutions (`$s3->$s2 x24, ...`), which reads as "which role is in whose register".

### Queue still to do (all unowned at notes; measurements are this batch's)

| Address | Unit | Bytes | State | Leads |
|---|---|---|---|---|
| `00389B50` | mt_evtMisc | 560 | 27 edits (19 positions with the step below) | `for (child = ...; child != NULL; child = child->next, index++)` is retail's order (next, then index: 0x00389D48); not landed. Retail: count `$s0`, allocator slot `$s1`, node and child `$s2`, records `$s3`, size and index `$s4`, block `$s0`; ours puts records in `$s0`. The store `records[index].ownedBlock40 = block` is base-first in retail (0x00389D14): an element pointer there (E.5). The two allocations are the body of `FUN_00386ae0(size, pool)` (same `K_Assert` line 0x3b): calling it with `auto_inline on` at its definition does expand it, but with CSE on the `index * 0x54` product is shared across the calls (retail recomputes it: 37 edits) and with CSE off the slot address is not (51). So `opt_common_subs off` + the pointer local stay for now; apply F.19 to the roles (`tools/ra_want.py` refuses this capture: a spill rewrote the PCode). Merge matrix prepared, not run: `build/f4/mmgen3.py`. |
| `0038CC10` | mt_evtMisc | 2,384 | 214 edits | Not opened. The level sweep moved it to 177 under `optimization_level 1` alone (a hint only). batch-1's note: the Fld resource's light block is at 0x100/0x110/0x120, NPC/Char's at 0x12C. |
| `00109180` | h_snd | 2,080 | 168 edits | Not opened. batch-1: opcode sequence equal except four address rebuilds (retail never reuses the `.flags` address for the `func_0054d030` control argument). That reads like F.15 / C.10: a conversion or a differently typed operand that keeps the address out of the shared temporary. |
| `003AEA50` | frTagTable | 464 | 7 edits | Needs `opt_common_subs off` (re-reads the cursor for every argument); the fifth argument's temporaries are coloured in the opposite order. Its sibling `003AEE20` matched with the untyped context read through `ITF_MES_CMD_CTX` for one argument: try which arguments read through the macro here with CSE on. |
| `001059B0` | h_dbprt | 3,456 | 622 edits (608 with the macro) | `H_Chrdsp_UpdateWork`, a guarded raw body; needs a typed rewrite first. |
| `00249C10` | bpe_main | 1,392 | 9 edits, one site | Retail re-forms `icon + i * 12` in its own statement for the x term of the position sum only; irdump shows ours shares `@279`. A base cast or a `(u32)i` index gives the four instructions (3 edits left, operand order). F.15 fits but an accessor would have to serve the x term alone. |
| `001D7D40`, others | k_encount etc. | | | an earlier batch's files; not this batch's. |

Other leads handed on:

- **Prototypes**: `func_002505b0` / `func_002508c0` take their frame count unsigned (sfl_card evidence); six other units still declare
  `s32` (bcm_panel, bp_tex, sfl_result, sfl_root, br_friend, br_root). Routed to an earlier batch.
- **C.9 scan**: a `void` function whose retail body never writes `$v0` after a call and uses it from there returns that result
  (nmCmdList `003C5FA0`). Worth a pass over the remaining `void` floors.
- **Level sweep** (`build/f4/lvsweep.py`): mdlEffect `003542A0` 412 -> 244 and itfMesManager `003A5CA0` 112 -> 68 under level 1 are
  hints that those drafts carry single-definition locals retail keeps (F.13) or values that want to be temporaries (G.3).
- **sfl_card.c** already had an `optimization_level 1` bracket (lines 834-865) before this batch: a second unit with a level-1
  function, next to k_fldCamera `001D5A90`.

### Gates at notes

Tip of this commit, merged with `p3fes-complete` after. Full verify 14,047 rows, 10,302 MATCH, status-identical to `merged492.json` (0 differences; its one MISMATCH, uttmx `func_00114450`, and the cri SIZE_MISMATCH are upstream's); plausibility with all six switches 0 new / 0 grandfathered, pragma scope 0; name gates clean; reloc exit 0; literals 0 mismatches (4,075 distinct; the two wrong debug strings of `00255B20` that reported are fixed in `2ddaff6e1`); defuse 0; protos_lint exit 0 (259 calls); nulscan 0; `configure.py && ninja` both checksums OK, 9,427 functions from C, 27 demotions (the 26 vendor ones and upstream's uttmx row); `tests/test_plausibility_audit.py` 63 passed.

Lesson recorded: `tools/verify.py` masks string contents. When a function with string literals goes MATCH, run `python tools/literal_audit.py --report <unit report> --file <unit> --gate` with the unit gates, not only at the batch boundary.

## Scratch tools (`build/f4/`, untracked)

`mkfinal.py` (the K_FldEvent edit as a script), `spec1.py`..`spec4.py` (variant tables for `build/f3/var.py`), `m1.c` (the first
micro-test, superseded by `tools/jump_thread_lab.py`), `gate_edit.py` / `doc_edit*.py` (CRLF-preserving edits).

Added later: `sweep.py` / `digest.py` / `dshow.py` (near-miss lists and hunks), `lvsweep.py` (level sweep), `posdiff.py` (position-by-position register substitutions), `rwmacro.py SRC.c ADDR OUT.c` (rewrites one function's rwGlobals slot pointer locals as SDK macro calls, for a scratch copy), `rwslot_scan.py`, the `*gen*.py` variant tables of each function (`bpgen*.py` brp_param, `scgen*.py` sfl_card, `hcgen.py` h_camp, `mmgen*.py` mt_evtMisc, `begen*.py` bpe_main, `bogen.py` bpo_main, `ncgen.py` nmCmdList, `nmgen.py` nmSequence, `fcgen*.py` k_fldCamera). They live under the worktree's `build/` and are not tracked; copy what is useful before the worktree is removed.
