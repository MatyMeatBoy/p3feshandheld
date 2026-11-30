# Camp recoveries 1

## Camp New Item and result-work corrections

| Retail address | Source | Result |
| --- | --- | --- |
| `0014c5c0` | `src/Camp/_h_camp_comu.c` | `c665e6e3a`: **10,072 produced MATCH bytes**, 10,080-byte padded window. Linked from C after `a4c61c289` / `82395569b` register the selected consumable ID and cite its retail accesses. |
| `001f1240` | `src/Main/Battle/Result/br_root.c` | `979568de0`: retained **368 MATCH bytes** using signed `BrRootWork` EXP fields and the canonical calculation signature. |
| `00201ef0` | `src/Main/Battle/Cmd/bcm_main.c` | `964c7330e`: retained **280 MATCH bytes** using `BcmWork` flags. |
| `001f1c90` | `src/Main/Battle/Result/br_root.c` | `979568de0`: guarded typed NONMATCHING, nd 4 / 348 B. The old claimed 348 B used an overlapping work view and an artificial flag temporary; the later stale-pragma removal also broke the match. |
| `003c7610` | `src/nmCmdList.c`, `include/nmMesWindow.h`, `include/nmSequence.h` | `06a807fed` makes the real latch field signed, then `22dc6a3d9` makes the returned, already-sign-extended value `s32`. Each independently preserves all 14,047 statuses, sizes and diffs. |

### Measured levers and residuals

- New Item: direct destination subscript plus source member array reproduces the archive slot copy; a real shared origin and depth in the callback block defer the signed cutoff conversion. Keep distinct counters for assembling social entries and walking flags. `u16 effectFlags` accounts for the two consecutive masks. Read the virtual repeat direction only when the physical direction was absent; the real short-circuit fallback reproduces the item/equipment arms. The closing draw walk has its own counter. The Persona arm checks a signed slot, preserves a separate successful-application result, and forms a named, typed entry-array base before taking the selected stock field's address. All 31 arm lengths and all words now agree. Scratch starting at `build/batch-newitem-combo.log`; final proof `build/batch-camp-land.json` (only this row changed).
- Result packet `001f1c90`: a signed `BrRootWork.expRewardPercent` is evidenced by the compare and float conversion in the two users. The truthful `params[0] |= 1` emits a stack load where retail uses move-zero at `001f1cd4`; other instructions agree with two scoped optimization settings. Direct assignment drops the OR; staging one flag value across both stores moves its zero into the first store's setup and the second delay/branch schedule. Scoped optimizer sweep did not close this single instruction (`build/batch-br-repair.log`, `build/batch-br-opts.log`).
- Message animation flag `003c7610`: widening the return while keeping the old byte local introduced an extra sign-extending pair; widening just the local instead generated `lbu` because the field was unsigned. The field's signed `lb` at `003c7634`, the `-1` fallback of the latch's producer, and Camp's full-width tests at `0014e4b0` and `0014ffbc` establish the canonical shape.

### Full gates

`build/batch-batch-width*` at source tip `22dc6a3d9` on the integration baseline: 14,047 rows, 9,885 MATCH (7,696 first-party), 4,159 NONMATCHING, 2 STUB, only existing CRI `00780a20` SIZE_MISMATCH. No compile errors or other regressions. Plausibility, callcast and union gates clean; 37,563 resolved call relocations with zero wrong targets; 3,001 distinct literals and zero differences; def-use 0, names clean, protos_lint 419 baseline calls. Configure + ninja retains both retail SHA-1 values (explicit checksum output in `build/batch-link2-build.log`); 247 eligible units, 9,010 C-linked functions, 26 existing demotions. Batch net for the first batch relative to the last tree where the old result-packet body claimed MATCH: **+9,724 produced MATCH bytes**.

## Camp Persona status carousel

| Retail address | Source | Result |
| --- | --- | --- |
| `001311d0` | `src/Camp/_h_camp_status.c` | `67448515b`: **8,108 produced MATCH bytes**, within an 8,112-byte window. Linked from C. `8ed01e138` types the 0x6c work block, 0x44 transition records and destructor without moving 983 Camp/Fcl rows; `f6218445c` supplies the first complete typed draft, which was 8,152 B, nd 4,806. |
| `0016c910` | `src/Main/g_data.c`, `include/Main/g_data.h` | `1450330e4`: retains **16 MATCH bytes** with an `s32` rather than `s16` result. Retail loads a signed halfword; the only direct caller, `00132d64`, tests full `v0` at `00132d6c`. No direct jump or aligned address reference found. Full verifier status-identical before the subsequent Camp recovery. |

Typed snapshot pairs use separate real origins for label/icon transitions and the later subpage/title/restore phases. Block-scoped draw walk counters and two scoped optimizer settings preserve the allocation. Use the loaded button mask at both shoulder-button endpoint decisions (retail rechecks at `001324f0`/`00132580`), and choose the archived message outcome with the correct case order. The final three differing words were the store to `personaCount` and its word-to-halfword conversion appearing in reverse order: a reload of the stored authoritative count before clamping the cursor finished the match (`build/batch-persona-count.log`, `build/batch-persona-match.json`).

Full gates (`build/batch-batch-persona-closed*`, tipped at `67448515b` on): 14,047 rows, 9,897 MATCH (7,708 first-party), 4,147 NONMATCHING, 2 STUB and one existing CRI size mismatch. The only status change versus is `001311d0`. Plausibility/callcasts/unions and name checks pass; 37,938 resolved calls with no wrong targets; 3,008 distinct literals with no differences; def-use 0, protos_lint 418. Both image SHA-1 lines OK; 247 eligible units, 9,022 C-linked functions and 26 existing demotions. Cumulative net through this batch versus the old result-packet MATCH claim: **+17,832 produced MATCH bytes**.

## Camp calendar renderer

| Retail address | Source | Result |
| --- | --- | --- |
| `001599f0` | `src/Camp/_h_camp_system.c` | `988520c30`: **6,456 produced MATCH bytes** (6,464-byte padded window), linked from C. First complete typed draft `9fdc5695b`: nd 1,675 with 35 register-normalized shape edits and all 97 direct calls in retail order. |
| `0017ae30`, `0017adf0`, `0014f680` | `include/Main/g_data.h`, `src/Main/g_data_2.c`, Camp | `2635ea3df`: typed the saved four-byte date records, reset and availability reader. All 14,047 status/nd/size tuples unchanged. |
| `0016c2f0` | `include/Main/g_data.h`, `src/Main/g_data.c` | `a1c538f02`: typed the existing table of pointers to 35 fixed-width `DatCalendarEventName` strings. Owner remains a 380-byte MATCH, all 14,047 tuples unchanged; named table registered with provenance. |

The closing pass restores the real mode-0 sprite parent for its other modes (whose draw APIs ignore the uninitialized parent, as retail passes inherited `$s5`); event-loop base loading and separate phase counters; one-based month table pointers; and the single-digit month coordinates before its remainder. The last two words were the indexed year-character address: the meaningful `const char* cell = &text[i]` feeds the digit tests while MWCC CSE shares one byte load (`build/batch-cal-chars-a.log`). The final body measures nd 435 with neither scoped setting, nd 71 with invariant hoisting only, and zero with scoped invariants and lifetimes on (`build/batch-cal-scope-final.log`). The `Go out w/` prefix is read from `0x005d7de8` via the retail pointer at `0x007cb574`; the format is `%s`, and the year literals are `2010` and `2009`.

Full gates on green plus `988520c30` (`build/batch-batch-cal-closed*`): 14,047 rows, 9,907 MATCH (7,718 first-party), 4,137 NONMATCHING, 2 STUB and one existing CRI size mismatch. Plausibility/callcasts/unions and names clean; 38,398 resolved calls, zero wrong; 3,026 literals with zero differences; def-use 0; protos_lint 417. Both retail checksums OK; 247 eligible units, 9,032 C-linked functions, 26 existing demotions. Cumulative net through this batch versus the old result-packet MATCH claim: **+24,288 produced MATCH bytes**.

## Camp equipment and party status tasks

| Retail address | Source | Result |
| --- | --- | --- |
| `0012c430` | `src/Camp/_h_camp_status.c` | `2a3d4cd06`: **6,124 produced MATCH bytes** (6,128-byte padded window), linked from C. All 13 retail states recovered, with typed per-phase coordinate snapshots, release/repeat handling and proportional HP/SP updates. No new optimizer settings. |
| `00131090` | `src/Camp/_h_camp_status.c` | `d9a2ed7a8`: accept the actual `u16*` slot list and `u16` PC ID. Sole retail caller `0012ce34` uses `lhu` at `0012ce24` and the finder sign-extends internally for DAT calls. Owner stays a 308-byte MATCH; all 14,047 verification tuples unchanged. |
| `0012dc20`, `0012dcf0`, `0012ddc0`, `00130e40`, `00130f20` | `include/Camp/_h_camp_status.h`, `src/Camp/{h_camp,_h_camp_status}.c` | `4ccb0a1bb`: merge the two preexisting equipment work views into `CampEquipDrawWork` and use the actual banner `CampMenuDrawItem`. All 14,047 verification tuples unchanged. |
| `00164920` | `src/Camp/_h_camp_fr_status.c` | `21c01ffaa`: honest guarded NONMATCHING, nd 42/8,324 B (was 5,206/8,224 B). Retail `0x260` frame, exact size/all 137 direct calls, 18 instruction edits left across four coordinate load/store sequences plus case-13 register allocation. `c47a33267` canonically declares the existing `00177c10` void slot-marker ABI without changing any verification tuple. |

Full gates on green plus `2a3d4cd06` (`build/batch-batch-equip-closed*`): 14,047 rows, 9,908 MATCH (7,719 first-party), 4,136 NONMATCHING, two STUB and one existing CRI size mismatch. Plausibility/callcasts/unions and names pass; 38,496 resolved calls, zero wrong; 3,028 literals with no differences; def-use 0; protos_lint 417. Both retail checksums OK; 247 eligible units, 9,033 C-linked functions, 26 existing demotions. Cumulative net versus the old result-packet MATCH claim: **+30,412 produced MATCH bytes**.

## Camp equipment detail renderer draft

- `0012f6d0` (`5137c38ae`, `src/Camp/_h_camp_status.c`): complete typed guarded draft on the unified `CampEquipDrawWork`. All 89 retail direct calls match in order (`build/batch-equip-detail-calls.log`); **NONMATCHING nd 2,946/5,984 B** vs 5,988 B produced retail (6,000-byte padded window). The outline agrees in all arms; selected-category call argument lifetimes and the stat comparison loop stack spills remain. The shape probe reports 104 edits with scoped invariants versus 120 without. No new C-linked or MATCH bytes.
- `003c7e20` (`1e0176123`): normalize the item message wrapper's last four word parameters to `u32`, move its sole prototype to the narrow `include/nmMesWindow.h`, and remove Camp/Fcl copies. The owner still matches. Keeping those parameters `s32` moved the final item-ID load in `001406d0` and `00140e30` (nd 29 each); canonical `u32` preserves all 14,047 verify tuples.
- Full gates (`build/batch-batch-detail-draft*`): the only changed verifier tuple vs the closed equipment batch is `0012f6d0`. 9,908 MATCH (7,719 first-party), 4,136 NONMATCHING, two STUB and the existing CRI size mismatch. Plausibility/callcasts/unions and names pass; 38,496 resolved relocations, zero wrong, 3,028 exact literals; def-use 0, protos_lint 417. Both retail checksums OK, 247 eligible/9,033 C-linked/26 existing demotions.

## Camp party status task closure

- `00164920` (`332a28a36`, `src/Camp/_h_camp_fr_status.c`): **8,324 produced MATCH bytes** (8,336-byte padded window), linked from C. Status-identical prep `e044498e4` removed the duplicate `CampSkillRecord` view: both lists are allocated by the GS transition producer and use its canonical `GsTransition` layout. Copying the real `endPos` aggregate at the four snapshot sites leaves nd 6; a dedicated case-13 settle flag scoped after its row declaration closes the register swap. Scoped invariant hoisting still moves nd 6,388/8,276 B to zero (`build/batch-skill-finish.log`).
- Literal audit caught the previous guarded draft’s wrong strings. Retail loads two AGS and one ordinary `camp/chara/*i_camp_hum_blue_*.tmx` path patterns at `0x005dbda0`, `0x005dbdd0`, `0x005dbe00` and the parser diagnostic source string `_h_camp_fr_status.c` at `0x005dbe30`. The `.pak` paths in the separate archive creator remain unchanged.
- Full gates (`build/batch-batch-skill-closed*`): 14,047 rows, 9,909 MATCH (7,720 first-party), 4,135 NONMATCHING, two STUB, one known CRI size mismatch. Plausibility/callcasts/unions and names pass; 38,633 resolved calls, zero wrong, 3,033 exact literals; def-use 0, protos_lint 417. Both retail checksums OK, 247 eligible/9,034 C-linked/26 existing demotions. Cumulative net versus the old result-packet MATCH claim: **+38,736 produced MATCH bytes**.

## Additional equipment and title typing

- `0012e3b0` (`e2bcd8c8d`, `src/Camp/_h_camp_status.c`): restore the equipment category renderer on `CampEquipDrawWork` and `CampMenuDrawItem`. The typed four-entry name cache, highlighted rows, digit positions, effect-help text and footer reproduce all 79 direct calls in retail order (`build/batch-equip-main-calls.log`). Guarded **NONMATCHING nd 3,622/4,892 B** vs 4,896 B retail; 52 case-aligned mnemonic edits, predominantly text-alpha argument evaluation. No new pragmas or MATCH bytes.
- `00268e20` and title quad consumers (`7d5822e90`, `src/Main/Battle/Panel/op_title.c`): use the actual `RwSky2DVertex[4]` type for each 0x100-byte quad and drop render call casts. All 14,047 verification tuples unchanged. A typed `00267430` draft remains scratch-only: it moved some retired raw fields onto `OpTitleWork`/`BpTexFrameData` but still has more than 3,000 differing bytes and needs more timer-branch work.
- Full gates (`build/batch-batch-main-draft*`) reproduce the party-status closure counts, 38,633 resolved calls, 3,033 exact literals, protos 417, both retail checksums and 26 existing demotions unchanged. The only verifier tuple delta since then is the guarded `0012e3b0` body.

## Camp paged cursor closure

- `0011abd0` (`d320a5aae`, `src/Camp/h_camp.c`, `include/Camp/h_camp.h`): **1,240 produced MATCH bytes** (1,248-byte padded window), linked from C. Correct the previous draft’s accidental `u16`-to-pointer casts, reverse the misleading `entryCount`/`pageSize` names, and preserve the ordinary repeat versus wrap trigger checks. Declaring the selected row before the first visible row while loading the first visible row first aligns the two live registers. The right shoulder boundary checks the next page by adding two page lengths in sequence. No optimizer pragma retained (`build/batch-cursor-final.log`).
- Full gates (`build/batch-batch-cursor-closed*`): only `0011abd0` changes versus the prior batch. 14,047 rows, 9,910 MATCH (7,721 first-party), 4,134 NONMATCHING, two STUB, one existing CRI size mismatch. Plausibility/callcasts/unions and names pass; 38,646 resolved calls, zero wrong, 3,033 exact literals; def-use 0, protos_lint 417. Both retail checksums OK, 247 eligible/9,035 C-linked/26 existing demotions. Cumulative net **+39,976 produced MATCH bytes**.

## Camp persona row draft

- `001344b0`/`00133e10` (`7d92d435a`): the atlas pointer array is typed consistently with `CampStatusPersonaDrawWork.resources`, passed at all nine live settle calls. Full verification preserves all 14,047 tuples.
- `00133e10` (`23f8c9c56`, `src/Camp/_h_camp_persona.c`): moving banner, persona name and level rows, current marker and footer. All 29 retail direct calls agree (`build/batch-persona-rows-calls.log`). Guarded **NONMATCHING nd 30/1,688 B**, exact size. Forming the typed hero-list slot pointer first removes the folded index displacement; the text call’s opacity load/subtract still appears after the coordinate conversions instead of before them.
- Full gates (`build/batch-batch-persona-rows*`) preserve the cursor closure counts, both hashes and 26 existing demotions. Only the `00133e10` draft tuple changes. No new MATCH bytes.
