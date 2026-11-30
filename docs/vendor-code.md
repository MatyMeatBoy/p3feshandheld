# Vendor code

Persona 3 FES links four kinds of vendor code: the RenderWare Graphics 3.7 library, the CRI ADX/Sofdec
middleware, the Sony SDK libraries and the compiler runtime archives. This repository is published under
CC0, so it carries none of their source or headers, and nothing copied from them:

- **Excluded: the vendors' headers.** The RenderWare 3.7 SDK headers and the CRI Middleware SDK headers are the
  vendors' text. Where a unit needs a declaration it has our own, written from what the binary calls and passes
  (`include/rw/rwlibtypes.h`, `include/cri/recvx-decomp-cri/**`).
- **Excluded: the vendors' source, including ports of it.** The RenderWare 3.7 library functions (`src/rw/b119`, 157
  functions) keep their `// FUN_` marker, name and prototype, but their bodies are `INCLUDE_ASM`: they link from
  retail's bytes, **pending a clean-room decompilation from the binary**. The earlier bodies came from a
  Persona 4 port of SDK-style source with its debug macros and the vendor developers' prose.
- **Excluded: retail itself.** No executable, disc image, asset or SDK archive is tracked
  ([Retail bytes and data](#retail-bytes-and-data)).
- **Kept: our reconstructions.** C we decompiled from the binary for the CRI middleware, the Sony libraries and the
  RenderWare glue, including the reconstructions imported from the author's Persona 4 decompilation (CC0 as well,
  see [Checked and kept](#checked-and-kept-class-a)). They carry no SDK debug macro, vendor prose or Japanese
  development comment, and every string literal in them is in the retail image.

The cost is measured: the 157 RenderWare functions and two CRI callers that matched only through vendor-shaped source are
`NONMATCHING` now ([Net effect](#what-the-audit-found-and-what-was-done)); the progress figures count them as unmatched.
The audit below records what was checked before publication and what each finding became.

## How it was checked

Scope: every tracked file under `include/`, `src/`, `tools/`, `config/`, `docs/` and `tests/`. Method: vendor banners and SDK
doc-comment styles (`Criterion`, `RenderWare(TM)`, `CRI Middleware SDK`, `\ingroup`, `Module  :`), the commit that added each
file (`git log --follow --diff-filter=A`), file sets compared with what an SDK ships, size, and, for the decompiled units, a
look for text no binary can carry: SDK debug macros (`RWASSERT`, `RWFUNCTION`, ADX/CRI assert or trace macros), the vendor
developers' own prose, Japanese development comments and function-name strings that only debug builds hold. Every string literal
of the vendor trees is also compared with the retail image (`tools/literal_audit.py --unmarked`).

Class **(a)** is ours: hand-written, or our decompiled C of vendor functions. Class **(b)** is verbatim or near-verbatim vendor
text and is not published.

## What the audit found and what was done

| Tree | Files | Found | Resolution |
|---|---:|---|---|
| `include/rw/{core,plcore,world,p2,p2null,drvcommon,drvnull,inc,worldp2,worldp2null}`, `include/rw/ps2/{osintf,ostypes,rtfsyst}.h` | 78 | **b**: RenderWare 3.7 SDK headers (Criterion banners, Doxygen, whole public headers) | Deleted. Nothing but the `src/rw/b119` units read them. The type names those units' signatures use are declared in our own `include/rw/rwlibtypes.h` (names and callback types only: every structure is passed by pointer, so no layout is needed). |
| `include/cri/recvx-decomp-cri/**` | 5 | **b**: CRI Middleware SDK headers (Shift-JIS banners and comments, 99 KB) | Replaced, same paths, by our own minimal declarations (8 KB): the types, constants and prototypes the libadxe units use, no comments. The 30 units that include them compile to identical objects. |
| `include/rw/{rtquat,rphanim,rwcore,rwplcore}.h` | 4 | **a / b**: our layouts, but macro bodies shaped like the SDK's | The macro bodies are rewritten in our own temporaries and layout with the evaluation order and expression shape kept; the unused `RwMatrixMultiplyVUMacro` (the SDK's COP2 sequence) is deleted. The 213 default-toolchain units that include them compile to identical objects. |
| `src/rw/b119/**` | 37 | **b** (missed by the first pass): RenderWare SDK *source* in SDK style, ported from the Persona 4 tree: 394 `RWASSERT`, 170 `RWFUNCTION`/`RWAPIFUNCTION`, 331 `RWRETURN`, 60 `RWERROR`, 815 comments, many the vendor developers' own prose. A release build compiles the debug macros to nothing, so this text cannot have come from the retail binary. | Every function keeps its `// FUN_` marker, its name and its prototype; the body is `INCLUDE_ASM`, so each of the 157 functions is assembly only and links from retail's bytes. The SDK function name from the removed `RWFUNCTION` string is kept as a trailing comment on the prototype where it differs. The bodies, scaffolding and comments are gone. **These functions are to be re-decompiled clean-room from the binary.** The units now build with the default compiler (the four `compilers.txt` and four `cflags.txt` lines are gone). 157 MATCH rows became NONMATCHING (34,608 bytes of function window); nothing else changed. |
| `src/cri/libadxe/{lsc_svr,adx_bwav}.c` | 2 | Stand-ins: P4 bodies for `lsc_StatWait`/`lsc_StatRead`/`lsc_StatEnd` and `ADXB_ExecOneWav4/8/16` that retail does not hold (its own are different, assembly-only functions) were kept only so `lsc_ExecHndl` and `ADXB_ExecOneWav` compiled to retail's `bne` instead of `bnel`. | The bodies are deleted. Retail's real callees (`FUN_0055DDC8`, `FUN_0055DEF0`, `FUN_0055DFB8`; `FUN_00539248`, `FUN_005393c0`, `FUN_00539558`) moved from `cri_adx.c` into the units they belong to by address as `INCLUDE_ASM`. The two callers are demoted with a `// Residual:` note (2 words and 1 word). |
| `src/cri/re4/{svm,sfh_main}.c` | 2 | 23 unmarked P4/RE4 helper bodies with no verify row and no effect on any MATCH row. | Deleted; the MATCH functions that call five of them resolve through `config/symbol_aliases.txt`. |
| `src/cri/re4/svm.c`, `src/cri/libadxe/lsc_svr.c` | 2 | Three string literals that P3's image does not hold (P4 text). | `svm_build` now reads P3's text at `0x007C6D48`; `E0007` carries its newline as at `0x007C5990`; the two P4-only `lsc_StatWait` messages are gone. |

Net effect on the matching status: 159 rows MATCH -> NONMATCHING (157 + 2, 34,904 bytes of function window, about 34.1 KiB), 0 other
differences, 14,047 rows, both checksums OK.

The five names the MATCH rows still call by their P4/RE4 spelling are aliases in `config/symbol_aliases.txt` for P3's real
retail functions, at the addresses the MATCH callers `jal` to (`tools/reloc_audit.py` compares each call with retail's target and
reports 0 differing calls):

| Alias | Retail address | Registered name | Called by |
|---|---|---|---|
| `sfh_IsAnlyOk` | `0x0059D240` | `func_0059d240` | `sfh_GetElem`, `SFH_IsExistStmId` |
| `sfh_SearchElem` | `0x0059D4E0` | `func_0059d4e0` | `sfh_GetElem`, `SFH_IsExistStmId` |
| `sfh_GetStmType` | `0x0059E760` | `func_0059e760` | eight MATCH functions of `sfh_main.c` |
| `svm_lock` | `0x00564978` | `func_00564978` | `func_005655e8`, `SVM_SetCbErr` |
| `svm_unlock` | `0x00564990` | `func_00564990` | `func_005655e8`, `SVM_SetCbErr` |

## Checked and kept (class a)

The remaining vendor-tree sources look like reconstructions from our binaries, not like SDK source: none has an SDK debug macro,
vendor prose or a Japanese comment, and every string in them is in the retail image.

| Tree | Files | MATCH functions | Evidence |
|---|---:|---:|---|
| `src/cri/cri_adx.c` | 1 | 795 | Raw Ghidra output (`WARNING: Do nothing block with infinite loop`). |
| `src/cri/re4/**` | 130 | 605 | The Persona 4 decompilation's CRI/Sofdec reconstructions, built against other PS2 games that link the same middleware: notes such as "retail reads picusr_ptr at 0x17C", structure layouts read from the debug record of a prototype build; the only ADX error calls are retail's own runtime `ADXERR_CallErrFunc1`/`ADXCRS_Lock` and their strings are in the image. |
| `src/cri/libadxe/**`, `src/cri/p4/**` | 36 | 243 | Persona 4 twin ports: marker-only, plus the same runtime calls. |
| `src/rw/*.c`, `src/rw/p4/**` | 13 | 322 | Ghidra-style bodies and "Retail does X" notes. |
| `src/sce/**`, `src/lib/**` | 17 | 38 | Ours: measurement notes only. |
| `include/cri/cri/**` (41 headers) | 41 | | Reconstructed libadxe-internal declarations (CRI never shipped them); imported from the Persona 4 decompilation. |

Sibling-project imports (`include/cri/cri/**`, `src/cri/re4/**`, the Persona 4 twin ports) stay as reconstructions and are
credited in the README. The Persona 4 decompilation they come from ([Raikaru/Persona4-Decompilation](https://github.com/Raikaru/Persona4-Decompilation))
is this project's author's own work, so the P4-derived code is published here under the same CC0 licence.

## Retail bytes and data

No binary is tracked: `git ls-files --eol` reports `-text` only for two files that are text with Shift-JIS bytes
(`include/Battle/btlEffect.h`, `src/Scene/mt_scene.c`). Tracked `.c` files carry data tables initialised from retail (strings,
numeric tables): source data, as in every decompilation; no executable bytes are embedded. `.gitignore` excludes `/image.bin`,
`/SLUS_216.21`, `/baserom*`, `/asm/code*.s`, `/build` and `/assets`.

## Tooling that is third party

`tools/mwccgap/**` (11 files) carries its own MIT `LICENSE`, kept next to it and credited in the README.
