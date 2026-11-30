# Large near miss recoveries 1

Starting point `e62911679`; read kfldevent-and-btlaction-recoveries.md first.

## Recovered

| Function | Bytes | Was | Shape of the fix |
|---|---:|---|---|
| `func_001b9480` (k_field.c) | 3,920 | asm-only | Typed `FldRootWork` state machine from the asm: 19 cases that fall through with `work->state++`, `sField.*` task slots, the event reader's four out values as `s32` locals in retail's slot order. `sceneResource`/`transitionTask`/`loadRequest`/`calendarTask`/`spawnTask` are `KwlnTask*`, `blockScriptRequest` is `HCdvd*` (its `fileMemory` feeds `scrCreateTaskFromHeader`). `unk_18`/`unk_1a` are `s16` (retail loads them with `lh`; as `u16` the draft cost a sign-extension). Matched on the second compile. |
| `K_FldShadow_UpdateShadowMapTask` (k_shadow.c) | 3,520 | C body, nd 2313 | Rebuilt from the asm (see below). 2313 -> 0 in one sitting. |

## Levers measured (new)

- **A masked-word diff beats the aligner for frame/offset-heavy functions.** `fnalign` counts every `$sp` offset and every `lui`/`addiu`
  relocation as an edit. Mask jal targets, branch offsets, `lui` immediates, hi/lo pairs and `$gp`/`$sp`-relative immediates, compare the
  rest word by word (`difflib` over masked words), and read the real residual directly (k_shadow: 880 vs 880 words, 10 edits, all one cause).
  Unmasked `$sp` offsets afterwards tell the slot layout.
- **`(RwFrame*)rwObjectGetParent(camera)` is not `camera->object.object.parent`.** The SDK macro goes through a `const RwObject*` cast and
  mwcc then CSEs the address `camera + 4` (`addiu $s0,$s1,4` ... `lw $s0,0($s0)`) while the loads stay separate; the member spelling does
  not. If retail shows an address register next to a load from the same field, the source used the SDK macro.
- **SDK macros that evaluate their argument twice** are the explanation of an odd call/store/call: `RpLightSetFlags(kwlnGetDirectionalLight, 0)`
  is `((rwObjectSetFlags(light, 0)), (light))`, so the getter runs twice. The project's `rw/rpworld.h` is not the SDK header; the two
  macros are now there. `rwObjectSetFlags` casts to `RwUInt8`, which is the `andi 0xff` retail shows when the saved flag is a `u32` local.
- **Argument evaluation order is the prototype order, and registers are assigned by class.** `K_FldShadow_Draw`'s floats land in `$f12..$f17`
  and its pointers in `$a0/$a1` whatever their positions, so the callee's own match cannot tell `(.., zNear, recipZ, top, bot)` from
  `(.., top, bot, zNear, recipZ)`. Retail loads the two colour addresses before the `lwc1 $f16` depth value; only the second order
  reproduces that (10 edits -> 0). The prototype moved to `k_shadow.h`; k_spipe.c's definition follows (status-identical).
- **Locals of two disjoint loop bodies share stack slots; locals declared at function scope do not.** Retail kept `modelPosition` of the
  character and npc loops apart, our single function-scope variable shared one slot; two function-scope variables (`characterPosition`,
  `npcPosition`) gave retail's frame (0x140) slot for slot. The deeper block locals (`originalColor`, `tint`) allocate ABOVE the
  function-scope ones, like retail.
- **Block-scoped loop counters** reproduce retail's `$a0` counter in four separate weapon loops; a function-scope `i` coloured it `$v0`.
- **A declaration with an initialiser copies at the declaration**: `RwRGBA originalColor = *mdlGetColor(m); RwRGBA tint = {0,0,0,255};`
  gives retail's order (colour copy, then the `.sdata` image copy). The image of a block-scoped aggregate initialiser is the `lwc1`/`swc1`
  from a gp-relative `.sdata` word; a function-scope one copies at function entry.
- **`#pragma opt_dead_assignments off` was a symptom.** The inherited draft carried it (nd 2297 -> 2260) because the body was wrong in
  structure; with the real body the pragma only reversed the order of float constant loads (reverse: `1.0f`, `48`, `128`, `0`; retail:
  `0`, `128`, `48`, `1.0f`).
- **Float literals that are not `lui`-loadable are pooled gp-relative**: `1.1f`, `0.001f`, `1.4f` need no extern; the `extern f32 gFld...`
  names an earlier contributor invented were wrong for the third constant (`WRONG_SYMBOL`: verify masks gp offsets, `link_report --explain` and
  the verify symbol check catch it).
- **Dead second names**: the draft's `FldShadowDirectionView` byte-offset overlay was `customDirMat` (0x150) of the two resource types.

## br_root func_001f2300 (3,152 B): MATCH

The result-card task update (`BrCardWork`, states 1..25, `src/Main/Battle/Result/br_root.c`). Written as a typed state machine from the
m2c draft; 25 includer units re-verified (1,057 functions), no other status change.

- **Declaration order picks the saved registers.** `chance`, `doubled`, `node` in that order = 8 edits; any order with `node` first = 84.
  `doubled`/`chance` before `node` hands `node` the right saved register in state 11.
- **Two node variables.** Retail reuses the task's `$s0` for the node in state 17 (the task is dead there), while state 11's node lives
  in `$s3`. One shared `node` leaves state 17 in `$s3` (8 edits); `shownNode` as a second function-scope variable closes it.
- **`(~flags & 0x200) != 0` instead of `(flags & 0x200) == 0`** gives retail's `not`/`beqz` (25 -> 2 edits with the table fix below).
- **Counters read through `slti` are signed**: `BrCardWork::unk_14`, `retryCount`, `unk_e4` became `s32` (`sltiu` otherwise).
- **A gp-relative byte table needs its real size.** `extern u8 gBrCardDoubleDrawChance[7]` (retail 0x007cc378: 5 18 20 5 5 5 5) reaches
  `addiu $v0,$gp,-0x6978`; unsized it is `lui/addiu` absolute, and a `static const` copy goes to `.rodata`.
- **Switch shapes are retail's**: the single-case `switch (type)` in state 11 and the nested `switch` in state 17 cost 5/9 edits when
  turned into `if` / a flat `switch`.
- **Plausibility**: `SflCardNode` embeds `SflResultEntryHeader header` (0x04) in place of the loose `type`/`data` pair, so
  `brRewardRegisterEntry(const SflResultEntryHeader*)` loses its `(const SflResultEntryHeader *)f32*` cast and the call passes
  `&node->header`. Callees use canonical names and owner headers (the callers' `func_XXXXXXXX` spellings were second names).
- The two trailing `nop`s of the 3,152-byte window are alignment padding (`object_size 3144`, `normalized_diff 0`).

## k_encount func_001d7d40 (3,184 B): NONMATCHING, 1 instruction

Typed field-encounter task update. The one residual is the base-first `addu $v0,$s2,$v0` of `K_FldUnit_Destroy(work->ec[ecIndex])`
in the enemy removal loop (a slot pointer, `ptr+idx`, `*(&..)` and `[0]` spellings all give 4 edits or more). Levers: `EncounterWork`
counters are `s32`; `func_001d7b70`/`func_001d7c60` `static` (C.7); a loop variable and slot pointer per loop; a second `encounter`
pointer for the `task->workData` re-read; dot products in x,y,z order; `(u32)unit->unk_184 < level`.

## btlFormation btlFormationUpdateStepPacket (002b7c50, 3,240 B): NONMATCHING, 16 edits of 810

Typed draft; function-scoped `opt_propagation off` (26 -> 16). Residuals: the genus-1 branch has the actor in `$s1` and `moved` in `$s2`
(ours are reversed), and the persona-distance test compiles in retail to `bc1f` over a jump (an empty then; a float self-copy gives it
but is banned). Block-scoped `unit`/`moved`, a separate actor variable, declaration reorderings and retyping `moved` were all worse.

## bpo_main FUN_00252340 (2,848 B): NONMATCHING, 22 masked edits of 707

Typed draft of the battle-order voice prompt's three-panel draw (BpoVoiceWork quads 0..2). Instruction sequence is retail's; the
residual is the order the gp pool constants (1.2, 1.5, -1.0) load in, `i = 0` against the hoisted `radians`, and which corner pointer takes
`$s4`/`$s5`. Levers: one counter per call-free corner loop (220 -> 83: retail keeps them in `$v1`), a distinct `popScale` for panel 2
(83 -> 25), declaration order scale/angle/alpha, function-scoped `opt_loop_invariants on` (hoists the 127/61 and 133/146 offsets),
`BpoVoiceWork::timer` is s32 (slti), sinf/cosf need libm.h (implicit-int returns break everything), `a + b*c` is `adda.s $zero,a; madd.s`
so no `0.0f +` is needed.

## br_root func_001f13b0 (1,776 B): NONMATCHING, 2 edit instructions of 443

Experience / level-up update. Levers: the three skill scans as one inline `brRootFindSkill(skills, count, id)` plus
`opt_loop_invariants on` (78 -> 39: `j` in `$a1`, the id hoisted into `$a0`), a distinct loop variable and persona per loop (39 -> 19),
declaration order from a permutation search (19 -> 3), `u32` hero persona id (a `u16` local adds `andi 0xffff`), `u8` prototype for
func_0016d280. Floor: retail sets datDidCharacterLevelUp's first argument before loading the experience.

## itfMesManager FUN_003ab320 (2,032 B): MATCH; FUN_003abb10 (1,824 B): NONMATCHING, 39 edits of 453

**New lever: the gp-pool float loads place themselves after the integer arguments, so only the true parameter order reproduces them.**
FUN_003c9000's callee parameter order is (x, y, depth, alpha, slot, frame, scaleX, scaleY): with the scales last the gp `lwc1` of
1.2f/4.845f lands after the ints (nd 18 -> 0), with the old (.., scaleX, scaleY, slot, frame) order it lands before them. The callee's
body cannot tell, so the definition and prototypes were reordered (no other caller existed). A `u8` alpha parameter gives one `andi` into
`$a2` for a float argument (a `u32` parameter with a `(u8)` cast gives two); `tick > 10` instead of `>= 11` flips the first compare of a
branch to `$at`; the x temp of the sine arc is a variable. FUN_003abb10: `anim` initialised at its declaration (the body pointer loads
before the aggregate-initialiser copy loops), one shared `offset` variable (a single-use temp is sunk behind the next call), residual is
register naming (`$s1/$s6/$s3` vs `$s3/$s2/$s1`) - hill climbing and 120 random declaration orders never got below 42.

## Launder cleanup (plausibility_audit --launder)

btlFormation (`BtlFormationWork::items` is `u32*`), k_shadow func_0019c2f0 (`u32 value`), bcm_main func_003086f0 (`DatUnit*`), mdlEffect
(`FUN_00348da0(MdlEffectChainBody*)` with the billboard parameters embedded at +4 so `&body->params` is re-formed per call; the record
callees FUN_00324740/FUN_00324870/FUN_003257e0 take `void*`), g_data (`iGpffffb2c0` is `gCampDataBridge`). FUN_0016bee0 is demoted:
typed `&root->groups[i]` / `&group->records[i]`, `i + ptr`, index variables and two-step forms all emit the base first (nd 2); only
adding offsets to `(u32)(uintptr_t)` pointer copies reproduced retail's offset-first `addu`s.

## Residual notes / not done

- `g_data FUN_00177db0` and `FUN_0017ad90` moved to an earlier batch (gGlobalWork layout).
- `btlAction.c` aliases: the project asked for small status-identical commits switching the remaining local aliases to the canonical headers
  (batch-1, 0ce189df9); not started.

## Gates

At `c22cc066e` (a work branch merged with p3fes-complete `2096c6b11`): ninja both checksums OK, 9,266 functions from C, 26 demotions;
plausibility/callcast/unions/puns 0; reloc audit 0; literals 0 mismatches; defuse 0; protos_lint gate exit 0; name audit clean.

At `7b2087c2b` (a work branch merged with p3fes-complete `ef0eb78c5`): ninja both checksums OK, 9,281 functions from C, 26 demotions;
plausibility/callcast/unions/puns 0; reloc audit 0; literals 0 mismatches; defuse 0; protos_lint gate exit 0 (baseline ratcheted, br_root.c 2 -> 0); name audit clean.

At the merge with p3fes-complete `0de536f76` + a work branch (launder cascades): ninja both checksums OK, 9,294 functions from C, 26 demotions; full verify 7,980 MATCH / 246 NONMATCHING / 1 SIZE_MISMATCH (pre-existing uty_tmr FUN_00780a20); reloc 0, literals 0 mismatches, defuse 0, name gate clean, nulscan 0; launder: none left in my files (19 elsewhere).
