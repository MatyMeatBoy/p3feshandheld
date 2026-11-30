# The naming campaign (placeholder functions -> real names, evidence only)

Placeholder share of the first-party rows (`FUN_xxxxxxxx` / `func_xxxxxxxx` in the verifier report):
5,296 of 8,183 (64.7%) at the start, 4,897 (59.8%) at the end: 399 functions named. Every rename is name-only
and status-identical (full verify: 14,047 rows, 10,314 MATCH, no row moved); the batch's tools are
`tools/rename.py`, `tools/rename_tasks.py` and `tools/fnrange.py` (see docs/naming.md, "Giving placeholders names").

## Per class

| evidence | names | what the evidence is |
|---|---:|---|
| kwlnTaskCreate task-name strings | 231 | the task name in the binary (a literal, or a `D_` string read from image.bin) plus the argument position (update, destroy) and the creator that makes exactly one task; a callback used by two tasks is not named |
| battle AI condition table (`{fn, name, flag}` at 0x006971bc) | 44 | the retail table names each condition callback; the function word precedes its name |
| battle AI target-selector table (`{fn, name}` at 0x006975e0) | 28 | the script-visible name of each selector, named after the existing `btlAICommandPick...` siblings |
| camera state table (`{init, update, unk, unk, name}` at 0x00693a04) | 44 | the retail state name; init/update roles from BtlCameraStateEntry's call sites |
| P4 twins (`p4-twin`) | 23 | one-to-one byte twin, the P4 name shares a word with the P3 module, the P3 body agrees with the P4 body |
| P4 siblings (`inferred: P4 sibling <name> (similarity N), <why>`) | 14 | `tools/p4_siblings.py`-style opcode-skeleton similarity >= 0.9, a unique best match, a shared word with the module, the bodies do the same job (shared named callees or the same call position in an already-named twin) |
| field accessors and one stub | 10 | `return gBtl->camera.state;`, a setter of one field, `return gComuTable.giftThresholds;`; the K_Clump metrics stub whose caller picks it when no "metrics draw" task exists |

## Corrections the tables forced (existing names that were wrong)

- `btlCond_FRHP` (002c25e0) is `btlCond_FRHANSYA_ST`; the real FRHP is 002c1440. The name came from a
  many-to-one Persona 4 twin pair (14 P4 `btlCond_FR*` functions have the same reloc-masked bytes).
- `btlAct_SKILL_EXEC_ONE`, `btlAct_TARGET`, `btlAct_WIN_P` sat on the init callbacks of SKILL_EXEC_REC, FREE and
  CONDITION (the previous record's name); they are `btlCameraInitStateSkillExecRec`, `...Free`, `...Condition`.
- Lesson: a twin pair is evidence only when it is one-to-one, and a retail table beats a twin name.

## Method notes that matter for the next naming pass

- A name table in retail pairs a function with its name in a fixed record layout; find the layout with the
  generic scan (records of a string pointer and a code pointer, six in a row) and confirm the pairing with
  names that already exist and with the bodies. The condition table is `{fn, name, flag}`: the function belongs
  to the name *after* it in the stream, and my first decode was off by one.
- A rename that joins two spellings of one address can expose a prototype conflict (two declarations with other
  types). `tools/rename.py` checks the units and the defuse gate stops it; the conflicts found were K_Clump's
  `(void)` against `(s32)`, `func_001a7020` against `FUN_001a7020`, and btlVoice's K&R `u64` extern.
- The script command mnemonics (`btlScrCmd_*`) are not in the image and have no Persona 4 names: not named.

## Left, with the reason

- Blocked by prototype joins (an earlier batch): h_perefect2.c's task names (`h_camp.c:122` declares
  `u32 h_perefect2CreateCampSprSetupFileTask(KwlnTask*, u32)` against the header's `KwlnTask*`, and
  `_h_camp_system.c:3306` stores it in a `u32`); btlTarget.c 002d5550 `btlGetEncountId` (u16 against btlEfficacy's
  u32: nd 174 in 002daa20); mdlEffect.c 00348110 `mdlEffectApplyShakeEnvelope` and 0034cc00
  `mdlEffectCommitTreeFrame` (registered names whose local declarations differ).
- Referenced from yajima-handlers's files (h_cutin, mt_evtMisc, h_snd, h_dbprt, frTagTable, datCalendar): about ten task
  names (`h_permixefcUpdatePerEfcMixraidDrawTask`, `K_Field_CreateRootTask`, `K_Fldrc_CreateEverydayScriptTask`,
  `comuTimerCreateProcessTask`, `h_campPersonaCreateDispCtlFreeTask`, `btlAICommandPickAi`, ...). Re-run
  `python tools/rename_tasks.py` and `tools/rename.py` after the batch joins the data phase.
- `mdlEffectUpdateModelChildTransforms` (0034cc00) and `mdlEffectDrawModelChildren` (0034cf30) are P4 names for
  addresses the registry already names differently (`mdlEffectCommitTreeFrame`, `mdlEffectFlushTreeFrame`): a naming
  decision, not a mechanical one.
- About 4,900 placeholders have no evidence beyond their own behaviour; those are not named.
