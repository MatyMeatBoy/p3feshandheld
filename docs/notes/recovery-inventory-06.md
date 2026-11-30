# Recovery inventory 06

## Result

Current batch result: **12 / 50 MATCH**, **38 NONMATCHING**.

The eleven batch matches recovered in this batch are:

- `001ed0f0` `func_001ed0f0`
- `001e7b10` `func_001e7b10`
- `00361980` `FUN_00361980`
- `003646d0` `FUN_003646d0`
- `00364b10` `FUN_00364b10`
- `00364e40` `FUN_00364e40`
- `003650c0` `FUN_003650c0`
- `003ae420` `FUN_003ae420`
- `003afc70` `FUN_003afc70`
- `003af110` `FUN_003af110`
- `003c5af0` `FUN_003c5af0`

`00115de0` also reports MATCH after an upstream recovery; it is not claimed as a batch-11 recovery.

## ABI and typed-layout work

- `06dbc8b69` widens `datSetFlag`'s enable parameter from `u8` to `u32` and updates every duplicate declaration. The `g_data.c` definition remains MATCH. Full verify before and after the change had zero status, normalized-diff, object-size, or window differences.
- `67f6bf5ea` uses that ABI to recover `FUN_003af110` without truncating its decoded enable value.
- `f9eec37c8` corrects `D_0086B180` to the retail 7x7 grid of seven-entry cells. This also improves the existing `FUN_001c6a20` draft.

## Measured NONMATCHING improvements

- `003aea50`: typed five-argument motion-slot decoder; **nd 26**, object 452 / window 464. Residual: fifth decoded halfword register coloring and one mask scheduled across the call setup.
- `001c6720`: typed nearest-visible-unit search; **nd 289**, object 752 / window 768. Residual: register allocation and scheduling.
- `001c6a20`: corrected 7x7x7 grid; **nd 336 -> 288**, object 820 -> 812 / window 848.
- Earlier retained improvements include `003655f0` nd 10, `00365f80` nd 64, `00361fe0` nd 104, `0036f000` nd 98, `001dc6f0` nd 157, and the other rows below.

## Full batch inventory

| Address | Function | Status | nd | Object / window | Notes |
|---|---|---|---:|---:|---|
| `0029a690` | `FUN_0029a690` | NONMATCHING | 5 | 192 / 192 | Register-role coloring floor. |
| `0027ee00` | `btlPacketUpdate` | NONMATCHING | 348 | 816 / 864 | Existing draft. |
| `002dcc40` | `btlSound002dcc40` | NONMATCHING | 21 | 212 / 224 | Loop-base/register coloring floor. |
| `00361980` | `FUN_00361980` | MATCH | 0 | 472 / 480 | Batch recovery. |
| `00361fe0` | `FUN_00361fe0` | NONMATCHING | 104 | 284 / 288 | Typed draft. |
| `003646d0` | `FUN_003646d0` | MATCH | 0 | 528 / 528 | Batch recovery. |
| `00364b10` | `FUN_00364b10` | MATCH | 0 | 816 / 816 | Batch recovery. |
| `00364e40` | `FUN_00364e40` | MATCH | 0 | 628 / 640 | Batch recovery. |
| `003650c0` | `FUN_003650c0` | MATCH | 0 | 400 / 400 | Batch recovery. |
| `003655f0` | `FUN_003655f0` | NONMATCHING | 10 | 496 / 496 | Call argument-load order floor. |
| `00365f80` | `FUN_00365f80` | NONMATCHING | 64 | 648 / 656 | Typed choice dispatcher. |
| `00366660` | `FUN_00366660` | NONMATCHING | — | — / 784 | Asm-only; broad probes reverted. |
| `00368f20` | `FUN_00368f20` | NONMATCHING | — | — / 1024 | Asm-only. |
| `003698a0` | `FUN_003698a0` | NONMATCHING | — | — / 384 | Asm-only; typed probes reverted. |
| `0036f000` | `FUN_0036f000` | NONMATCHING | 98 | 612 / 608 | Typed draft. |
| `001eeb90` | `func_001eeb90` | NONMATCHING | 449 | 588 / 688 | Existing draft. |
| `00191af0` | `H_Malloc` | NONMATCHING | 296 | 516 / 544 | Existing draft. |
| `001c6720` | `func_001c6720` | NONMATCHING | 289 | 752 / 768 | New typed draft. |
| `001c6a20` | `func_001c6a20` | NONMATCHING | 288 | 812 / 848 | Corrected 7x7x7 grid. |
| `001c6f50` | `func_001c6f50` | NONMATCHING | — | — / 480 | Asm-only. |
| `001c7270` | `func_001c7270` | NONMATCHING | — | — / 592 | Asm-only. |
| `001c7830` | `func_001c7830` | NONMATCHING | — | — / 736 | Asm-only. |
| `001dc6f0` | `func_001dc6f0` | NONMATCHING | 157 | 464 / 496 | Existing draft. |
| `001dd8e0` | `func_001dd8e0` | NONMATCHING | — | — / 592 | Asm-only. |
| `001e2e50` | `func_001e2e50` | NONMATCHING | — | — / 2800 | Asm-only. |
| `001e6ea0` | `func_001e6ea0` | NONMATCHING | — | — / 864 | Asm-only. |
| `001e7b10` | `func_001e7b10` | MATCH | 0 | 272 / 272 | Batch recovery. |
| `001eba80` | `effAfterRunCommands` | NONMATCHING | 31 | 760 / 768 | Existing draft. |
| `001ed0f0` | `func_001ed0f0` | MATCH | 0 | 1960 / 1968 | Batch recovery. |
| `001eda90` | `Vpad_RefreshSelection` | NONMATCHING | 8 | 324 / 336 | Initial load/shift schedule floor. |
| `001edbe0` | `func_001edbe0` | NONMATCHING | — | — / 752 | Asm-only. |
| `001edf10` | `func_001edf10` | NONMATCHING | — | — / 704 | Asm-only. |
| `00254b90` | `bpTexSortVisibleNodes` | NONMATCHING | — | — / 640 | Asm-only. |
| `00255570` | `bpTexQueueNodeRange` | NONMATCHING | 407 | 668 / 672 | Existing draft. |
| `00255810` | `bpTexRemoveNodeAt_y2` | NONMATCHING | 455 | 752 / 784 | Existing draft. |
| `003ae420` | `FUN_003ae420` | MATCH | 0 | 312 / 320 | Batch recovery. |
| `003aea50` | `FUN_003aea50` | NONMATCHING | 26 | 452 / 464 | New typed decoder. |
| `003aec20` | `FUN_003aec20` | NONMATCHING | 7 | 240 / 240 | Glyph/count register-coloring floor. |
| `003aee20` | `FUN_003aee20` | NONMATCHING | — | — / 752 | Asm-only. |
| `003af110` | `FUN_003af110` | MATCH | 0 | 580 / 592 | Batch recovery. |
| `003af7a0` | `FUN_003af7a0` | NONMATCHING | — | — / 672 | Asm-only; contains a retail empty counting loop. |
| `003afc70` | `FUN_003afc70` | MATCH | 0 | 444 / 448 | Batch recovery. |
| `003c5490` | `FUN_003c5490` | NONMATCHING | 389 | 576 / 720 | Existing draft. |
| `003c5af0` | `FUN_003c5af0` | MATCH | 0 | 188 / 192 | Batch recovery. |
| `003c5d40` | `FUN_003c5d40` | NONMATCHING | 102 | 208 / 224 | Existing draft. |
| `00110650` | `func_00110650_y2` | NONMATCHING | — | — / 384 | Asm-only. |
| `00112110` | `func_00112110` | NONMATCHING | 214 | 600 / 608 | Existing draft. |
| `001126b0` | `func_001126b0` | NONMATCHING | 83 | 132 / 144 | Override-address CSE floor. |
| `00112740` | `func_00112740` | NONMATCHING | 83 | 132 / 144 | Override-address CSE floor. |
| `00115de0` | `func_00115de0` | MATCH | 0 | 280 / 288 | Upstream recovery; not claimed here. |

## Latest gates

- Target-unit verify: exit 0; 663 functions, **567 MATCH / 96 NONMATCHING**.
- Full verify: 14048 functions, **9318 MATCH / 4727 NONMATCHING**, plus the known unrelated 1 `SIZE_MISMATCH` and 2 `STUB`; exit 1 is from those retained anomalies.
- Literal audit: 2208 functions in 212 units, 2888 data references, 2156 distinct literals; **0 unresolved / 0 stale / 0 mismatches**.
- Plausibility gate: **0**.
- Name gate: **0 unsourced names**.
- Prototype lint gate: exit 0; 575 undeclared calls remain within the ratified per-unit baseline, with no unit above it.
- `ninja reloc`: exit 0; 27696 call relocations checked, 0 incorrect targets.
- `ninja defuse`: exit 0; 0 conflicts.
- `python configure.py && ninja`: checksum OK, `3929cd7c02be944f25ec6b924e5f1eab9bc5e9cb`.

Known unrelated full-verify anomalies remain `FUN_00780a20` (`SIZE_MISMATCH`) and `FUN_004c08a0` / `FUN_004c0a80` (`STUB`).
