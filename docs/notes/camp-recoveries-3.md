# Camp recoveries 3

This batch continues the earlier Camp/Main batch (the batch list minus an earlier batch's two files): `K_Fldrc_Init`, `mt_sceneFunc`
`003b9610`, `datScript` `0030fdf0`, `bpc_main` `00243150`, `brp_seq` `00272810`, and the closing passes on the Camp skill menu and
the facility payout. Four functions recovered to MATCH (**+18,984 B** of retail windows), two guarded drafts (`00243150`, `00160800`), and the
closing pass on `00156f80` re-measured without a new floor.

## Recoveries

| Address | File | Reconstruction |
|---|---|---|
| `001b10f0` `K_Fldrc_Init` | `Kosaka/Field/k_fldrc.c` | The field resource loader state machine (states 0-10, 30-32, 40/41, 999), 5,776 B. `K_Field_Get->rcRes[K_Field_Get->rcResCount]` as one expression (retail scales the index before the second `K_Field_Get` call); every `i`-indexed argument written without temporaries (left-to-right evaluation, deferred loads); `fldrc_primary_model(i)` static inline returning `&rcRes[0]->models[i]` at six sites (retail forms that element address as a pointer value, base-first `addu`); the dungeon block test as `>= 0x33 && <= 0x3a`, `>= 0x47 && <= 0x4e` (inclusive upper bounds give retail's `$at` branches); `if (A) { ...; break; } return false;` and `if (A) {...} else { return false; }` placements recover the shared return-false exit; `u16 handle; RwMatrix* matrix; s32 i;` declaration order fixes the model loop's saved registers; `opt_lifetimes on` + `opt_loop_invariants on` (nd 60 -> 0). Prep `ada979fdf`: `MT_Scene_CreateResModelFld` and `FUN_003b66b0` take a **u16** resource id (the 16-bit field argument is then loaded at the call instead of hoisted: nd 1,559 -> 33), `K_Misc_FindNextFreeResId` returns u16 (retail has no `andi` in `Cmd_CreateModelResource`), `FUN_003b6b90/6c50/6d10/66b0` follow it for `func_001bb300`, `func_001bd450` takes its ignored second argument. `1959311b4`. |
| `003b9610` `FUN_003b9610` | `Scene/mt_sceneFunc.c` | The per-frame resource update (5,216 B window), ported from the Persona 4 twin with the P3 `Resrc` layout (no orbit mode): frame count with the skip flag, position modes 0-2, rotation, scale, opacity (character and effect resources), camera scalar, attached effect commit, queued model animation and the footstep sequence. `Resrc` preps: `moveElapsed` is a tagged union `{frames, distance}`, `ResrcScaleAnim` (retail walks the block through one cached pointer), `ResrcBlink` was the footstep block (`ResrcFootsteps`), `ResrcBlock18` is the queued animation request (`ResrcQueuedAnim`, signed `startFrame` keeps `FUN_003b8ff0`'s sixth argument load in place), `fadeFlag` s8, `skipFrames`. Per-axis scale step locals give retail's `madd.s` operand order; an element pointer for the effect slots gives base-first `addu`; the footstep stream is read before the note sum. `79ea92736`; declaration fix `76f7423bc`. |
| `0030fdf0` `FUN_0030fdf0` | `Main/Battle/Data/datScript.c` | The 34-term float formula evaluator (5,008 B window), typed with `DatUnit`, `BtlSkillData`, `gBtl` and the level tables. Block-scoped per-case level/difference locals give retail's temporary registers; `& 0xFF` on the level reads; `table[step + 6]`. The command globals at `0x957190..0x9571a4` are declared once with `section(".bss")` (the `#define`/`#pragma alias` views, the u32 views and `DatScriptWordArea` are gone). Old-style split, project-approved: the unit is compiled without `datCalc.h` and declares the unit-state getters and the stat getter K&R with a full-word return and `FUN_003082f0` with a u16 id, because retail widens their results here with no `andi` while widening them in the shared header regresses 32 MATCH tuples. `ea1910f74`. |
| `00272810` `func_00272810` | `Main/OpEd/brp_seq.c` | The persona level-up result state machine (3,984 B window): stat-gain messages, learned-skill messages with the nine-skill cursor menu and its forget path, the evolve/gift birth sequence with fades, and the skill swap. `BrpSeqWork` gets the fields it reads (`swapMode`, `oldSkillId`/`newSkillId`, `rewardKind`, `cursorRow`/`cursorColumn`, `giftItemId` as the real s32). Single-case `switch (x) { case 0: ... }` where retail jumps `beq`/`b`; `switch` with `default:` for the close-and-retry path; per-case slot locals; an element pointer for the skill shift and the stat-gain scan (base-first `addu`); `> 8` instead of `>= 9` for the fused `$at` compare. `func_001fb560`/`func_001fba70` are unprototyped locally (retail passes the persona id zero-extended; their definitions take s16). `5a52d6709`, `4ebe5a8db` (canonical `gSkillNameTable`). |

## Guarded draft

- `00243150` (`f7411f486`, `bpc_main.c`): **NONMATCHING nd 1,565/4,048 B** (4,040 B object). The command panel's entry and
  description draw, typed. The entry loop (retail word 0 through 408) is byte-identical. Retail recomputes the render-state hook
  address (`&rwGlobals.device.setRenderState`) in each mode case and in the description block, each in a fresh register, where
  ours reuses the first computation; block-local hook declarations reproduce the recomputation but cost 12 more edits, and the
  `RwRenderStateSet` macro costs 150 more. `opt_loop_invariants on` folds the entry element address base first (nd 1,702 ->
  1,565). Preps: `BpcUnitEntry`/`BpcWork` sprite arrays are `BcmPanelSlot`, `modelHandle` is `descriptionLine`
  (`FrFontLineLayout*`; `FUN_003b0970`/`FUN_003b0170` from `frFont.h` replace the u32 aliases).

## Measured residuals and dead ends

- **Narrow vs wide unit-state getters.** Widening `datCalcGetLevel/GetHp/GetMaxHp/GetMaxSp` to u32 in `datCalc.h`/`datCalc.c`
  regresses 32 MATCH tuples (btlAIScript, btlAICommand, btlMain, g_data's getters, datCalc's own definitions): their bodies need
  the narrow return. `datScript.c` sees them wide (old-style split above).
- **`00156f80` (nd 6, `_h_camp_system.c`).** Two words: retail loads the payout `reward->value.word` as the very first
  instruction of the case and the `%7d` address just before `sprintf`; ours schedules them in the opposite order and sinks the
  load. Re-measured: a literal format, a pre-loaded signed or unsigned amount (the load is sunk back to the call), and the format
  declared after the coordinates all stay at nd 6 or worsen it (nd 56-61). No steering added.
- **`00160800` (guarded draft, edits 73 -> 55 at 946/946 instructions).** Retail inlines the panel-slide overlay: its s16
  parameter is sign-extended at each of three uses and never at the definition, and the state-0 call is the same body with
  constants folded (`0xffffffff`, `0x4fa4ff19`). A `static inline` taking `s16 fade` and a wide caller local reproduces the
  deferred extensions, but only with propagation on, which the draw loops reject (113 edits); so state 0 stays expanded and the
  loops stay under `opt_propagation off` (55). A block-local `records = work->records` before the progress compare gives the
  base-first load (-8 edits across four loops); an element accessor or `&records[index]` locals do not (edits 141-144 or no
  change). What is left: the extension scheduling next to the f12/f14 setup, six operand-swapped `addu`, and the skill id.
  Retail narrows the u32 skill-id field with `andi` at each callee argument; `(u16)skillId` casts compute it once (`andi s3`
  + `daddu` moves), +1 instruction and a one-word shift of every branch to the epilogue, which is why nd reads 1,319 against the
  old draft's 1,046 although the aligned edit count fell. The cure is a `u16` skill-id parameter on `FUN_0017b480`,
  `dat0017b4e0`, `FUN_0017b660`, `FUN_0017bb40`, `FUN_0017bc20` in `g_data.h`/`g_data_2.c` (their definitions already mask the
  id by hand); `g_data_2.c` and `y_misc.c` are off-limits to this batch.
- **`bpcDraw` 00245ea0 (guarded draft, nd 6,446 -> 1,814, aligned edits 1,091 -> 157 of 2,427 instructions).** The structure
  now follows retail block for block; what is left is FP colouring (retail opacity `$f31`, ours `$f27`: about 50 edits; marker
  pivots `$f30/$f29`, rotation `$f28` against ours `$f31/$f30/$f29`; the rotation loops' temporaries one register apart) plus six
  swapped base-plus-offset `addu`. Levers, each measured on this function:
  - *Positive-form conditions.* `if (x == 0) {B} else {A}` lays the blocks out the other way round from retail's fall-through =
    flag set; rewriting every draft condition in retail's order removed ~500 edits at once (1,091 -> ~590).
  - *A double `b` (`b L; nop; b L; nop`) at the end of an if/else-if chain inside a then-block is an inlined helper with early
    `return`s* (the not-taken branch lands on the `b` that a `return` leaves behind). No `break`, `else {}` or `else if` spelling
    produces it (mini-compiles in `build/batch-mini/`). The four entry-fade blocks and the three icon-fade blocks are such
    helpers; the fade they update is passed by pointer to a function-scope local (an address-taken local that is inlined away stays
    in `$f24`), with a flag for the one site whose 0x20 branch does not recompute it.
  - *A constant that is not folded* (`mul.s $f0, 1.0, x` kept in `2t - t(1.0t)`) is the parameter of an inlined helper
    (`bpcEaseCurve(t, k)`), not a literal.
  - *Switch lowering*: `switch (v) { case 0: ... case 1: case 2: ... default: }` gives retail's compare order (2,1,0); the
    `||` spelling gives a range test. A two-way mode test in retail is a one-case `switch`.
  - *`(u8)(u32)x` drops the `andi 0xFF`*; `(u8)x` keeps it, as retail has it.
  - *Stack layout*: retail's `0xE0` gauge rectangle is the first half of a 32-byte array; declaring `RwV2d bounds[4]` gives frame
    0x130 and the colour at 0x12c (ours was 0x120/0x11c with a 16-byte rectangle).
  - *Block-local pivots/rotation* (declared in the marker stage) cut 21 edits against function-scope floats.
  - *Declaration order* was searched with a one-compile-at-a-time hill climb (`build/batch_order.py`, ~47 MB RSS; an earlier
    version anchored on the wrong `void* cursorAtlas;` and materialised ~10^6 candidate sources, the 10 GB incident): 291 -> 218 -> 178.
- **bpcDraw colouring diagnosis (`tools/rareduce.py` + `regalloc_order.py` + `ra_sim.py --class fpr`; the reduced unit needs the
  `BpcWork_size_must_be_0x72e4` typedef removed by hand).** The FPR model holds: the high-degree call-crossing nodes are coloured
  in descending vreg number from `$f20` (screenY v38 `$f20`, screenX `$f21`, entryY `$f22`, entryX `$f23`, fade `$f24`), then
  `opacity` (v32, degree 147) took `$f25`; retail instead colours `opacity` last, with the highest free colour `$f31`, so in retail it
  is a node of degree < 32 pushed first. In ours the stage-1 `opacity` was a separate web (v96, an inlined helper's result) and the
  cursor-lerp reused `opacity` as its blend factor (v32); a block-local `blend` for the lerp merges the webs but moves nd 1,814 ->
  1,838, as does writing the fade/opacity through pointers into the caller's locals (edits 157 -> 161/163) � measured, not kept.
  Retail's lerp factor is a short-lived temporary (`$f3`), and its `opacity` never interferes with fewer than ten persistent nodes.
- **`FUN_00163330` (Camp equipment row, 473 edits, 1402/1402 instructions)** is a pure colouring floor: retail has work `$s0`,
  record `$s1`, icon `$s2`, equipment `$s3`, parent `$s4`, id `$s5`; ours has icon `$s0`, equipment `$s1`, work `$s2`, record `$s3`,
  id `$s4`, parent `$s5`. Declaration order of the function-scope and case-2 locals (all 6+6 permutations) moves nothing, because
  the call-result locals are temporaries numbered by their position. `tools/rareduce.py src/Camp/h_camp.c FUN_00163330 --pcode`
  (unit, not `_h_camp_system.c`) shows the nodes: record v32 deg 283 score 175, work v34 deg 254 score 59, the uninitialised parent
  v35 deg 212 score 33, equipment/icon v51/v58; the parameters have the highest interference degree and spill score, so the push
  order is a spill-candidate order, not the ascending-vreg pass.
- **`00156f80` (nd 6, 2 edits)**: seven further spellings of the `%7d` call (amount-first s32/u32 locals, format-last, literal, cast,
  split declarations) are all worse (edits 3-4, nd 56-61); the init order `amount`, `moneyFormat` ties the committed form.
- **Hook-address recomputation (`00243150`)**: see above. The `$at`-versus-register compare spelling, the single-case `switch`
  lowering (`beq`/`b`) and the element-address accessor are reusable levers; this one needs the original region structure.
- **Mixed declarations** do not compile in this unit mode (C89 blocks): a late-initialised local needs its own braced block.

## Levers worth reusing

- `x >= 0x33 && x <= 0x3a` (inclusive upper bound) reproduces retail's `$at` branch on the second compare of a range test;
  `>= 9` versus `> 8` decides the same thing for a single compare (`func_00272810`).
- A `static inline` returning `&p->array[i]` gives base-first `addu` when every access re-forms the address after a call
  (`K_Fldrc_Init`); a local element pointer at the access does it for a single use (`brp_seq`, `FUN_003b9610`).
- A callee parameter of u16 where the caller passes a halfword field makes the argument load deferred (pointer kept across the
  second call) instead of hoisted; s32/u32/s16 all hoist.
- A value kept unextended in its register and sign-extended at each use is an inlined helper's `s16` parameter, not an `s16`
  local (`00160800`).
- `if (flag != 0) {} else {...}` shapes (`beq`, `nop`, `b`) are single-case `switch` statements.
- Declaration order of block locals decides the vreg numbers the saved-register colouring follows (`handle, matrix, i`).

## Gates

Each landing was gated against the current gate report (`merged409` .. `merged413` as they appeared). Plausibility, callcast, union
(except the `bpp_panel.h` finding from another batch), name, name-dupes, literal and def-use gates clean for the landed functions;
reloc audit zero wrong targets for them; protos_lint without a GATE line for the touched units after the two fix commits
(`76f7423bc`, `9429d7d76`); both retail checksums OK on each tip.
