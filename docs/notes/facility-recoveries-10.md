# Facility recoveries 10

The owning unit is `src/Event/Fcl/fclFacility.c`. The baseline is 651 MATCH /
51 NONMATCHING across 702 functions. The assigned batch contains 50 of the
remaining functions. Batch 1 brings Fcl to **653 MATCH / 49 NONMATCHING**,
with **10,484 instruction bytes** recovered in 10,496 bytes of retail slots.
Batch 2 brings Fcl to **654 MATCH / 48 NONMATCHING**, with **16,692
instruction bytes** recovered in total. Batch 3 brings Fcl to **655 MATCH /
47 NONMATCHING**, with **20,616 instruction bytes** recovered in total.
Batch 4 brings Fcl to **656 MATCH / 46 NONMATCHING**, with **24,328
instruction bytes** recovered in total. Batch 5 brings Fcl to **658 MATCH /
44 NONMATCHING**, with **29,320 instruction bytes** recovered in total.
Batch 6 brings Fcl to **659 MATCH / 43 NONMATCHING**, with **31,676
instruction bytes** recovered in total. Batch 7 brings Fcl to **661 MATCH /
41 NONMATCHING**, with **35,392 instruction bytes** recovered in total.
Batch 8 brings Fcl to **662 MATCH / 40 NONMATCHING**, with **37,500
instruction bytes** recovered in total. Batch 9 brings Fcl to **663 MATCH /
39 NONMATCHING**, with **40,504 instruction bytes** recovered in total.
Batch 10 brings Fcl to **664 MATCH / 38 NONMATCHING**, with **42,292
instruction bytes** recovered in total. Batch 11 brings Fcl to **665 MATCH /
37 NONMATCHING**, with **45,276 instruction bytes** recovered in total. The
remaining 37 retail slots total 37,648 bytes.

## Recoveries

| Address | Included source | Reconstruction |
|---|---|---|
| `003D06D0` | `fclBankManager.c` | Dispatch the bank result animation using the established `FclAnimationResultRecord` API, with the 20 intact poses from `006A43E0`. Like the shop twin `003E0C20`, each command initializes a local table with its node ID and delay and copies the selected pose. Bank command 10 moves panels 2 and 3 together; declare their selected motion records by phase to fix their six use-site stack offsets (nd 6 → 0). No pragma. 5,912 B; `6a26db82b`. |
| `003CBA50` | `fclMisc.c` | Draw the typed preview and comparison tabs, reusing the backdrop, Camp preview and kind labels. Snapshot the signed tab-edge positions at `007CD708` / `007CD710`; scoped propagation off keeps all four loads ahead of the stores, and pullout-constants off prevents retaining a shared scale across draws (combined nd 64 → 0). The two comparison arms are both present in retail. 4,572 B; `89f4950b5`. |

| `003E6E80` | `fclShop.c` | Rebuild the shop state machine with the nested mode switches, typed Persona-link scan, distinct message fall-throughs and the 0x1c equipment-delivery record. The two reads of the date template use `007CD7C8`. Stage the real fade success value before polling, and share the fallback state between mode 8 and the default. Scoped loop invariants and lifetimes: nd 3,273 → 0. Publish `003C83B0` as a word; retail tests its full result at `003E7124`, `003E76B0` and `003E776C`. Title poll calls at `003E7BB0` and `003EB540` both pass zero. The two tier getters return sign-extended halfwords as words and the delivery uses the unsigned item ID from `003E7A90`. All existing sampled code remains byte-exact. 6,208 B; `983531611`. |
| `003D3D20` | `fclCombine.c` | Run the fusion and level-up controller using the typed 0x410-byte work area, Cross input and real field messages. The fusion list constructors pass a reserved third zero. For experience, use the sign-extended link bonus and select the smaller of the remaining amount and the animation step, with all remaining experience granted on frame 45. Return the actual `NmCallback`. No pragma. 3,924 B; `80ecd5ea3` + `5c9d3809c`. |
| `003DA700` | `fclCombineList.c` | Run the material selection and cancellation states, restoring the cursor through the row metadata. Read the live `used` field inside the typed inline lookup rather than passing the previously tested count: it eliminates the last seven register differences. Scoped loop invariants keep the selection index in the preheader. Preserve the mode argument to `003D7180` even though the helper does not consume it. 3,712 B; `a97f03028`. |
| `003E9AF0` | `fclShop.c` | Run the main item list, quantity picker, equipment offer and tier prompts. Pass the full quantity word to `003F1720`, which still narrows each use, and take the signed-word result of `003F10B0`. Keep the mode and item ID snapshots in retail load order with scoped propagation off. 2,524 B; `ba2a01469`. |
| `003EAF90` | `fclShop.c` | Run the equipment-for-persona trade, candidate details and confirmation prompts with typed inventory and Persona rows. The trade generator takes item and Persona pointers; the completed trade source is 0x1c bytes. Load its signed flag halfword and set the next state before initializing the quantity. Preserve the signed and unsigned callers of `00401890` via a full-word argument. No pragma. 2,468 B; `b8d73f53f`. |
| `003E6400` | `fclCombineList.c` | Draw the shop backdrop, money panels and button guides using the typed result and pointer/count sprite groups. The sprite tables at `006A6F10`–`006A6F70` hold integer IDs and counts. Write the two inner shop-mode labels in ascending order; MWCC emits retail's descending comparisons (nd 10 → 0). `armcmp` found identical callees in 19/19 arms. No pragma. 2,356 B; `d7969fdc8`. |
| `003EF2B0` | `fclShop.c` | Draw the animated subtitle guide from seven literal sprite-pair tables and the mode map. Share the six-slot animation work layout with `003EEE80`, preserving that updater's bytes. Declare the signed Y value before the counter to resolve their exchanged registers. No pragma. 1,716 B; `ffc8ff752`. |
| `003F4DE0` | `fclShopMisc.c` | Layer the list panel, scrollbar and per-mode details. Name the common pose member and keep the local sprite/height table in each draw arm. Share one `s32` bar Y local across those disjoint arms, closing the final 12 word-vs-quad spill differences with no fake width. Scoped propagation and constant pullout preserve the opacity and sprite setup order. 2,000 B; `6c45fbbff`. |
| `0040B910` | `fclShopMisc.c` | Handle compendium navigation, comparison panes, purchase, and exit. Keep the incoming context for the busy check and reuse its owner for subsequent operations; declare owner, entry and refresh in that order (nd 36 → 0). Snapshot each pad halfword at its first short-circuit test. Scoped propagation off preserves the snapshots and the side shared by the exit comparison and first draw. Call `003C5BB0` with its published node return. 2,108 B; `ab9a7b83a`. |
| `003DB650` | `fclCombineList.c` | Draw fusion card layers, text and tier-dependent pad poses. Use the unsigned Persona ID for its definition and the signed halfword for its displayed name. Stage the real GP scale step and add the animation zoom to the computed scale. Literal zero depth and propagation off preserve the alpha conversion and index setup (15 aligned edits → 0). 3,004 B; `b56267715`. |
| `0040CC30` | `fclShopMisc.c` | Draw the gated shop row, label, anchor, and scrollbar. Type the gated row's name and entry flags. Use the canonical font call and a byte palette in each aligned word. Keep the palette table in the label phase, and declare anchor X before Y while reading Y first. An early return in mode zero targets the correct exit (nd 1 → 0). No pragma. 1,788 B; `a9e187b5a`. |
| `0040A7F0` | `fclShopMisc.c` | Draw the compendium's visible names, price rows, selection panels, and scrollbar. Share the aligned name-palette record and reuse the `%d` format at `007CD900`. Declare the visible name-row Y before its row pointer to recover their registers; stage the base arcana frame before adding highlight (nd 2 → 0). The canonical `0040A7C0` font callback forwards the glyph in `t0`; it remains MATCH. No pragma. 2,984 B; `0d0c9ddf3`. |

The fusion controller depends on two layout fixes. `f216e1c56` and
`f2d25528a` share `BrpSeqParam` across the level-up calls; battle results
embed it at the beginning of their 0x0c resource entry. `991d5afd0` shares
the 0x18-byte `FclCombineSummary` with the Yajima effect readers. The
existing readers and battle result code retained their instruction bytes.
`5ae47ce74` publishes the node already returned by `003C5BB0`, as used by
retail at `0040BD40`–`0040BD48`; `nmSequence.c` and Fcl retain their bytes
and call targets.

## Gates

- Batch 1 at `5ea50975e` (upstream `4c361e5bd`): `tools/verify.py` reports
  9,825 MATCH / 4,219 NONMATCHING / 2 existing STUB / the known CRI
  `00780A20` SIZE_MISMATCH. Only the two Fcl and eight upstream promotions
  changed status since an earlier batch's last report. Plausibility, callcast, unions
  and names passed; prototype ratchet at 442 existing diagnostics. Reloc
  compared 34,277 calls (25 existing skips); literal audit checked 2,903
  distinct literals; both clean. Defuse has 0 conflicts. Both image checksums
  and Ninja audits passed; 247/247 eligible units, 26 link demotions, none in Fcl.
- Batch 2 source at `983531611`, gated at `099d44d75` (upstream `330807b36`):
  `tools/verify.py` reports 9,830 MATCH / 4,214 NONMATCHING / 2 STUB /
  the same CRI SIZE_MISMATCH. Only `003E6E80` and four upstream promotions
  changed status. Plausibility/callcast/unions and names passed; the prototype
  ratchet remains at 442. Reloc compared 34,790 calls with 25 known skips;
  2,918 distinct literals, all clean; 0 defuse conflicts. Both SHA-1 checks
  and Ninja audits passed; 247/247 eligible units, 26 demotions, none in Fcl.
  The first build at `da52aba67` had an unrelated `btlEffect.c` header-rename
  compile failure, fixed upstream before the completed gate run.
- Batch 3 gated at `b97a3e181` (upstream `af2b391f6`): `tools/verify.py`
  reports 9,833 MATCH / 4,211 NONMATCHING / 2 STUB / the same CRI
  SIZE_MISMATCH. Only `003D3D20` and two upstream promotions changed
  status. Plausibility/callcast/unions and names passed; prototype ratchet
  440. Reloc compared 35,146 calls with 25 known skips; 2,932 distinct
  literals, all clean; 0 defuse conflicts. Both image SHA-1 checks passed;
  247/247 eligible units, 26 demotions, none in Fcl.
- Batch 4 gated at `d5f15ece2` (upstream `eb2793d9e`): `tools/verify.py`
  reports 9,834 MATCH / 4,210 NONMATCHING / 2 STUB / the same CRI
  SIZE_MISMATCH. Only `003DA700` changed status or normalized diff in Fcl.
  Plausibility/callcast/unions and names passed; prototype ratchet 440.
  Reloc compared 35,282 calls with 25 known skips; 2,934 distinct literals,
  all clean; 0 defuse conflicts. Both image SHA-1 checks passed; 247/247
  eligible units, 26 demotions, none in Fcl.
- Batch 5 gated at `b8d73f53f` (upstream `59045212e`): `tools/verify.py`
  reports 9,836 MATCH / 4,208 NONMATCHING / 2 STUB / the same CRI
  SIZE_MISMATCH. Only the two targets changed status or normalized diff in
  Fcl. Plausibility/callcast/unions and names passed; prototype ratchet 434.
  Reloc compared 35,479 calls with 25 known skips; 2,939 distinct literals,
  all clean. Both image SHA-1 checks passed; 247/247 eligible units, 26
  demotions, none in Fcl. Defuse flagged one upstream call to
  `bpRoot001fef30` in `btlAction.c`; the separately merged wrapper fix is
  in `6a5df930e`.
- Batch 6 gated at `d7969fdc8` (upstream `6a5df930e`): `tools/verify.py`
  reports 9,837 MATCH / 4,207 NONMATCHING / 2 STUB / the same CRI
  SIZE_MISMATCH. Only `003E6400` changed Fcl status or normalized diff.
  Plausibility/callcast/unions and names passed; prototype ratchet 434.
  Reloc compared 35,532 calls with 25 known skips; 2,948 distinct literals,
  all clean. Defuse has 0 conflicts, both SHA-1 checks and Ninja audits
  passed; 247/247 eligible units, 26 demotions, none in Fcl.
- Batch 7 gated at `6c45fbbff` (upstream `a4542f7ce`): `tools/verify.py`
  reports 9,845 MATCH / 4,199 NONMATCHING / 2 STUB / the same CRI
  SIZE_MISMATCH. Exactly two Fcl functions changed status or normalized
  diff. Plausibility/callcast/unions and names passed; prototype ratchet
  434. Reloc compared 35,986 calls with 25 known skips; 2,967 distinct
  literals, all clean; 0 defuse conflicts. Both image SHA-1 checks and
  Ninja audits passed; 247/247 eligible units, 26 demotions, none in Fcl.
- Batch 8 gated at `ae18d8fec` (upstream `dca1f87e5`): `tools/verify.py`
  reports 9,852 MATCH / 4,192 NONMATCHING / 2 STUB / the same CRI
  SIZE_MISMATCH. Only `0040B910` changed Fcl status or normalized diff.
  Plausibility/callcast/unions and names passed; prototype ratchet 433.
  Reloc compared 36,442 calls with 25 known skips; 2,976 distinct literals,
  all clean. Defuse has 0 conflicts, both SHA-1 checks and Ninja audits
  passed; 247/247 eligible units, 26 demotions, none in Fcl.
- Batch 9 gated at `b56267715` (upstream `2441749ca`): `tools/verify.py`
  reports 9,854 MATCH / 4,190 NONMATCHING / 2 STUB / the same CRI
  SIZE_MISMATCH. Only `003DB650` changed Fcl status or normalized diff.
  Plausibility/callcast/unions and names passed; 426 existing prototype
  diagnostics. Reloc compared 36,524 calls with 25 known skips; all 2,979
  distinct literals agreed. Defuse has 0 conflicts, both SHA-1 checks
  and Ninja audits passed; 247/247 eligible units, 26 demotions, none in Fcl.
- Batch 10 gated at `a9e187b5a` (upstream `8bee8dc41`): `tools/verify.py`
  reports 9,859 MATCH / 4,185 NONMATCHING / 2 STUB / the same CRI
  SIZE_MISMATCH. Only `0040CC30` changed Fcl status or normalized diff.
  Plausibility/callcast/unions and names passed; 426 existing prototype
  diagnostics. Reloc compared 36,654 calls with 25 known skips; 2,982
  distinct literals, all clean. Defuse has 0 conflicts, both SHA-1 checks
  and Ninja audits passed; 247/247 eligible units, 26 demotions, none in Fcl.
- Batch 11 gated at `0d0c9ddf3` (clean upstream `8bee8dc41`, plus Batch 10):
  `tools/verify.py` reports 9,860 MATCH / 4,184 NONMATCHING / 2 STUB / the
  same CRI SIZE_MISMATCH. Only `0040A7F0` changed Fcl status or normalized
  diff, including parity against the integration `merged374.json`.
  Plausibility/callcast/unions and names passed; 426 existing prototype
  diagnostics. Reloc compared 36,711 calls with 25 known skips, 2,987
  distinct literals agreed, and defuse found 0 conflicts. Both image
  SHA-1 checks and Ninja audits passed; 247/247 eligible units, 26 demotions,
  none in Fcl.
