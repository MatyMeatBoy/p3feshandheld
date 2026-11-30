# Facility recoveries 4

## Facility translation unit

`src/Event/Fcl/fclFacility.c` builds the nine marked parts of the retail facility
unit. The linker places one run, `0x003C8400`–`0x00417160` (exclusive). The
part names are preserved for source work; `fclCombineEffect.c` has no marked
definitions and is not a part of this unit.

The checked-in unity probe (`python tools/fcl_unity.py --out build/fcl-unity`)
reduced the reconstructed compiler diagnostic count from 473 to 0. The first
clean compile still exposed four caller/definition register-width differences;
those were resolved before switching the build. See `docs/tu_census.md` for the
intermediate counts.

## Verification inventory

The baseline (the baseline report) has 509 MATCH / 192 NONMATCHING among the
701 facility addresses. The only changed status is `FUN_0040b840` at `0040B840`,
NONMATCHING → MATCH after typing the persona panel and its signed byte count
and index. No original MATCH was lost or demoted.

| Part in `src/Event/Fcl/` | MATCH | Assembly-only NONMATCHING | Guarded NONMATCHING draft | Conversion commit |
| --- | ---: | ---: | ---: | --- |
| `fclMisc.c` | 72 | 18 | 1 | `83069f274` |
| `fclBankManager.c` | 17 | 3 | 0 | `0a0130fde` |
| `fclCombine.c` | 27 | 6 | 1 | `f02cea0f5` |
| `fclCombineMisc.c` | 22 | 13 | 4 | `41a52ca53` |
| `fclCombineList.c` | 53 | 18 | 3 | `2278b1696` |
| `fclShop.c` | 101 | 6 | 0 | `f578962d5` |
| `fclShopMisc.c` | 186 | 75 | 12 | `c9582bbea` |
| `fclDrawSprite.c` | 1 | 10 | 0 | `b19e0d5c7` |
| `fclShopBGManager.c` | 31 | 21 | 0 | `fc4f791ad` |
| **Total** | **510** | **170** | **21** | |

The 170 raw bodies were replaced with `INCLUDE_ASM`; each part was verified
against the same owning unit before the next part was changed. All 21 typed
drafts keep their guards and residual notes. No raw body had to be retained to
protect a matched caller.

## Layouts and ABI fixes

- Shop: separate root, sequence, item trade, picker, comparison, party selector,
  title, stock and result work. Typed `NmContext*` and `KwlnTask*` owners replace
  integer carrier declarations. The shop main record remains 0x9c bytes.
- Fusion: shared 0xe0-byte `FclBankWork`; one `FclList` definition; the ordinary
  `DatPersonaWork` and `FclCombineResult` layouts replace parallel result types.
- Animation and draw: one result stream and animation preset layout, explicit
  extra-byte counts, real `UiSprite` and sprite-pack file descriptors. The
  linked build uses the same analysis object as verification.
- Callback wrappers now forward return values consumed by their retail callers.
  In `003D7A30`, forwarding the narrow result directly preserves retail's call
  without a redundant sign extension.

## Gates and commits

- `bb9ebcf8c` repaired the inherited shop split; `019e8ad26` added the reusable
  unity compiler probe.
- `ac456cc40` through `2d749d3ed` reconcile declarations and object layouts;
  `018105542` contains the sole MATCH promotion.
- `8d75839c6` resolves four unity-only regressions; `6554abeaf` switches the
  verification and build graph to the actual unit. At that milestone, full
  verification reported 9309 MATCH, 4736 NONMATCHING, 2 STUB and the pre-existing
  `FUN_00780a20` SIZE_MISMATCH. Plausibility, names, defuse, reloc and literals
  passed; the retail checksum passed. The link report had 247/247 eligible
  units, 26 demotions and none in Fcl.
- After conversion, the owning-unit verify and plausibility gate still pass.
  The repository-wide prototype ratchet excludes the Fcl batch; running the
  linter explicitly on Fcl measured 208 undeclared-call diagnostics before
  conversion and 95 after it.
