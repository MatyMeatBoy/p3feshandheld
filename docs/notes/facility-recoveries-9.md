# Facility recoveries 9

The facility builds as one unit, `src/Event/Fcl/fclFacility.c`. At the
first merge its 702 functions had 608 MATCH and 94 NONMATCHING (89
assembly-only, five drafts). Batch 1 recovers four assembly-only functions:
**612 MATCH / 90 NONMATCHING** in `tools/verify.py`, with no other facility
status changes. Batch 2 adds five more: **617 MATCH / 85 NONMATCHING**
and no other facility status changes. Batch 3 adds the two formatter twins:
**619 MATCH / 83 NONMATCHING**. Batch 4 adds the two fusion checks:
**621 MATCH / 81 NONMATCHING**. Batch 5 adds the ingredient-checking
twin: **622 MATCH / 80 NONMATCHING**. Batch 6 adds the bank state/draw and
shop stock checks: **625 MATCH / 77 NONMATCHING**. Batch 7 adds the bank result controller:
**626 MATCH / 76 NONMATCHING**. Batch 8 adds the candidate list scan
and result callback: **628 MATCH / 74 NONMATCHING**. Batch 9 adds spread setup and two
recipe/fusion paths: **631 MATCH / 71 NONMATCHING**. Batch 10 adds the normal fusion and shop
calendar checks: **633 MATCH / 69 NONMATCHING**. Batch 11 adds the aggregate
shop-stock query: **634 MATCH / 68 NONMATCHING**. Batch 12 restores bank
slot allocation: **635 MATCH / 67 NONMATCHING**. Batch 13 restores the
fusion chance rolls: **636 MATCH / 66 NONMATCHING**. Batch 14 recovers
equipped-item prices: **637 MATCH / 65 NONMATCHING**. Batch 15 restores
fusion result selection and draw: **639 MATCH / 63 NONMATCHING**. Batch 16
adds the single-Persona detail panel: **640 MATCH / 62 NONMATCHING**.
Batch 17 restores polar-triangle drawing: **641 MATCH / 61 NONMATCHING**.
Batch 18 restores the slot-menu draw callback: **642 MATCH / 60 NONMATCHING**.
Batch 19 restores the title ribbon: **643 MATCH / 59 NONMATCHING**.
Batch 20 restores both equipment comparison panels: **645 MATCH / 57 NONMATCHING**.
Batch 21 restores the quantity picker controller: **646 MATCH / 56 NONMATCHING**.
Batch 22 restores the fusion-bank loader: **647 MATCH / 55 NONMATCHING**.
Batch 23 restores the shop loader: **648 MATCH / 54 NONMATCHING**.
Batch 24 restores the catalogue list builder: **649 MATCH / 53 NONMATCHING**.
Batch 25 restores the scheduled-stock list builder: **650 MATCH / 52 NONMATCHING**.
Batch 26 recovers the shop animation dispatcher: **651 MATCH / 51 NONMATCHING**,
with **20,184 instruction bytes** recovered.

## Recoveries

| Address | Included source | Reconstruction |
|---|---|---|
| `003FEB30` | `fclShopMisc.c` | Reuse the inlinable stock ownership scan. Store the current stock in the signed halfword at +0x0e, then test that field to give the retail store/sign-extension order. `003FEE40` shares the typed offer row but keeps its three retail calls. `0c368013c` |
| `003DC700` | `fclCombineList.c` | Read the typed fusion recipe and the trailing ingredient pointers. Load the material's signed 10-bit ID when no selected Persona is present. The level format and both font pairs are from `007CD798` and `007CD7A4`–`007CD7AB`; typed element pointers and scoped propagation keep the retail load and sprite argument order (nd 232 → 0). `8361ce9d0` |
| `003DCC90` | `fclCombineList.c` | Use the same recipe pointer for a fallback result preview, read the two font pairs at `007CD79C`–`007CD7A3`, and stage the sprite-strip index after the depth and byte opacity setup. Scoped propagation: nd 535 → 0. `8361ce9d0` |
| `003CA230` | `fclMisc.c` | Recover the typed archive-loading callback's phase switch and signed fade/slide counters. Stage the two `%x` diagnostic address conversions without moving the package argument; the three strings are from `006A4190`, `006A41B0` and `006A41D0`. Scoped propagation: nd 8 → 0. `e332952d8` |
| `003CA960` | `fclMisc.c` | Select one of two typed Camp preview records, then blend their sliding status panels. Byte-clear the by-value screen origin and mirror its x member in place (the two `mul.s` operand orders now agree). The distinct 30%, 70% and curve constants are checked against `007CAD7C`, `007CADD0`, `007CAE00` and `007CAEE0`. `f630bd779` |
| `003CCC40`, `003CD0B0`, `003CD5A0` | `fclMisc.c` | Share the panel setup, decorations and shop-kind labels. Use the signed label mode, unsigned sprite-set handles and canonical Camp ABI. `003CD0B0` additionally draws the lower-right pair; `003CCC40` selects a different Camp stat drawer. `f630bd779`, `3abb2149f` |
| `003CB1F0` | `fclMisc.c` | Share the panel body and kind labels, and draw the social-link rank/bonus in two modes using the format strings at `007CD700` and `007CD704`. Retail stores the screen pointer at `003CB49C` and `003CB8B4`; `0040EE54` forwards it to `003CB050`, so the glyph callback now takes `void *userData`. The other font functions and callers remain status-identical. `3abb2149f` |
| `00402C80`, `00402800` | `fclShopMisc.c` | Format the active and explicit-window requirement/reward fields with a shared typed name switch. IDs index the two name tables as signed halfwords; the string template at `007CD9D0` is separate from the existing stock format at `007CD900`, and the empty label is `oooooooo` at `006AF3D0`. Scoped propagation (nd 25 → 0 in each) keeps the item category evaluation ahead of the ID load. `00402800` uses a K&R definition with an `s16 slot` after caller-side default promotion at `00403184`–`00403188` and `00403264`–`00403268`; its two previously matched callers stay exact. `b43a1f7c8`, `b70396551` |
| `003D72F0` | `fclCombineMisc.c` | Recover accident probability from the Persona definition byte at `+0x0c`, the signed moon-phase multiplier table at `006A53D0`, and the one `{0, 1000}` override at `007CD788`. The result flags belong to the full `DatPersonaWork` record; forwarding that pointer leaves `003DE470` unchanged. Scoped loop invariants: nd 22 → 0. `4f50f7ef6` |
| `003D84C0` | `fclCombineMisc.c` | Check recipe result flags, retaining the ingredient collection loop from the adjacent `003D8630` twin after its loads and stores are eliminated. `003D5BB0` uses the same typed flag table at `006A5410`; wrapping it around the inline test changes its own bytes, so it retains its retail loop and externally visible return type. Scoped lifetimes: nd 18 → 0. `4f50f7ef6` |
| `003D8630` | `fclCombineMisc.c` | Collect the occupied slot IDs, call the ingredient matcher, and require the signed `spread + 2` minimum before testing the result flags. Retail skips stores for empty slots (`003D867C`). The typed recipe requirements block starts at `+0x04`, with entries at `+0x08`; `003D5A40` remains exact after changing to the recipe pointer, signed threshold and signed count output. Scoped lifetimes: nd 21 → 0. `64ccc5e03` |
| `003D1DF0` | `fclBankManager.c` | Draw the bank overlay from the typed draw record. The three sprite IDs are the copied `{9, 10, 8}` table at `006A4610`. In the backdrop case the two calls share the narrowed signed alpha value. Both existing callers stay exact. `02fa601f6` |
| `003D2200` | `fclBankManager.c` | Recover the bank state machine, forwarding its context to `003C5460`, and scan enabled spreads via `003D8630`. The dialog ID from `003F0830` is compared and forwarded full-width, and `003D3B70` takes the signed spread selector. Both already-matched definitions stay exact. `02fa601f6` |
| `003F2DC0` | `fclShopMisc.c` | Refresh owned count, funds and shop counter availability for an item row. Count equipment across inventory slots, or return the consumable quantity. Typed category and key locals occupy the retail `sp+0x5C` and `sp+0x58`; passing the key as a by-value `DatPairKey` removes the old ABI obstacle. `02fa601f6` |
| `003D4FF0` | `fclCombine.c` | Recover the fusion bank's result-menu state machine from the shop twin `003EDFC0`. Keep the eight distinct diagnostic objects at `007BB6E0`–`007BB797`, plus typed row selection and field visibility. Bank message calls use the established names; Fcl retains its full-width `nmMesWindowCurrentOpenState` result, already sign-extended by retail's `lb` at `003C78B4`. Declaring `s8` instead changed eight existing facility callers. `a4fb5fe93` |
| `003DA570` | `fclCombineList.c` | Search the typed selection array before simulating fusion with a temporary candidate appended to the selected inputs. If that candidate is already selected, clear its preview instead. Scoped propagation: nd 9 → 0. `86304a27a` |
| `003DD800` | `fclCombineList.c` | Build the draw callback record, setting the cursor and eligibility flags from the typed selection and fusion result. Both scans reuse the inlinable checked accessor `003DA3E0`; its standalone bytes, existing caller, and `003DA470` stay exact. Scoped propagation: nd 9 → 0. `86304a27a` |
| `003D32E0` | `fclCombine.c` | Build the named spread list, gate advanced spreads via `003D84C0`, and attach each row's animation node. The labels and index tables are copied from `006A4730`, `007CD760` and `006A4810`. Name the separate one-based spread selection at bank offset `+0x10` and retain the child-node offsets. Both `003DEE80` and `003DF220` still match when accepting the full direction/duration words retail forwards. Scoped propagation: nd 311 → 0. `65e5e5792` |
| `003D6200` | `fclCombineMisc.c` | Scan typed recipes with `003D5A40` and the shared result-flag test. Load up to four bonus skills at `+0x18`; the nested skill-loop scope keeps the outer recipe index and row register allocation (nd 11 → 0 without new pragmas). `65e5e5792` |
| `003D6740` | `fclCombineMisc.c` | Use the recipe override first, then compute the normal three-Persona result from the resultant arcana and input base levels. Stage IDs in the same order as the two input arrays. The Persona definition's `+0x03` base level and typed scratch Persona retain both matched callers. `65e5e5792` |
| `003D64A0` | `fclCombineMisc.c` | Check a recipe override, look up the two-Persona arcana outcome in the typed table at `006A56B9`, and choose the appropriate level-limited result. Keep the two independent zero-result guards. The typed Persona scratch does not change `003D8260`. `85c6e5483` |
| `003F04F0` | `fclShopMisc.c` | Apply weekday/story prerequisites and decode a date interval or day span. `s8` day/kind and `s16` month match the retail extraction at the byte and halfword boundaries without changing the eight-byte availability layout. Use an earlier batch's canonical `datCalendar.h`. Scoped propagation: nd 6 → 0. `85c6e5483` |
| `003F2F70` | `fclShopMisc.c` | Query regular stock, level-gated catalogue rows, timed stock and social-link tiers, stopping at the first matching item. Typed catalogue and tier entries replace guessed halfword pointers; share the iteration core with the checked `003F0350` (still MATCH). Scoped lifetimes: nd 13 → 0. `9b872eb8b` |
| `003CF6C0` | `fclMisc.c` | Find an unused or evictable portrait-bank slot, log and install the queued portrait, and release the pending node. Use the existing typed slots, retail `BankNo:%d\n` at `006A42D8`, and stage the packed portrait fields before the stored slot ID. Scoped propagation: nd 87 → 0. The `003F2F70` availability cleanup removes two wrappers with no status change. `ca8c04136` |
| `003D6C90` | `fclCombineMisc.c` | Draw the bounded fusion-accident roll for each spread and story-flag state. Even the disabled spread advances `RpRandom`. The shared helper expresses the same unsigned scaling as all six arms; scoped constant folding plus propagation keeps the signed comparisons in the two zero-width arms (nd 124 → 0). `3c47dec7a` |
| `003F1DC0` | `fclShopMisc.c` | Build one equipment row from typed weapon, armor, accessory or consumable definitions. Multiply the unsigned list price by the effect and rank factors before truncating. Preserve the existing full-width equipment ID query for `003F9B20` (see caller table below). Scoped CSE/propagation: nd 18 → 0. `7a6bb754d` |
| `003DDD20` | `fclCombineList.c` | Drive the fusion result selection state and dialogue, short-circuiting when the fresh L1 press already matches. Restore the two ignored `003D8230` arguments from `003DDE4C/50` and the full-width `003D5DC0` glyph result from `003DDEC0`. Both callees stay MATCH. `7104e0800` |
| `003DFAE0` | `fclCombineList.c` | Draw the standard and selected fusion-menu plates from the typed animation node. Rotate the selected thumbnail offset using the two retail `cosf`/`sinf` pairs; group the common native-scale draws. The three formerly casted calls in `003DEDA0` stay MATCH. `7104e0800` |
| `003DC2D0` | `fclCombineList.c` | Draw the single-Persona fusion detail or empty panel. Use the two retail font pairs at `007CD79C` / `007CD7A0`, the correctly scaled dimmed alpha, and the typed source-link ID. Passing the named sprite-pair base as part of the draw expression closes the final addition (nd 2 → 0). Separately type the existing `003DFAC0` animation accessor and its callers, all still MATCH. `d823ff63e` |
| `0040DCC0` | `fclShopMisc.c` | Build three `RwIm2DVertex` records and draw the polar triangle at 120-degree intervals, using RenderWare's render-state hooks. Stage degrees-to-radians and the quarter-turn separately. Scoped propagation (nd 900 → 0) and separate first-offset locals (nd 5 → 0) preserve the floating-point sequence. `341996cee` |
| `00406CA0` | `fclShopMisc.c` | Draw one animation entry into the slot menu using a typed callback payload and typed row links. The dimmed marker converts to integer opacity after each of its two multiplications; the half-rate applies only to the row outside the cursor. The scrollbar uses the existing typed position. A shared exit and staged conversions match without pragmas. `839f275b9` |
| `0040F030` | `fclDrawSprite.c` | Animate the two signed-motion ribbon sprites: load the three mode presets from `006AF9C0`, then move, fade, wait, and restart each part until both finish. Named flag bits and a word state at `+0x28` agree with the stores and the matched draw callback's `0x14` position stride. Scoped loop invariants: nd 455 → 0. `ed9a233df` |
| `003FC060`, `003FC540` | `fclShopMisc.c` | Draw equipped and purchased items in the two shop layouts, with signed item-kind lookup, low-byte icon variants and the decimal stat buffer at `sp+0x88`. The first layout restores the backdrop's two ignored arguments. The second uses scoped lifetimes (nd 63 → 0) for its stat pointer and drawing cursor. `8cf516f8e` |
| `003FB6B0` | `fclShopMisc.c` | Recover the quantity picker's setup, slide, input, confirmation and fade states. The two animated offsets follow the `0x30` quantity record; the `003EA820` caller now exposes the complete `0x34` panel and remains MATCH. Clamp arrow opacity after the signed fields have promoted to words. `a4bd57a61` |
| `003D2740` | `fclCombine.c` | Start and poll the six bank-load steps at `006A4380`, with typed CD requests, BMD data and camera transform. The asset table's referenced paths also pass the literal audit. The sprite pack takes its actual persisted disc-request pointer, closing the last load-order difference (nd 8 → 0). No pragma; existing bank request cleanup remains MATCH. `dc010c334`, `5168ae92c` |
| `003E8860` | `fclShop.c` | Walk the current shop's typed load schedule and poll the matching asset requests. The paired data at `+0x64` is cached file memory, not a size. Install BMD messages through the registered pointer ABI and share camera setup with `003D2740`. Scoped loop invariants retain the base-first request indexing (nd 22 → 0); the schedule initializer `003E87C0` and the typed next callback stay exact. `7d4e4149f` |
| `003F2940` | `fclShopMisc.c` | Walk the read-only catalogue entries, apply the category and story checks, and either test availability or append a populated row. Use signed `s16` index keys for node lookup and insertion, and build both counter-key halfwords through the registered pair-counter ABI. No pragma. `9722c7547` |
| `003F25E0` | `fclShopMisc.c` | Read the signed default percentage and entry count of the `0x14` stock row, then apply the entry-specific or default percentage. The named ordinary word filters preserve the five retail `sq`/`lq` spills without wide types, and the item pointer check stays separate from the row-price update. Shares the registered counter and named flags with `003F2940`. No pragma. `31a4ba462` |

The shared `CampStatPreview` layout exposes `DatPersonaWork` at `+0x04`
without moving its existing `+0x38` bonuses. The sole existing includer,
`src/Camp/h_camp.c` (directly and via `_h_camp_persona.h`), remains
212 MATCH / 69 NONMATCHING with all 281 per-address statuses identical.
`18167cae9` is the standalone header commit.

## Pair-counter ABI

`8ae6a1b20` exposes `DatPairKey` and the by-value `0017D250` query in
`include/Main/datPairKey.h`. The stored union is retained as
`DatPairStoredKey`: `0017D060` uses its word copy (`lwc1`/`swc1`), and
replacing that storage with the plain query struct changed the code (nd
143). The two Fcl callers (`003FB0C0` and `003FB2F0`) build the two-halfword
key directly rather than reading the struct through a `u32 *`. Every
per-address status in the 14,047-function report was unchanged, including
all `g_data.h` users. The split header avoids the legacy Fcl calendar
prototype conflict: `clndIsDateInRangeFromStart(s8, s8, u32)` in Fcl
versus `clndIsDateInRangeFromStart(u32, u32, u32)` in `datCalendar.h`.
an earlier batch resolved that ABI in `34ec46c0b`; batch 10 uses its canonical header.

The canonical `nmMesWindowCurrentOpenState` now returns `s32` in
`nmCmdList.h` (upstream `1f25cf024`). Keep the identical narrow Fcl
prototype until an earlier batch separates that API: a unity scratch compile that
included `nmCmdList.h` hit the competing `FUN_003c7e20` signatures: the
registered `u32` arguments conflict with the signed arguments in
`fclShopDraw.h`; `fclShop.c` also has legacy full-width aliases.
That conflict is outside this batch.

The status-neutral `FclShopStockResult` header split from an earlier batch
(`3fd4ceb32`) is present in the batch 13 upstream base. Fcl uses
`include/Main/datShopStockResult.h` through `fclShopFlowTypes.h`.

Batch 15 merges an earlier batch's `nmMesWindow.h` and matching `003C7E20`
prototype from `0332e782d`, eliminating those specific declaration
conflicts. Fcl does not import the full `nmCmdList.h`; its legacy
`003C7430`, `003C74E0`, `003C77A0`, and `003C7610` forms still differ.
The unused `003C7E20` suffixed declarations and aliases were removed.

## Caller disagreement: `datGetEquipmentId` (`0016F630`)

The installed declaration in `include/Main/g_data.h` stays
`u16 datGetEquipmentId(s16 pcId, s32 equipmentIdx)`. The definition itself
matches with either the original `u16` or a widened `s32`/`u32` result:
retail already returns the ID with `lhu $v0` at `0016F65C`, `0016F68C`,
`0016F6D4`, and `0016F710`. The callers do not agree. In Fcl `003F9B20`,
a call at `003F9C38` tests full `$v0` at `003F9C40`; a visible `u16`
prototype inserts an extra `andi` (nd 68). Fcl keeps the approved local
old-style `s32 datGetEquipmentId;` in `fclRetailCalls.h`, with its normal
argument conversions expressed in C. Do not include the conflicting
`g_data.h` declaration in the Fcl unity.

Changing the shared definition and header to either `s32` or `u32`, and
updating the independent Yajima declarations to agree, changed these
previously exact functions when compiled in their real units:

| Caller | Unit | nd with widened return |
|---|---|---:|
| `0013C240` | `h_camp.c` | 718 |
| `0013C780` | `h_camp.c` | 851 |
| `0013CC90` | `h_camp.c` | 450 |
| `0013CF80` | `h_camp.c` | 250 |
| `001830C0` | `datCalendar.c` | 171 |
| `001C3B00` | `k_command.c` | 161 |
| `001C4E50` | `k_command.c` | 118 |
| `001C5180` | `k_command.c` | 256 |
| `001FA4F0` | `br_friend.c` | 754 |
| `00173C60` | `g_data.c` unity (`datPersona.c`, inline lookup) | 1514 |
| `004245C0` | `y_misc.c` | 4 |

The other audited units (`btlTarget`, `datCalc`, `datScript`, `y_stparts`,
and `nmCmdList`) do not change. The Fcl-only declaration preserves all
636 prior Fcl MATCHes, including the full-width `003F9B20` test.


## Measured residuals

- `00412BC0`: still nd 4 (273/273 instructions). Outer, case and loop
  float-local declarations and permutations do not change the allocation of
  the half-pi wrap and pose increment. The retail `f1`/`f3` assignments stay
  exchanged in the closest draft.
- `003F61D0` / `003F67E0`: a new attempt through a typed pointer-to-pair
  and shared index accessor still puts the stack-base offset before the
  index sum. The index-first exception puts the two operands in order but
  does not place the displacement afterward; nd 9/18 for the new forms.
- `00404120`: a new scope sweep around the dispatch and live consumption
  counter leaves nd 13 in the initial draft. Explicit `return 1` in the no-op
  case and a scoped level-2 probe remove the dispatch register differences
  (nd 5); the item type and count still exchange `$s2` / `$s3`. A break in
  the no-op case folds away one retail branch and exceeds nd 140.
- `003F7390`: the retained material row and draw-X local still exchange
  `$s0` and `$s1`. Moving the real formatter scratch scope, declaring the
  row counter in its block, and changing `for`/`while` did not fix the
  exchange; the previous nd 15 draft remains the best.
- `003CACC0`: recover the two local signed-halfword start/spacing arrays
  at `006A41E8` / `006A41F8`. The typed candidate's load counts and arm
  tails still disagree; best nd 453 against 220/227 instructions. CSE
  measures show either an extra saved scale float or duplicate pointer
  setup, not a missing sprite call.

- `003D5510`: nd 165 with the typed `+0x04` recipe requirements block,
  explicit successful return, scoped loop invariants and propagation off
  (133 instructions vs. 132 retail; `build/batch-5510c.log`). The loop's
  narrow bounds, input ID lifetime and saved-register uses remain apart.

- `003D6F80`: nd 31 at 125/125 instructions with the existing halfword
  `00176680` persona-ID declaration. A full-width `s32` ID is exact in
  isolation, but changes two existing MATCH callers: `003D6200` (nd 8)
  and `003DCC90` (nd 6). Those callers move the result pointer before
  loading the ID halfword; the wide declaration swaps the loads. Plain
  typed locals, scoped propagation, and an old-style probe did not keep
  both exact (`build/batch-6f80d.log` through `6f80f.log`). No ABI edit.
- `003D5E60`: nd 340 (`build/batch-5e60p4.log`), from 402 after comparing
  P4 sibling `00311EA0` (0.986 opcode similarity). Its stack swap slots
  and the two arcana pair tables are typed in the draft. The shared
  prebiased field pointer and tie-break ordering still differ; the
  sibling's byte-stride field access was not copied.

- `003F2320`: nd 16, 123/123 instructions (`build/batch-2320c.log`). The
  per-category price reduction uses the retail FPU accumulator chain;
  swapping operands or naming the reduced price did not fix the ordering
  of the zero accumulator input and the quarter/half rate registers.
- `003D7AC0` / `003D7DA0`: nd 89 / 91 (`build/batch-scang.log`) with a
  typed fallback ID and bounded selection loop. P4 sibling `003133B0`
  has the same opcode skeleton, but uses an explicit no-op and raw byte
  strides to preserve the intermediate candidate. The typed drafts no
  longer spill the exclusion list; repeated GP base loads and candidate
  widening/comparison still differ.

- `003F3FC0`: nd 3, 227/227 instructions (`build/batch-3fc0c.log`). The
  typed depth/alpha setup and the render-state hook address from the matched
  BG sibling close the rest of the function. Only its vertical slider spill
  differs (`sq`/`lq` in retail, `sw`/`lw` in C), the same floor as
  `003F4350` and `003F45E0`. No fake wide field was used.
- `0040D640`: nd 2 at 413/413 instructions (`build/batch-d640c.log`).
  Typed RenderWare quad vertices and staged vertex coordinates close
  the body. Retail allocates `0x1f0` bytes versus `0x1b0` with the typed
  four-vertex array, but never accesses the extra 64 bytes. No dummy
  vertex or padding was added.

## Gates

- Batch 1 at `90d7feb47` (upstream `aadddb977`): fully rescanned after
  separating the fusion `%d` at `007CD798` from the title `%d` at `007CDA50`.
  9,571 MATCH / 4,473 NONMATCHING / 2 existing STUB / the known CRI
  `00780A20` SIZE_MISMATCH. Relative to the last an earlier batch report, only the four
  Fcl and three upstream promotions change status. Plausibility, callcast,
  unions, names, prototype ratchet (468 existing diagnostics), relocations
  (30,410 compared, 25 existing skips), literals (2,424 distinct), and
  defuse (0 conflicts) passed. Both image SHA-1 checks passed; 247/247
  eligible units, 26 demotions, none in Fcl.
- Batch 2 at `3abb2149f` (upstream `cf20b584a`): 9,591 MATCH / 4,453
  NONMATCHING / 2 existing STUB / the same CRI `00780A20` SIZE_MISMATCH.
  The five Fcl and fifteen upstream promotions are the only status changes
  since the batch 1 report. Plausibility, callcast, unions, names, the
  prototype ratchet (468 existing diagnostics), relocations (30,853 compared,
  25 existing skips), literals (2,482 distinct), and defuse (0 conflicts)
  passed, including `ninja reloc literals defuse`. Both image SHA-1 checks
  passed; 247/247 eligible units and 26 demotions, none in Fcl.
- Batch 3 at `9a16a03c1` (upstream `cf1ad51fe`): 9,605 MATCH / 4,439
  NONMATCHING / 2 existing STUB / the same CRI `00780A20` SIZE_MISMATCH.
  Only the two Fcl and twelve upstream promotions changed status. The
  plausibility, callcast, unions and names gates are clean; protos passes
  at 467 diagnostics. Both image SHA-1 checks passed; 247/247 eligible units
  and 26 link demotions, none in Fcl. 31,054 compared call relocations
  (25 existing skips), 2,509 distinct literals and 0 defuse conflicts.
- Batch 4 at `760627482` (upstream `257dea705`): 9,608 MATCH / 4,436
  NONMATCHING / 2 existing STUB / the same CRI `00780A20` SIZE_MISMATCH.
  Only the two Fcl and one upstream promotions changed status. Plausibility,
  callcast, unions and names gates passed; protos unchanged at 467.
  31,096 call relocations compared (25 existing skips), 2,523 distinct
  literals and 0 defuse conflicts. Both image SHA-1 checks passed; 247/247
  eligible units, with 26 link demotions and none in Fcl.
- Batch 5 at `64ccc5e03` (same upstream as batch 4): 9,609 MATCH / 4,435
  NONMATCHING / 2 existing STUB / the same CRI `00780A20` SIZE_MISMATCH.
  Only `003D8630` changed status. Plausibility, callcast, unions and names
  passed; protos unchanged at 467. 31,099 call relocations compared (25
  existing skips), 2,523 distinct literals and 0 defuse conflicts. Both image
  SHA-1 checks passed, with 247/247 eligible units and the same 26 link
  demotions (none in Fcl).
- Standalone ABI cleanup at `8ae6a1b20` (upstream `cbdf56e05`): 9,614
  MATCH / 4,430 NONMATCHING / 2 STUB / known CRI size mismatch, status-identical
  with `d3958e53a`. Plausibility, callcast, unions, names and protos (467)
  passed. Relocation gate compared 31,160 calls (25 existing skips); literal
  gate checked 2,541 distinct objects, with no mismatch; defuse 0. Both
  SHA-1 checks correct and same 26 link demotions, none in Fcl.
- Batch 6 at `02fa601f6` (upstream `a298bb2b8`): 9,628 MATCH / 4,416
  NONMATCHING / 2 STUB / known CRI `00780A20` size mismatch. Only the three
  Fcl and eleven upstream promotions changed status. Plausibility, callcast,
  unions and names passed; protos 461. 31,266 call relocations
  (25 existing skips), 2,556 distinct literals, and 0 defuse conflicts.
  Both image SHA-1s are correct, 247/247 eligible units, 26 link demotions
  and none in Fcl.
- Batch 7 at `a4fb5fe93` (upstream `8136f9e45`): 9,638 MATCH / 4,406
  NONMATCHING / 2 STUB / known CRI `00780A20` SIZE_MISMATCH. Only one Fcl
  and nine upstream promotions changed status. Plausibility, callcast, unions,
  names and protos (461) passed; 31,405 compared call relocations (25
  existing skips), 2,566 distinct literals, 0 defuse conflicts. Both image
  SHA-1 checks passed; 247/247 eligible, 26 link demotions, none in Fcl.
- Batch 8 at `86304a27a` (upstream `7eccaff46`): 9,645 MATCH / 4,399
  NONMATCHING / 2 STUB / known CRI `00780A20` SIZE_MISMATCH. Only two Fcl
  and five upstream promotions changed status. Plausibility, callcast, unions,
  names and protos (461) passed; 31,455 compared call relocations (25
  existing skips), 2,588 distinct literals, 0 defuse conflicts. Both image
  SHA-1 checks passed; 247/247 eligible, 26 link demotions, none in Fcl.
- Batch 9 at `65e5e5792` (upstream `7eccaff46`): 9,648 MATCH / 4,396
  NONMATCHING / 2 STUB / known CRI `00780A20` SIZE_MISMATCH. Only the three
  Fcl promotions changed status. Plausibility, callcast, unions, names and
  protos (461) passed; 31,486 compared call relocations (25 existing
  skips), 2,591 distinct literals, 0 defuse conflicts. Both image SHA-1
  checks passed; 247/247 eligible, 26 link demotions, none in Fcl.
- Batch 10 at `85c6e5483` (upstream `1f33363e4`): 9,660 MATCH / 4,384
  NONMATCHING / 2 STUB / known CRI `00780A20` SIZE_MISMATCH. Only two Fcl
  and 10 upstream promotions changed status. Plausibility, callcast, unions,
  names and protos (461) passed; 31,711 compared call relocations (25
  existing skips), 2,622 distinct literals, 0 defuse conflicts. Both image
  SHA-1 checks passed; 247/247 eligible, 26 link demotions, none in Fcl.
- Batch 11 at `9b872eb8b` (upstream `2f8f123a1`): 9,663 MATCH / 4,381
  NONMATCHING / 2 STUB / known CRI `00780A20` SIZE_MISMATCH. Only `003F2F70`
  and 2 upstream promotions changed status. Plausibility, callcast, unions,
  names and protos (461) passed; 31,735 compared call relocations (25
  existing skips), 2,623 distinct literals, 0 defuse conflicts. Both image
  SHA-1 checks passed; 247/247 eligible, 26 link demotions, none in Fcl.
- Batch 12 at `ca8c04136` (upstream `1f25cf024`): 9,681 MATCH / 4,363
  NONMATCHING / 2 STUB / known CRI `00780A20` SIZE_MISMATCH. Only `003CF6C0`
  and 17 upstream promotions changed status. Plausibility, callcast, unions,
  names and protos (461) passed; 32,036 compared call relocations (25
  existing skips), 2,624 distinct literals, 0 defuse conflicts. Both image
  SHA-1 checks passed; 247/247 eligible, 26 link demotions, none in Fcl.
- Batch 13 at `3c47dec7a` (validated on `2aa05f5f1` after merging
  the upstream prototype-lint fixes at `270c6693b`): 9,692 MATCH / 4,352
  NONMATCHING / 2 STUB / known CRI `00780A20` SIZE_MISMATCH. Only `003D6C90`
  and 10 upstream promotions changed status. Plausibility, callcast, unions,
  names and protos (459) passed; 32,104 compared call relocations (25
  existing skips), 2,626 distinct literals, 0 defuse conflicts. Both image
  SHA-1 checks passed; 247/247 eligible, 26 link demotions, none in Fcl.
- Batch 14 at `7a6bb754d` (upstream `5b1513e06`): 9,700 MATCH / 4,344
  NONMATCHING / 2 STUB / known CRI `00780A20` SIZE_MISMATCH. Only `003F1DC0`
  and 7 upstream promotions changed status. Plausibility, callcast, unions,
  names and protos (458) passed; 32,204 compared call relocations (25
  existing skips), 2,627 distinct literals, 0 defuse conflicts. Both image
  SHA-1 checks passed; 247/247 eligible, 26 link demotions, none in Fcl.
- Batch 15 at `7104e0800` (upstream `19d62d82c`): 9,709 MATCH / 4,335
  NONMATCHING / 2 STUB / known CRI `00780A20` SIZE_MISMATCH. Only `003DDD20`,
  `003DFAE0` and 7 upstream promotions changed status. Plausibility
  has one upstream finding in `mdlEffect.c` (`00324BD0`, byte offsets and
  steering casts); no Fcl, callcast or union findings. Names and protos
  (458) passed; 32,319 compared call relocations (25 existing skips),
  2,631 distinct literals, 0 defuse conflicts. Both image SHA-1 checks
  passed; 247/247 eligible, 26 link demotions, none in Fcl.
- Batch 16 at `d823ff63e` (upstream `19d62d82c`): 9,710 MATCH / 4,334
  NONMATCHING / 2 STUB / known CRI `00780A20` SIZE_MISMATCH. Only `003DC2D0`
  changed status. Same upstream `00324BD0` plausibility finding as batch 15;
  an earlier batch fixed it upstream in `27f72174e` after these gates launched.
  Names/protos (458), callcast and unions passed; 32,333 compared calls
  (25 existing skips), 2,634 distinct literals, 0 defuse conflicts. Both
  SHA-1 checks passed; 247/247 eligible, 26 link demotions, none in Fcl.
- Post-batch-16 merge `c9b5840df` (upstream `72c446649`): 9,713 MATCH /
  4,331 NONMATCHING / 2 STUB / known CRI `00780A20` SIZE_MISMATCH. Fcl is
  unchanged at 640/62; only upstream `001B4720`, `001EBA80`, and `0021E170`
  changed status. Plausibility, callcast, unions, names and protos (457)
  passed; 32,424 compared calls (25 existing skips), 2,634 distinct
  literals, zero defuse, 247/247 eligible, 26 link demotions (none in Fcl),
  and both retail checksums. Redundant Ninja audits passed.
- Batch 17 at `341996cee` (upstream `f6a233c95`): 9,714 MATCH /
  4,330 NONMATCHING / 2 STUB / known CRI `00780A20` SIZE_MISMATCH. Only
  `0040DCC0` changed status. Plausibility, callcast, unions, names and
  protos (457) passed; 32,432 compared calls (25 existing skips),
  2,634 distinct literals, 0 defuse conflicts. Both SHA-1 checks passed;
  247/247 eligible, 26 link demotions, none in Fcl.
- Batch 18 at `839f275b9` (upstream `ca49bec32`): 9,715 MATCH /
  4,329 NONMATCHING / 2 STUB / known CRI `00780A20` SIZE_MISMATCH. Only
  `00406CA0` changed status. Plausibility, callcast, unions, names and
  protos (457) passed; 32,454 compared calls (25 existing skips),
  2,635 distinct literals, 0 defuse conflicts. Both retail SHA-1 checks
  and redundant Ninja audits passed; 247/247 eligible, 26 link demotions,
  none in Fcl.
- Batch 19 at `ed9a233df` (upstream `f7eb61043`): 9,716 MATCH /
  4,328 NONMATCHING / 2 STUB / known CRI `00780A20` SIZE_MISMATCH. Only
  `0040F030` changed status. Plausibility, callcast, unions, names and
  protos (453) passed; 32,456 compared calls (25 existing skips),
  2,636 distinct literals, 0 defuse conflicts. Both retail SHA-1 checks
  and redundant Ninja audits passed; 247/247 eligible, 26 link demotions,
  none in Fcl.
- Batch 20 at `8cf516f8e` (upstream `6f8a41bea`): 9,727 MATCH /
  4,317 NONMATCHING / 2 STUB / known CRI `00780A20` SIZE_MISMATCH. Only
  `003FC060`, `003FC540` and 9 upstream promotions changed status.
  Plausibility, callcast, unions, names and protos (451) passed;
  32,722 compared calls (25 existing skips), 2,642 distinct literals,
  0 defuse conflicts. Both retail SHA-1 checks and redundant Ninja audits
  passed; 247/247 eligible, 26 link demotions, none in Fcl.
- Batch 21 at `a4bd57a61` (upstream `6f8a41bea`): 9,728 MATCH /
  4,316 NONMATCHING / 2 STUB / known CRI `00780A20` SIZE_MISMATCH. Only
  `003FB6B0` changed status. Plausibility, callcast, unions, names and
  protos (451) passed; 32,743 compared calls (25 existing skips),
  2,644 distinct literals, 0 defuse conflicts. Both retail SHA-1 checks
  and redundant Ninja audits passed; 247/247 eligible, 26 link demotions,
  none in Fcl.
- Batch 22 at `5168ae92c` (upstream `ae23961ed`): 9,743 MATCH /
  4,301 NONMATCHING / 2 STUB / known CRI `00780A20` SIZE_MISMATCH. Only
  `003D2740` and 14 upstream promotions changed status.
  Plausibility, callcast, unions, names and protos (451) passed;
  32,931 compared calls (25 existing skips), 2,656 distinct literals,
  0 defuse conflicts. Both retail SHA-1 checks and redundant Ninja audits
  passed; 247/247 eligible, 26 link demotions, none in Fcl.
- Standalone `003C7D80` ABI at `876f8edde`: register the actual
  `struct BmdHeader *` message input in `nmMesWindow.h`, call the typed
  `itfMesMngInitialize`, and drop local g_data/Camp prototypes and unused
  aliases. All 14,047 verification statuses equal batch 22; the four
  directly affected units also verified 1,267 MATCH / 132 NONMATCHING
  across their 1,399 rows. All gates and both checksums passed with
  unchanged relocation/literal/prototype/defuse findings.
- Batch 23 at `7d4e4149f` (upstream `9c8133228`): 9,771 MATCH /
  4,273 NONMATCHING / 2 STUB / known CRI `00780A20` SIZE_MISMATCH. Only
  `003E8860` and 27 upstream promotions changed status.
  Plausibility, callcast, unions, names and protos (451) passed;
  33,070 compared calls (25 existing skips), 2,665 distinct literals,
  0 defuse conflicts. Both retail SHA-1 checks and redundant Ninja audits
  passed; 247/247 eligible, 26 link demotions, none in Fcl.
- Standalone `0017D060` ABI at `ead9b2358` (upstream `4b15a33bf`): move
  the existing pair-counter types unchanged into `datPairKey.h`, give
  callers the real by-value signature, and drop the duplicate return
  record and casts. A plain `DatPairKey` formal was not byte-exact (nd
  140–254 across aggregate and field copies), so the stored key's type
  stays unchanged. All 14,048 rows are status-identical, including the
  inherited `eff_afpack.c` NO_SYMBOL marker (fixed upstream afterward).
  All other gates and both checksums passed, with 33,230 compared calls
  and 2,666 distinct literals.
- Batch 24 at `9722c7547` (upstream `550855518`): 9,783 MATCH /
  4,261 NONMATCHING / 2 STUB / known CRI `00780A20` SIZE_MISMATCH.
  Only `003F2940` changed status; the extra malformed upstream marker
  is gone. Plausibility, callcast, unions, names and protos (448) passed;
  33,245 compared calls (25 existing skips), 2,666 distinct literals,
  0 defuse conflicts. Both retail SHA-1 checks and redundant Ninja audits
  passed; 247/247 eligible, 26 link demotions, none in Fcl.
- Batch 25 at `31a4ba462` (upstream `550855518`): 9,784 MATCH /
  4,260 NONMATCHING / 2 STUB / known CRI `00780A20` SIZE_MISMATCH. Only
  `003F25E0` changed status. Plausibility, callcast, unions, names and
  protos (448) passed; 33,257 compared calls (25 existing skips),
  2,667 distinct literals, 0 defuse conflicts. Both retail SHA-1 checks
  and redundant Ninja audits passed; 247/247 eligible, 26 link demotions,
  none in Fcl.
- Batch 26 at `3ae721a99`, prep `85795f50c` / `cdbacf686` (upstream `1eb60945a`):
  `003E0C20` MATCH, recovering **20,184 instruction bytes** in a 20,192-byte
  retail slot. The Fcl unit moved 650/52 -> 651/51; only this function
  changed status anywhere in the 14,047-row prep and recovery reports.
  Prep embedded the actual `NmList` at result-list +4, switched animation
  links to canonical `NmNode *`, and named the 36 typed presets. The body restores all 38 ordinary slot/phase arms plus
  slot 17's two flag commands, using the exact preset data at `006A6B20`.
  Slot 0 moves its node to the head, and phase 1 for slots 2/3 uses a
  30-frame delay that phase 2 omits. The literal local array reproduces
  the retail two-word copy loop; separately declared selected records
  reproduce the stack layout. The allocation count is unsigned, like the
  downstream `FUN_003C4910` work size. The signed call prototype gave
  nd 760 (152 aligned edits) with all 38 payload-size loads in the wrong
  order; correcting the size type gives nd 0 without a pragma or a cast.
  The two P4 search hits scored .073/.064, so the implementation came
  from P3 retail. `verify.py`: 9,815 MATCH / 4,229 NONMATCHING / 2 STUB /
  known CRI `00780A20` SIZE_MISMATCH. Plausibility, callcast, unions,
  names and protos (442) passed; 33,642 compared calls (25 existing skips),
  2,755 distinct literals, zero defuse conflicts. Both retail SHA-1 checks
  and redundant Ninja audits passed; 247/247 eligible, 26 preexisting
  link demotions, none in Fcl. Full gate driver peaked at 780 MiB RSS.
