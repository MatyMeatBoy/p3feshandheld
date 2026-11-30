# Facility recoveries 8

The owning unit is `src/Event/Fcl/fclFacility.c`. The batch began at 580 MATCH /
122 NONMATCHING over 702 functions. Of the initial failures, 115 were
assembly-only and seven had C drafts. Batch 1 recovered five assembly-only
functions. Batches 2–7 recovered another 23, leaving **608 MATCH / 94
NONMATCHING**, with no loss of a prior Fcl MATCH.

## Recoveries

| Address | Included source | Reconstruction |
|---|---|---|
| `003F9B20` | `fclShopMisc.c` | Filter a stock row by current ownership. Retail inlines the existing `003F1910` ownership scan here but calls it three times in `003FEE40`. Callee-scoped `auto_inline on` (nd 7 → 0) and caller-scoped `dont_inline on` (nd 715 → 0) preserve both shapes. |
| `003FE3E0` | `fclShopMisc.c` | Build the landmark item list using the shared ID preset at `006AF180`. `003F2240` receives a word ID and returns a word result, evidenced by the setup/test at `003FE514`/`003FE440` and `003F9EE4`/`003F9EF0`; it narrows the item ID internally. The callee remains MATCH. |
| `003FEF30` | `fclShopMisc.c` | Build the current offer list from the typed configuration at `006AD4A0`, then filter it against the saved shop date. The `003FF150` result is an actual list context. Scope the extra-entry counter to the default-offers arm. |
| `003FF150` | `fclShopMisc.c` | Read the eight-byte saved date record, temporarily apply its shop flags using the signed IDs at `006ACC60`, build the corresponding offers, and restore the live flags. Share the live flag scan with `003F2510` (status unchanged). Scoped loop invariants retain the saved offer rank as the bound (nd 312 → 0). |
| `0040C6F0` | `fclShopMisc.c` | Create the typed result task and seed the gated list at `006A5390`. The special mode uses the eight word slots from `006AF930` and five initial animation events; the ordinary mode uses six. The bounds assertion reads the shop filename at `006AEDE8`. |

| `003F86A0` | `fclShopMisc.c` | Dispatch stock rendering by command-list phase. Shift both incoming coordinates for the moving arm and read the three four-icon presets at `006AEEE0`. |
| `003F8A00`, `003F8E10` | `fclShopMisc.c` | Share the typed sliding stock callback. Each uses its own cursor sprite, and the item and cursor keep their own fade clocks. Scoped propagation retains the stage ordering (nd 9 → 0 in each). |
| `003F9220` | `fclShopMisc.c` | Render the badge-free stock row, incrementing both coordinates for the shifted arm. Use a separate cursor fade step from the row slide step (scoped propagation, nd 9 → 0). |
| `004113F0` | `fclShopBGManager.c` | Tick the four fading icons and finish when all four signal completion. Stage the counters in frame-update order and scope loop invariants to retain the fade constants (nd 335 → 0). |
| `00411790` | `fclShopBGManager.c` | Use the five-icon background state, typed start positions, signed hold/fade counters and the drift vectors at `006B0020`. Preserve the conditional resets and the signed alpha interpolation. |

| `003D38B0` | `fclCombine.c` | Project the typed fusion orbit through the four-quadrant switch and the retail matrix/projection calls. The caller dispatches the other orbit phase through `003E0680`. |
| `00410A10` | `fclDrawSprite.c` | Draw the rotating sprite in four orientations. Declare the saved float locals in alpha, scale, angle order; no pragma. |
| `004120A0`, `00412610`, `004131A0` | `fclShopBGManager.c` | Advance the two typed keyframe phases per background, sharing the signed-alpha `FclShopBgSprite` record with the draw callbacks. Keep separate phase counters and scope loop invariants (nd 124 → 0 in each). |

| `003DCFB0` | `fclCombineList.c` | Draw the variant fusion badges using the signed callback flags and independent alpha snapshots. Scoped propagation off: nd 357 → 0. |
| `003F4A90` | `fclShopMisc.c` | Draw the panel style groups with a typed pose; stage the incoming alpha fade before reading the pose opacity. |
| `003F6F20` | `fclShopMisc.c` | Draw the equipment detail panel with signed stat-index pairs, including unavailable stats and separate dimmed-row positions. Scoped propagation off: nd 212 → 0. |
| `003F9510` | `fclShopMisc.c` | Choose the stock row renderer and cursor sprite by mode, then retain the distinct slide and fade phases. Scoped propagation off: nd 39 → 0. |
| `00403F20` | `fclShopMisc.c` | Validate or claim the tagged shop reward; recover the signed bitfields in the packed item value and preserve argument setup order (scoped propagation off, nd 9 → 0). The Fcl declaration of `00170C00` preserves the retail caller widths at `003F17CC` and `00403FD4` without changing the owner. |

| `003EDFC0` | `fclShop.c` | Recover the gated result menu's phase machine with typed list state and the row's message ID. |
| `003F7D50` | `fclShopMisc.c` | Render the card row on entry with independent row-slide and cursor fade steps, and select the renderer for the row mode. Scoped propagation off: nd 9 → 0. |
| `00402510` | `fclShopMisc.c` | Compare the packed equipment ID, rank and effect to a candidate slot while honoring the comparison flags. The equipment type and slot arguments both use word width. |

| `003FD990` | `fclShopMisc.c` | Update the party equipment menu with the typed pad fields, preserve the selected `NmNode.id` across L1/R1 member changes, and use a separate iterator on cancel. |
| `003FDCC0` | `fclShopMisc.c` | Render the party badge, member name or equipment list by result mode. Scoped propagation off: nd 13 → 0. |

| `003CFB50` | `fclMisc.c` | Advance each occupied bank slot's five-frame slide/fade phases. The position argument is a real by-value `RwV2d`, initialized with zero Y. |
| `003F9E30` | `fclShopMisc.c` | Build and sort the stock menu, then install three 16-byte-aligned callback tables from the retail presets. |

Source commits: `b8eb9ea98` (batch 1), `e1eb7a58b` (batch 2), `f2437e8d0`
(batch 3), `8e8708e89` (batch 4), `085626d74` (batch 5), `b6181cbee`
(batch 6), `28c11019d` (batch 7).

Batch 7 also includes two ABI fixes with no status changes: `2c9cc6a9f` makes
`003C7000` pass the comparator and reserved word on to `003C4FC0` and types
the Fcl comparators; `88543d4c7` passes the BMD argument of `003C94E0` to
`itfMesMngInitialize`.

## Measured residuals

- `003D84C0`: typed recipe-set fields and an inline result-flag check reach
  nd 10 (92/92 instructions). The incomplete material scan is dead in retail:
  `003D84E0`–`003D8504` retains its counter, unlike `003D8630` which uses its
  output. Remaining differences are the saved registers for the two counters
  and the flag default. The shared public helper did not inline here.
- `003D8630`: nd 293 with the typed slots and recipe rows. Retail uses separate
  count/pointer base materializations and passes a signed ingredient count to
  `003D5A40`; the current declaration's unsigned count and the loop frame
  remain unresolved.
- `003D6F80`: typed result and ingredient IDs reach nd 59 (125/125). The ID
  gets a second halfword mask just after the lookup in retail and the last
  range guard differs in allocation. No redundant source mask was used.
- `003D72F0`: typed accident-rate field and rule table reach nd 150. Retail
  separately materializes the two fields of its one-entry rule table and
  leaves the loop and signed-halfword sentinel visible.
- `00412BC0`: the typed pose draft reaches nd 4 at 273/273 instructions.
  The half-pi/scale-increment FP allocation still differs; not promoted.
- `003DCC90`: nd 4 at 200/200 instructions. Both sprite-style additions use
  the opposite operand order in the typed draft; cast and staging probes did
  not change it. `003F61D0`/`003F67E0` reach 2/4 instruction edits, both in
  forming the typed stat selector address. `003F4350`/`003F45E0` reach nd 3
  each; the typed scalar slider Y spills as a word instead of a quadword.
- `003F7390`: inlining the stock count helper reaches nd 15 at 229/229
  instructions. The outer row index and draw X occupy the opposite saved
  registers in every typed variant tried.

## Gates

- Batch 1 at `0f1938755` (upstream `da6f22d90`): full verification 9,502
  MATCH / 4,542 NONMATCHING / 2 STUB / existing CRI `00780A20` SIZE_MISMATCH.
  Versus the previous full report, only the five Fcl and eight upstream
  promotions changed status. Plausibility/callcast/unions and names clean;
  prototype ratchet passed with 471 existing diagnostics. 29,672 call
  relocations compared (25 existing skips), 2,365 distinct literals, and
  zero mismatches or defuse conflicts. Both SHA-1 checks OK; 247/247 eligible
  units and 26 link demotions, none in facility code.
- Batch 2 at `9c4dff0b0` (upstream `297f3e6e8`): full verification 9,517
  MATCH / 4,527 NONMATCHING / 2 STUB / the same CRI size mismatch. Only the
  six Fcl and nine upstream promotions changed status. Clean plausibility,
  names, prototype ratchet (471 existing diagnostics) and defuse (zero).
  29,841 call relocations compared (25 existing skips), 2,371 distinct
  literals, zero mismatches. Both SHA-1 checks OK; 247/247 eligible units
  and 26 link demotions, none in Fcl.
- Batch 3 at `10bb48f20` (upstream `ad5bea3e2`): full verification 9,523
  MATCH / 4,521 NONMATCHING / 2 STUB / the same CRI size mismatch. Only the
  five Fcl recoveries and upstream `0011B420` changed status. Plausibility,
  callcast, unions, names and defuse had zero findings; the prototype ratchet
  passed with 471 existing diagnostics. 29,877 call relocations compared
  (25 existing skips), 2,378 distinct literals, zero mismatches or unresolved
  literals. Both SHA-1 checks OK; 247/247 eligible units and 26 link demotions,
  none in Fcl.
- Batch 4 at `5e5b1e37c` (upstream `6dc4ec1fb`): full verification 9,531
  MATCH / 4,513 NONMATCHING / 2 STUB / the same CRI size mismatch. Only the
  five Fcl and three upstream promotions changed status. Plausibility,
  callcast, unions, names and defuse had zero findings; the prototype ratchet
  passed with 471 existing diagnostics. 29,996 call relocations compared
  (25 existing skips), 2,386 distinct literals, zero mismatches or unresolved
  literals. Both SHA-1 checks OK; 247/247 eligible units and 26 link demotions,
  none in Fcl.
- Batch 5 at `778638312` (upstream `d93b65a54`): full verification 9,543
  MATCH / 4,501 NONMATCHING / 2 STUB / the same CRI size mismatch. Only the
  three Fcl and nine upstream promotions changed status. Plausibility,
  callcast, unions, names and defuse had zero findings; the prototype ratchet
  passed with 470 existing diagnostics. 30,110 call relocations compared
  (25 existing skips), 2,389 distinct literals, zero mismatches or unresolved
  literals. Both SHA-1 checks OK; 247/247 eligible units and 26 link demotions,
  none in Fcl.
- Batch 6 at `eb7e2036b` (upstream `cc8579f78`): full verification 9,556
  MATCH / 4,488 NONMATCHING / 2 STUB / the same CRI size mismatch. Only the
  two Fcl and eleven upstream promotions changed status. Plausibility,
  callcast, unions, names and defuse had zero findings; the prototype ratchet
  passed with 468 existing diagnostics. 30,221 call relocations compared
  (25 existing skips), 2,397 distinct literals, zero mismatches or unresolved
  literals. Both SHA-1 checks OK; 247/247 eligible units and 26 link demotions,
  none in Fcl.
- Batch 7 at `a52129b91` (upstream `43b6e5219`): full verification 9,564
  MATCH / 4,480 NONMATCHING / 2 STUB / the same CRI size mismatch. Only the
  two Fcl and six upstream promotions changed status. Plausibility,
  callcast, unions, names and defuse had zero findings; the prototype ratchet
  passed with 468 existing diagnostics. 30,293 call relocations compared
  (25 existing skips), 2,415 distinct literals, zero mismatches or unresolved
  literals. Both SHA-1 checks OK; 247/247 eligible units and 26 link demotions,
  none in Fcl.
