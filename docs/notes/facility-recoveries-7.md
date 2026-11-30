# Facility recoveries 7

`src/Event/Fcl/fclFacility.c` is one retail translation unit. The included parts
below are source ownership, not independently compiled units. The initial
`tools/verify.py` scan had 556 MATCH / 146 NONMATCHING over 702 addresses, of
which 137 were assembly-only. The current scan has **580 MATCH / 122
NONMATCHING**, with **24 of 146 recovered** and no loss of a previous MATCH.

## Recoveries

| Address | Included source | Reconstruction |
|---|---|---|
| `003F7890` | `fclShopMisc.c` | Use the selected item's signed quantity and the two three-sprite layouts from `006AEFF0`. The formatter is `%2d` at `007CD954`. The callback uses the word alpha and the real list owner/node arguments. `1ecc8c4dd` |
| `003F0EC0` | `fclShopMisc.c` | Select the tier flags from five typed equipment categories in retail switch order. Fcl's `00170ED0` calls pass unreduced IDs; the real pointer-returning callee narrows the ID internally. Keep one old-style declaration in this TU. The sole tier caller promotes a signed item ID (`lh` at `003EA388`, extension at `003F1248`); the five previously matched wide-ID calls and the typed category result in `003FE690` are unchanged. `4bf2e6382` |
| `004138E0` | `fclShopBGManager.c` | Use the spinning emblem's phase, timer, signed alpha and pose index. The angle pair at `007CDA08` is −π/4 and zero. Read the start from a typed pose pointer, the endpoint from the indexed table, and return distinct running/finished results. The existing draw remains MATCH under the signed alpha field. `1e98f349a` |
| `003FD570` | `fclShopMisc.c` | Build the party equipment list from the eleven word flags at `006AF140`. Type the member's keys and menu pointer; use a word PC ID consistently through `003FE020`, `003FD730` and the assembly-owned `003F1DC0`. The two existing definitions and their callers stay MATCH. Scoped propagation retains the stack address of the current flag (nd 191 → 0); declaration order supplies retail's saved-register order. `51a60754e` |
| `003F7C60`, `003FCAD0`, `003FD030` | `fclShopMisc.c` | Use the typed item, active node and list mode. The message key holds two halfwords (ID and effect); mask both fields in the shared format macro. The previously matched `00416B90` uses the same format for its R/G and B halves and remains exact with the macro. Omitting the low-half mask gave a direct load in place of retail's load and move. `e70607308` |
| `00415C30` | `fclShopBGManager.c` | Use five automatic draw callback arrays and the five `{NULL, count}` descriptors at `006B16E0`. The callback arrays correspond to `007CDA28`, `007CDA30`, `006B16C8`, `007CDA38` and `007CDA40`. Four input registers are unused by the individual layers, but the dispatch uses the real shared title draw signature and all seven callback targets remain MATCH. `82e323c08` |
| `003F7A80` | `fclShopMisc.c` | Use the real signed item ID lookup and take its byte effect result. Distinguish the built-in effect (`0xff`), no effect (`0`), and a specific override. Reuse the two-halfword message key. `f112c3838` |
| `003DF220` | `fclCombineList.c` | Initialize the fusion animation node's two presets. The orbit radius is 464.0 and its reference height is 504.0; only the second preset sets the orbit flag. The assertion filename comes from `006A6020`. `13fc3e465` |
| `00414FE0` | `fclShopBGManager.c` | Animate the same five layouts the draw dispatcher uses, with four poses per layout. Copy the initial pose, interpolate x/y/alpha/scale, and track each row's completion. Staged seed pointer and pose offsets recover the 320 instructions. The owned jump table was still nd 8 until the cases were ordered by the ten targets at `007BC050`, grouping the two modes of each layout. Pose data are from `006B14F0` through `006B16A0`. `6ef12c2b2` |
| `003F4870` | `fclShopMisc.c` | Draw the typed item panel, strut and scroll thumb. The thumb coordinates precede the shared zero depth/angle local, and scoped level 1 yields nd 355 → 0. Treat the `003C6E10` command state as `u32`, matching the masked word that it returns. Both `nmCmdList.c` and all existing Fcl callers kept their statuses. `1af14fea1`, `f2a9afd52` |
| `003DF4A0` | `fclCombineList.c` | Tick a typed fusion animation node. Use the four transition phases plus the hold states, stage each sine interpolation's displacement, and refetch the signed orbit angle after storing it. The jump table at `007BB8E0` and all 392 instructions match. `68c5d96cb` |
| `003F5F50` | `fclShopMisc.c` | Draw the status panel with typed item stats and four position pairs from `006AEF50`, mask at `007CD920` and icon table at `006AEF60`. Stage the icon index with the genuine coordinate and alpha, preserving argument order under scoped propagation (nd 11 → 0). Share the four-byte `%d` at `007CD900` with `003F5AB0` and `003F5D10`; pooling with the other `%d` at `007CDA50` masked a relocation conflict in the original text match. The non-const array emits retail's GP-relative access (the const versions scored nd 150 in all three draws). `25fff172b`, `76925a549` |
| `00414E10` | `fclShopBGManager.c` | Draw six layouts with the real shared title callback signature; `006B1904`–`006B1924` pairs this draw with `00413B70`. Use the six descriptors at `006B14C0` and separate singleton callback presets. The existing nameplate reads the recovered selected-item member. `163e3d8fe` |
| `00413B70` | `fclShopBGManager.c` | Restore the six-layout pose animation and its 12-entry event table at `007BC020`. Copy the selected item where retail supplies it and share the scoped pose seed operation with the five-layout updater. The six pose arrays span `006B1190`–`006B1460`; the 353 instructions and the owned table match without pragmas. `c7c04858c` |
| `003F55B0` | `fclShopMisc.c` | Draw the typed stock item row, including selection, dimming, availability icons and price. Use the same `007CD900` format and the correct text renderer at `003B2CB0`. Callers pass the list owner and node as pointers. `18956fb7e` |
| `003FCDC0`, `003FD320` | `fclShopMisc.c` | Reuse the typed equipment name/stat renderer. Each callback supplies its own two-word font preset, at `007CD958` and `007CD960`; putting the initializer in the shared inline body pooled those addresses and caused link demotions. The text call is `003B2CB0`, and scoped propagation preserves the staged name and stat-font slot (nd 215 → 0). `18956fb7e` |
| `00415DC0` | `fclShopBGManager.c` | Seed and interpolate the six comparison layers from the 24 poses at `006B1710`. Copy the selected item, comparison Persona, equipped item and date into one work record shared by seven existing draw callbacks. The context getter at `003E0940` returns its actual `NmContext *`; it and all existing callers stay MATCH. `18956fb7e` |
| `003D71D0`, `003D8230` | `fclCombineMisc.c` | The new fusion result check and the owned-Persona lookup both pass promoted unsigned IDs (register setup at `003D7250`/`003D7268`, `lhu` at `003D8238`). The real pointer-returning `001749A0` narrows to a signed halfword at `001749B8`/`001749BC`. Replace three narrow prototypes with one old-style Fcl declaration; both functions match without pragmas. `460a551ba` |
| `00411EE0` | `fclShopBGManager.c` | Draw five fading icons from the IDs at `006B0050` and scale at `007CAEF8`. The fourth icon temporarily changes Z write/test and the GS alpha test through the real RenderWare device setter. Assemble TEST and ALPHA payloads with the SDK macros; scope propagation to keep the sprite ID before rotation and origin setup (nd 8 → 0). `9bdd1fee8` |
| `00413680` | `fclShopBGManager.c` | Draw three typed emblem sprites with two sets of IDs (`006B1178`). The first two use the trig projections from the degree scale at `007CAEF4`; the last uses its own scale twice. Reuse the paired IDs through a typed table slot and scope propagation to keep the draw setup (nd 29 → 0). `5ee960525` |

## Measured residuals
- `003F4350` / `003F45E0`: the same typed slider family measured nd 45 at
  162/162 (seven aligned edits each). Staging positions and the shared zero
  argument as in `003F4870` reduces both to nd 3. Retail's y-coordinate spill
  uses `sq`/`lq` where the natural scalar uses `sw`/`lw`. No artificial wide
  local was landed.
- `003F2DC0`: a typed ownership scan and price check measured nd 159. The
  halfword count was extended at each increment and the grouped switch cases
  were ordered differently. Independently, retail passes its two-halfword
  stock key from a stack word; the current external API takes `u32`. Its
  existing callers use a pointer pun; no new occurrence was added.
- `003F04F0`: typed date bitfields, signed and unsigned field variants, and
  early-return/switch forms measured nd 246 at 128/124 instructions. Byte and
  halfword sign extraction and the story-flag join differ. No raw bitfield
  address view was added.
- `004044C0`: a typed requested slot and a staged reward value measured nd 55
  at 67/67 instructions (six aligned edits). Retail preserves the scaled
  index across the first call and pairs it with a fresh shop table load.
  The near-exact legacy raw-stride spelling was not used.
- `0040A5B0` / `0040A640`: typed list rows and persona table indexing reached
  nd 15 / 19. Retail reloads the two record pointers in a different order and
  adds the shared arcana member offset before scaling either index.
- `00414320`: direct float-to-byte casts recover both unsigned conversion
  paths (nd 184 → 14 at 119/119). Retail preserves the source FPR through
  both conversions; b210 copies it in the first and clobbers it in the last.
  No hand-expanded conversion was landed.
- `003FBC00`: typing the picker and staging the arrow draw arguments gives
  nd 11 at 156/156 (two aligned edits). Retail computes the scaled layout
  index before the zero depth and alpha setup; the clean forms schedule it
  afterward. No byte-offset table access was used.

## Gates

- Batch 1 (through `e70607308`, upstream `1755797cd`): 9,448 MATCH, 4,596
  NONMATCHING, 2 existing STUBs, and the existing CRI `00780A20` SIZE_MISMATCH.
  Plausibility/callcast/unions and name gates clean. Prototype ratchet passes
  with 496 existing diagnostics. 29,074 compared call relocations (25 existing
  skips) and 2,301 distinct literals; no mismatches. Defuse clean, both image
  SHA-1 checks OK. 247/247 eligible units and 26 link demotions, none in Fcl.
- Batch 2 (through `f112c3838`, upstream `f6a16c25f`): 9,451 MATCH,
  4,593 NONMATCHING, 2 existing STUBs and the same CRI size mismatch. Clean
  plausibility, names, prototype ratchet (492 diagnostics), defuse, both
  checksums, 29,108 compared call relocations and 2,308 distinct literals.
  247/247 eligible units and 26 demotions, none in Fcl.
- Batch 3 (through `f2a9afd52`, upstream `99b702cb3`): 9,460 MATCH,
  4,584 NONMATCHING, 2 existing STUBs and the same CRI size mismatch. Clean
  plausibility, names, prototype ratchet (492 diagnostics), defuse, both
  checksums, 29,251 compared call relocations and 2,323 distinct literals.
  247/247 eligible units and 26 demotions, none in Fcl.
- Batch 4 (through `76925a549`, upstream `24f993436`): 9,470 MATCH, 4,574
  NONMATCHING, 2 existing STUBs and the same CRI size mismatch. Clean
  plausibility, names, prototype ratchet (474 diagnostics), defuse, both
  checksums, 29,326 compared call relocations and 2,345 distinct literals.
  247/247 eligible units and 26 link demotions, none in Fcl. The facility
  result stayed 572 MATCH / 130 NONMATCHING after separating the formats.
- Batch 5 (through `18956fb7e`, upstream `832d06b20`): 9,475 MATCH, 4,569
  NONMATCHING, 2 existing STUBs and the same CRI size mismatch. Clean
  plausibility, names, prototype ratchet (474 diagnostics), defuse, both
  checksums, 29,377 compared call relocations and 2,354 distinct literals.
  247/247 eligible units and 26 demotions, none in Fcl.
- Batch 6 (through `460a551ba`, upstream `033ce95f3`): 9,485 MATCH, 4,559
  NONMATCHING, 2 existing STUBs and the same CRI size mismatch. Clean
  plausibility, names, prototype ratchet (472 diagnostics), defuse, both
  checksums, 29,446 compared call relocations and 2,357 distinct literals.
  247/247 eligible units and 26 demotions, none in Fcl.
- Batch 7 (through `5ee960525`, upstream `0581f5cc4`): 9,489 MATCH, 4,555
  NONMATCHING, 2 existing STUBs and the same CRI size mismatch. Clean
  plausibility, names, prototype ratchet (472 diagnostics), defuse, both
  checksums, 29,497 compared call relocations and 2,361 distinct literals.
  247/247 eligible units and 26 demotions, none in Fcl.
