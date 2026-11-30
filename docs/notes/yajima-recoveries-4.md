# Yajima recoveries 4

batch file the batch list. an earlier batch's inventory
(`yajima-recoveries-3.md`) holds the earlier batches; this file starts at the `FUN_0022fa80` notes.

## Recoveries

| Address | Source | Bytes | Reconstruction |
|---|---|---|---|
| `0022FA80` `FUN_0022fa80` | `bpp_panel.c` | 13,344 | The parameter-overlay animation of the battle party panel (ten layouts behind one jump table, counterpart of `FUN_0022f3b0` and `bppPanelDrawParameterLayout`). Took an earlier batch's typed draft from 671 edits to 0. It is plain C89: **every scalar is one function-scope local** and the function is compiled with `opt_lifetimes on` + `opt_loop_invariants on`, as `FUN_0022f3b0` is (1,064 edits without the first, 932 without the second). The per-loop and per-arm registers of `i`/`j`/`k`, `frame`, the coordinates and the angle are the compiler's live-range splits, not block locals. Details below. |
| `0022C8A0` `FUN_0022c8a0` | `bpp_panel.c` | 5,744 | an earlier batch's typed function, 7 edits to 0 with `case 1: colorIndex = 0; break;` in the command-colour switch. Landed after the project reversed the earlier ruling: retail's jump table `0x007b7770` sends entry [1] (`0x007b7774`) to its own `b` stub at `0x0022de14`, which MWCC only keeps for a case whose body held a statement, and `FUN_00360ed0` already has the shape (matching-levers F.10). Measured first: the function is insensitive to `opt_lifetimes`/`opt_loop_invariants` (7 edits either way), and every no-op spelling of case 1 (`break;`, `; break;`, `{ break; }`, `case 1: default:`, an added `default:`) is threaded away (7 edits). |

| `001D9310` `func_001d9310`, `001D94D0` `func_001d94d0`, `001D96A0` `func_001d96a0` | `k_battle.c` | 448 + 464 + 448 | Assembly-only (an earlier batch drafts at 15/36/30 edits). Party scans of the periodic field task: each clears the `EncounterRecord` and lists the active members (slots 1..3) that are below 30% HP and not down / have status bit 0x80 and at least 30% / are between 30% and 60%. As they stand after batch 3: plain `gFldUnitsPc[i].member` accesses under a function-scoped `opt_loop_invariants on` (18/25/20 edits without it), the shared predicate `K_FldUnit_IsPcActive(slot)` (`k_unit.h`) returning `(genusBase != NULL && resrc != NULL) ? 1 : 0` (the flag is zeroed before the address is formed and tested with `sltu`), `record->ids[record->count] = ...; record->count++;`, and the K&R `u32` declarations of `datGetHp`/`datGetMaxHp`/`datGetBadStatusNoDown` in the unit (project ruling; the `u32 -> f32` conversion is retail's `bltz; srl; or; cvt.s.w; add.s`). The first landing used an accessor inline `K_FldUnit_GetPc` and an `id = &record->ids[n]` pointer local to get the same instructions without the pragma; both were workarounds and are gone. |
| `0029A690` `FUN_0029a690` | `btlOrder.c` | 192 | 5 edits (a `$t1`/`$t3` pair) to 0: one cursor and one counter serve both loops (`count = i` after the scan) under `opt_lifetimes on`. See "numbering" below. |
| `0029A750` `FUN_0029a750` | `btlOrder.c` | 1,168 | nd 120 "register colouring only" to 0: `opt_lifetimes on` with one `i` for all five loops and the two `...Ordered` cursors reused by the merge (155 -> 73 edits by the pragma alone); natural initialisation order; `randomValue -= weight` (the compound form masks the `u8` weight, the spelled-out `(u16)(randomValue - weight)` masks the `u16` value); the slot chance through two `u16` inlines (`btlOrderPlayerChance` -> `btlOrderAlternateChance`: retail narrows the 80/20 value once on its own and again after the opening 50 joins it); declaration order with the counters ahead of the weight totals (several orders are exact). |
| `001E58D0` `func_001e58d0` | `k_vpad.c` | 1,840 | Field object placement tool (pick a resource in a list window, move/turn/raise a marker, register it). 24 edits to 0: (1) `K_Draw_CopyPositionCenter` **returns `RwV3d` by value** (`k_draw.h`/`k_draw.c`, definition still MATCH: its zero-initialised unused local is the result object): the caller passes a stack temporary and copies it member by member (`lwc1/swc1` x3) into an initialised block local, where the explicit-pointer prototype gave `ld/sd`; (2) the window result goes through a one-case `switch` (`beq` to the case plus a separate `b` past it); (3) `rotation` is block-scoped (frame order). Follow-up after: the body read the unrelated `.sbss` `sVPadMoveSpeed`; retail reads the literals `0.12f` (`0x007cb118`) and `-0.025f` (`0x007cb11c`) (first landed as statics, see the literal-pool lever). `verify.py` cannot see that (data relocations are masked); `link_report --explain` did. |
| `001D9860` `func_001d9860` | `k_support.c` | 1,664 | Periodic field task (reaper state, members down / hurt / ailing -> a procedure of script `D_007CE220`). 67 edits to 0: value predicates `PeriodicReaperIs(state)` (`xori; sltiu`), the down scan as a `static inline` with its own counter (`PeriodicListDown`, same body as the k_battle scans), task slots written directly, `elapsed > 900`, every case breaking to one `return NULL`, and a doubled `slot = PeriodicFindFreeSlot(work)` where retail kept only the slot search of a check that compiles to nothing. Needs `opt_loop_invariants on` (54 edits without), not `opt_lifetimes`. |
| `001DD8E0` `func_001dd8e0` | `k_support.c` | 592 | Refresh of the party entries of the field status panel. 60 edits to 0: `K_FldUnit_IsPcActive(i)`, every access spelled `gFldUnitsPc[i].member` (no `unit`/`charId` pointer locals: the compiler's own sharing gives retail's mix of a saved element address and recomputed ones), `(u32)` on the level operand of the two unsigned compares (the members stay `s32`: `func_001c65e0` compares one signed), an `s32 id`, and the panel call through `SupportSetPcPanel(u16 charId, s32 mode)` (retail narrows the one wider argument, `andi $a1,$s0,0xFFFF`). `opt_loop_invariants on` (60 without). |
| `001DC6F0` `func_001dc6f0` | `k_support.c` | 496 | Field effect task. 32 edits to 0: the party loop is `K_FldUnit_IsPcActive(i)` + `gFldUnitsPc[i].resrc->base.flags &= ~2` under `opt_loop_invariants on` (39 without: table address and the constants 1 and ~2 are hoisted), an `s32` counter compared with `ARRAY_SIZE(gFldUnitsPc)` (retail's `sltiu`; a `u32` counter is a different index expression from the predicate's `s32 slot` and the element address is formed twice), `timer > 40` (D.8). |
| `001DDE00` `func_001dde00` | `k_support.c` | 2,096 | Standing animation (0/1) of a party member's field model, by character, field and flag 0xC35 / poison. 461 edits to 0 by matching-levers D.11: one `result` variable, a `break` per arm, a single `return` (as the MATCHed siblings `func_001de630`/`func_001ded40` are written); `gMtScene->fldMajorId`/`fldMinorId` read in every term; `datGetTime` once per term; cases 10 and 13 have their own copies. |
| `001DF450` `func_001df450` | `k_support.c` | 1,568 | Idle animation of a party member (hero: 15 in the dungeon fields, 6 + `RpRandom % 3` elsewhere, the standing one in a few fields). 291 edits to 0, first compile after the D.11 rewrite: `result` preset from `func_001dde00`, a one-case `switch`, the month/day test written once per day (`clndGetCurrentMonth` is called twice), and fields 41..47 listed twice as retail tests them. |
| `001DCB60` `func_001dcb60` | `k_support.c` | 2,256 | Assembly-only "field icon draw" task, written from the disassembly (67 edits on the first compile, then 29, then 0). `FldEffectDrawWork` gets its two `RwIm2DVertex` quads (frame `0x20`, icon `0x120`), the counter (`0x220`) and a `Model*` (`0x224`). Closed by: a `u8 alpha` (`daddiu $v0,$zero,0xFF` is a byte constant; a `u8` still converts to float through the unsigned sequence), `++work->anim > 8` (D.8), `opt_loop_invariants on` (33 without), and the three depth values (`zFar`, `zNear`, `farPlane`) declared at function scope ahead of the quad coordinates: block-scoped they were coloured after them (`$f20` instead of `$f25`). Retail's render-state function address in `$s1`/`$s0` needs nothing special: plain `RwRenderStateSet`/`RwIm2DRenderPrimitive`. |
| `001DFA70` `func_001dfa70` | `k_support.c` | 2,672 | Assembly-only "set free camera" debug task, written from the disassembly (60 edits on the first compile, 0 after three changes). `FldEffectResourceWork` gets its saved `RwMatrix` (`0x10`) and `RwCamera*` (`0x50`). (1) The case-1 locals are initialised declarations of the case block (`moved = 0`, `axis = &up`, `move = {0}`, `angle = 0.0f`): retail zeroes `move` inside the case, not at function entry. (2) Four stick variables instead of one: the two that do not live across a call sit in `$f2`, the other two share `$f21`. (3) The Euler angles are multiplied by `57.295776f` in statements of their own before the `printf` (`pitch *= 57.295776f; ...`): one load and all three products ahead of the first float-to-double call. Written inside the `printf` arguments the literal is the first operand and is reloaded per argument. `0.0125f` and `-0.1f` are literals (`0x007cb088`, `0x007cb110`; the first is the same slot `btlFormation.c` reads). Registered `asinf` (`0x0052ea00`). |
| `0038E860` `FUN_0038e860` | `mt_evtLoadSave.c` | 2,184 | 1 edit to 0: the second file handle is stored and passed to the inline open check in one expression (`evtAssertFilesOpen(pm2File, pm3File = FUN_004c0240(...))`), so the test reads the call's result register (`bnez $v0`); project ruling: a genuine store-and-pass is acceptable with a comment. |
| `001E60B0` `func_001e60b0` | `k_fldPosEdit.c` | 2,448 | Assembly-only editor for placed position markers, written from the disassembly on `func_001e58d0`'s marker code. First compile differed only in the frame (the name buffer is `0x80` bytes). The list entry's value slot holds the node pointer (`*(FieldRuntimeTaskNode**)sdkLboxGetValuePtr(...)`); the two marker colours are unit statics read by address. |
| `001E3F10` `func_001e3f10` | `k_vpad.c` | 3,072 | Assembly-only NPC placement editor. 44 edits on the first compile, 0 after: `u16 id` (the extra `andi 0xFFFF` in one case is the re-mask after an `if`/`else` join), component adds instead of an `RwV3dAdd` the headers do not have, and the type and value written to the placed record and the scene resource in one assignment each (one load, two stores; project ruling: acceptable, one loaded value stored into two real records). `sdkLboxGetValuePtr` returns `void*` now (the slot is a kind-selected payload: a 16-bit id, an int or a node pointer, cast per use). |
| `001E4BC0` `func_001e4bc0` | `k_vpad.c` | 3,168 | Assembly-only editor for placed NPCs; exact on the first compile with the idioms of the two above. Retail calls `MT_Scene_SetResPlacement` twice, the first time before the rotation is computed. |
| `001E3940` `func_001e3940` | `k_vpad.c` | 1,488 | Assembly-only: places a field's NPCs from its record file. 31 edits on the first compile, 0 after five changes: two loop counters (`$s0`/`$s3`); `rotation` declared ahead of the initialised locals; `opt_loop_invariants on` (3 edits without); **`u16` animation ids** in the talk entries (the conversion to `mdlAnimSet`'s `s16` parameter makes that argument the first one evaluated, so its load precedes the model's); and the file choice as three arms with a separate `header` local, `else if (file != NULL) { header = file; } else { return 1; }`: the middle arm is a copy the register allocator removes, which leaves retail's `beqz; b` pair. `ResrcNpcTalkA`/`B` gained `animId`, `scale`, `iconFlag`; `func_001dd460` is `(kind, priority)`. |
| `001E2E50` `func_001e2e50` | `Field/k_fldFBN.c` | 2,800 | Assembly-only loader of a field's NPC record file. One inline helper `FbnCreateModels(void* file)` expanded twice (the request's buffer, the pack's cached file); opcode-exact once the helper existed, then the colouring: `opt_lifetimes on` (76 mismatched roles to 16), the counter initialised before the count, a declaration-order hill-climb on the helper's locals (`build/f2c/helper_order.py`, 16 to 9), and the helper taking `void*` and copying it into a typed `header` local (9 to 0: with a typed parameter the second expansion's header went to `$s1` instead of `$s4`). `opt_loop_invariants on` (105 edits without) and `opt_dead_assignments off` (24: retail keeps a talk-record counter nothing reads). The pack arm returns 1 whether or not the file is cached. Types folded: `ResrcNpcTalkB` is the single 0x80-byte community record (k_data.c's private `KComuTableRecord` is gone). |
| `001E05B0` `K_VPad_UpdateTask` | `k_vpad.c` | 3,152 | Assembly-only player pad task. 787/787 instructions and 108 edits on the first compile; 2 after typing `VPadWork` (`animId` an int, the three counters signed) and ordering the declarations (the work pointer, an unused `camera = kwlnGetMainCamera` and the axis are initialised declarations; the local matrix first); 0 after `func_001e1590(task, playerHeading, inputHeading, matrix)`. `K_FldFrame_CtlMoveForward` is `(task, dist)`: both parameter orders were read from the callers' argument evaluation order (an earlier batch's lever). `k_vpad.c` is 80/80. |

`bpp_panel.c` is 24/24 and `btlOrder.c` 22/22 MATCH. MATCH bytes gained: 13,344 + 5,744 + 1,360 + 192 + 1,168 = 21,808 B, plus batch 3: 1,840 + 1,664 + 592 = 4,096 B (25,904 B). Batch 4: 496 + 2,096 + 1,568 = 4,160 B (30,064 B); Then `001dcb60` 2,256 B and `001dfa70` 2,672 B (34,992 B); `k_support.c` is 28/28. Batch 6: 2,184 + 2,448 + 3,072 + 3,168 = 10,872 B (45,864 B). Batch 7: `001e3940` 1,488 B (47,352 B), and the two `volatile` float externs of `k_vpad.c` became the literals `359.999f` / `0.001f` with every status unchanged. Batch 8: `001e2e50` 2,800 B and `001e05b0` 3,152 B (53,304 B); the old `k_vpad.c` range is three units now (`k_vpad.c`, `k_fldPosEdit.c`, `Field/k_fldFBN.c`), all without `INCLUDE_ASM`.

## FUN_0022fa80: what closed it, in the order it paid

Measured with `tools/arm_edits.py` (structure = registers and stack offsets masked / full) and, once the opcodes agreed,
`tools/reg_webs.py` (roles = retail live ranges whose register differs in ours).

Structure (148 -> 13, the 13 being relocated immediates only):

1. **Path tables are not `const`, and are read through pointer-taking inline helpers.** `bppPanelLerp(const f32* from,
   const f32* to, f32 t)` and `bppPanelDelta(const f32* to, const f32* from)` called as
   `bppPanelLerp(&gBppPanelDriftPath[slot].a.x, &gBppPanelDriftPath[slot].b.x, 0.95f * factor)`. With `const` tables MWCC
   keeps the four loaded floats in saved registers across the frame call (struct 151, `lwc1 $f23..$f20`); without it
   retail's shape appears: the element address is formed once, the `addiu`s of the three other members are spread
   through the first lerp, and the row address is rebuilt after the call. Layouts 1, 2, 4/10, 5 and 7: 148 -> 78, and
   the instruction count became retail's 3,335.
2. Layout 1: the fade loop addresses its quad as `&layout->quads[i * 2] + j` (a hoisted `pair` local computed the pair
   address in the wrong order); the placement half keeps `pair = &layout->quads[i * 2]` for the two calls; the scale is
   a variable in both halves (`scale = 1.0f; ... frame->width * scale`: retail multiplies by the loaded `1.0f`).
3. Layout 3: the four origin sums are written inside the `switch (i)` arms (`ox = 80.0f + posX; ... pivotX = ox;`), and
   the angle is two statements (`angle = angle + 3.14f * (2.0f * turns); angle = angle + -0.349f;`).
4. Layout 6: `bppPanelTurns(f32 turns)` (by value) for the two wobble products: an inline's parameter copies make each
   product finish before the subtraction (`mul.s`, `mula.s`, `mul.s`, `mul.s`, `msub.s`). The same helper in layout 3
   is wrong (retail fuses that product with the following add), so layout 3 writes it in place.
5. Layout 0: the Bezier takes its four control values **by pointer** (`bppPanelBezier(&corner[0].x, ...)`): the loads then
   happen where the inline's expression uses them and the x chain finishes before the y chain (38 -> 0). By value the
   arguments are loaded first and the two chains interleave.
6. `ry = x * sinf(a) + y * cosf(a)` (not `y * cos + x * sin`): 20 `jal` targets were exchanged between `cosf` and `sinf`.
   This is invisible to every instruction diff (relocations are masked); `tools/reloc_audit.py` catches it on a MATCH
   row, a per-call comparison of retail's targets with our relocation symbols catches it earlier.

Registers (105 mismatched roles with the structure closed; 90 after item 6, 75 after interim forms of the layout 3/6
corner loops that item 7 made unnecessary):

7. `#pragma opt_lifetimes on` and **one function-scope declaration per scalar** (75 -> 46). The draft had case-block
   locals and, in my first attempt, one block-scoped counter per loop; both leave the saved registers rotated between
   arms, and the pragma alone changes nothing while the scalars are still block-scoped. With function-scope locals the
   allocator's own live-range splitting gives each loop its counter register.
8. Declaration order, read from the capture instead of searched: the renumbering search (now `tools/ra_want.py
   --search`) answered "the table pointer above the counters" (`s32 i; s32 j; s32 k; BppFrame* frame; void* table;`,
   46 -> 22) and, for the floats, "`posX` first, `angle` and `posY` last" (22 -> 12, together with a first renaming of
   layout 6's temporaries).
9. Layout 6's pivot is held in `cx`/`cy` (the variables the other layouts use for their centre), not in the `pivotX`/
   `pivotY` of layout 3 (12 -> 0): the roles showed retail colouring layout 6's pivot like the centres.
10. Literals: `verify.py` then reported nd 6. Two wobble terms are `0.02f` (the first is `0.04f`) and -40 degrees is
    `-0.69813174f` (`0xbf32b8c3`): read every pool float from the image (`gp` + offset), not from a neighbouring arm.

Data registered: the twelve tables at `0x0068e400..0x0068e680` (`gBppPanelSparkHandles/Ends`, `gBppPanelBlinkPath/Keys`,
`gBppPanelSwirlPath`, `gBppPanelFlitterPath`, `gBppPanelTwinklePath`, `gBppPanelDriftPath`, `gBppPanelKeysLayout2/4/5/7`)
and the four `.sdata` float variables at `0x007cc448..0x007cc454` (`gBppPanelSpark{FadeInEnd,FadeOutStart,GrowStart,GrowMid}`).

## Levers

- **A source variable that changes register from loop to loop is `opt_lifetimes on`, not a set of block locals.**
  Symptom: the loop bodies agree with retail, the counter or pointer is `$s3` in one loop and `$s1`/`$s4` in the next, and
  `tools/reg_pairs.py` shows no single substitution. Declare the value once at function scope and turn the pragma on for
  the function. Siblings in one file tend to share the setting (`FUN_0022f3b0` and `FUN_0022fa80`).
- **Count roles, not edits.** The 493 edits left after the structure closed were 105 values, 46 after the pragma, and
  each later step removed a named group.
  `tools/reg_webs.py FILE FUNC` prints them; `tools/ra_want.py FILE FUNC TAG [--search]` maps them to virtual registers
  of a `rareduce` capture and proposes the renumbering.
- **`const` on a global is visible in the code**: a value loaded from a `const` object survives calls in a saved
  register; a non-`const` one is reloaded. Retail reloading a table element after a call means the table is not `const`
  (or was read through a pointer).
- **Inline parameters choose the evaluation order.** By value: every argument is evaluated (loaded) first, in order, and
  the result is a copy that stays where the statement is (use it to keep `a + b` ahead of a following call, or to finish
  a product before a subtraction). By pointer: the loads happen inside the inline's expression, in its order.
- **`x = y + c` puts the constant first, `x += c` the variable first.** Retail's `add.s $f21,$f25,$f0` for a fresh
  destination needed the by-value helper `bppPanelOffset(ox, 5.0f)`; in-place sums are plain `+=`.
- **A redundant case-body store is acceptable only with structural retail evidence that the case had a body** (project
  ruling for `FUN_0022c8a0`): a jump-table entry with its own `b` stub.
- **Member offset added after the element address = `opt_loop_invariants on`.** `lui/addiu sym; addu; lw 0x48($v0)`
  (and `addiu $s0,$v0,0x1a8` for a member pointer kept across calls) instead of the offset folded into the symbol
  (`addiu $v0,$v0,%lo(sym+0x48)`) is what plain `gTable[i].member` compiles to inside a loop with the pragma on. An
  accessor inline returning `&table[i]` and a pointer local to the entry reproduce the same instructions without the
  pragma; I landed that first for the k_battle scans and replaced it (the natural spelling plus the pragma also
  closed `func_001d9860` and `func_001dd8e0`, which the accessor could not).
- **Let the compiler choose which accesses share the element address.** `func_001dd8e0` keeps `&gFldUnitsPc[i]` in a
  saved register for some members and recomputes it for others; any `unit`/`charId` pointer local moved that. Spelling
  every access `gFldUnitsPc[i].x` gave retail's mix.
- **A value test of a condition (`sltu $v0,$zero,flag`, `xori; sltiu`) is an inline predicate whose return is
  `(cond) ? 1 : 0`.** In the body `(flag ? 1 : 0)` is a banned normalisation; as the return of a predicate retail
  expands at several sites it is the helper's natural form (project ruling). A predicate taking the *slot* zeroes the
  flag before the element address is formed (retail); one taking the unit pointer evaluates the argument first (4
  edits).
- **A struct returned by value** shows as a call with a stack temporary in `$a0` followed by `lwc1/swc1` member copies
  into an *initialised* declaration (`RwV3d lowered = K_Draw_CopyPositionCenter(task);`); a struct assignment between
  two locals is `ld/sd`. The callee's "unused zero-initialised local" is the result object.
- **`beq X; nop; b Y`** where an `if` gives one inverted branch is a one-case `switch`.
- **A helper's `u16` parameter explains a lone `andi 0xFFFF` at a call** whose callee takes an int: the other call
  sites pass a freshly loaded `u16` and need no mask.
- **Two separate jumps to the exit per two-way choice = one result variable** (matching-levers D.11). `if (c) return A;
  return B;` is rewritten into a conditional value unless the test's block has exactly two predecessors; measured in
  `build/f2c/lab6.c`..`lab9.c`. An enum result type stops the `sltu`/`xori` fold but keeps the join.
- **`sltiu` on a signed counter** is `i < ARRAY_SIZE(table)` (`sizeof` makes the comparison unsigned, the index stays
  signed and so stays the same expression as an inline's `s32 slot`).
- **Saved float registers follow the declaration scope.** Three values of an inner block that retail colours ahead of
  five function-scope ones (`$f27..$f25` vs `$f24..$f20`) had to be declared at function scope before them; their
  order among themselves did not matter (`func_001dcb60`).
- **`daddiu $vN,$zero,K` for a small constant is a `u8` variable**, `addiu` an int one.
- **A gp-relative float load at `0x007ca8xx..0x007cb1xx` is a literal, not a variable.** A float constant whose low 16
  bits are not zero cannot be built with `lui`; MWCC emits it as an `R_MIPS_LITERAL` slot and the linker merges equal
  slots program-wide. `build/f2c/gpmap.py LO HI` shows the signature: every slot is read with `lwc1` only, never
  stored, has a non-zero low half, and is shared by unrelated units (`0.0125f` by `k_support.c` and `btlFormation.c`,
  `-0.1f` by `k_support.c` and `mt_evtMenu.c`). So `0x007cb118`/`0x007cb11c` in `k_vpad.c` are `0.12f`/`-0.025f` and
  `0x007cb114` is `57.295776f`; I first wrote them as statics and as an extern `sDegreesPerRadian` (both MATCH, since
  the image bytes are the same) and replaced them. The names other units give such slots (`DAT_007cb110`,
  `fGpffff8398`, `gPI2`, `DAT_007cb144`) are literals too.
- **Whether a literal is loaded once or per use is the statement form.** `printf(fmt, a * K, b * K, c * K)` loads `K`
  for each argument with `K` as first operand; `a *= K; b *= K; c *= K;` before the call loads it once and multiplies
  variable-first (`mul.s $f12,$f23,$f0; mul.s $f22,$f22,$f0; mul.s $f21,$f21,$f0`, `func_001dfa70`).
- **A local zeroed in the middle of the function** (`sb $zero` loop after other initialisations) is an initialised
  declaration (`RwV3d move = {0};`) of that block, in declaration order with its neighbours.
- **One float value in a scratch register here and a saved one there** is several variables, not one reused.
- **Asm-only functions are worth a direct write-up**: both tasks here compiled within 70 edits of retail on the first
  try from a careful reading of the disassembly, and each closed with three source changes.
- **A string literal that two functions use but retail keeps twice is a unit boundary** (docs/tu_split.md section 8):
  `link_report --explain` reports it as a static section whose references imply two addresses. Run it after every
  MATCH that adds a string literal.
- **Sibling tools are worth doing together**: the four editor tasks share the pad block; once `func_001e58d0`
  matched, the three assembly-only ones took one or two compiles each.
- **`beqz X,RET; b BODY; RET:` where an `if (x == NULL) return` gives one `bnez`** is an arm that held only a copy:
  `else if (file != NULL) { header = file; } else { return 1; }` with `header` a local and `file` the parameter. The
  copy is coalesced away after the branches are laid out. An empty arm, a one-case `switch` and the inverted nesting
  do not give it (`func_001e3940`).
- **An argument that needs a conversion is evaluated before the plain ones.** `mdlAnimSet(resource->mdl, 0,
  entry->animId, 8, 1)` loads `animId` before `resource->mdl` when the field is `u16` and the parameter `s16`; with an
  `s16` field the loads come in argument order.
- **A `volatile` on a float extern in the literal-pool range was standing in for a literal**: a literal is reloaded at
  every use anyway. Replace both the qualifier and the name with the value.
- **The same body twice with its own stack locals each time is one inline helper expanded twice.** If one expansion
  colours and the other does not, look at the parameter: a helper that takes `void*` and copies it into a typed local
  has one more variable per expansion than one with a typed parameter, and that was the whole difference here.
- **A counter retail increments and never reads** survives only with `opt_dead_assignments off` (scoped, with the
  addresses of its instructions in the note). Check first that it is not a field or global and that no later
  instruction reads the register before it is redefined.
- **`verify.py`'s `WRONG_SYMBOL` catches a registered name on the wrong variable**: registering `sComuTableRecords` at
  an address that was really `sComuTableEmptyRecords` turned two MATCHed k_data.c functions `WRONG_SYMBOL` at once.
- **When a draft is opcode-exact but mis-coloured, compare opcodes with registers masked** (ten lines of difflib over
  `fnalign --dump`) before reading the edit list: 776 "edits" were 0 opcode differences.
- **`verify.py` does not see which variable a gp-relative load reads.** After a MATCH that touches statics, run
  `python tools/link_report.py --explain <unit>` (a static resolving to two retail addresses demotes its functions).
- **Narrow-integer masks say which operand is the variable.** A `u16` that is only added/subtracted and truncated is
  not masked on use, a `u8` operand of it is; MWCC keeps "clean" knowledge along single-predecessor blocks and drops
  it at a join. Compound assignment (`x -= w`) and the spelled-out cast form mask different operands.
- **Two `andi 0xffff` in a row are two typed steps**, here two `u16` inline returns; a cast on a constant ternary is
  folded away entirely.
- `tools/reg_webs.py` + a declaration-order hill-climb scored by miscoloured roles (0.1 s per candidate through
  `fnalign.compile_function`) closes the order once the structure is right; then pick the tidiest exact order by hand.

## Numbering: why a second pair of locals cannot stand in for a reused variable (FUN_0029a690)

`tools/rareduce.py --pcode` on the 5-edit body: the declared locals are `v33..v40` (function-scope, block-scoped and the
locals of an expanded `static inline` alike: all are numbered before any code), the frontend's hoisted loop invariants
come next (`v41`/`v42` = `(u16)genus` for the inner and outer loop, `v43` a CSE temporary), statement temporaries
after that (`v44`...). Caller-saved values are coloured in descending number, so a declared cursor/counter is always
coloured *after* the hoisted invariant. Retail has them before it (counter `$t1`, cursor `$t2`, genus `$t3`, flag
`$t4`): they are numbered above `v42`, which only a live range created later can be. `opt_lifetimes on` creates one
for every further live range of a variable, so the scan loop and the pass loop share `actions` and `i`. Measured
without effect: block-scoped pair (12 edits), initialised block declarations, a K&R parameter, a local copy of
`genus`, the pass as a `static inline` (locals still `v35..v37`), `defer_codegen`/`inline_bottom_up`/`auto_inline`.

## Measured dead ends (FUN_0022fa80)

- One block-scoped `s32 i` per loop (20 loops) without the pragma: 493 edits before and after.
- A pragma sweep on the function before `opt_lifetimes`: `opt_propagation off` 1,477, `opt_dead_assignments off` 591,
  `peephole off` 1,863, `opt_common_subs off` 2,705, `optimization_level 1/3/4` 2,930/3,675/3,761;
  `opt_strength_reduction`, `opt_dead_code`, `opt_vectorize_loops`, `opt_unroll_loops`, `global_optimizer`, `scheduling`
  change nothing.
- Corner loops as inline helpers with their own counters fixed layout 3/6's `$v1` counters before the pragma and were
  removed after it (plain `k` loops are exact under `opt_lifetimes`).
- `bppPanelTurns` in layout 3: 5 structural edits (`mul.s; add.s` for retail's `adda.s; madd.s`).
- Plain `ox + 5.0f` in layout 6: operand order `add.s $f21,$f0,$f24`; `cx += 5.0f` on one variable: a `mov.s` moves ahead
  of the test and the `else` copy disappears.

## Measured dead ends (func_001d9860, before the pragma lever)

All with the accessor-based predicate, kept here so nobody repeats them: scan written in the function body: 12 edits,
`slot` and the scan counter exchange `$s3`/`$s4` (block-scoped declarations, reusing `i` for the first slot and a
declaration-order hill-climb change nothing; `ra_want --search` wants the counter numbered above the slot's range,
which only a helper's own local is); scan in a helper: 14 (genusBase reloaded for the call); a `unit` local plus a
hand-written flag: `active &&`/`!= 0`/`> 0`/`!!` 10, `active == 1` 2, `(u8)active` 1, `(active ? 1 : 0)` 0 (banned);
a unit-pointer predicate 4; `#pragma auto_inline on` on a plain `static` scan 14.

## Tools added

- `tools/reg_webs.py FILE FUNC [--candidate BODY.c]`: web-level register comparison (reaching definitions on both
  streams, retail webs as roles). Needs opcode-aligned streams. Also run on `FUN_0029a690` (2 roles, the known
  `$t1`/`$t3` pair) and `FUN_0038e860` (1 role).
- `tools/ra_want.py FILE FUNC SNAP|TAG [--search]`: aligns a `rareduce` capture's PCode with the object, reads the retail
  register of every virtual register and searches single renumberings with `tools/ra_whatif.py`'s replay.

## Gates

Batch 6 (`0038e860`, k_vpad `001e60b0` / `001e3f10` / `001e4bc0`, the `k_fldPosEdit.c` split, literal-pool
clean-up): numbers in the commit that adds this paragraph.

Batch 5 (k_support `001dcb60` and `001dfa70`, both assembly-only before; unit 28/28): numbers in the commit that adds
this paragraph.

Batch 4 (k_support `001dc6f0`, `001dde00`, `001df450`, matching-levers D.11 and V.1b): numbers in the commit that
adds this paragraph.

Batch 3 (k_vpad `001e58d0`, k_support `001d9860` + `001dd8e0`, k_battle respelled): tip `622735551` (merge of
`p3fes-complete` `467d32235`): 14,047 rows, 10,058 MATCH, `report_cmp` against `merged432.json` 2 differences (both
NONMATCHING -> MATCH), plausibility/callcast 0, name_audit 0, name_dupes 0, reloc 0, literals 0 mismatches (3,251),
defuse 0, protos_lint exit 0 (345), nulscan 0, both checksums OK, 26 demotions.

Batch 2 (k_battle trio, btlOrder pair): numbers in the commit that updates this file.

Tip `899a3c074` (contains the `FUN_0022fa80` commit `edc22e828`): 14,047 rows, 10,026 MATCH, `report_cmp` against
`merged423.json` 0 differences; plausibility/callcast 0, name_audit 0, name_dupes 0, reloc 0, literals 0 mismatches,
defuse 0, protos_lint exit 0 (349), both checksums OK, 26 demotions. The batch with `FUN_0022c8a0`, the tools and these
notes is gated in the commit that adds this file (numbers in the commit message).

## Batch 9: `y_stparts.c` (notes from batch-1 at 111/121; now 120/121)

Full gate at `1aa0d71f2` (merge of `p3fes-complete`): 14,047 rows, 10,157 MATCH, no MATCH lost against
`merged451.json` (+2 there, the rest was merged earlier), plausibility `--callcast --unions --puns` 0, name_audit 0,
name_dupes 0, reloc 0, literals 0 mismatches (3,595), defuse 0, protos_lint exit 0 (334), nulscan 0, both checksums OK,
26 demotions, `link_report --explain src/Yajima/y_stparts.c` clean.

| Address | Bytes | Before | What closed it |
|---|---|---|---|
| `0043CA30` | 45,216 | 90 edits, 5 arms | arm 2: the file size goes to `RwCalloc` / `memcpy` as `(s32)`; arm 26: one assignment for the three equal colour channels (`c.r = c.g = c.b = 0xff`, retail forms the address before any store and stores innermost-first); arm 29: `rowY = ...; rowY += ...;`; arms 35 and 44: `selected` is the `s8` 1-based id and every use writes `selected - 1`; arm 35's tail has its own `spriteX`; arm 44: row cells assigned inside the loop, centring term `(6 - n) * 0x20`. Six pad tests read `justReleased` (+6), not `justPressed` (+2): invisible to verify, found by `link_report --explain`. |
| `0044BEB0` | 5,968 | 14 edits (registers) | the start cell of both path requests is written in the call; `Y_UnitCtl_IsUnitActive(work)` replaces the free-standing `active = (...) ? 1 : 0` (also in `0044aaf0`, `0044dfc0`). |
| `0044F300` | 1,968 | 17 edits | the narrowed player id is `char`, the type of `unk_18` and of `FUN_00437e20`'s parameter. |
| `00452A70` | 1,280 | 27 edits | every argument of the two path requests in the call; three unused locals removed. |
| `004523C0` | 1,712 | 248 edits, 6 words short | plain `gFldUnitsPc[i].resrc` / `gFldUnitsEc[work->unitIndex].resrc` at each use, arguments in the calls, `opt_loop_invariants on`; three pointer locals and ten value locals removed. |
| `00452010` | 944 | nd 562 | from the disassembly: inline `s8 Y_Smap_IsOpenCell(s8 x, s8 z)` expanded twice, initialised declarations, `i`/`j` declared before them, `best <= i + j`. |
| `00452F70` | 864 | `INCLUDE_ASM` behind `NON_MATCHING` | from the disassembly: returns `RwV3d` by value and takes the task (prototype fix), one forward `goto` out of the stairs search with the measured shared-exit note, own counters for the second scan, `work->unk_34 = FUN_001bf220(col, row)` per direction. |
| `004514A0` | 2,256 | 407 edits | from the disassembly: three float locals for the neighbour centre with `y` never assigned (retail reads `$f20`), `direction == -1` tested before the switch, the start index written at the queue seed and again for the saved copy, own counter for the copy loop. |
| `004534B0` | 2,272 | 515 edits, 58 words short | written like its twin `FUN_00433de0` (y_misc.c): fields at every use, an index local only for the first neighbour, no pragma. `unk_78`/`unk_79` are `u8`; `FUN_00453ed0` then needs `work->unk_78 = work->unk_5c = goalX`. `FUN_00453d90` rewritten with one `x`/`y` pair so the leaked `opt_propagation off` region could go. |

Still NONMATCHING: `00447F90` (208 B, 2 edits). Retail evaluates the entry index before it loads `DAT_007ce6ec`; the
body `if (entry[i].id == entry[slot].id) { row = i; }` in its (retail-empty) counting loop, with `row` never read,
measures 0 edits. Not applied: it is a guess about removed code and needs a dead local. The note is in the source.

### Levers of this batch (all measured)

1. **Write the arguments in the call.** `startX = GetX(a); startZ = GetZ(a); f(unit, startX, startZ, ...)` and
   `f(unit, GetX(a), GetZ(a), ...)` emit the same instructions, but the `s8` locals are numbered before the function's
   other locals and take their saved registers (`0044beb0`), a CSE temporary of a later argument is formed after the
   locals instead of at the statement start (`00452a70`, `004523c0`), and inlined helper arguments are evaluated
   right-to-left before the other calls, which decides their parameter stack slots (`00452a70`).
2. **`char` is not `s8`.** A local that feeds a `char` field and a `char` parameter must be `char`; as `s8` the int
   promotion made for `id != 0` is shared with the call argument and the store and lands in a saved register.
3. **A narrow local holding a field value, with `local - 1` at each use**, is hoisted into a loop preheader and reused
   after the loop; an `s32` local holding the decremented value is computed where the statement stands
   (`0043ca30` arms 35/44).
4. **A predicate takes what it reads.** `Y_UnitCtl_IsUnitActive(work)` reads `work->unitIndex` after the flag is
   cleared and shares the scaled index with the next statement; a slot argument (75 edits) or a row pointer (52) is
   evaluated before the flag is cleared.
5. **`x * 0x20` and `x << 5` are different CSE candidates** (the order of the temporaries changes); `best <= i + j`
   gives `slt $at`, `i + j >= best` gives `slt $v1`.
6. **Statement-per-channel vs one assignment.** `c.r = c.g = c.b = v` forms the element address before the first
   store; three statements store first. `a->u8field = a->charfield = charParam` stores the raw parameter; two
   separate `u8` stores of one `char` parameter share a masked copy (`andi 0xFF`).
7. **Two scans, two pairs of counters** when retail colours the second scan the other way round (`00452f70`: no
   pragma, no declaration order of one pair reaches it; 120 permutations stayed at 24 edits).
8. **One pair of locals for "the cell in hand"** (`00453d90`): with separate start locals, propagation moves the
   first load past its statement; reusing the loop's `x`/`y` keeps both loads ahead of the first store.
9. **An uninitialised local is a callee-saved register read** (`004514a0`, `$f20`): do not look for the store.
10. **Field reads before a call** (`lbu $s0` ahead of `jal K_Field_Get`) are CSE temporaries of the index expression,
    not locals; an explicit local is merged with an earlier test of the same field (5 edits).
11. **Build defaults of this unit**: `opt_propagation` is on (`reset` == `on`), `opt_loop_invariants` and
    `opt_lifetimes` are off. A file-scope `opt_propagation off` with a missing `pop` ran over ten functions; one
    needed it. Check `reset` before adding `on`.
12. **The trap:** verify masks the low half of a data relocation. A NONMATCHING body can carry a wrong member
    (`justPressed` for `justReleased`) for as long as it stays NONMATCHING; run `link_report --explain UNIT` the
    moment a function closes.

Scratch tools of this batch are in `build/ys/` (untracked): `difflist.py` / `sidebyside.py` (word-level retail vs
candidate for one function), `gen_14a0.py`, `gen_34b0.py`, `gen_3d90.py` (candidate generators with switches),
`cmp_full.py` (MATCH lost/gained between two full reports).

## Batch 10: `y_misc.c` (219 -> 224 of 228) and `y_timeLimit.c` (30 -> 31 of 34)

Full verify at `640afc3f3` (merge of `p3fes-complete` plus this batch): 14,047 rows, 10,171 MATCH, no MATCH
lost against `merged456.json`; plausibility `--callcast --unions --puns` 0, reloc 0, literals 0 mismatches (3,716),
defuse 0, protos_lint exit 0, nulscan 0, both checksums OK, 26 demotions, `link_report --explain` clean for y_misc,
y_timeLimit, y_stparts and the Fcl unit. The two name gates failed there on a stale `name_dupes_allowlist` line for
`bcm_main.c` (not this batch); they pass at `cc89d077a`, which is `p3fes-complete` with everything of this batch in it.

| Address | Unit | Bytes | Before | What closed it |
|---|---|---|---|---|
| `004339D0` | y_misc | 1,040 | 4 edits | the inlined always-0 cell test is `s32 result = 0; if (pattern == 4) return 0; return result;`: an `s8` result, two literal returns or a ternary fold the compare away, a switch reverses the branch. |
| `00438010` | y_misc | 5,104 | 7 edits | case 1 is the loop retail has, `do { ... } while (work->unk_100 == 0);` (back edge `beqz $v0` at 0x00438a18). Project ruling: a loop whose back edge is in the binary is not the banned do-once form; this reverses the floor recorded by three earlier batches. |
| `0041C180` | y_misc | 2,800 | 2 edits | `FclAnimationNode.value_storage` is the kind-selected payload pointer, now `void *`; the panel reset clears `((YFusionPosePayload *)node->value_storage)->frame` (`sh`), the two shop sites cast to `FclNodeValueStorage`. |
| `004177E0` | y_misc | 224 | pun demotion | a local initialiser: `FclCmbEffLoadEntry files[16] = { { 3, "facility/effect/card_b.RMD" }, ... }` (the two-word copy loop). |
| `0041C140` | y_misc | 64 | pun demotion | a local initialiser: `s32 ids[2] = { 0x1c, 0x1d }`; the "two floats" were ints, b210 copies a two-word initialiser with `lwc1/swc1`. |
| `0045C530` | y_timeLimit | 912 | nd 508 | the tween track is passed as a pointer (retail re-forms `&work->cursorPulse` per call); `1.0f - progress` written at both uses; no pragma. |

Also: the tween track API is typed (`NameTweenState *`, the same change landed upstream from batch-1 and was merged),
`yTimeTrackProgress` reads `track->entries[track->count - 1].hold`, the pooled `-0.4f` replaces two extern names for
0x007CAFC0, `DAT_007ce718` is one `MaestroBlobNode *`, and `FUN_0045d990` (1,392 B, was `INCLUDE_ASM`) is a typed
draft at 94 edit instructions.

### Levers of this batch

1. **A struct-typed extern copied by assignment is usually a local initialiser.** Word loop (`lw/lw/sw/sw`, count =
   elements) = `T table[N] = { ... }`; two words copied with `lwc1/swc1` = `s32 pair[2] = { a, b }`. The values are
   in retail's data at the address the "extern" had; strings follow by content. Check the "floats" as ints first.
2. **`if (c) return K; return v;` with `v` an int variable that is still K** keeps a compare the compiler would fold for
   two equal literals (the arms differ until propagation).
3. **A backward branch in retail is a loop in the source**, even when it cannot repeat. Look for `beqz/bnez .-N`
   before calling a body a floor.
4. **A payload pointer that different owners fill differently is `void *`**, cast per owner; a store of another width
   then needs no second view.
5. **An address cast to an int is a value and gets CSE'd into a saved register; a typed `&work->member` is re-formed
   at each call.** If retail re-forms it, the parameter is a pointer.
6. **The index of a flattened grid**: the pun scanner only sees `name[... * 0xNN]` at the end of the index; the unit's
   own spelling `y * 0x10 + x` is the same code and does not trip it.

### Open, with what was measured

- `FUN_0041abc0` (y_misc, 528 B, 12 edits, `$s0`/`$s1` of `cmd` and `item`). `tools/rareduce.py` shows the colouring
  order is descending virtual register: `item` is v63 (the if/else join) and `cmd` v41 (its initialiser's value), so
  `item` takes `$s0`. Uninitialised locals are numbered first in declaration order (v34...), an initialised
  declaration takes the number of its value. `item = NULL; if (effect != NULL) item = effect->data;` keeps `item` at
  v34 and gives retail's registers but not its if/else layout (6 edits); goto, do/break, switch and inline-return
  forms all recreate the join.
- `FUN_0042ba50` / `FUN_0042bd80` / `FUN_0042aa40` (y_misc tile sprites). `0042ba50`: with `opt_loop_invariants on` and
  an `entry` pointer the address shapes are retail's (`work + i * 8` shared by `tileOffset` and `tile`) but the four
  loop-invariant `color` byte stores are hoisted behind a guard (23 edits); retail keeps them in the loop and reads
  the floor entry with the `- 31` folded into the displacement. `0042bd80`: retail recomputes `column << 4` after a
  dropped `K_Field_Get` call, which reads like the argument list of an inlined helper taking the column and row.
- `FUN_0045d990` (y_timeLimit): Residual in the source. `FUN_0045c8c0` (1,296 B) and `FUN_0045ce90` (2,816 B) are
  still `INCLUDE_ASM`; m2c drafts are `build/m2c/func_0045c8c0.c` / `func_0045ce90.c`, the Persona 4 twins are
  `yTimeNameDrawSelections`' callee and `yTimeNameDrawKeyboard` in `y_timeLimit_inferred_002a03b0.c`. The draw
  calls pass a never-set local as first argument (datCalendar.c does the same).

## Type folds after batch 8 (commit `bb205ae95`, gated at `3c08095a6`)

`FieldModelMetadata` folded into `FldModelDescriptor` (`k_data.h`, one prototype for `func_001b8cf0`);
`FieldRuntimeResourceNode` / `FieldRuntimeTaskNode` defined once in `Kosaka/Field/k_fieldRuntime.h` (five unit copies
removed, two of them `RuntimeMatrix`-typed and unused in `eff_afpack.c` / `br_root.c`); `FieldArchiveRequest`, a second
view of `HCdvd`, deleted (`func_001e7290` takes `HCdvd*`). 169 functions in the six units status-identical; full gate
with `--unions --puns` clean. fclFacility.c went to batch-1 in a batch swap; the notes below is for that batch.

## Notes: fclFacility.c

Not started beyond reading `FUN_003ce2a0` (`fclMisc.c`, 1,968 B). `tools/m2c_decompile.py` needs `-` instead of the
unit path for Fcl (the unit context has K&R headers m2c rejects) and the `func_` label. The function is the update of
the `FclMiscEffectWork` task: states 1..3 (re)create the model `mdlCreateAndResolvePath(0xB, effectId)`, wait for
`mdlStreamRead`, clear model flag 0x100, set 0x200 or call `mdl00319070` by `func_0017c0e0(effectId)` (2 / 4), and
fetch the two vectors (`FUN_0016bc80` / `FUN_0016bdb0`); state 4, when flags bit 0 and bit 16 are set, steps three
fades (the RGBA at `0x80` from the bytes at `0xa8` towards `0xa4`, the two `FclMiscVec4` at `0x84` / `0x94`) by
`value = start + (elapsed * (target - start)) / duration` and calls `FUN_003cea50(work)`. An 8-byte zeroed local at
`sp+0x38` is unused. Expect float-to-`u8` conversions (`2147483648.0f` compare) and `u8`-to-float (`bltz`) pairs.
