# Facility recoveries 5

Batch: the batch list, 191 initial NONMATCHING functions. The unit is
`src/Event/Fcl/fclFacility.c`; the entries below name its included parts. The
starting unity verification was 510 MATCH / 191 NONMATCHING over 701 addresses.
`tools/verify.py src/Event/Fcl/fclFacility.c` reports 539 MATCH / 162
NONMATCHING after eight batches: **29 of 191 recovered**, with no existing
MATCH lost and no Fcl link demotions.

| Included part | Initial NONMATCHING | Recovered | Still NONMATCHING |
|---|---:|---:|---:|
| `fclBankManager.c` | 3 | 0 | 3 |
| `fclCombine.c` | 7 | 2 | 5 |
| `fclCombineList.c` | 21 | 5 | 16 |
| `fclCombineMisc.c` | 17 | 2 | 15 |
| `fclDrawSprite.c` | 10 | 4 | 6 |
| `fclMisc.c` | 19 | 6 | 13 |
| `fclShop.c` | 6 | 0 | 6 |
| `fclShopBGManager.c` | 21 | 0 | 21 |
| `fclShopMisc.c` | 87 | 10 | 77 |
| **Total** | **191** | **29** | **162** |

## Recoveries

| Address | Part | Shape |
|---|---|---|
| `003D2D80` | `fclCombine.c` | Type the sequence callback's context and node, and store the work-slot pointer returned by `003D2F00`. The latter already leaves the `003C5480` work-slot reference in v0; its typed return changes no bytes. |
| `003D3280` | `fclCombine.c` | Combine the two null guards and keep the real `NmContext*` across both calls rather than reloading `item->task`. |
| `003E0780` | `fclCombineList.c` | Forward the mode already supplied by the two retail callers (`0027CB1C` loads it from sequence data; `003E0760` passes the switch value). Create the three shop tasks with the eight-byte GP name at `007CD7B8` and the literals at `006A6AD8` and `006A6AE8`. |
| `0040E420` | `fclShopMisc.c` | Forward the incoming alpha word to `0040E930`; that routine uses only its low byte. The only retail caller loads that word with `lbu`. |
| `003C8B50` | `fclMisc.c` | Use the actual request, handle and slot types and the real callee declarations. `003C9340` returns the sign-extended state from `lb` as a word (verified unchanged); scope propagation off to keep the handle address before the two scalar arguments (nd 8 → 0 after the ABI fix). |
| `003DFFC0` | `fclCombineList.c` | Share the typed early-return result search with `003DFF80`. The inlined early return reproduces the `bne` plus hit-exit branch; local break/loop forms leave nd 15 or more. Do not auto-inline the public `003DFF80` into `003E0260`, which has a retail `jal`. |
| `003E0080` | `fclCombineList.c` | Use a two-dimensional automatic preset initializer (22 × 2 records, template at `006A6040`). Runtime row and flags are initializer fields; MWCC emits a constant-template copy and then the runtime stores. This is not a manually unrolled loop. |
| `003E0330` | `fclCombineList.c` | Same automatic initializer for 8 × 2 records (`006A6510`) and a distinct output record declared first, giving retail's frame layout. The row and duration stay word-sized on entry. |
| `003E04E0` | `fclCombineList.c` | Same for 4 × 2 records (`006A66D0`) with the existing unsigned halfword flags contract. Putting the output after the preset declaration moves both stack objects (nd 26). |
| `0040E3F0` | `fclShopMisc.c` | Match both sides of the byte-alpha contract: `0040E710` takes `u8` and computes `0xff - alpha` directly (owner unchanged). Widening the wrapper instead changed five existing callers, including repeated float-alpha conversions. |
| `003D5CD0` | `fclCombineMisc.c` | Use `DatPersonaWork*`, the actual persona definition pointer, a signed halfword index/count and the unsigned halfword hero count. Declaring the scan index before the count gives retail's saved-register ordering. |
| `003D5DC0` | `fclCombineMisc.c` | Forward the signed arcana result directly to each consumer, with a separate indexed definition read at each call. The rank glyphs are the twelve halfwords at `006A53B0`. No integer pointer sum was needed. |
| `00405970` | `fclShopMisc.c` | Reuse the existing `FclShopSlotState` helper and make its availability accessor selectively inlinable at this later call site (nd 11 → 0). The two earlier helper callers retain their retail calls. |
| `00405DB0` | `fclShopMisc.c` | Read the two actual slot-menu items through the common inlined rank accessor, then subtract right minus left. This keeps the first key load before the second; plain subtraction over two direct subscripts remained nd 3. |
| `00409C80` | `fclShopMisc.c` | Use the actual `NmContext`, `NmItem` and typed persona row with a price member, canonical allocator/stat calls, and the two expansions of the same stat sum. Keep the candidate pointer outside the loop and assign it in the test. Place the cap in the high-price arm so retail's signed compare and block order agree. |
| `003CF160` | `fclMisc.c` | Pass the full word mask to the typed bank request; scoped `peephole off` preserves the public wrapper's signed return extension (nd 26 → 0 after ABI correction). |
| `003CF960` | `fclMisc.c` | Share the typed bank-slot search with `003CF8F0`, use direct indexed field reads/writes for an existing request, or return the allocated request node. A separate slot pointer reordered one address add; no integer pointer sum was needed. |
| `003FE2B0` | `fclShopMisc.c` | Use the eight landmark IDs at `006AF180`, returning each signed halfword as a `u16`. Inline the ownership scan, then check the remaining equipment slots. The inlined early-success path accounts for retail's second result test. |
| `003F00D0` | `fclShopMisc.c` | Separate the current cursor from the caller's optional pointer. The retail level-failure branch at `003F014C` advances the index without stepping the row. Use a real per-row signed level and scoped `opt_common_subs off` (nd 110 → 0). |
| `003CB050` | `fclMisc.c` | Recover the draw callback's typed screen work and signed color field. Pass the actual unsigned sprite set last after the FP arguments; this reproduces the late load without changing the callee's bytes. |
| `00401170` | `fclShopMisc.c` | Run phase-three title draw callbacks with the current row. The targets in the retail row table (e.g. `006AFD20` → `0040FAB0`) read that second argument. Passing it gives the retail row/definition registers without any steering. |
| `0040FAB0` | `fclDrawSprite.c` | Use the title row's animation payload and the eight-element order at `006AFAF0`. `0040F5D0` interpolates alpha using `lh` and `sh`; the draw call legitimately converts that signed halfword to `u8`. |
| `003CB100`, `003CB960` | `fclMisc.c` | Share the identical retail screen-frame draw through one typed inline helper. The signed horizontal sprite offset supplies `-0x104` without the unsigned immediate change. |
| `00400E90` | `fclShopMisc.c` | Recover the title event stream and the row's advance callback. Walk the live track count, invoke events at their frame, tick active rows, and apply the two distinct flag transitions in retail order. The assert filename is the literal at `006AEDE8`. The final scan uses an ordinary `for`, not a comma expression. |
| `0040EEF0` | `fclDrawSprite.c` | Use the exact five maestro font IDs at `006AF9A0`, canonical resource lookup and `UiSprite` color channels. Palette entries 3 and 4 use the sprite-frame offset of 11. |
| `0040F430` | `fclDrawSprite.c` | Use the phase-three title row payload and its actual signed-halfword alpha (interpolated by `0040F030`). The draw call narrows it to a byte; the three mode-specific sprite IDs are the words at `006AF9D8`. |
| `00403E40` | `fclShopMisc.c` | Scan the current slots with the actual signed halfword pointer and run the eligibility test only for IDs outside the supplied list. The early-return membership helper inlines to the retail hit branch and common result test; no jump or per-call alias needed. |
| `0040F5D0` | `fclDrawSprite.c` | Advance the five sprite parts from title events. Two automatic 2 × 5 keyframe arrays copy the 120-byte templates at `006AF9F0` and `006AFA70` in word pairs. A signed frame field is a start delay or end duration. Scoped loop invariants keep the duration address for the interpolations (nd 124 → 0). |

Batch 1: `c0849e53c`, `fbaa8b54f`, `e34b78050`.
Batch 2: `0be1ca30e`, `8210bd2a1`, `60292fae0`.
Batch 3: `ec19f163d`, `2a964d466`.
Batch 4: `dcac30446`, `564c8c149`.
Batch 5: `d624bf3f8`, `dda8d40ed`.
Batch 6: `8531690e4`, `b363d11f2`, `b79a4ba83`.
Batch 7: `486692174`.
Batch 8: `511578c59`.

## Gates

- Batch 1 at `cc3b1f624` plus the four recoveries: full verification 9,327
  MATCH / 4,718 NONMATCHING / 2 STUB / known CRI size mismatch `00780A20`. 27,751
  compared call relocations and 2,165 distinct literals, no mismatches. Name,
  plausibility/callcast, protos and defuse gates passed. Both checksums passed;
  link report 247/247 eligible units, 27 demotions, none in Fcl.
- Batch 2 plus upstream `001365B0` and `003B2F90`: full verification 9,335 MATCH
  / 4,710 NONMATCHING / 2 STUB / the same CRI mismatch; 27,790 calls and 2,170
  distinct literals compared, no mismatches. Name, plausibility/callcast,
  defuse and checksum passed; 27 demotions, none in Fcl. Camp's independent
  prototype regression was fixed upstream before the commits; after merging
  `de5cf65b5`, the prototype ratchet passed at 575 diagnostics.
- Batch 3 (full scan at `de5cf65b5` plus the five recoveries, then merged
  `4bf14b050` and rechecked the unity unit): 9,343 MATCH / 4,702 NONMATCHING /
  2 STUB / the same CRI mismatch. 27,855 call relocations and 2,174 distinct
  literals clean. Name, plausibility/callcast, protos, defuse and both
  checksums passed; 27 demotions, none in Fcl. The upstream `gHalfPi`
  rename preserved the unit statuses.
- Batch 4 at `4bf14b050` plus the three recoveries: 9,348 MATCH / 4,697
  NONMATCHING / 2 STUB / the same CRI mismatch. 2,177 distinct literals, no
  relocation or literal mismatch. All remaining gates passed, including both
  checksums and protos at 575; 26 demotions, none in Fcl.
- Batch 5 at `19c52be69` plus the four recoveries: 9,356 MATCH / 4,689
  NONMATCHING / 2 STUB / the same CRI mismatch. 27,925 call relocations and
  2,180 literals compared, no mismatches. Both checksums and all other gates
  passed; 26 demotions and none in Fcl. Merging `b441d9e40` kept the unity statuses.
- Batch 6 at `b441d9e40` plus the five recoveries: 9,363 MATCH / 4,682
  NONMATCHING / 2 STUB / the same CRI mismatch. 27,952 call relocations and
  2,183 distinct literals clean, both checksums passed, 26 demotions and none
  in Fcl. The unrelated `k_shadow` prototype ratchet regression was fixed by
  upstream `c6c2c6e0c`; after that merge the ratchet passed at 542.
- Batch 7 at `c6c2c6e0c` plus the recovery: 9,366 MATCH / 4,679 NONMATCHING /
  2 STUB / the same CRI mismatch. 27,973 call relocations and 2,183 distinct
  literals clean. All other gates passed at 542 prototype diagnostics and 26
  link demotions (none in Fcl).
- Batch 8 at `8d66a8aae` plus batches 7 and 8: 9,372 MATCH / 4,673 NONMATCHING /
  2 STUB / the same CRI mismatch. 28,016 call relocations and 2,192 distinct
  literals clean, 0 defuse conflicts, both checksums passed. All other gates
  passed at 539 prototype diagnostics and 26 link demotions (none in Fcl).
  After merging `39cae09f5`, the unity recheck still reports 539 MATCH / 162
  NONMATCHING. The prototype ratchet on that upstream revision has an
  unrelated `br_friend.c` regression (11 diagnostics vs a baseline of 6);
  the prototype batch is handling that fix and integration is rerunning the
  full gates.

## Remaining measured misses

- `003D8230`: nd 1. The unsigned record halfword at `+6` loads as `lh` when
  passed to the canonical signed `FUN_001749a0(s16)` parameter; retail uses
  `lhu`. Kept the genuine declaration. The previously documented wider
  persona-lookup ABI family needs separate cross-unit work.
- `003F9B20`: typed restoration, nd 7 (two aligned edits). The `s64` extended
  item ID and genuine slot counter give the right body, but retail clears the
  slot counter before extending the ID. Moving the clear ahead changes the
  saved-register colors. Hoisted/arm-local counters and loop-invariant knobs
  did not close it; the routine remains assembly-only.
- `003DA570`: typed command-list work and selected-persona array reproduce the
  body except loop exit and indexed-load ordering. The ordinary break variant
  reached nd 136; single shared exit with staged pointers reached nd 138 with
  eight aligned edits. The register holding the loaded array base still
  differs, and the hit branch shortens into a direct branch to the exit.
  No raw helper or pointer arithmetic was added.
- `0040A5B0` / `0040A640`: typed comparator layouts and scoped propagation
  reached nd 15 / 18 in scratch. Retail holds the byte-biased definition base
  for both operands and hoists the two row chains; variants with typed row
  pointers and declaration/load permutations still color the `$a1`–`$a3`
  values differently. No split table view was introduced.
- `003F7D50`: typed owner/link prototype and explicit row-index load plus
  propagation reached nd 13; the remaining arithmetic/alpha registers
  differ. `003F7C60` remains nd 75 after typing the record and canonical draw
  call: retail keeps an extra high-half mask during value packing.
- `003D71D0`: unchanged nd 81 (four aligned edits); the canonical signed
  persona lookup extends an already zero-extended halfword while retail
  copies it. This is the same unresolved ABI family as `003D8230`.
- `004044C0`: original draft regenerates its first slot scale after a call,
  where retail scales the incoming slot before the call and reloads the base
  later. An early typed pointer would cache the base across the call, a
  different behavior. No raw byte-offset helper was introduced.
- `003FC540`: typed comparison draw, nd 19 (17 aligned edits) at 272/272
  instructions. The first pass exchanges the index and horizontal-offset
  registers; the second advances them in reverse order. A second index local
  or moving the increments to the loop body did not close both differences.
  It remains assembly-only.
- `0040F030`: typed title position and fade fields reached nd 543 at 256/256
  instructions. The setup table and state-machine operations are identified,
  but the emitted branch placement, final completion arm and fade/division
  sequences do not yet match. It remains assembly-only.
