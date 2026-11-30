# Facility recoveries 6

The facility builds as one translation unit, `src/Event/Fcl/fclFacility.c`.
The 162 functions in the batch list, plus `003E6E20` (assigned after the
comma-operator cleanup), started at 538 MATCH / 163 NONMATCHING. The current
facility is **556 MATCH / 146 NONMATCHING** over 702 functions: 17 of 163
recoveries plus one newly identified callback. No existing MATCH was lost.

## Recoveries

| Address | Included source | Source shape |
|---|---|---|
| `003C8400` | `fclMisc.c` | The pending-list payload is the very same `FclAssistSlot`; remove the duplicate view. Inline the early-return slot lookup and reload the list for allocation. Both assertion filenames are read from retail. `bfdf852ab` |
| `003E6E20` | `fclShop.c` | Nested guard and early true return, with `shop` and its flags read in the inner block. No comma or pragma. `3a4a6d61f` |
| `003F06E0` | `fclShopMisc.c` | Walk the typed dialogue rows; the two special tests each skip the row if `003F03E0` returns nonzero. Its signed word return is already extended by the callee; exposing that width preserves the owner and other callers. `d2dd6510a` |
| `003FF460` | `fclShopMisc.c` | Compare the four signed item statistics in retail order, drop rows with no matching candidate, and consume the comparison row. The lookup is assigned in the `if`, keeping both its early test and its later node pointer. `fccb029a9` |
| `003FFA20` | `fclShopMisc.c` | Use the signed halfword fade fields and the linear or cosine scale/alpha curve. Scoped propagation keeps the staged elapsed time and half-pi load (nd 14 → 0). `fccb029a9` |
| `004008F0` | `fclShopMisc.c` | Switch on live list count to draw the three badge pairs; expire markers using their typed row and advance the cursor before removing the old node. `fccb029a9` |
| `00400A90` | `fclShopMisc.c` | Compute the selected-row slide from the manager's frame and duration, then apply the row's dim flag. Use the real signed coordinates and float scale of `003FF630`, with scoped propagation (nd 66 → 0). `fccb029a9` |
| `00400B90` | `fclShopMisc.c` | Dispatch the three draw states; one inline helper serves both stationary states. Scoped propagation preserves the placement of the scale and draw arguments (nd 76 → 0). `fccb029a9` |
| `004045D0` | `fclShopMisc.c` | The slot's two required flags live at `+4`; test those and the date range before adding the row. Keep both the list cursor and the candidate reloaded after the scenario check. `646754d38` |
| `0040EC50` | `fclDrawSprite.c` | Format digits and optional separators, align the run, and invoke the real glyph callback with its glyph index, run length and user data. The parse block scopes the input index and separator count, and the output count declaration precedes the draw cursor. Scoped loop invariants retain the width product and grouping flag (nd 413 → 0). `b0895b630` |
| `00410D30` | `fclDrawSprite.c` | Initialize the title row's Maestro task with the canonical API; reload the flags from its definition after configuring the task. `8ec10a190`, then real title arguments in `43f13617c` |
| `00410E70` | `fclShopBGManager.c` | Switch on the result of the Maestro event handler. Tick the typed frame field before each division and finish the fade at its signed duration. `43f13617c` |
| `00416240` | `fclShopBGManager.c` | Typed item nameplate with separate coordinates for the icon cluster and border. `8dc2d2cd8` |
| `004163F0` | `fclShopBGManager.c` | Typed skill/cost record, text row and definition element; separate coordinates for the closing sprite group. The format is `%d` at `007CDA50`. `79a28a16a` |
| `004167D0` | `fclShopBGManager.c` | Read both 0x1c-byte compared items and use the text offsets from `007CDA58`. Keep the equipped column's horizontal offset staged before its base; scoped propagation (nd 9 → 0). `477258951` |
| `00416D20` | `fclShopBGManager.c` | Render the month and day from their signed bytes, reload the ones digit after rendering the tens digit, and prepare the weekday depth before the nested calendar calls. `477258951` |
| `00417030` | `fclShopBGManager.c` | Typed title-row callback dispatch; an automatic table of six draws reproduces `006B1830`. Its dispatch record is `{NULL, 6}` from `007CDA60`, patched with the copied table. The paired update selects between two poses by the low mode bit. All six real callbacks use the same signature. `ed143490a` |

`004110E0` is `fclShopTitleNoDraw`, a separate return-zero callback (not a
padding tail of `00410E70`). The first of 19 aligned pointers to it is
`006AFDAC`, in the draw slot of a `006AFC90` title definition. The same record
names `00410E70` and `00410D30`. `43f13617c` registers and defines the callback;
`46c6ded50` regenerates the authoritative windows with
`tools/reconcile_function_boundaries.py`. The analysis object holds the actual
0x264- and 0x0c-byte symbols. The link layout failure before regeneration was
stale window metadata (0x280 window encompassing the new entry), not an
oversized object section or compiler padding bug.

### Status-neutral cleanup

- `b99d3fd9f`: retire the unused `003C7070` quaternion alias after its shared
  prototype landed upstream.
- `378cccb5d`: adopt `frFontDrawTextEffect` from `frTagTable.h` and remove the
  unused `003B32D0` alias pair. `DAT_007CE4E4` now points to 17-byte text rows,
  not glyph sets. `003F5830` keeps the two real character conversions at the
  individual draw sites by staging the position, scale and signed byte before
  the call (scoped propagation, nd 164 → 0). Its local cost-character preset is
  the two words `{2, 1}` at `007CD908`; the old float/word overlay is gone.
  `tools/verify.py` reports all 702 facility statuses unchanged.

## Measured misses

- `00414320`: ordinary C unsigned conversion of faded alpha reaches nd 216
  with 115/118 instructions. Retail masks alpha within both arms of each
  float-to-u32 conversion. The canonical `u8` alpha parameter leaves a shared
  narrowing after the arms, and scoped pragmas did not close that gap.
- `003D6C90`: the four real chance thresholds are reconstructed; both
  mode-2 arms consume a random roll with a zero threshold. Natural switches
  reached nd 124, but the compiler deleted the rest of the zero-chance
  arithmetic; none of the measured pragma versions reproduced the full tail.
- `00402510`: nd 169 on a typed equipment comparison. The caller needs
  deferred callee results from its canonical signed/byte contracts to line up
  with retail's explicit narrowing; direct return tests still move multiple
  extensions and blocks. No ABI changes were made for it.
- `003DD800`: nd 127, 118/119 instructions. The apparent flag inversion in the old draft was corrected in scratch, and retail clearly expands both the lookup and its guarded accessor (assert lines `0x438` and `0x411`). Nested inline helpers leave a call to the accessor, while a typed flattened version retains different join branches. The existing assembly fallback remains unchanged.
- `003FBC00`: nd 27 and six edits, 156/156 instructions. The copied 9×4 sprite table at `006AF0B0`, signed alpha and 16-byte formatter buffer give the correct frame. Staged depth and color move the first pair of sprite loads into place, but the first scaled index then appears two words late. The two arrow calls still materialize x before rather than after the loaded sprite ID. The typed array/record and pointer variants did not close both ordering differences.
- an earlier batch's deferred persona-getter, comparator and other recorded misses remain
  unchanged unless listed above.

## Gates

| Batch | Full MATCH / NONMATCHING | Calls compared | Distinct literals |
|---|---:|---:|---:|
| Through `46c6ded50` | 9377 / 4669 | 28064 | 2201 |
| Through `fccb029a9` | 9388 / 4658 | 28159 | 2206 |
| Through `646754d38` | 9399 / 4647 | 28252 | 2231 |
| Through `477258951` | 9409 / 4637 | 28459 | 2242 |
| `286b382a6` | 9419 / 4627 | 28629 | 2248 |
| `9bb93dd1b` | 9421 / 4625 | 28644 | 2249 |
| `61039759c` (latest verified merge) | 9423 / 4621 | 28702 | 2254 |

Each completed batch has 2 existing STUBs and the pre-existing CRI
`00780A20` SIZE_MISMATCH (the reason for the full verifier's exit 1).
The first batch's image/link reports are from after regenerating the
boundary metadata. Names, plausibility/callcast/unions, prototype ratchet,
relocation, literal and defuse gates pass. Latest: 0 plausibility findings,
0 unexempted union findings, 514 prototype diagnostics in the existing
ratchet; 25 pre-existing skipped calls and no mismatches; 0 literal
mismatches and 0 defuse conflicts. Both image SHA-1 checks pass; 247/247
eligible units, exactly 26 link demotions and none in Fcl. The independent
`nmCmdList.c` and `y_timeLimit.c` compile regressions seen at `053798aeb`
are fixed upstream (`580b1fa92` and later).
