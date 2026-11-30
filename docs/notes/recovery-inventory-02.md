# Recovery inventory 02

Each address reached `MATCH` in owning-unit `tools/verify.py` and source/relocation gates. This table records the predecessor's 25 targets; see [`batch-continuation.md`](batch-continuation.md) for 13 more, 38/120 cumulatively. Do not count upstream changes as batch work.

| Address | Recovery |
| --- | --- |
| 00197350 | `kwlnInitRenderer`: typed renderer/callback initialization and compiler-visible engine state. |
| 001d6630 | Field camera rotation: typed unit and camera, structured angle wrap, real software-double `fabs`/comparison. |
| 002a54f0 | `btlCameraFrameAction`: typed frame blend, preserving the evidenced uninitialized wide-path stack read. |
| 002b2060 | Typed camera callback/state flow and scoped code-generation settings. |
| 003164f0 | Typed RMD scale chunk and model slots; documents retail scale register reads without track-zero initialization. |
| 003a30c0 | Typed message request and label replacement with separate `u16` local/store (no chained assignment). |
| 003a37c0 | Typed choice filtering and geometry, truthful signed X coordinate and scoped propagation. |
| 003a5980 | Typed message row/font state, unsigned effect byte, documented inline record bounds check. |
| 003a6ca0 | Box size and alpha presets; distinct retail default and case 1. |
| 003a7a40 | Typed pad input, hidden-choice scan, signed binding result. |
| 003a7dd0 | Signed placement-frame fields and fixed offset table. |
| 003a7e90 | Row/choice transition rendering; truthful signed return codes for two font wrappers. |
| 003a9780 | Typed border mesh with retail `{0,8,48}` Y-inset table. |
| 003a9930 | Typed border mesh with two fixed-stride rows. |
| 003ace60 | Shared biased argument decoder, scoped CSE off. |
| 003ad030 | Shared biased argument decoder, scoped CSE off. |
| 003ad400 | Item glyph prefix using typed resource flags and the matching 8-byte buffer. |
| 003ad740 | Typed message tag pointers and full-word item arguments. |
| 003adb80 | Packed effect argument and mode decode; scoped CSE off. |
| 003add40 | Typed packed effect command with split cursor loads. |
| 003ade70 | Biased field decode and evidenced two-u16 ABI before downstream byte narrowing. |
| 003ae160 | Shared biased argument decoder, scoped CSE off. |
| 003ae260 | Shared biased argument decoder, scoped CSE off. |
| 004198f0 | Typed fusion wait/reset state. |
| 0042ac60 | Typed 0x3c4 minimap floor, texture path, measured index-first loads. |

Status-neutral: typed greeting row and sole caller's truthful selector width; shared `003b4e90` draw stub declaration; the `fabs` / `_dpflt` / `dpsub` canonical runtime names; and respective ABI fix prerequisites. `00105800` remains NONMATCHING with a measured double-sign-extension residual. `003aa370` remains NONMATCHING because shared `003b4d10` typing regresses existing `003ac500` (and narrowing regresses `003b4d10`). Closest nonlanded: 00316e00 and 00319490 nd1 each with truthful tentative type check second arg, because branch threading skips a retail join jump; 001717c0 nd10 with structured nested guards; 0017ad90 nd18 and 0023ca10 nd19 with typed loads but folded-offset differences. No unsupported source landed for the misses.
