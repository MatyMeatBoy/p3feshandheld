# Data phase notes

State at the notes (tip of a work branch, merged with p3fes-complete e1d4de902, every gate green): the share holds **241
`DAT_`/`D_` placeholder addresses (1,004 references) and 30 `s_`/`PTR_` spellings, from 935 addresses and 3,197 references at
the start of the phase**. 81 of the remaining addresses are single-unit rodata tables (below), the rest are small-data and bss
globals.

## Tools and how to run them

* `python tools/rename_data.py PLAN.json --commit "..."` names an address (every spelling, registry line, name_sources
  line, per-unit check). `tools/dead_decls.py FILE.c --apply` drops declarations a unit never uses (s_/PTR_ included).
  `tools/lit_accept.py FILE.c` and `tools/float_inline.py FILE.c --apply` turn strings and pooled floats into literals.
* `python tools/data_define.py PLAN.json FILE.c --commit "..."` defines a table as `static const T name[N] = {...}` where its
  one unit reads it, initialised from retail's bytes (scalar types, `RwV3d`, `cols` for two columns; a word that looks like
  an address is refused). The checks are lit_accept's: rows, `link_report --explain`, literal and reloc audits; a failed file is
  restored. `const` can make mwcc fold a struct copy (k_unit's two vectors needed plain `static`: measured).
* `python tools/data_base_map.py LO HI --big BASE --region NAME:ADDR:SIZE` says how retail reaches a range (own base or
  an object's start plus a member offset): docs/notes/gglobalwork-one-object-or-several.md.

## The finding with the most left in it: template copy loops are local initializers

A `do { first = source[0]; second = source[1]; source += 2; ... } while (count > 0);` that copies a `DAT_` table into a
local is mwcc's code for a **local aggregate initializer**: the table is the compiler's template, not a global. The honest
form is `T local[N] = { ... };` declared where the copy stood. Rules measured on Fcl:

* the copy order is the *declaration* order, and a call that precedes the first copy in retail is the initializer of an
  earlier local (`s32 mode = *(s32*)FUN_003c5460;` first);
* the array is declared with the size the copy covers (`shadows[5]`, `durations[10]`, `group4Storage[6]`, not a rounded-up
  size: mwcc copies the whole declared size and zero-fills the tail);
* stack offsets follow the declaration order, so a local that retail keeps at the top of the frame is declared first
  (here `group6Storage[6]` after `group4Storage[6]` placed it right).

Done (MATCH kept): FUN_003eee80 (ten templates), FUN_003ee920, FUN_0040eb50, FUN_0040ebc0, FUN_003f7730. Left:

* `fclCombine.c` FUN_003d3760 / FUN_003d38b0 (and the declarations in fclMisc.c / fclBankManager.c): `DAT_006a4830` is the
  7-pair template of a `FusionTemplate` local, two of them in one `stack` aggregate;
* `fclMisc.c` FUN_003c9570: `DAT_006a3f70` (`{400,4,200,2,500,6}`) and `DAT_006a3f88` (three ints) initialise
  `FclMisc9570Layout`, whose `specialValues` is a raw/vec union: type it first.

## Tables left as `static const` candidates (type and evidence)

Single-unit rodata, readers in one translation unit (`tools/data_define.py` fits scalar ones once the element count is known
from the reader's loop or a sentinel). The report with every candidate is `build/batch_tables_report.txt` (regenerate with
`python build/batch/d_census.py && python build/batch/d_census2.py && python build/batch/d_tables.py`).

| table | type and evidence |
|---|---|
| g_data `D_005DE040/880/8E0`, `D_005DC1B4` family | pointer tables of message strings read by `func_001715f0` (`((const char**)D_005DE8E0)[id]`); the elements are string pointers, so they need symbol initialisers (not data_define) |
| baus_main `D_006850C0..D_0068CDE0` (8) | `SflRewardEquipmentRow` / `PaymentRow` / `StatRow` / `ConditionRow`, one per scenario, returned by `func_00209c40..d00` to other units; the payment option is a tagged union (kind selects money or item) |
| sfl_data `D_0068D140..0068E020` (10) | `SflCardRank`, `SflCardRange`, `SflRewardRow`, `SflBlankRanges`, `SflSpanWeights`, `SflActionRow`, `SflShuffleRates`, `SflShuffleSpeed`: typed rows returned by getters; row counts from the consumers |
| Fcl `FclShopEntry` `006ac9d0`, `FclShopIdRange` `006acca0`, `FclCombineRule` `006a5410`, `FclCombineArcanaPairs` `006a56b9/58e9/5ad9`, `FclShopLoadSchedule` `006a6a90` | struct tables of the shop and fusion code, counts from the readers' loops |
| `D_006A48F0` | `s16 [rows][19]` fusion skill weights, rows indexed by `gPersonaTable[].unk_0a` (count unknown) |
| k_vpad `D_00683E10`, `D_00684120`, `D_00684220`, k_fldPosEdit `D_00684330` | `sdkLboxAddDescriptors` tables of 0x20-byte rows (labels as string pointers: "CAMERA", "RESID", ...) |

## Globals left (small data and bss)

By file, with the reading functions: k_vpad (field editor statics), k_event (`D_007CE210/238/23C/27C/288`: the object-script
pair at `7ce238`/`7ce23c` is size/memory like the registered `gFldScrSize`/`gFldScrMemory`, set outside the recovered code),
k_clump (`D_007CC1E4..204` are named; `D_007CC208` is read as f32 but holds an RGBA word), fclShopMisc (`D_007CE698/69C/6A0`
sprite pack and cdvd handles), datCalc (`D_007CE410`, the enemy record table pointer), g_data (`D_0083AA98`, the 0..99 value
`func_0017d7b0` / `func_0017d7c0` get and set; `D_007CDFB8`, `D_007CDFD0` and `D_007CDFE0`, the table-directory pointers with no
named reader), sfl_* statics. Each is one object whose role needs a reader to be understood; none is a
fragment of a larger object that I found.

## Open items for other batches

* `DAT_007ce428` in `br_friend.c` / `br_data.c` (yajima-handlers): switch to `gDatPersonaLearnTable` (datPersonaTypes.h).
* `fclMisc.c` `DAT_0095be80[1]` versus `fclMiscMessageHandle` (an earlier batch): an array of two `FclAssistHandle` in retail, typed
  differently by nmCmdList.c; routing a single type for 0x95be80 needs the prototype owner.
* The social-link block: `FUN_0016ddd0`, `FUN_001729d0`, `func_0017ac60`, `FUN_0017b660` stay demoted with their analysis
  (docs/notes/gglobalwork-one-object-or-several.md); a pointer-valued source form that is plausible on its own would match them.

## Numbers (since the start of the data phase)

935 -> 241 DAT_/D_ addresses in the share; about 60 objects named by evidence, 9 table pointers typed, one social-link model, one
persona-table model, 4 honest demotions (-992 B); about 700 dead declarations dropped, about 130 strings and several float groups
turned into literals, 20 vectors and 7 tables defined as `static const`, 14 local-initializer templates folded into their
functions (five of them in the last batch).
