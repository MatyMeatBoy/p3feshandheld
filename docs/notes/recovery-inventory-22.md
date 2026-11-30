# Recovery inventory 22

batch file the batch list. Batch 1: the three biggest asm-only functions left.

## Recoveries (batch 1)

| Address | Source | Bytes | Reconstruction |
|---|---|---|---|
| `func_001ae580` | `k_fldFrame.c` | 4,960 | Collision mover task update (`FldFrameMoveWork`, nine states). `K_FldFrame_CtlRotate` / `K_FldFrame_CtlMoveForward` are inlined through callee-scoped `#pragma push / auto_inline on / pop` around their definitions (no unit flag; unit 77 -> 78 MATCH). `opt_loop_invariants on` (function-scoped) gives retail's base-first element addresses in the pending-point copy loops. Evidence levers below. |
| `H_SfdPlay_UpdateTask` | `h_sfdply.c`, `h_sfdply.h` | 4,768 | Movie task update. `HSfd` gets `HSfdPlayerParam` (MWSFD_CRPRM, 0x30), `HSfdFrame` (the 0x90 frame record), `RwIm2DVertex quads[4]`; the 44-row movie table is `gSfdMovieTable` (0x005d4b70, rows of 0x28), `HSfdResourceList` types 0x0077e4e0. The six release sites are a `static inline H_SfdPlay_Release` plus an explicit `isStart` test at each site (the `-1` return must escape). |
| `FUN_00373700` | `mt_evtMenu.c` | 4,256 | Edit-window page update (pages 0-18). Block-scoped locals reproduce retail's 0x230 frame; `opt_dead_assignments off` (scoped) keeps the cleared page-4 `RwV3d` and the constant-first schedule of the camera offset. |

MATCH bytes gained: 13,984 B.

## Levers that generalise

- **Retail's inlined callee bodies** (`K_FldFrame_Ctl*`): the frame grows by the callees' temporaries (axis, velocity, negated position) and the `jal` disappears. `#pragma auto_inline on` scoped by push/pop around the callee definitions reproduces it; no per-unit flag is needed.
- **Float arguments and angle wraps**: a separate `heading` local (`heading = 180.0f + angle`) fixes the commutative operand order of `180.0f + x` when the constant is already in a register (`add.s $f20,$f1,$f20`, not `$f20,$f20,$f1`); `current = 180.0f + call; work->currentAngle = current;` keeps the value in a register instead of reloading it; `speed = d / 7.68f; speed *= 2.0f;` keeps the quotient first in the `mul.s`.
- **Literal one ulp off the shortest decimal**: retail's `0x40F5C290` is not `7.68f` (`0x40F5C28F`); write `7.6800003f` with the pool word in the comment. Check `verify.py --json` for `value ... != retail` on `R_MIPS_LITERAL` rows.
- **`quads[i]` loops with `opt_loop_invariants on`: one counter per loop** (`i`, `j`, `k` as separate `s16`); one shared counter took the third loop's colouring 91 edits away.
- **If-chains vs switches**: a value list tested in source order with `beq`/`bne` falls through in order (`id == 1 || id == 35`, `else if (id != 32 && id != 33 && id != 42)`); the same list as a `switch` compares in descending order. A single `case 8:` with `break` gives retail's `beq; nop; b`; a three-case switch lists the cases in the retail layout order (4, 9, 8) and compares them descending.
- **A local pointer read once before the check** (`decoderWork = work->decoderWork; if (decoderWork == NULL || ...)`) removes a reload after a `params->work = ...` store (the stores alias a `void*` field).
- **Block-scoped locals set the frame layout**: all locals of a case in `{ }` inside the case give the 16-byte `RwV3d` slots in retail's order; function-scope declarations put everything above. `RwV3d x = {0}` in a block is a retail-visible clear loop even when nothing reads it, and it is dropped at function scope only if the pragma lets it.
- **`tools/pragma_sweep.py --extra --include-schedule` is a one-call answer for a 2-edit scheduling residue** (`opt_dead_assignments=off`, `FUN_00373700`).
- **Retail passes dummy arguments to an empty callee** (`H_Pad_IgnoreRumbleCallback(0,-1,0,-1)`, `FUN_003628f0(menu)`): give the callee the real parameter list in the header (status-identical) so the caller's argument setup is evidence-backed.
- **An unprototyped retail call** (`FUN_00395550`): a prototyped call CSEs the page values stored just before; keep the K&R `void f;` (not counted by `protos_lint`) with the measurement in the comment.

## Type fixes made on the way

`EvtEventWork.word210` is `EvtLightBurst* lightBurst`; `matrix6a0` is an `RwMatrix` and `FUN_003957d0` takes `const RwMatrix*` (the `EvtMatrix4` typedef is gone); `FUN_003628f0` takes the menu pointer; `gEvtSavedPosition`/`gEvtSavedTarget` (0x00958840/0x00958830) and `gSfdMovieTable` are registered; `_dpfgt` (0x0045EC20, the double greater-than helper) replaces `func_0045ec20`.

## Recoveries (batch 2)

| Address | Source | Bytes | Reconstruction |
|---|---|---|---|
| `func_001f3270` | `sfl_root.c` | 5,088 | Persona-pool roll. Declaration order (`first` before `last`, `j` after `reserved`) with the first loop (0x100-persona scan) on `j` closes the spill slots; the blank re-roll is `type = (type == 3) ? type + 1 : type;`, which keeps the `bne` on the continue jump. |
| `func_001f4a00` | `sfl_root.c` | 2,464 | Second selection loop tests `roll < sum + weights[pick]` before `sum += weights[pick]`: the `addiu` + `lw 0(...)` form of a double read of an array element. sfl_root.c is 17/17 MATCH. |
| `func_001b02c0` | `k_fldStick.c` (split from `k_fldFrame.c`) | 1,104 | Stick heading. The lstickY and button reads index `gPads` through an unsigned copy of the pad index (`u32 port`), lstickX through `padIndex`: the signedness keeps the two `padIndex * 0x36` products apart. `57.295776f` is a literal; retail has it in two pool slots (`0x007cafa0`, `0x007cb114`), so this function is a unit of its own (docs/tu_split.md section 9). |
| `bpTexUpdateNode` | `sfl_card.c` | 2,656 | Member-wise `toCamera.x = toCamera.x;` (x, y, z) after `RwV3dNormalize(&toCamera, &toCamera)`: retail executes three same-slot `lwc1/swc1` copies at `0xE0..0xE8($sp)`; whole-struct, inline-by-pointer and by-value forms differ (project ruling). |

MATCH bytes gained: 11,312 B.

### Levers (batch 2)

- **An unsigned copy of an index changes which products are shared**: `u32 port = padIndex;` for two of three `gPads[...]` reads keeps `padIndex * 0x36` and `port * 0x36` apart (signed and unsigned scale chains are not merged), giving retail's register for the button word.
- **A literal in two retail slots is a unit boundary**: `link_report --explain` showing a pooled literal with two retail addresses is the evidence; a registered name for such a slot only hides it (`matching-levers.md` H.10).
- **Declaration order does not reach every colouring**: `FUN_0038cc10` (`$s0`/`$s3` swap of the resource parameter and the reload flag) is the same under all 49 single-declaration moves, because the vregs follow first assignment, not declaration; `ra_whatif` says the resource node (degree 26 in its pass) has to lose two interferences to be pushed before the reload flag.

## Batch 3 (no new MATCH)

| Address | Source | Result |
|---|---|---|
| `func_0010f6c0` | `uttmx.c` | Typed NONMATCHING draft of the Maestro effect-sheet task update (was `INCLUDE_ASM`), 159 edits of 772. `MaestroFrameRecord` has its fields (mode, type, colour[4], x, y, x2, y2); `sMaestroVertexColor` at `0x007cb568`. Residual: register colouring (`i`/base/`tail`/`lastX`) and one spilled record offset. |
| `k_encount.c`, `k_fldCamera.c` | | Dead `extern f32 sDegreesPerRadian;` removed, the two reads in `func_001d7d40` use `57.295776f`; status-identical. |

### Levers (batch 3)

- **`opt_loop_invariants on` + `opt_lifetimes on` scoped on a big loop body**: 807 -> 774 instructions and 376 -> 272 -> 219 edits for `func_0010f6c0` (a per-effect base `work + i * 4` formed once per iteration instead of a scaled index); found by `pragma_sweep.py`, then `opt_lifetimes` took it to 116 after the body casts below.
- **Colour clamps, `if/else` against `?:`**: with an `s16` variable an `if (v >= 0x100) c = 0xff; else c = v & 0xff;` converts twice (once in the arm, once at the join); the ternary converts once at the join (retail's alpha); an `s32` variable with `(s16)(v & 0xff)` in the else arm converts once in the arm into the variable's register (retail's red/green/blue). `mini.py` on a three-line function shows each form in seconds.
- **A declared local's vreg number is its declaration order; a CSE temp's is its creation order** (`ra_whatif --moves`): a loop index declared above can never be coloured before a hoisted base `work + i * 4` (a temp, so higher-numbered). Declaration-order hill climbing (`build/s30/hill.py`-style, 23 locals) cannot cross that line.
- **A float `cvt.w.s` on `(s32)work->position.x`** is the normal truncating cast; the `.word 0x46000024` in the asm dump is that instruction.

## Batch 4

| Address | Source | Result |
|---|---|---|
| `FUN_0038dad0` | `mt_evtLoadSave.c`, `mt_evtNode.h` | **MATCH** (2,960 B; was `INCLUDE_ASM`). Scene event file section tables: `EvtScenePmHeader` / `EvtScenePmSection`, thirteen child-numbering loops on the existing kind payload structs (`EvtPayloadKindFilter` and `EvtPayloadKindHblur` gain `half02`), the header, then one 0x10-byte table entry per non-empty section. mt_evtLoadSave.c is 18/18. |
| `func_0010ec50` | `uttmx.c` | Typed NONMATCHING draft, 155 edits of 668 (the draw loop of `func_0010f6c0`, state 3 only). |

### Levers (batch 4)

- **N copies of one counting loop on a shared node/child cursor pair**: scoped `opt_lifetimes on` first (638 -> 191 edits; the cursors become short live ranges, `$a0`/`$v1` instead of saved registers), then `opt_loop_invariants on` (191 -> 79; each loop keeps its kind constant in a register). `pragma_sweep.py` finds both in one call.
- **`totalSize = 0; totalSize += 0x20;`**, not `= 0x20`: retail's `daddu $a1,$zero,$zero; addiu $a1,$a1,0x20` and `addiu v,$a1,0x10` (a single `= 0x20` folds into one instruction and into the later sums). **`sectionCount = 2; ... sectionCount++`** (not `= 3`): retail's `addiu $s2,$a0,1` reuses the register that holds 2.
- **A running sum written as one expression adds `term + running` (`addu $a0,$v1,$a0`); `total = a; total += b; total += c;` adds `running + term`** (retail's order for terms reloaded from spill slots).
- **A byte conversion of one use of a parameter**: retail's `dsll32/dsra32` before `+ 0x30` only; an `s8` parameter converts at every widening use (443 edits). Write the cast at the one use (`(s8)mode + '0'`).
- **Assembly-only functions left** (assessed, not started): `FUN_003c33c0` (comuEventExec, social-link event step: the record type at `+0x24/+0x2a/+0x30` overlaps `ComuEventRecord.answers`, eight duplicated case bodies; the pre-asmify Ghidra draft measured nd 1,436 to 1,603), `opRoot00265030` (op_root.c: 0x4530-byte title/opening root state machine, most callees unprototyped; prior measurement nd 1,289), `func_0019b2b0` (k_spipe), `func_001abd20` (k_fldFrame: 0xC80-byte frame, an m2c draft is in `build/m2c`).

## Open (this batch, in order)

Asm-only, in this order: `func_0010ec50` (uttmx, 2,672), `FUN_0038dad0` (mt_evtLoadSave), `opRoot00265030` (op_root.c, unowned), `FUN_003c33c0` (comuEventExec), `func_0019b2b0` (k_spipe), `func_001abd20` (k_fldFrame; m2c draft in build/m2c). Near misses: `func_002f14a0` (14 edits, `$s0`/`$s1` loop index and slot count swapped), `FUN_0036e2f0` (11), `func_001ee2e0` (16, `$s3`/`$s4` swap), `func_0010cdd0` (29), `func_002e58a0` (36), `FUN_0038cc10` (214, `$s0`/`$s3` swap), `campD8SetSprite` in `h_cutin.c` (919, 0x20 bytes of frame short).
