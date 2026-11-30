# K FldEvent UpdateFldEventTask, btlAction state drafts

Targets: `K_FldEvent_UpdateFldEventTask` (`001C8620`, 20,304 B, `k_event.c`),
`btlActionUpdateStateSkill` (`00290BE0`) and `btlActionUpdateStateAttack` (`0028EB50`) in `btlAction.c`.

## K_FldEvent_UpdateFldEventTask: 945 -> 98 edits of 5,073 (still NONMATCHING)

| Commit | Edits | Change |
|---|---|---|
| `d23c5d2d6` | 945 -> 472 | The six goto joins and the comma in the npc prompt condition are gone: case 1's checks end in `break`, the attack swing follows an `(!pad \|\| no target)` block, cases 7/8/19 break early. `func_001c7270` (the object search near the hero) is expanded in place as retail does: function-scoped `#pragma auto_inline on` + `#pragma inline_max_auto_size(30)` on the callee (20 keeps the `jal`; the out-of-line copy stays MATCH for y_misc.c), 938 -> 472. The caller takes function-scoped `opt_loop_invariants on` (899 -> 472). The bgm call passes `work->bgmId` (retail loads the table field once), which moved `work` to `$s3` as in retail. |
| `648e45daa` | prep | `FldEventCollisionEntry`/`FldEventCollisionItem` retired: the grid entries and `func_001c7270`'s result are `FldObject` (`k_fldObject.h`); y_misc.c changed only in spellings. |
| `ecf41e227` | prep | `H_Snd_StreamTaskIsFinished` and `K_Fldrc_IsFldPacLoaded` return `u32` (retail callers test them unmasked); `Field.fieldBufferSize`/`nsScriptSize` and `D_007CE238` are `s32` (hoisted as conversions into `u32` parameters, like `gFldScrSize`); `FUN_00429d40(KwlnTask*, RwV2d)` in y_misc.h replaces a wrong local extern that read the wrong globals (`D_007CBCB0` is the string "0x4044"; retail passes `{32.0f, 251.0f}` initializer images at `0x7CC2B0`/`0x7CC2B8`, now block-scoped `RwV2d mapPos` initialisers, which also restores retail's frame `0x360`); `func_0030c440` takes no arguments. |
| `8914848f8` | 411 -> 102 | One shared-exit label (`noFldHit`) for the field-hit guards (an unset flag, an area out of view): 259 -> 233 against break + re-tests. The flag-copy loop gets its own counter and steps its pointer in the `for` header; the npc talk animation is its own local (a temporary in retail); block-scoped counters for the task-teardown and resource loops; address-taken locals declared in retail's slot order; struct copies for `swingStartPos`; the effect matrix origin cleared z, y, x; `majorId` is `s32`; `k` starts at 1 in the `for` header. |
| `4d41b6b65` | 102 -> 98 | `D_007CE20C` is the `u32` locked flag; `FldHitRecord.npcAnimId` is `u16` (retail loads it with `lh` ahead of the model argument). |

### Levers measured here

- **A struct-valued argument built from a block-scoped initializer is stored to its own stack slot** (`ld $a1, image; sd $a1, slot; ...; jal`).
  The literal image in `.sdata` is one per initializer; two identical images mean two initializers. The local takes a block-local slot.
- **Frame slot order** (micro-tested, `build/batch/t12-t16.c`): function-scope locals in declaration order from the top, then block-scoped
  locals in source order (any depth), then struct-return temporaries, then the locals of inlined functions in call-site order; within these,
  objects up to 16 bytes come before larger ones. Retail's `K_FldEvent` slot order puts `npcDelta` and `swingPos` after `promptPos`, i.e. among
  inline-function locals; an inline 0x2bff check (`npcDelta`) measured equal (102), not landed.
- **`#pragma inline_max_auto_size(n)`** is honoured by b210 together with `auto_inline on` at the callee; a non-static `inline` keyword alone drops
  the out-of-line symbol (`NO_SYMBOL`) when no earlier caller in the unit references it.
- A loop counter shared by two loops takes one colour; retail's two loops over `unk_10d4`/`unk_10e4` colour their counters differently,
  so each has its own (block-scoped) counter (171 from 183).
- A `u8` return declared for a callee whose retail callers test it unmasked costs far more than its `andi`: fixing `H_Snd_StreamTaskIsFinished`
  moved 164 -> 101 through the colouring.

### Residual (98)

- Field-hit table offset (`hitIndex * 44`, a frontend CSE temporary) and the flag counter exchange `$s1`/`$s2`. The colour replay
  (`tools/ra_sim.py`, `build/batch/ra_trace.py`/`ra_search.py`) reproduces the compiler's push order; retail's colours need the flag counter
  numbered above the CSE temporary, which no declaration order gives.
- `npcDelta`/`swingPos` slots (see above), `mapPos`/`promptPos` follow from them (about 23 stack-offset edits).
- The attack test re-reads the pad (4 instructions; the one label is spent on the field-hit guards, which saves more).
- About 14 edits are relocation artefacts of the aligner (`lui/lw` pairs naming a symbol plus addend, gp-relative initializer images);
  `tools/verify.py` masks them.

## btlActionUpdateStateAttack (`0028EB50`): 448 -> 307 edits of 2,078 (still NONMATCHING)

- The closing state goes through retail's switch on `action->target.commandId` (`case 1: case 3: case 2:` and `default:` both
  `BTLACTION_STATE_PACKET` into a `u16 state`, the BADDMG path returns early), exactly as the matched `btlActionUpdateStateSummon` writes it;
  retail tests 2, 3, 1 (reverse written order) and loads the state with `daddiu` (an unsigned 16-bit destination, B.2).
- `hitDuration` is `s32`: retail keeps the unnarrowed sum in `$fp` and sign-extends it at each halfword store.
- The two formation packets get `preUpdateDelay = hitDuration; preUpdateDelay += 5;` (retail forwards the stored halfword: `sh $fp`,
  `dsll32/dsra32`, `addiu 5`, `sh`); the draft's recomputed double store is gone.
- The animation-packet mode is a one-case `switch` (retail's `beq; b` layout ahead of the other arguments); the ternary measured 350 vs 337.
- Pragmas: one push/pop; measured on the current body opt_lifetimes on 635 -> 337, opt_loop_invariants on 439 -> 337,
  opt_pulloutconstants off 419 -> 337, opt_propagation off 348 -> 337. Declaration-order search 337 -> 307.
- Residual: retail spills `animPacket` (word slot 0x28C) and keeps `hitDuration` in `$fp`, ours the reverse (declaration positions of both
  measured flat); the spill-slot order.

## btlActionUpdateStateSkill (`00290BE0`): 1,000 -> 704 edits of 4,170 (still NONMATCHING)

- Local widths read from retail's spill slots (`lhu`/`sh` = u16, `lh`/`sh` = s16, `lw`/`sw` = word): `resultIndex`, `targetIndex`,
  `resultCount`, `hitAccum`, `hitSpacing`, `resultDelay2`, `castDelay` u16; `maxDelay`, `selfDelay`, `waitFrames` s16; `totalFrames`,
  `idleDelay`, `chargeAnimId`, `effectDelay` s32 (retail keeps the sums unnarrowed). With them the frame is retail's 0x540 (was 0x4C0)
  and the object size equals retail's. A greedy type tool (`build/batch/greedy_types.py`) tried each candidate width on the current best.
- The u16 copy `skillIdNarrow` was an alias of `skillId` once its width was right; removed.
- Same closing switch as the attack state; pragmas one push/pop (opt_lifetimes on 3050 -> 711, opt_loop_invariants on 802 -> 711).
- After the skill-table prep the `usesWeapon` read is typed (`gBtlSkillTable[skillId].flags & 2`), 704 -> 708.
- `mode2` and `kind` are u16 (retail loads their constants with `daddiu`, B.2), 708 -> 680; every `daddiu` site now agrees.
- The scratch result is declared above the format buffer (retail's frame: `scratch` 0x4f0, `buffer` 0x470), plus a declaration search:
  680 -> 633.
- Spill slots of declared locals follow declaration order (first declared highest, `-g` home offsets); `build/batch/slotorder.py` maps
  ours onto retail's and yields retail's order for the stack-homed locals, but imposing it moves the colouring (633 -> 709), so it is
  recorded, not landed.

## Prep: `gBtlSkillTable` (`3eb5be4e6`)

The gp global 0x007ce3f8 had three spellings (`iGpffffb708`, `DAT_007ce3f8`, `gp0xffffb708`) and four record views. One name and one
type now: `BtlSkillData` (include/Battle/btlSkillData.h) with `extern BtlSkillData* gBtlSkillTable;`, BtlSkillEntry/BtlSkillEffectEntry
retired, every byte-stride reader typed (`flags & 2`, `unk_02`, `costType`, `flags2`). 15 units, all status-identical.

## K_FldEvent_UpdateFldEventTask: 98 -> 56 (still NONMATCHING), with the role tools

- `tools/reg_webs.py`/`tools/ra_want.py` need an opcode-aligned stream; an *experimental* variant (a second label for the attack
  swing, the dead loop re-test, `FUN_00453470(s16)`; never landed) aligns 1:1, and the tools named the miscoloured roles:
  retail keeps the nearby party unit (case 1) and the swing target (case 8) in different variables, the effect handles of
  cases 4/6 apart from the swing's hit handle, and passes `K_Field_GetMajorId` straight into `MT_Scene_Load` (`517ee7aa1`, 98 -> 83).
- The last roles (the field-hit table offset vs the flag counter) were the F.11 lever: with `opt_lifetimes on` and ONE counter for
  the required-flag copy loop and the check loop, the check loop's live range is split off and numbered after the hoisted table
  offset, as retail colours it (`d78479bf8`, 86 -> 56 with the pragma, `requiredFlags` moved in the declaration order). The
  experimental variant now has 0 miscoloured roles (`reg_webs`: roles 2529, mismatched 0) and 31 edits, which are the npcDelta/
  swingPos slot order (23) and relocation artefacts.
- Floor under the rules: the attack test (retail jumps from the target test into the swing: a second label), retail's dead
  `bnez` after the flag loop (a goto in the loop plus a dead re-test), `FUN_00453470` declared `u16` in y_stparts.h where retail
  passes -1 sign-extended, and the slot order of npcDelta/swingPos (retail allocates them like inline-function locals).

## btlActionUpdateStateAttack: 307 -> 214

- `resultDelay = 0xa` after the 0x400 reaction packets (the draft wrote a dead `effectDelay`); `hitDuration` built in place from the
  hit start (no `hitStart`), which also moved `animPacket` into retail's memory slot and `hitDuration` into `$fp` (303 -> 247);
  `iGpffff9838` is `BtlAttackTiming[2]` (gp-relative in retail).
- Clamped delays as conditionals stored once (`x < 0xf ? 0 : x - 0xf`, `x > 6 ? x - 6 : 0`, `x > 8 ? x - 8 : 0`), `hitCount > 1`,
  positive tests of the special damage anims (`== 0x12 || == 8`), a real `case 1:` in the charId switch: 245 -> 214.
- Measured not landed: `func_002bd850(BtlUnit*, s16)` (removes an andi here but breaks MATCH `0028aa20`), `func_002bd590(.., u16)`
  (breaks MATCH `00295160`).

## btlActionUpdateStateAttack: 214 -> 4 (floor), and the btlAction alias cleanup

- Retail's slot order (`df00803af`, 214 -> 119): spill and memory slots of declared locals follow declaration order (first
  declared highest). `build/batch/slotorder.py` maps our -g homes onto retail's frame. For Attack the 21 stack-homed locals in
  retail order were a straight win, and the four formation indices are four s16 locals. (On Skill the same mapping is ambiguous: two
  locals map to one retail slot, and four pointers sit 8 bytes apart. Forcing it cost 633 -> 704.)
- The counter-voice formation test is an inline predicate (`btlActionCounterEndsFormation`) that retail inlines in both Attack and
  Skill (`d0b935855`, Attack 119 -> 58, Skill 633 -> 603). It takes s32 survivors/counter (u16 measured worse).
- Stale local aliases: btlAction.c declared about 50 callees under func_ placeholders with guessed parameter types. The owner
  prototypes fixed argument-load order and masks directly:
  - btlPacketCreateCastMessage (s32 messageId; the posePose local of 0028aa20 became s32 castMessage to keep it MATCH);
  - btlEffectCreateSpriteFramePacket (u16);
  - the btlCalls.h colour family (u16 skillId; seValue/seCount u32);
  - FUN_002d4cc0 (u16, now in btlTarget.h);
  - btlSoundCreateChannelCuePacket (u16 x3; the (u16)/&0xffff steering went with it);
  - btlPacketCreateUnitCounter (s16).
  Batches 1, 2a and 2b moved 28 more to owner headers, status-identical. Two "arguments" to the post-update packet
  creator were the preceding call's a0/a1 setup.
- Lever (b) one-case switch: the damage-anim tests are compare chains (beq; beq; b default), i.e. switches with two case labels on one
  body, case order measured. A conditional instead of an if/else narrowing for recoverDelay, s32 mainDuration, u8 weaponType.
- Floor (project ruling): retail's callers saw a u16 prototype for FUN_0028a540 and FUN_003082f0. The definitions take u32 and mask,
  and FUN_0028a540 is defined in btlAction.c itself (a u16 prototype fixes each pair; 0028a540 turns MISMATCH). Not expressible.
- Not yet converted (definition-side issues for their owners): btlFormationCreateMovePacket/StepPacket/TurnPacket,
  btlSoundCreateUnitFlagClear/SetPacket, func_002e35d0 and func_002e3de0 are defined `void` but every caller uses the returned
  packet. btlFormationGetScale takes `int unit`, btlFormationGetFlags takes `s32 record` (callers pass a BtlAction field
  address), FUN_002fded0 returns Ghidra's `code`, and FUN_00308a50 has u64-returning local declarations in btlFormation.c and
  btlCamera.c.

## btlActionUpdateStateSkill: truthful widths (ruling) and the alias round

- Ruling: truthful conversions land even when the NONMATCHING draft's aligner count rises (the MATCH must be reached with the true
  types). `s16 skillId` (retail: lh into $s7, unnarrowed to s16 parameters, andi for u16 ones), the u16 parameters of
  func_002e35d0/func_002e3de0. Skill's count went 562 -> 713 from colouring alone; nd and object size moved toward retail.
- Retail-shaped fixes that also scored: an s32 animMode set to 2 in both arms (retail: addiu in each arm, andi at the u16 use;
  `u16 mode2` and `s32 mode2` were both worse), conditionals stored once for two delays, a bounded declaration descent (-2).
- Creators defined `void` whose callers use the packet in $v0 (btlFormationCreateMove/Step/TurnPacket,
  btlSoundCreateUnitFlagClear/SetPacket, func_002e35d0, func_002e3de0) return it now and stay MATCH; their prototypes are in the
  owner headers.
- Cross-unit split, commented in btlAction.c: btlUnit002843e0 (callers pass the pose with lhu; the definition takes s16) and
  btlTargetGetUnitIndex (btlCamera's func_002acf90 needs the wider return view; the u16 prototype is out of btlTarget.h).
- Lesson: a prototype added to a shared header has to be verified in every includer (btlTarget.h broke btlCamera.c).
  battle.h pulls btlFormation.h and btlUnit.h into nearly every unit: changes there get a full verify.

## btlActionUpdateStateSkill: 713 -> 474 by reading retail's homes (F.8/F.10)

- Retail's stack accesses name the variables: `sw`/`sh` homes are declared locals that were spilled (one home per variable),
  `sq` slots are temporaries. A single-definition local assigned from an expression is not a vreg (the temporary stands in), so a
  value retail keeps in an `sq` slot must be written as one definition.
- isMagic: `(unk_1a & 0x10) != 0 && usesWeapon == 0` as one && (retail: sltu; beqz; xor/sltiu into the same sq slot). The
  assign-then-reassign form made it a declared local with a home and shifted every slot below it (627 -> 474).
- chargeAnimId: one memory-homed s16 (sh/lh 0x3F0), not modelAnim plus a copy; waitFrames is s32 (lw); castFrames (never read) and a
  personaUID = 0 store MWCC already dropped were removed; retail's order for the 35 memory-homed locals (713 -> 627).
- Still open, by retail's homes: effectPacket (0x44c), cameraPacket (0x444) and formPacket (0x43c) are memory-homed in retail but
  register-allocated in ours (reordering them alone measured 640). Two u16 copies of the skill id are homed at 0x250 (colour,
  sound, FUN_002d4cc0, FUN_003082f0 calls) and 0x240 (tint, format name). An s32 copy of skillId sits at 0x260 before the target
  loop, and an s32 copy of targetIndex at 0x230 is written after the increment. Modelling the 0x250 copy alone measured 633.

## K_FldEvent 55 -> 24 and Skill 474 -> 563 (truthful) by reading homes against retail's dataflow

- K_FldEvent (13f5dcdd7): retail's frame lists the caller's initialised block locals (mapPos x2, promptPos) and then, in source order,
  npcDelta (0x280), the expanded func_001c7270's delta (0x270) and swingPos (0x260): the allocation order of inlined functions'
  locals (block scoping alone puts them before mapPos). Two static inline helpers own them (K_FldEvent_IsPcNearSceneModel,
  K_FldEvent_SwingHitLine); the helper keeps its per-arm `near = 0` stores because retail branches to a `b` stub for each arm
  (001C8F5C, 001C8F8C; project ruling). What is left is the second label (attack test) and retail's dead loop re-test.
- Skill: comparing every home's store/load counts with retail (`build/batch/homecmp.py`) found draft dataflow errors, now fixed
  in the source as retail does it:
  - the cut-in and persona branches set hitUID (`$s5`) where the draft set castUID;
  - the first magic arm keeps hitUID = the camera packet's uid (no second hitUID = leadPacket->uid);
  - firstTarget is re-read for the revive camera (draft: hitAction plus a dead targetAction copy);
  - the cut-in packets, the row packet, the step packet and the persona-6 cut-in are their own locals (each has its own retail home).
  The truthful set costs aligner edits (397 -> 563) until the spill choices agree: retail spills waitFrames and personaCutIn,
  ours spills hitUID, guardFlag and leadPacket. `tools/rareduce.py --pcode` gives the vreg numbers (zero-initialised locals map in
  source order) and each node's score/degree; waitFrames sits on the spill boundary (score 6 / degree 208).

## Skill 563 -> 326: values retail keeps apart, conditionals, fixed-order descents

- `anim` was four retail values: the func_002e33f0 cut-in voice (`$s1`, masked for func_002e35d0), the func_002f9690 blend count (a `$v1`
  temporary set to 6 in both arms), the weapon swing anim, and the homed 0x18/0x19 charge anim (0x200). The single draft local let the
  enemy blend count reach func_002e35d0 (a real draft bug).
- guardFlag is one `||` value (retail: addiu 1; sq; bne; sltu/xori; sq into one temporary slot).
- Pooled floats fGpffff8088/fGpffff839c are the literals 0.4f/0.8f (merged float-literal pool).
- Re-measuring the if/else single-store pairs on the new body: hitAction and the first weaponFlag model packet as conditionals
  (409 -> 326). Earlier the same scan found only the two delays; the local set decides which pairs matter.
- `build/batch/dsearch.py --fixed NAMES` keeps retail's homed declaration order and moves only the register locals; unconstrained
  descents land 70-90 edits higher.
- Still open: retail homes waitFrames, personaCutIn and pre-loop copies (an s32 narrowed copy of skillId for func_002bdbd0, u16
  copies for the colour/tint calls, an s32 copy of targetIndex); ours homes hitUID, cutInVoice, leadPacket. Retail passes skillId raw
  to both s16-parameter callees (FUN_002d6370, func_002f8fd0), so skillId stays s16.

## lane_batch (44 unowned functions): first pass over the C-bodied near-misses

- bcm_main FUN_00202830 -> MATCH (de4128cbc): func_003083f0 was declared locally as (u32, u16) with the datUnit pointer cast to u32 at three
  calls; the conversion node evaluated the first argument before the row address. (DatUnit*, u16) loads them in retail's order.
- itfMesManager FUN_003a5ea0 -> MATCH (2c0a7b59a): the value is written through objects[slot] after the store (forwarded); writing
  through allocations[slot] forced a reload (the arrays may alias) and renumbered the saved registers.
- mdlEffect FUN_003505d0 11 -> 9 edits (9d946fbe9): the corner loop's comma increment (wrong order) became a body increment.
- Recorded floors (project rulings): g_data_2 00177c10/c50/ca0 (2 edits each; retail indexes pcId - 2 from the folded gPcs + 2 * stride +
  0x110; only a single-use partyIndex local reproduces it, ruled a steering temporary; accessors measure 4). FUN_0017ad90 needs
  gGlobalWork's real layout around 0x8367a4 (retail clears dates[i - 1]). Queued as data-ownership work (project). Starting point:
  0x836200 is gGlobalWork (DatGlobal); g_data.c/g_data_2.c also reach it through an untyped `u8 DAT_00836200[]` with casts to
  DatUnitStatusView, struct CodeWork and raw byte offsets (second views). FUN_0017ad90 (0x0017ad90) loops i over 0..0xff reading the
  byte at gGlobalWork + 0x5a7 + 4*i (`lbu 0x5A7(base + i*4)`, base 0x836200 in a0), and on the first zero byte with i != 0 stores
  `sb $zero` at 0x8367a3 + 4*i (folded symbol: the same byte of entry i - 1), then returns. So 4-byte records whose last byte is the
  "used" flag start at 0x8367a4 (DatUnitStatusView models them as DatSocialLinkDate dates[256] at +0x5a7 with `month` first, which is
  one byte off). Our DatGlobal puts CalendarWork (0xc bytes: s16, s8, u32, s16, s8) at 0x83679c and unkData3[0x400] at 0x8367a8, so
  either CalendarWork is 8 bytes (daysSinceApr5/time/skipToTarget) with the records starting at 0x8367a4, or the record array overlaps
  the skip-target fields; check the other users of 0x8367a4..0x836ba4 before changing either type. func_0016dfb0 (cross-declaration narrowing),
  mdlEffectUpdateShakeFrame (retail's shared idx*4 offset), FUN_00352f70 (zero/one creation order), mdlEffectUpdateParticleTrail
  (register numbering) keep their previous owners' residual notes.
- Not started: the 22 asm-only functions (g_data 00177db0, k_field 001b9480, btlFormation 002b7c50, k_encount 001d7d40, br_root 001f2300,
  bpo_main 00252340, itfMesManager 003ab320/003abb10, bcm_main 00206740/002057c0/00207340/00204000, mt_sceneFunc 003be2a0/003bd280,
  btlFormation 002b71e0/002ba3a0/002ba0f0, bpc_main 002441b0, bpe_main 00249c10, br_root 001f13b0/001f2080, K_FldShadow_CreateRenderTexTask).

## lane_batch asm-only, biggest first: where the two largest stand

- g_data FUN_00177db0 (4,736 B, the save-image writer): the asmified draft (git aac0a38e0~1:src/Main/g_data_2.c) writes ~40 chunks
  (id, size, data) out of gGlobalWork plus ten 0x364-byte party records (gPcs[2..]) and a byte checksum, but through raw offsets
  into `DAT_00836212 + N` and byte-cursor macros. An honest version needs the typed gGlobalWork layout first (the queued
  data-ownership work, see the 0x8367a4 finding above); deferred until then.
- k_field func_001b9480 (3,920 B, the field root task update, a 15-state machine): the last C draft (git 5e9665e89~1:src/Kosaka/Field/
  k_field.c, ~61% by its notes) reads FldRootWork through ROOT_U32/ROOT_U16(work, offset) and sField through FIELD_U32(address).
  A mechanical typed conversion is in build/batch/k9480_t1.c (state/unk_04/archiveId/unk_24/unk_28/unk_2c/sceneResource/
  transitionTask/loadRequest/calendarTask/spawnTask/majorId/minorId/unk_18/unk_1a; sField at 0x869f60: cameraCtlTask 0x04,
  eventTask 0x08, playerPadTask 0x0c, mapObjectsEnabled 0x14, mapTask 0x18, unk_1c, unk_20, reaperTask 0x24, unk_28,
  footstepOwner 0x2c, fieldBuffer 0x1048; 0x8717f0 gFldUnitsPc[0].mdl; 0x8717f4 is gFldUnitsPc[0]'s next word, still to name;
  DAT_007ce24c and 0x7cc2a0 are other globals). Next: replace the draft's FUN_ callees by their current names and owner prototypes
  (many were renamed since), retype the FldRootWork u32 task slots as KwlnTask*, then compile under NON_MATCHING and measure.

## Gates

At `dbe48749a` (a work branch: K_FldEvent 56, merged with p3fes-complete `7e37c857c`): full verify 10,051 MATCH, 0 status differences
against merged429; plausibility/callcast/unions 0, names and name_dupes clean, protos lint 346, reloc 0, literals 0 mismatches
(3,244 distinct), defuse 0, both checksums OK, 9,176 functions from C, 26 demotions.

Earlier: `ce9c94a3f` 10,042 MATCH (0 differences against merged427); `b87c00f6d` (skill-table prep) 10,038; `4d41b6b65` 10,026.
