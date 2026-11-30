# Union and comma plausibility gates

`tools/plausibility_audit.py` gained two checks that reached MATCH status unseen: union dual views
(`--unions`) and comma operators in a body (`comma_expr`, part of `--gate`). This note records what the
checks found, how each finding was settled, and what they deliberately do not look at.

## The checks

- **Unions.** Every union in first-party `include/` and `src/` is laid out (natural alignment, 4-byte
  pointers, nested structs and unions flattened) and the leaves of different members that share bytes are
  compared: `int_ptr` (integer over pointer), `wide_int` (a 64/128-bit integer over a narrower, float or
  pointer leaf) and `sign_twin` (same width and offset, one signed, one unsigned). A union is exempt when its
  opening line carries `/* tagged: <field> */`. No grandfathering. Skipped as vendor: the SDK trees,
  `src/_divdi3.c` / `src/_moddi3.c` (libgcc's own `DWunion`) and `include/mw_harvest_compat.h`.
- **Commas.** A tokenizer (strings, characters, comments, preprocessor lines, bracket stack, `for` headers,
  call versus grouping parentheses, cast detection through known typedef names, initialiser and enum braces,
  declarators versus expression statements) flags a comma operator in grouping parentheses, a condition,
  an index, a `return` or an expression statement. First-party macros whose expansion holds one count at each
  use. Never grandfathered.
- **Wiring.** `ninja plausibility` runs `--gate --unions`; tests: `tests/test_plausibility_unions.py`,
  `tests/test_plausibility_commas.py` (positive and negative forms for every legitimate construct, plus a
  whole-tree union test).

## Census and disposition

| | found | settled |
| --- | ---: | --- |
| Unions with findings (first party) | 125 (823 member pairs: 58 sign_twin, 52 int_ptr, 28 wide_int unions) | 0 unexempted |
| ... tagged with their discriminant | | 25 |
| ... retyped to one real type, flattened or removed | | 100 |
| MATCH functions with a comma operator | 43 in 24 files | 0 (40 rewritten, 3 demoted) |

Demotions (every other function stayed status-identical under `tools/verify.py`):

| Function | File | Why |
| --- | --- | --- |
| `FUN_003e6e20` | `src/Event/Fcl/fclShop.c` | comma sequenced the `shop` assignment; no comma-free spelling gives retail's `and` operand order (nd 1 of 22) |
| `func_0021e170` | `src/Main/Battle/Panel/bp_tex.c` | one expression statement `nextPoint[0] = (point[0] = x, y)`; as statements MWCC hoists one store (nd 2 of 129) |
| `bppMain0020edf0` | `src/Main/Battle/Cmd/bpp_main.c` | comma sequenced a `selectedId` load ahead of the `action->unit->id` chain (nd 2 of 281) |
| `WindCreateKindEntryAlt` (`FUN_00345f00`) | `src/Graphics/Model/mdlEffect.c` | retail read the parameter word through a `u32` view of the pointer slot (nd 3 of 40) |
| `func_001a7710` | `src/Kosaka/k_clump.c` | the nine free-list heads were read as an `s32` and as a pointer so MWCC could not share the test and body loads (nd 38) |

## Tagged unions (discriminant named in the comment)

`BtlBossSlot` (`startInfo.enmUnits->encountId`), the 0xb5c boss voice scratch (`voiceUpdateFunc`),
`BtlPacketCondition::value` in five twin headers (`kind`, P4 documents it), the hit-row/recovery overlay in
four twin headers (`currState`), the camera focus/orbit/track overlay (`state`), `EvtChildPayload`
(`EvtNode.kind`), the debug-menu page overlays in `mt_evtNode.h` (`state`), `GcPoseState` / position and
rotation data (`type`, `mode`), `ScrValues` (`ScrData.stackTypes`), `YUnitWork` offset 8 and the render
collection word in `eff_afpack.c` (`KwlnTask.update`), `HsndChannelModeArg` (`startMode`), the
`EffGeometryBlock` count overlay (`kind`), `FlashParameters::unk70` (`FlashEffect.kind`), the `h_cdvd.c` slot data
(`operation`), `RpIntersection`'s payload (`type`).

## Retyped or removed, by family

- **u64 / quadword by-value puns:** `MaestroStreamDimensions` is now passed by value to
  `func_00111150/00111260/00111380` (h_perefect2, h_permixefc, datCalendar callers; `GsPackedDimensions`
  gone); `EvtMenuIconDesc` carries the `RwV2d` it really is; `CampCarouselPackedPosition`, `SceneVector`,
  `FclMiscPair`, `BtlCameraGhidraPair`, `CampBits`, `Local128` are plain pairs or gone; the dead `Vec128`
  Ghidra shims and their fake VU macros are deleted from five units (the qword copy helpers in
  `mdlEffect.c` take `u_long128 *`); `FldCameraRuntimeCmr` and `RpIntersection` lose their `u_long128`
  copy views (a 16-aligned matrix member keeps the quadword copies).
- **mdlEffect headers:** `EffGeometryBlock`, `EffParticleInstance`, `EffTrackWord`/`EffThunderWord`
  (each field gets its type), `MdlEffectEmitter`, `FlashBlock`/`FlashParameters`, Blur/Distort/Ring/Hlp/Wind/
  Source/Node/Instance/State/Clone, `MdlMatAnimAddress`: most of the 70-odd `{signedValue; value}` and
  `{handle; bytes; pointer}` unions, each retyped from retail's loads with integer uses cast at the callee.
- **Others:** `BtlSoundState` bank/age, `BtlAction` messageId/roundUpTimer, `Model.runtimeData` (the byte array and
  `animationFields` were `cueState` members under other names), `bcm_main` item list, `bp_rush`, `sfl_script`,
  `gc_pose` words, `CampMenuDrawItem::alpha`, `BsaWork` (named transition counters), `GsB270Work`, and a few
  size-pin or unused twins.

## What the checks do not flag

- Float/integer bit views of one width (`union { f32 f; u32 bits; }`, `GcPose` and `BlurFilter*` word
  unions, `EffThunderInstance::scale`) are not in the rule set; they remain and may deserve a later rule.
- A comma-free `if ((x = f) != 0)` is ordinary C and is accepted; `(x = f) == 0`-style assignments
  in index or base expressions (`rec[n = persona->charId]`, `(entries = scr->entries)[i]`) were used where
  statements did not match; they are not flagged.
- `protos_lint --gate`, `ninja reloc/literals/defuse/names` and the image checksums stay green; `link_report`
  shows 27 demoted functions, the baseline set by the pending `gPI` reference in `k_draw.c`, none from this
  batch.
