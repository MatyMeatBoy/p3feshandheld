# Recovery inventory 25

## Batch 1

| Address | Source | Bytes | Result |
|---|---|---|---|
| `func_0010ec50` | `uttmx.c` | 2,668 | **MATCH** (was 155 edits). Maestro effect-sheet draw (state 3). |
| `func_0010f6c0` | `uttmx.c` | 3,088 | **MATCH** (was 159 edits). Maestro effect-sheet task update. |

`MaestroResourceWork.resources` is `struct MaestroFrameRecord* resources[40]` (`include/h_uttmx_types.h`; includers `h_camp.c`, `h_permixefc.c`, `h_cutin.c` verified unchanged).

## Levers (all measured; matching-levers F.16, F.17, F.18)

- **Record pointer local vs. per-node CSE temporaries** (`tools/irdump.py`, `IRO_DoTransformations`): the `recordIndex * 0x12` product is a local temporary only in a flow-graph node that holds two or more occurrences; singletons share the dominating node's global temporary. `record = ptr + recordIndex` in every arm makes every arm a singleton, so one temporary stays live in a saved register across the whole body (`$s6`, taking `tail`'s colour). `work->resources[i][recordIndex].field` at each use gives retail's per-arm temporaries. Not reached by: `u32` index, `s16` index, pointer-to-element forms, `switch (record->type)`, an `index` copy, adding dummy uses (those either did nothing or made it worse).
- **Colour clamps**: `c > 0xff` (`slti $at`) not `c >= 0x100` (`slti $vN`); `red += coord[i]` not `red = red + coord[i]`; `s16` channel locals with no casts (the `s32` + `(s16)` casts measured 86-125 edits).
- **Declaration order by real compile** (`tools/decl_order.py`, ~1.3 s per candidate, arrays movable): 96 -> 0 on `func_0010f6c0`. A first-round colouring replay (`build/batch-capture.py`, spill set included) found register-correct orders that compiled to 114/103 edits: slot order follows declaration order among the spilled locals, which the model does not see.

## Measured residual

`itfMesManager.c` FUN_003a5ca0 (112 edits) was read but not started this batch; target 3 (`brPanel002350f0`) is batch-1's (SDK macro lever).

## Gates (tip `86d127b05`)

Full verify 14,047 rows; status changes against merged491: this batch's two, plus `FUN_003d7ac0`, `FUN_003d7da0` (fclFacility), `func_001d7d40` (k_encount), `func_00278550` (brp_param) from the merged tip. Plausibility/callcast/unions/puns/launder/pragmas 0, name_audit and name_dupes clean, defuse 0, protos_lint exit 0 (260), reloc 0, literals 0 mismatches (2,870 functions), both checksums OK, NUL-filled files 0. `link_report` says 27 demotions: the new one is `k_encount.c func_001d7d40` (unresolvable external `sEncountAxis`), another contributor's fresh MATCH from the merge, not this batch's.

## Batch 2

| Address | Source | Bytes | Result |
|---|---|---|---|
| `FUN_003a5ca0` | `itfMesManager.c` | 512 | **MATCH** (was 112 edits, `opt_common_subs off`). Direct `slots->objects[slot]` / `slots->allocations[slot]` subscripts with common subexpressions on give the structure (50 -> 42, the two arms hold `&allocations[slot]` before the allocator call as retail does); scoped `opt_lifetimes on` (the reused `size`) closes the colouring (42 -> 0). |
| `FUN_003abb10` | `itfMesManager.c` | 1,812 | **MATCH** (was 39 edits). `opt_lifetimes on` (the reused `sprite`) 39 -> 34, then a declaration-order search (`build/s36/hill3.py`, 148 steps) 34 -> 0: `offset, sprite, transparency, alpha, x0, y0, x1, y1`. itfMesManager.c is 213/213. |
| `FUN_003a0220` | `mt_evtMessage.c` | 900 | **MATCH** (was 1 edit). `opt_loop_invariants on` (pragma_sweep --extra: the only knob that moved it). mt_evtMessage.c is 31/31. |
| `H_Chrdsp_UpdateWork` | `h_dbprt.c` | 3,456 | Draft only: `RwRenderStateSet` / `RwIm2DRenderPrimitive` instead of the two slot pointer locals, `overlayVertices` declared before `archivePath`: frame (0x280) and every local offset now match retail; 602 edits are all one register exchange (`work` in `$s2`, retail `$s0`). |
| `FUN_00389b50` | `mt_evtMisc.c` | 560 | 27 -> 25: the loop steps `child = child->next, index++` in retail's order, one cursor for both loops. |

### Levers (batch 2)

- **Always run `pragma_sweep.py --extra` first**: it found `opt_loop_invariants on` for a 1-edit near miss in seconds, and `opt_lifetimes on` for `FUN_003abb10`.
- **A draft that needs `opt_common_subs off` is a draft whose subscripts were hidden behind pointer locals**: write the table reads in full at each use (E.9, F.16) and try common subexpressions on again before keeping the pragma.
- **`opt_lifetimes on` plus a real-compile declaration search** (`tools/decl_order.py`, or `build/s36/hill3.py` which keeps initialised declarations in place and moves only plain scalars) closes colouring floors that neither does alone (`FUN_003abb10`: 34 -> 0 in 148 steps).
- **Register-only floors that did not move**: `FUN_003aea50` (frTagTable, 7 edits: the fifth decoded halfword is evaluated after the other four arguments' conversions in retail; inlining the local costs 22), `func_00185980` (datCalendar, 7: retail re-reads `position.x` from its home slot at each sum, ours keeps it in `$f20`), `func_001f1c90` (br_root, 1: `params[0] |= 1` forwards the stored 0 in retail; with propagation on and CSE off it still reloads), `func_001abd20` (the `distances[i]` re-form), `func_001ee2e0` (`$s3/$s4` counters, 500 declaration steps), `FUN_0036e2f0`, `H_Snd_00109180` (irdump: every `channelIndex * 0x28` product is already a per-node temporary, so the four address rebuilds are not the front end's), `func_001126b0/00112740` (retail forms `output + 0x74` before adding the record offset: a base-first field address the record type cannot give).

## Gates (tip `7042b8cf0`, merged with `p3fes-complete` 4dafb8bd6)

Full verify 14,047 rows, 10,307 MATCH, status-identical to `merged493.json` (0 differences); plausibility with all switches 0, pragma scope 0; name gates clean; defuse 0; protos_lint exit 0 (259); reloc exit 0; literals 0 mismatches (2,880 functions; `--file` on itfMesManager, mt_evtMessage and uttmx: 0); `configure.py --force-split` + `ninja -j2`: both checksums OK, 9,432 functions from C, 26 demotions; `link_report --explain` clean for the three units; nulscan 0.

## Batch 3

| Address | Source | Bytes | Result |
|---|---|---|---|
| `FUN_0037d5d0` | `mt_evtMenu.c` | 2,432 | **MATCH** (was asm-only). The Bezier path editor's page update. First typed draft from `m2c_decompile.py` (context-free: `func_0037d5d0`) was 43 edits, 0 after four fixes. mt_evtMenu.c is 151/151. |
| `FUN_00395930` | `mt_evtNode.h`, `mt_misc.c` | | Header prototype added; `selected` is `s32` (a `u32` parameter hoisted the conversion of the signed global ahead of the path address: 4 edits). mt_misc.c's local declaration removed. |

### Levers (batch 3)

- **A scalar `extern` is gp-relative, a 12-byte `RwV3d` is not**: the clipboard at 0x958840 and the zero vector at 0x958830 are absolute (`lui`/`swc1`) in retail, so declaring three `f32`s (or `u32`s) there gives `$gp` forms that cannot link; declare the struct and copy it (`DAT_00958840 = points[i]` loads all three before the stores). The `sw $zero` stores are `RwV3d` members assigned `0.0f`, written z, y, x as retail has them.
- **A selected-index global read through the typed table at each use** (`DAT_00958700.path.points[DAT_007ce5fc]`, no pointer local) reloads the global at each use, as retail's `lw $v1,-0x46F4($gp)` does; the one pointer local (`point`) is formed once, where retail forms `$s1`.
- **The 0x13-quadword struct copy** (`DAT_009585d0 = DAT_00958700.path`) is `lq`/`sq` even though the source is a union member.
- **Pad macros**: `pressed` / `justPressed` / `justReleased` with `HPAD_BTN_*` (the neighbouring page 8 code is the same shape: `pos += at * step` is `adda.s`/`madd.s`, and `5.0f * at.x` hoists with `opt_loop_invariants on`).
- **A field the m2c draft shows as `arg2->unkD4`**: look it up in the work struct before naming it (`EvtEventWork.state`, 0xD4); I first used the neighbouring `editWindow` (0xE8) and the only residual was that load.
- **`FUN_003b5d00` is `MT_Scene_GetResManager`** (takes no argument; mt_evtMain.c's `s32 FUN_003b5d00(s32 id)` prototype and its `0xf` argument are stale).

## Gates (tip `cbf8295ad`, merged with `p3fes-complete` 6eaa6ed91)

Full verify 14,047 rows, 10,310 MATCH, one status difference against `merged494.json` (this function); plausibility with all switches including `--rwslots` 0 (rwslots 0 un-allowlisted, 0 stale); name gates clean; defuse 0; protos_lint exit 0 (254); reloc exit 0; literals exit 0 (2,881 functions, 0 mismatches; `--file src/Event/mt_evtMenu.c`: 0); `configure.py --force-split` + `ninja -j2`: both checksums OK, 9,435 functions from C, 26 demotions; `link_report --explain` clean for mt_evtMenu.c and mt_misc.c; nulscan 0.

## Open floors measured after batch 3 (for whoever continues)

- **`FUN_0038a180`** (mt_evtMisc.c, 160 B, still `INCLUDE_ASM`; a typed draft reaches 10 edits of 39): the outer test is a one-case `switch (uGpffffb924) { case 0x21: ... }` inside `if (uGpffffb924 == kind)` (retail's `beq; nop; b`); `opt_loop_invariants on`; and retail's four bound loads stay inside the loop behind four separate hoisted `lui`s, which only separate symbols give (a typed `EvtEaseData`/union read hoists the loads): `extern s16 DAT_00958978 __attribute__((section(".bss")))` and the three after it (the file already carried stale `u32` externs of those names; scalars need the section attribute because the address is outside gp range). Locals for the four values loaded before the four stores (retail loads all four, then stores). Remaining 10: the temporaries' colours (the stores rotate: retail `first` is `$t3`, ours `$t0`); the order of the four loads, of the four stores, of the extern declarations and of the declarations made no difference beyond 12 -> 10.
- **`func_001f1c90`** (br_root.c, 1 edit): the retail zero-forward (`daddu $v0,$zero,$zero; ori`) appears with common subexpressions on (24 edits: `source`/`entry` addressing then differs: retail reads the first `entry->id` through the address temporary and holds `&entries[i]` in `$s0`, recomputes `rootWork + i * 8` for `source->value`), but not with `opt_common_subs off`; reading the arguments in full (`rootWork->entries[i].id`) measured 6 and 11. A `flags` local for `params[0]` gives `daddu $v1,$zero,$zero; sw $v1` (5): retail's first store is `sw $zero`.
- **`H_Chrdsp_UpdateWork`** (h_dbprt.c): one register exchange (`work` `$s2` vs `$s0`). The persistent nodes are `work` and the two rwGlobals slot temporaries, all three in one ascending pass, so the highest vreg takes `$s0`; making `work` a later web or a copy local did nothing (propagated).
- **`campD8SetSprite`** (h_cutin.c, 4,428 B, 906 edits): `tools/frameslots.py` shows retail's frame is 0x20 bigger (0x220): one more saved register (`$s3`) and a 32-byte `RwV2d[4]` at the top (0x200..0x21F, each word used twice) where ours has an 8-byte local; `record->field` read in full at each use (F.16) measured 921 against 906 (not the lever at this level; structure first).
- **`func_0010cdd0`, `func_001875f0`, `FUN_003bb620`, `K_FldShadow_CreateRenderTexTask`**: `pragma_sweep --extra` and a declaration-order search found nothing (K_FldShadow `opt_propagation off` 591 nd but 75 edits).

## Batch 4 (after the restart)

| Address | Source | Result |
|---|---|---|
| `FUN_0038a180` | `mt_evtMisc.c` | **MATCH** (see F.25, F.26, F.27): one clipboard object, `EvtEaseBounds` struct copy, `EvtEaseWord` kind-tagged union; `gEvtEaseClipboard` / `gEvtEaseClipboardKind` registered. |
| `func_00249c10` | `bpe_main.c` | **MATCH** (9 edits -> 0). `pragma_sweep --extra` named it: a file-scope `#pragma opt_loop_invariants off` before the function had been left in force for it; the earlier `on` applies. The residual note (the x term's fresh `icon + i * 12`) was a symptom of the hoist, not of the source. bpe_main.c 11/11. The position cursor is a `u8*` stepped by `BpeStream.stride` and cast per iteration. The stride is a runtime value: `func_00474640` (the RpPTank lock, `EffPTankLock { u8* data; s32 stride; }` in `mdlEffect.c`) stores it from the atomic's PTank at `sw $v0,4($a1)`, so the byte cursor is the SDK's own idiom, not stride arithmetic over a constant-size record (project ruling: a typed `BpeVec3*` with `++` would be required only for a compile-time stride; the function stays MATCH). |
| `campD8SetSprite` | `h_cutin.c` | Draft only (906 edits; 815 with `opt_loop_invariants on`, 273 structural hunks under `tools/arm_edits.py --noregs --nosp`). See below. |

### What the small `h_cutin.c` functions say about the record accesses

`func_001126b0` / `func_00112740` (19 edits each) fall to **1 edit** (the operand order of one `addu`) with a second view of the override halfwords as an array of 0x80-byte elements at +0x74, a pointer to the first element, and the pointer assigned AFTER the `right - left` statement:

```
record = (MaestroOutputRecord*)node->blob->output + node->outputIndex;
value = record->right - record->left;
ov = ((MaestroViewProbe*)node->blob->output)->overrides;   /* MaestroViewProbe { u8 pad[0x74]; MaestroOverrideProbe overrides[1]; } */
if (ov[node->outputIndex].x != 0) value = ov[node->outputIndex].x;
```

That reproduces retail's `addiu $v0,$a1,0x74; addu $v0,$v0,$a2; lh $v0,0($v0)` (the field address formed base first with the displacement, then the scaled index) and the shared `lw output` / `sll idx,7` temporaries; the record's `addu` stays swapped (ours `output, scaled`, retail `scaled, output`: E.5, the left operand of retail's first sum is a load descriptor). It is a dual view of the record memory with an offset pad (`u8 pad[0x74]`), so it is not landed (project ruling: banned; a record-struct change is acceptable only as the one true layout with every user agreeing). `campD8SetSprite`, `func_001126b0` and `func_00112740` stay NONMATCHING with this finding. The same retail shape recurs ten times in `campD8SetSprite` (`output + 0x74`, `+0x76`, `+0x44`, `+0x48`, `+0x18`, `+0x104` base first), which is most of its remaining hunks, together with: the four UV-swap temporaries (landed), `width` / `height` read as `lwc1` + `cvt.s.w` (float locals), the colour unpack with its masks kept in registers (retail 0x1F6..0x240), and a fourth saved register holding the render-state slot address through the tail.

The other floors measured this batch: `func_0010c5f0` (the loop's `continue` is `beqz +4; b top` in retail, `bnez top` in every source form; `while (entry != NULL)` adds the rotated entry jump), `func_001f1c90` (zero-forward needs CSE on, which breaks the loop addressing), `H_Chrdsp_UpdateWork` (file pragmas `opt_dead_assignments off` and `optimization_level 2` in force: `da reset` 622, `lt on` 596, `prop off` 607, `inv off` 863).

## Batch 5

| Address | Source | Result |
|---|---|---|
| `func_00110650` | `uttmx.c` | **MATCH** (28 -> 0). Two things: `opt_pulloutconstants off` joins the measured `opt_propagation off` scope (23 edits alone), and `right` / `bottom` are assigned their numerator (`src.x + src.width - dst.x`, `src.height + srcBottom - dstBottom`) in a statement of their own and then scaled in place (`right = right * width / dst.width`). The fused `(a + b - c) * width / d` made the subtraction a temporary that b210 colours into the multiply's register; retail keeps the two numerators in their own registers across both multiplies, which is what a named variable assigned twice gives. Neither pragma alone is enough (7 and 46). |

Floors re-measured this batch (all NONMATCHING, nothing landed):

- `datCalendar` `func_00185980` (7): the `position.x` loads. Retail reads `position.x` from its stack home at each of the two sums and keeps only `position.y` in `$f21`; ours shares one load in `$f20`. Direct reads in the call arguments (36), `y` only as a local (15), taking `&position` through a pointer (35) and the file's `opt_common_subs off` / `opt_propagation off` scope all measured; `pragma_sweep --extra` ties at 7.
- `frTagTable` `FUN_003aea50` (7): the fifth halfword's low/high temporaries colour in the opposite order. Shared `low`/`high`/`rawHigh` for the fifth decode (7), `u8`/`u32`/`s32` types for the fifth's locals (9 to 11), a 150-step declaration-order climb (7), `pragma_sweep --extra` (all ties, `peephole=off` 427). The idiom is open-coded in fifteen places in this file, so a decode helper is not the original shape.
- `mt_evtMain` `FUN_0036e2f0` (11): with `opt_common_subs` ON and direct subscripts everywhere (`poll->entry[i].value` / `.kind`, `poll->node[i]` twice in the case 3 arm) cases 2 and 3 match retail instruction for instruction (the index-first `v1` sum with displacements 0x8/0xC, and `addiu $s4,$v0,0x2C` beside `lw $s3,0x2C($v0)`), and ONLY the case 1 loop deviates: retail recomputes `i * 4` and the node address after the call (`sll; addu; sw 0x2C(v0)`), ours shares them in a saved register (a sixth one, frame 0x70). `node` read into a local first, `work->poll.node[i]` for the store (85), `opt_loop_invariants` off/on, lifetimes, strength reduction, propagation and dead assignments all stay at 86. Retail's loop behaves as if CSE were off for the store while case 3 shares, so the cure is a source shape for the loop that I did not find; the 11-edit CSE-off form stays.
- `br_root` `func_001f1c90` (1): with `opt_common_subs off` the only difference is `params[0] |= 1` reloading `params[0]` where retail uses `daddu $v0,$zero,$zero` (the stored zero forwarded). CSE on forwards it (24 edits, the loop's `out` pointer is then shared across the join). A `flags` local (4 to 5 edits), a separate tail pointer (24), direct subscripts for the tail (44) or the arms (35) did not close it.
- `h_sfdply` `func_0010c5f0` (13): the tail of the entry walk. Retail's state 3 arm is `lw s1,0(s1); beqz s1,epilogue; beqz s1,.+4; b top`, i.e. a return test followed by a second, never-taken test whose break target is the queue increment; ours folds the second test into `bnez s1,top`. Nothing else differs but branch offsets. The one forward `goto dispatch` is already there; I did not add another.
- `mt_sceneFunc` `FUN_003bb620` (14): the matrix struct copy (`lq/sq` vs retail's 8-byte `lw/sw` loop); the existing note in the file stands.
- `h_dbprt` `H_Chrdsp_UpdateWork` (602): all one register exchange. Retail colours `work` `$s0`, the setRenderState slot `$s2` and the draw slot `$s1`; ours colours them in exactly the reverse order (`work` `$s2`, setRenderState `$s0`, draw `$s1`). `ra_want` needs structure first (620 opcode differences until the exchange is closed).
- `mt_evtMisc` `FUN_00389b50` (25): `pragma_sweep --extra` finds `opt_loop_invariants on` at nd 21 but the same 25 edits; `decl_order.py` 150 steps, nothing; `ra_want` refuses (a spill rewrote the PCode).

### Batch 5, later

- `h_sfdply` `func_0010c5f0` **13 -> 1 edit** (still NONMATCHING, `086653ad3`). The walk over a queue's entries is now `if (entry != NULL) { do { switch (...) {...} break; } while (entry != NULL); }` instead of the guard `continue` plus `for (;;)`: instruction count, the hoisted constant 3, the entry guard `beqz` and every branch offset match retail, and only the tail of the state 3 arm differs (retail `beqz $s1,+4; nop; b top`, ours `beqz $s1,+4; nop; bnez $s1,top`: retail's back edge is an unconditional jump). Other shapes measured: `for (;;)` with `return; continue;`, a dead second `break` test, an else-break, return-in-else: 13; `while (entry != NULL)` with the guard 8-11, without the guard 4 (the rotated entry jump `b cond` replaces retail's guard `beqz`); `do..while (1)` 13, `while (0)` 35, `while (entry->state != 99)` 17. The dead-looking bottom condition is only reached by the arm's `continue`, which is why the form is kept as a measured improvement and not claimed.
- `mt_evtMisc` `FUN_0038cc10` (214): declaration order (80 steps), `u32 reload`, swapped init order, `reload` initialised at its declaration, assigned late, or as one boolean expression (214-232): the `resource`/`reload` saved-register exchange does not move. The `resource + 0x12C` / `+ 0x13C` addresses ours keeps in `$s2`/`$s1` are the CSE of the colour stores' member address with the struct copies' source address; retail reads `0x12C($s3)` directly.
- `datCalendar` `func_001875f0` (35): unchanged, the `xori` boolean normalisation of `(f32)angle > 180.0f` (see the residual in the file).
- `h_snd` `H_Snd_00109180` (168): unchanged, retail rebuilds `&sBackendControls[channelIndex]` per arm and never holds it across the jump table.

### Batch 5, campD8SetSprite and the Maestro record type

- `MaestroBlobNode.output` is `MaestroOutputRecord*` (it was `void*`); see matching-levers F.29. `func_001126b0` and `func_00112740` **MATCH** (19 -> 0, direct `sample->blob->output[sample->outputIndex].field` at each use; their parameter is `MaestroRenderNode*`, as are `campD8SetSprite`'s and the `uttmx.h` / `h_cutin.h` prototypes). `YSpriteTable` / `YSpriteSlot` (an offset-padded second view in `y_stparts.c`) are removed.
- `campD8SetSprite` 906 -> 83 edits, still NONMATCHING (`opt_loop_invariants` + `opt_lifetimes` on; plain `angle > 180.0f`, not the stored xori flag). The steps, in the order they paid: per-arm colour unpack with u8 channels (826 -> 584), `resourceIndex` read once into a local (584 -> 339, the fourth saved register), positions-then-UVs in each extension block (339 -> 225), direct subscripts (225 -> 174), typed `output` (174 -> 116), compound `-=` for the pivot (116 -> 94), lifetimes (94 -> 83). Left: the xori wrap, the first raster read's `addiu $v0,$a0,0x104` form, the schedule of the UV stores in the bottom/left/right blocks.

## Data phase (placeholder globals to literals, typed objects and evidence-backed names)

What the share (Yajima, mt_evt*, h_*, uttmx, itfMesManager, br_*, frTagTable, datCalendar) went through, in the order that paid:

- **Strings.** A string one unit reads is a literal at its use site (`tools/lit_inline.py` + `tools/lit_accept.py`). Extensions that mattered: `char`/`u8`/`s8` externs with control characters (retype to `const char` first, a `u8` table qualifies only when printable), the unary `&NAME` use of a char array, `.sdata` strings (`SDATA` range; `lit_accept` still decides: `"NULL"` in mt_evtMenu was rejected), and the Ghidra labels `s_NAME_addr`. **Pool bases** (`(const char*)(DAT_006a0000 - 0x1410)`, `&DAT_006a0000[0x10]`): `tools/lit_pool.py` replaces each offset by the literal at the target, only when no code outside the unit reads that target. An empty string `""` that only a static table points at cannot be placed (`link_report`: `.sdata: no address`), so a table with such a row stays a typed extern (mt_evtMenu's four list-box tables).
- **Placeholder families the census missed.** `s_NAME_addr` and `PTR_*_addr` count as placeholders in `tools/name_audit.py`; `tools/dead_decls.py` now deletes their dead declarations (304 in this share, 302 more in `scrComuCommand.c` / `scrTraceCode.c`, copy-pasted preludes).
- **Const tables.** A table one function reads is a `static` of that function (or of the file when several functions of it read it), initialised from retail's bytes (`build/s36/tab_local.py` for scalar tables, `tools/data_define.py` is the batch version). Measured rules: `const` is fine where retail has the table in rodata, and **wrong where retail reaches it through $gp** (`const char* const` flipped `FUN_00369a20` to MISMATCH; plain `const char*` kept it); a table whose retail read is `lwc1` is an `f32` object, not an `RwRGBA` (mt_evtMenu `FUN_003747a0`: 18 edits when typed as a colour); a table shared by two units is a real global defined in the unit that owns its `.sdata` address and declared **unsized** in the other's header (a sized extern there measured 66 edit instructions). Local array initialisers replace Ghidra copy loops: `char names[7][8] = {...}` and `u32 flagIds[5] = {...}` in `frTagTable.c` (the second must sit in the `case` it is used in), `s32 thresholdTable[3]` / `valueTable[3]` in itfMesManager. Pointer tables (`const char*` label tables, `KWindowEntryDescriptor` rows with callbacks) pass `link_report` because it compares relocation-masked bytes.
- **One object, one name.** Offset views of a record under their own placeholder are folded into the record: `DAT_00959ec4/ecc/ed0` and `gItfMesEntries` into `gItfMesManager`, `DAT_00958700` as `EvtMenuPath`'s untagged `words`/`path` union (deleted: `FUN_0037cf50`'s 0x26-pair copy loop is the struct assignment `gEvtMenuPath = *path`, MATCH), `BrDataPersonaLearnTable` into `DatPersonaNormalLearnTable` (`gDatPersonaLearnTable`).
- **Not natural: kept as NONMATCHING.** datCalendar `func_0017fd30` / `func_0017fe10`: `gPcDefaultItemSlots[pcId - 2][index]` costs 13 edit instructions (retail folds the `-2` into the load displacement; the 0-edit spelling `slot = (table[0] + pcId * 12) + index; slot[-24].id` is a hand-written stride and was rejected).
- **Left with evidence too thin to name**: the Yajima state words 0x7ce6bc (a 0/1 mode two helper functions flip for every unit slot), 0x7ce6c4..0x7ce6dc, 0x7ce6cc/d0/d4, the 0x95c110 cell grid; the seven per-kind block words at 0x958470..0x958580 (each tested as `>> 24`); `gEvtMenuPageHandlers` (48 handlers with mixed u64/s32/u32 prototypes: a prototype job).

## Notes (end of the data phase for the yajima-handlers share)

State at the notes: placeholders in the share are down to evidence-thin state words and a few structural items; everything below is committed on a work branch.

- **Done and reusable**: `tools/lit_pool.py` (offset uses of a string-pool base), `tools/lit_inline.py` (+`s_NAME_addr` labels, unary `&NAME`, `.sdata` strings), `tools/dead_decls.py` (+`s_`/`PTR_` placeholders), `build/s36/tab_local.py`-style local statics (use `tools/data_define.py` now), the per-kind payload clean-up scripts `build/s36/pay_slim.py` / `pay_rename.py` (drop unused union members of the `EvtPayloadKind*` structs, then suffix the kept ones with the kind so a plain field of another kind is not read as a second view of them).
- **Measured rules** (see the Data phase section above and docs/matching-levers.md): `const` is wrong where retail reaches a table through `$gp`; a `static const` initialised table lets mwcc fold constant-index reads (`sMapSpriteCells` in y_stparts is a non-const `static`, `const` removed 92 instructions); a table shared by two units is a real global defined in the unit that owns its `.sdata` address and declared unsized elsewhere; retail's `lwc1` read of a 4-byte constant means an `f32` object, not an `RwRGBA`; an empty string only a static table refers to cannot be placed.
- **Left, evidence too thin to name**: Yajima state words 0x7ce6bc (a 0/1 mode two helpers flip for every unit slot), 0x7ce6c4..0x7ce6dc, 0x7ce6cc/d0/d4, 0x7ce6e8[3], 0x95c110 (cell grid); the seven per-kind block words at 0x958470..0x958580 in mt_evtMain (each tested as `>> 24`); frTagTable's font state (0x95ae1c/20 pools, 0x95ae24/28/60/64: a struct recovery, not a name); itfMesManager words shared with frTagTable (0x7cd4e8, 0x7cd500, 0x7ce63c).
- **Left, prototype job**: `gEvtMenuPageHandlers` was routed to an earlier batch (done upstream).
- **`--unions2` residual in the share (26 findings at the notes, from 45)**: all in `include/Event/mt_evtNode.h` and `include/Yajima/y_misc_internal.h`. 16 are `tag_field`: the per-kind payload unions are selected by the node kind (`EvtNode.kind`, 0x38 of EvtChildNode), which is not a member of the payload struct, so the tag cannot name an enclosing field; the fix is to give each kind's payload struct one real selector member it already has (kindUnit/kindP3eff/kindPadact have `mode`) or to split the slot into per-mode structs; EvtEaseWord / EvtPayloadInit's two slot unions are the same case. 4 are `tag_unread` (EvtPayloadPlacement x2, EvtCustomPayload, EvtChildPayload: functions that reach two members never mention the tag word). 6 are untagged dual views: EvtCameraMenuSelection / EvtPositionPageSelection (`word` + `fields`: a packed selector read both ways in MATCH functions), the sceneLight `effect`/`ambient` pair, and y_misc_internal.h's three `id`/`kind` unions. None changes bytes either way; the honest conversion of the packed selectors is a struct-copy of `fields` instead of the word, which costs codegen and needs a measurement per function.
- **Bytes lost to honest bodies in this share** (all NONMATCHING with Residuals): `func_0017fd30` / `func_0017fe10` (datCalendar, 13 edit instructions each), `H_Pad_Poll` (h_pad, 11 edit instructions).
