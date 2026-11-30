# Camp main register residuals

This batch continues the earlier Camp/Main batch (the batch list minus an earlier batch's `_h_camp_comu.c` and `_h_camp_status.c`) on
a work branch, where what was left were register-colouring residuals.

## Recoveries

| Address | File | Reconstruction |
|---|---|---|
| `00156f80` `FUN_00156F80` | `Camp/_h_camp_system.c` | Facility payout draw, **10,616 B** (nd 6 -> 0). Case 3 assigns `reward->value.word` to the function-scope `value` local (it already has definitions in the other reward cases, so it stays a real variable and its load is emitted where it is written) before the coordinates, and passes the `"%7d"` literal directly: the load is the first word of the case and the gp-relative format address is formed just before `sprintf`, as in retail. A single-definition local (`u32 amount = ...`) is propagated back to the call; the old `const char* moneyFormat` put the format address first. `3120f400c`. |
| `00163330` `FUN_00163330` | `Camp/_h_camp_system.c` | Equipment comparison rows, **5,612 B** (473 aligned edits -> 0). Case 4 builds its sprite in `inheritedParent` (retail keeps the case-4 sprite in `$s4`, the register the other cases pass unset): 417 -> 96 edits, because the variable now has a definition and sits in the push order next to `work`/`record`. The comparison colour triples are `u8` (retail spills them with `sb` and passes them without `andi`). `row` has to be numbered after `rowY` and the attack comparison's `red` (retail `row` `$s2`, `rowY` `$s3`): `u8 red, green, blue; s32 rowY; s32 row;` at the case-3 level (the other comparisons keep their own triples), 92 -> 21. `iconOffset` after `textMode` and `betterBlue` before `betterGreen` give retail's spill slots (`0x130/0x12c/0x110/0x100`), 21 -> 10. The list entries go through `campEquipmentEntry` (base-first `addu`), the name takes a `u16 itemId` and an `s32 slotType` (the `move $a0` and the 16-bit sign extension), the case-6 effect word is `itemId \| ((effect << 16) & 0xffff0000u)` as in the sibling draws. The scroll thumb is `thumbY = first * 90; thumbY /= overflow;`: written as one expression, the if/else value is folded into the float argument and converted before `3.0f + y` (retail converts after). Scoped `opt_loop_invariants` (nd 63 -> 0). `2ff170575`. |
| `00245ea0` `bpcDraw` | `Main/Battle/Cmd/bpc_main.c` | Battle command panel order list, status frames and description panel, **9,712 B** (guarded draft at 157 aligned edits, nd 1,814 -> 0). Structural: the description centre is an int constant per branch (`centerX = 0x113`, converted in each arm), the two panel rectangles go through `panelLeft`/`panelWidth` locals (retail stores after the join), the second panel's left recomputes `(centerX - textWidth / 2) - 57`, the text row is a float local (retail converts 664.0 at run time), the HP fill width is scaled in place (`fillWidth *= hpRatio`, retail's `diff * ratio` operand order and store order). Shape: the mode 0/1 entry fades, the status-frame fades and the lead entry's fade are inline helpers (`bpcEntryFade`, `bpcEntryStatusFade`, `bpcLeadStatusFade`): retail's early returns land on shared exit branches. Colouring (FPR): both corner rotations as `x*cos - y*sin` / `x*sin + y*cos` (sinf called first, loads after the calls, so the loop values are temporaries numbered after the calls); the cursor lerp gets its own `blend` local and `effect` is declared before `opacity`, which makes opacity one web numbered below the marker pivots, so it is pushed ahead of them and coloured last (`$f31`, pivots `$f30/$f29`, rotation `$f28`). Alpha bytes via `effect = opacity * 255.0f` (constant-first `mul.s`); element pointers for `selectedIds`/`affinityStates` (base-first `addu`); the marker loop counter is zeroed before the pivots (`cornerIndex = 0; ... for (; ...)`, the file's own style). Owner headers `libm.h`/`Kernel/Kwln/kwln.h` replace local `sinf`/`cosf`/`gPI2` externs. `8f0317551`. |
| `00243150` `FUN_00243150` | `Main/Battle/Cmd/bpc_main.c` | Command panel sprite draw pass, **4,048 B** (nd 1,565 -> 0). The mode-specific and description sprites look their frame up first and then set their own raster-hook pointer (`setRaster`; retail re-forms the `setRenderState` slot address after the lookup, `$s6` in the mode cases, `$s4` in the description block, while the main path and the affinity icons keep the function-level `$s1`), with one triangle-hook pointer per group of quads (retail reuses it for the description's last two sprites across the text call); the modifier loop forms the sprite before its triangle hook; element pointers for `selectedIds`/`affinityStates`. `opt_loop_invariants` removed (it hoisted the modifier loop's hook, which retail reloads per iteration), `opt_lifetimes` kept (nd 1,835 -> 0). `a53147838`. |
| `00283a70` `func_00283a70` | `Battle/btlUnit.c` | Animation blend frames, **300 B**. The genus resolver `func_00283510` breaks out of its table case to a shared `return result` (its standalone copy stays MATCH), which gives the inlined copies retail's separate table/animation id extensions; `unit->animations[animId].blendFrames` read directly (index-first `addu`). `f06e2f09b`. |
| `00156240` `FUN_00156240` | `Camp/_h_camp_system.c` | Fusion-spell list draw callback, **3,136 B**, new draft (was assembly-only). The recipe panel reads `FUN_0030c220`'s `DatCalcRecipeRow` (prep `ca8eecb86`), rows are gated by the spell unlock flags `0x13d0 + cursor + scroll` (retail adds the row first), the case-1 colour is `shade = 0xff - alpha` before `sprintf` and `color = shade \| 0xffffff00` after, case 4 has its own row counter, and the scroll bar converts the parameter in place (`scroll = (scroll << 6) / 10`): a block-local `thumbY` is forwarded into the float expression and divides after `179 + y`, the parameter keeps retail's divide-first order. Scoped `opt_lifetimes` (3 edits -> 0: case 3's sprite shares the cursor's register). `8b2ae32ec`. |
| `0027f940` `btlUnitComputePlacement` | `Battle/btlUnit.c` | Unit placement, **820 B** (nd 262 -> 0). Typed `gBtlCharRecords` (prep `12d607397`) indexed directly; the placement row is converted into `point` and scaled into its own `scaled` vector (retail's `0xd0`/`0xc0` slots), `point` is reused as mode 2's placed position, mode 2 sums the two offsets before adding the centre and stores `y` last, `scale` is converted then scaled in place, no `rotation.real` store. Old-style definition (`u16 tableIndex`, `u8 mode`), evidence: retail narrows `tableIndex` at its use (`andi` before `func_002812d0`) while the caller `btlFormationPlaceStep` passes its sign-extended `s16` category unnarrowed; a `u16` prototype adds the caller's mask (`btlFormationPlaceStep` nd 45), an `s32` parameter drops the callee's. No float parameters; the header prototype uses the promoted types. `b0d56521a`. |
| `0015fa90` `FUN_0015FA90` | `Camp/_h_camp_system.c` | Party status draw callback, **3,428 B**, new draft (was assembly-only). `CampDrawRecord`'s corner is a `CampSystemPosition` (retail passes it whole to the list and footer draws; the twelve slot draws read `position.x/y`), `FUN_0015CE50` takes `(position, depth, pool, alpha)` and `FUN_0015D8E0` a `u32` alpha (retail evaluates the depth before the integer arguments and passes the alpha word unnarrowed). The SP column declares `drewHundreds` before `remaining` (as `h_campStatusDrawSp`), the level column takes its slot from `index - 12` as retail, and each column indexes `work->partyIds[slot]` with a `slot` local (an element pointer gives the base-first `addu`). `a8f11af45`. |
| `001618a0` `func_001618a0` | `Camp/_h_camp_system.c` | Social-link view task, **1,212 B**, new draft. Two `static inline` per-member creators (the forms of `FUN_00122660` / `h_campPersonaCreateKaniControlTask`); exact once `RWSRCGLOBAL` took the SDK shape (`d68f54fd9`, the CSE'd `RwCalloc` slot). `FUN_00167f40` takes `s16` ids and a trailing unread `f32` (both callers load `0.0f` into `$f12`). `cbdd80e3b`, `e88b6aa7d`. |
| `00166c70` `func_00166c70` | `Camp/_h_camp_fr_status.c` | Skill view task, **2,356 B**, new draft; the skill twin of `001618a0` (member list from flags `0x142..0x14a`, member cycling recreates both tasks, 30-frame delay). `FUN_00166c00/c30/c50` are wrapped in a scoped `auto_inline` (retail inlines them here, after their definitions; `001618a0`, before them, calls them). `5491c015e`. |
| `00167930` `FUN_00167930` | `Camp/_h_camp_fr_status.c` | Persona bridge screen update, **1,412 B**, new draft. `FUN_001339a0`/`FUN_00133a80` scoped `auto_inline` in `_h_camp_persona.c` (every earlier caller calls them); `origin.x = origin.y = 0.0f` (retail stores `y` first and keeps the `0.0f` in `$f0`); each fade level is a `level` local set before the persona lookup; `opacity > 0xff` for the `$at` compare; scoped `opt_lifetimes` (5 edits -> 0). `ac7cc0625`. |
| `0015ce50` `FUN_0015CE50` | `Camp/_h_camp_system.c` | Skill list draw, **2,688 B**, new draft. Scoped `opt_loop_invariants` (row positions hoisted) + `opt_lifetimes`; the cursor block reads the address-taken `position` through `const CampSystemPosition* origin` (retail stores the a0 pair to its home slot and reloads it there and in the loop preheader; the 00136a10 ruling) with `6.0f + origin->y` written in both calls, the loop reads `position` directly; `shade | 0xffffff00` in the text call; a block-local `atlas` keeps the resource across the type-icon call. `4d73fe2ab`. |
| `00168810` `FUN_00168810` | `Camp/_h_camp_fr_status.c` | Equipment swap screen task, **2,096 B**, new draft. `CampTargetLoadWork.drawIdWord` is `s32` (retail sign-extends it into `FUN_0013cf80`'s 64-bit parameter), resources are `MaestroBlobNode*`; `func_00119f10` prototype added to its owner header `h_perefect2.h`; the fade is a local set before the origin pair; scoped `opt_loop_invariants` + `opt_lifetimes` (11/10 edits without each). `5eb50183e`, `bd2016dac`. |
| `00169470` `FUN_00169470` | `Camp/_h_camp_fr_status.c` | Item discard screen task, **1,648 B**, new draft; the discard twin of `00168810`, returning carried equipment through `func_001830c0(&record)` with a `DatEquipment`. Case 3's cursor copies are address-taken locals (stack, `selected` declared before `first`), case 4's are block locals (registers); `i` declared before `loaded`. `CampTargetMenuWork.frame` is at 0x08. Scoped `opt_loop_invariants` + `opt_lifetimes` (6/18). `437cf4ae3`. |
| `0016a030` `FUN_0016A030` | `Camp/_h_camp_fr_status.c` | Member hand-over scrComu command, **1,640 B**, new draft. `i + 4000` written at every use (retail recomputes it), `count > 99` for the `$at` compare, the discard task created by a `static inline` creator; scoped `opt_lifetimes` (57 -> 0). `996eca652`. |
| `00169b90` `FUN_00169B90` | `Camp/_h_camp_fr_status.c` | Item discard screen draw, **1,172 B**, new draft. The two panel draws take a `panel` pair built from `position.x` and the kept `y` (retail's temporary at 0x88); the unset sprite parent is declared last (`tools/ra_want.py --search` named it: retail colours it after the depth-address temporary). No pragma; the old unscoped CSE/lifetimes/propagation block and its negative notes are gone. `func_00115de0` prototype added to `h_maestro.h`. `522fda99e`. |
| `0016a700` `FUN_0016a700` | `Camp/_h_camp_fr_status.c` | Item discard list panel, **2,184 B**, new draft. The empty categories assign the default explicitly (`case 4: frame = 9;`, retail keeps their jump-table stubs); the name goes through `static inline campItemName(u16 itemId, s32 kind)` (retail's halfword load and per-call kind sign extension); the signature is `(resources, position, depth, list, fade)` (retail homes the depth right after the pair); scoped `opt_loop_invariants` + `opt_lifetimes` (248/143 edits without each). `97d31e479`. |
| `0016af90` `FUN_0016af90` | `Camp/_h_camp_fr_status.c` | Item discard detail panel, **2,668 B**, new draft; same signature, `"%3d"` written as a literal (the camp sdata pool's last entry), stats by equipment class with dashes elsewhere. No pragma. `cf73a7651`. |
| `00154970` `FUN_00154970` | `Camp/_h_camp_system.c` | System menu draw dispatcher, **1,532 B**: the batch-3 colouring-only draft (135 edits) closes with a scoped `opt_lifetimes` (F.11). `df225145b`. |
| `001345b0` `FUN_001345b0` | `Camp/_h_camp_persona.c` | Persona list page draw callback, **836 B**, new draft. The two cards go through a `static inline campDrawPersonaCard(position, scale, persona, fade)` that inverts the fade it gets (retail's double inversion: the caller passes `0xff - alpha` and the helper draws with `0xff - fade`); `item->position` passed by value gives retail's field copy into the parameter, so `CampMainDrawItem`'s corner becomes one `CampVec2 position` (an earlier batch's `_h_camp_status.h`, two reads in `_h_camp_status.c` follow); the fade is computed into a local first. `35eccbd06`. |
| `00100980` `H_Cdvd_Read` | `h_cdvd.c` | CD read poll, **1,012 B** (nd 743 -> 0). The read-state switch breaks to the completion check after it, with `HCDVD_READ_COMPLETE` an explicit `case ...: break;` (retail's breaks land on that check, which ends the pass for an unfinished entry; the old draft handled completion inside the switch, so its breaks skipped the check). `51c38953b`. |
| `00215b00` `func_00215b00` | `Main/Social/sfl_psel.c` | Persona select list open, **1,212 B**, new draft (batch an earlier batch). Scoped `opt_lifetimes` (13 -> 0), element pointers for the order slots, the persona definition row (`DAT_007ce420` as `FclPersonaTableEntry*`) and the cursor colour rows; declaration order from `tools/ra_want.py`. Prototype evidence: `FUN_00175410` returns `u16` (every caller masks it, the definition returns constants, 9 caller units status-identical); `SflPselWork.entryCount` is `s32`; `FUN_001749a0` declared with the `u16` view `brp_seq.c` already uses; `sflPsel00260a50`/`bd0` in `sfl_psel2.h`. `a37314ae2`. |
| `00155070` `FUN_00155070` | `Camp/_h_camp_system.c` | Old Documents reader, **1,692 B**, new draft (was assembly-only). `gCampOldDocuments` (005da500, registered with provenance): `{title, lines[6]}` records indexed through the unlocked list. Case 3 builds its sprite in `inheritedParent`; the list case has its own block counter; the text colour is subtracted before the loops and its alpha mask, like the document row, is hoisted by a scoped `opt_loop_invariants` (nd 923 -> 0). `d00f01dc4`. |
| `00155830` `func_00155830` | `Camp/_h_camp_system.c` | Options page draw callback, **2,308 B**, new draft. One block counter per row loop (retail colours the four apart), sprite cases in `inheritedParent`, `row > 5` for retail's `$at` compare. `c5363c8c0`. |
| `0015da70` `FUN_0015DA70` | `Camp/_h_camp_system.c` | System draw records slide-in setup, **1,760 B**, new draft; the opening twin of the matched `FUN_0015E150`. One `CampPair` start per record, declared in reverse order of use as in `FUN_0015E6E0`, gives retail's stack slots. `e70892617`. |

## Method: what-if replay of the simplify passes

`tools/ra_whatif.py SNAPDIR --key "51=66"` replays b210's simplify/colour model (F.10 refinement) on a captured snapshot
(`tools/rareduce.py` + `regalloc_order.py`) after renumbering chosen vregs, and prints the colours the persistent nodes would get.
It reproduced the capture exactly and predicted the `row`/`rowY` fix (`row` numbered after `rowY` and `red`) before any compile.
`--moves --want "34=s0,32=s1,..." --free ...` lists every single renumbering that reaches more of the wanted colours (here only
`v51 -> 65.5 .. 820.5`), and `--trace N` prints the last passes with each node's current degree and physical-neighbour count (the
uninitialised parent had 17 physical neighbours instead of 20, which is why it was pushed early until case 4 gave it a definition).
`tools/rareduce.py` on a unity unit does not see the part file's pragmas: add them to the reduced file by hand.

## Lever notes from bpcDraw / 00243150

- An `if`/`else` that assigns one variable used once afterwards is folded into the using expression (it becomes an operand that is
  evaluated, and converted, first). Splitting the computation into two statements (`t = a * 90; t /= n;`) keeps it a variable
  (`FUN_00163330`'s scroll thumb).
- `x * 255.0f` written into a new variable puts the constant first in `mul.s`; `x = x * 255.0f` puts `x` first.
- MWCC splits a local into webs in the front end; the web that keeps the declared number is not necessarily the first one. A later
  web gets a number among the inline-helper variables, which can be the wrong side of the nodes it must be pushed before; giving the
  other webs their own locals (`blend`) leaves the declared number to the web that needs it.
- A function-pointer slot address held in a local (`p = &rwGlobals.device.setRenderState; (*p)(...)`) is formed where the
  assignment is written; a block-local with an initialiser is formed at block entry. Retail's address after the first call means an
  assignment after the frame lookup.

## Drafts and blocked items (batch 3)

- `00154970` (`Camp/_h_camp_system.c`): typed guarded draft, 135 aligned edits of 383, colouring only. Retail colours the sprite
  parent first and the texture copy last; `tools/ra_whatif.py` only reaches it with the texture numbered before the item, so the
  interference graph differs (per-case counters and a texture local measured, no change). `78b2b2b0a`.
- `002835e0`, `00283750`, `002838d0` (`Battle/btlUnit.c`): match with an `s32 id` parameter (retail passes the id to
  `func_002fb860` unextended), but the MATCH callers `func_002826d0` (btlUnit) and `btlActionUpdateStateError` (btlAction) need
  the u16 view; with the f32 parameter there is no honest split. Left guarded; patch in `build/batch_animproto.patch`.
- `btlCommandGetPlacementCategory` (`00284040`): draft 16 -> 6 edits; one word left (retail adds the flags offset to the table base
  before the scaled index). `b2152a452`.
- `0015C520` (and `00160800`): blocked on u16 skill-id parameters of `FUN_0017b660`/`FUN_0017b860`/`FUN_0017bc20` in
  `g_data.h`/`g_data_2.c` (retail `andi`s the id at each call). The `00156240` and `0027f940` blockers are resolved (batch 4).
- `001f1c90` (br_root): one word; retail forwards the stored zero of `params[0]` (`move v0, zero`) where CSE-off reloads it, while
  CSE-on breaks the loop's re-formed addresses.

## Gates

Merge of p3fes-complete `afc98b162` as `fb75296fe`; full verify against `merged420.json`: only `00156f80` and `00163330`
change (NONMATCHING -> MATCH), 10,016 MATCH. Plausibility + callcast 0, name gate and name-dupes clean, reloc audit 0 wrong targets,
literal audit 0 mismatches (3,204 literals), def-use 0, protos lint 354 calls (no GATE line), configure + ninja both SHA-1 OK, link
report 247 eligible units, 9,141 functions from C, 26 existing demotions.

Batch 2 (`bpcDraw`, `00243150`) on merge `668dc9722` (p3fes-complete `899a3c074`): full verify against `merged422.json` changes only
`00243150` and `bpcDraw` from this batch (plus other batches' merged work: `0022fa80` MATCH, `001c8620`/`0043ca30` drafts), 10,027 MATCH.
Plausibility + callcast 0, name gate and name-dupes clean, reloc 0 wrong targets, literal 0 mismatches (3,229), def-use 0, protos lint
349 calls (no GATE line), configure + ninja both SHA-1 OK, link report 247 units / 9,152 from C / 26 demotions.

Batch 3 (`00283a70`, `00155070`, `00155830`, `0015da70`, drafts above) on merge `703d6e9ff`: full verify against `merged425.json`
changes, from this batch, only `00155070`/`00155830`/`0015da70` (MATCH) and the `00154970` draft (the btlUnit commits were already
in); 10,039 MATCH. Plausibility + callcast 0, name gate and name-dupes clean, reloc 0 wrong, literal 0 mismatches (3,236),
def-use 0, protos lint 347 (no GATE line), configure + ninja both SHA-1 OK, link report 247 units / 9,164 from C / 26 demotions.

## Batch 4

Preps (status-identical, full verify 0 tuple changes): `ca8eecb86` `FUN_0030c220` returns `const DatCalcRecipeRow*` (row type in
`datCalc.h`); `12d607397` `gBtlCharRecords` (`007ce42c`, registered with provenance) typed `BtlCharRecord*` in `btlUnit.h`, the
raw `0x58`-offset reads in btlBossElizabeth/btlTarget/g_data_2/btlUnit indexed (`func_0027fc80`, optimization level 1, reads the
table pointer before indexing as retail loads it first). Recoveries `00156240` and `0027f940` above.

- `001618a0` `func_001618a0` (`Camp/_h_camp_system.c`): typed guarded draft, nd 118 / 30 aligned edits (was assembly-only).
  `CampSocialScreenWork` (0x30) moves into the system part; state 0 creates the panel-transition and persona kani-control tasks
  through two `static inline` creators (the per-member forms of `FUN_00122660` / `h_campPersonaCreateKaniControlTask`: retail's
  `return NULL` paths store an explicit zero), then the list/bridge child screens, the fade and the scrolling banner. Residual,
  state 0 only: retail keeps `&rwGlobals.memFuncs.RwCalloc` in `$s2` across both inlined creations; b210 folds each inlined
  `RwCalloc` into its own `lui/lw` (measured in a scratch unit: two plain or inlined `RwCalloc` calls never share the address).
  Written out in the caller with one `allocate` local it reaches nd 12, but only with a redundant `created = NULL` per failure path,
  so it is not landed. `FUN_00167f40` (bridge-screen creator) now takes `s16` ids (its fields are `s16`; both retail callers pass
  `lh` values) and a trailing `f32` it never reads (both callers load `0.0f` into `$f12`); the system part's alias prototype
  (`FUN_00167f40_skill`, `unsigned long`) is replaced by the real one. `cbdd80e3b`.
- `00239170` (sfl_ground): re-measured, scoped pragmas change nothing (10 aligned edits, base-first `addu` of the second store
  and the next-vertex register); left as is.

Gates on merge `47e08f603` (p3fes-complete `de93a8ac0`): full verify against `merged429.json` changes, from this batch, only the
`001618a0` draft (the other commits were already in; other batches' `001c8620`/`001a1550`/`004281f0` drafts move); 10,051 MATCH
in plus none new here. Plausibility + callcast 0, name gate and name-dupes clean, reloc 0 wrong, literal 0 mismatches
(3,244), def-use 0, protos lint 345 (no GATE line), configure + ninja both SHA-1 OK, link report 247 units / 9,176 from C / 26
demotions.

## Batch 5

Recoveries above (`0015fa90`, `001618a0`, `00166c70`, `00167930`). Draft: `0015ce50` (`Camp/_h_camp_system.c`, skill list draw,
was assembly-only) at 51 aligned edits, FPR names only, with scoped `opt_loop_invariants` (721 -> 672 words) and `opt_lifetimes`
(165 -> 51): b210 loads `position.y` once at entry for the cursor block and the loop, retail reloads it in the loop preheader, so the
hoisted row positions are one register off; a `y` local, a by-value or pointer cursor helper and the pragma sweep do not split the
load. `abd2bf581`.

Gates on merge `6d0d3470b` (p3fes-complete `467d32235`): full verify against `merged432.json` changes, from this batch, only
`00166c70`/`00167930` (MATCH) and the `0015ce50` draft (`0015fa90`/`001618a0` were already in). Plausibility + callcast 0, name
gate and name-dupes clean, reloc 0 wrong, literal 0 mismatches (3,252), def-use 0, protos lint 345, configure + ninja both SHA-1 OK,
link report 247 units / 9,181 from C / 28 demotions (the two extra are the known `k_vpad` static).

## Batch 6

Recoveries above (`0015ce50`, `00168810`, `00169470`, `0016a030`, `00169b90`). Levers that closed them: `opt_lifetimes` with shared
function-scope counters (F.11) on every task update; address-taken by-value pairs read through a pointer (00136a10 ruling) where retail
reloads from the home slot; prototype fixes from caller evidence (`s32 drawIdWord` into a 64-bit parameter, `u32` alpha words); the
`tools/ra_want.py --search` declaration move for `00169b90`.

Gates on merge `4be8ceba8` (p3fes-complete `f1bca3f9a`): full verify against `merged434.json` changes, from this batch, only
`00169470`/`00169b90`/`0016a030` (MATCH; `0015ce50` and `00168810` were already in). Plausibility + callcast 0, name gate and
name-dupes clean, reloc 0 wrong, literal 0 mismatches (3,295), def-use 0, protos lint 343, configure + ninja both SHA-1 OK, link report
247 units / 9,199 from C / 26 demotions. Full verify covers every includer of the touched headers (`h_maestro.h`, `h_perefect2.h`).

## Batch 7

Recoveries above (`0016a700`, `0016af90`, `00154970`). Draft: `0011ddb0` `h_campUpdateRootMenuEntryFinish` (`Camp/h_camp.c`, was
assembly-only), 6 aligned edits: `CampRootDrawWork` 0x20 is the `s32 ribbonY` (`+= 1.0f`, wraps past 767 by 448, init 200), drawn by a
`static inline campDrawRootRibbon(pair, alpha)` that `0011d6d0`/`0011dfe0` share; retail copies the cached ribbon y before the
wrapped pass's subtraction (`mov.s $f0, $f22`), which no measured form reproduces. `654993e1d`.

Gates on merge `5e54fd21e` (p3fes-complete `f14af0b09`): full verify against `merged435.json` changes, from this batch, only
`00154970`/`0016af90` (MATCH), `0011ddb0` (draft) and `0016a700` (already merged upstream); the other moves are the merged batches'
(`btlAction`, `mt_evtCustomEvent`, `k_support`, `y_misc`). Plausibility + callcast 0, name gate and name-dupes clean, reloc 0 wrong,
literal audit 2 mismatches, both in the merged `FUN_0039c440` (mt_evtCustomEvent, not this batch), def-use 0, protos lint 343,
configure + ninja both SHA-1 OK, link report 247 units / 9,203 from C / 26 demotions. Every includer of `h_camp.h` verified for the
`ribbonY` field change (0 tuples moved).

## Batch 8

Recoveries above (`001345b0`, `00100980`). Draft: `0011bbb0` `h_campDrawRootUi` (`Camp/h_camp.c`, was assembly-only), 97 aligned edits
with scoped `opt_lifetimes` + `opt_loop_invariants`: four GPR roles (`tools/ra_want.py` wants `work` numbered after the sprite parent)
and two `add.s` operand orders (`y + 17`, `y + 30` keep y first in retail). `clndGetCurrentMonth`/`clndGetCurrentDay` return `s32`
(this caller divides and compares them signed; `mt_sceneFunc.c`/`comuFunction.c` already declared `s32`); all 13 caller units are
status-identical. `57dd0da8f`. The `0011ddb0` ribbon residual (one `mov.s`) stays after two-level pass helpers and by-value float
parameters were measured.

Gates on merge `ea4ed6940` (p3fes-complete `edd58629f`): full verify against `merged436.json` changes, from this batch, `001345b0`,
`00100980`, `00154970`, `0016af90` (MATCH) and the `0011bbb0`/`0011ddb0` drafts; the rest are merged batches'. Plausibility + callcast 0,
name gate and name-dupes clean, reloc 0, literal 0 mismatches (3,318), def-use 0, configure + ninja both SHA-1 OK. Two items from other
batches in the merged tree: protos_lint GATE fails on one unprototyped call in `y_stparts.c`, and link report shows 28 demotions (the new
two are `k_sceneDraw` `func_001a2a80` and `sfl_cursor` `FUN_0025aad0`); neither is in this batch.

## Batch 9 (batch an earlier batch started)

Recovery above (`00215b00`). `002392d0` (sfl_ground, the batch's biggest): retail computes the wave distance and the screen diagonal
with the SDK `rwSqrt` inline `sqrt.s`, not `sqrtf` calls; with that the guarded draft is 2477/2477 words (`3307ca1d4`). The colouring
residual stays (361 aligned edits): ours keeps the row start in `$s6` and spills the hoisted diagonal constant where retail holds it
in `$f28`, so `tools/ra_want.py` cannot align it yet.

Gates on merge `8f8f23f56` (p3fes-complete `8f8f23f56`): full verify against `merged437.json` changes, from this batch, only
`00215b00` (MATCH) and the `002392d0` draft; `fclShopMisc` `003f1720`/`003fe020` are an earlier batch's pun demotions from the merge. Plausibility +
callcast 0, name gate and name-dupes clean, reloc 0, literal 0 mismatches (3,362), def-use 0, configure + ninja both SHA-1 OK,
`link_report --explain` clean for h_camp.c, h_cdvd.c, sfl_psel.c, sfl_ground.c and btlUnit.c. From other batches: protos_lint GATE fails
on one unprototyped call in `k_event.c`, link report at 29 demotions (the known three).

## Batch 10

- `0011cfb0` `h_campUpdateRootMenuEntryTransition` (`Camp/h_camp.c`, was assembly-only): **MATCH 1,004 B** (`f128ba63d`).
  Fade `255 - (frame >= 10 ? 255 : frame * 255 / 10)` (the `>= 10` arm first, retail `slti $v0`), no pragma.
- `0011d6d0` `h_campUpdateRootMenuEntryFadeOut` (was assembly-only): **MATCH 936 B** (`75a08b0a1`).
- `0011ddb0` `h_campUpdateRootMenuEntryFinish` (draft, 6 edits): **MATCH 552 B** (`75a08b0a1`).
- `0011dfe0` `h_campUpdateRootMenuSelectionEffect` (was assembly-only): **MATCH 912 B** (`d89c98677`). The cursor
  transition's end y is `19 * entry + 57` as an int converted at the compare; `selectionReady` is set once it settles.
- `0011c880` `h_campUpdateRootMenuEntryEffect` (already MATCH): passes the no-op callback arguments directly now that
  an earlier batch's reorder landed, and drops `opt_propagation off` (`3c4d87720`).

Two levers closed the root-menu family:
1. **Shared ribbon inline:** the wrapped pass writes `position.y - 448.0f` at each use. A `y` local folds the copy away,
   and retail's `mov.s $f0, $f22` copy of the cached y is gone with it.
2. **`0xffU - fade16` for the glow opacity:** with the unsigned literal, mwcc sign-extends the s16 fade before loading the
   255. `255 - fade16` loads 255 first, and only `opt_propagation off` had reproduced the retail order before. This also
   took `FUN_00160800` from 35 to 31 edits (`657120309`).

The unset sprite parent is declared last; retail colours it s1, after the emblem.

Drafts:
- `00117540` `func_00117540` (`h_perefect2.c`): nd 205 -> 119, 131 -> 114 edits, 14 -> 2 structural (`f53b6c0f5`).
  - Retail reads pi from the pooled literal 0x7caf38, not `gPI` (0x7cae58), so the code now uses `3.1415927f` and the
    unused extern is gone.
  - The ring angles are converted to radians in place, so both degree counts are converted before the first multiply.
  - `age > 40` (retail `$at` compare).
  - Left: the `func_00119960` argument order (a0 move before the a1 load) and the s2/s3/s4 colouring of the two row
    pointers and `task`. `tools/ra_want.py` needs the opcodes to agree first.

Also this batch:
- **`gPersonaTable` fold** (`f162b6f35`, project-approved, 35 files): one name and one row type for 0x007ce420.
- **h_camp float-pool literals** (`e78e21e27`): 0.8f, 0.6f, 0.4f and 0.2f in h_camp.c and _h_camp_system.c.

Gates on merge `e3d3b1dbf` (p3fes-complete `e18abd25c`):
- Full verify against `merged440.json`: from this batch, only the four MATCHes and the two improved drafts change. The
  `y_stparts` and `btlAction` moves come from the merged batches.
- Clean: plausibility + callcast, name gate, name-dupes, protos_lint, reloc 0, literal 0 mismatches (3,402), def-use 0.
- configure + ninja: both SHA-1 OK. link_report: 26.
- `link_report --explain` is clean for h_camp.c and h_perefect2.c.
