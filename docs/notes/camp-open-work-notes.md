# Camp open work notes

in <worktree> (merged green `3d0f67046`). Last commits: the 00139fc0 guarded draft, `9c765ae5b` (0012e3b0 nd 4),
`a895872fe` (0013afd0 guarded draft, `sCampDetailScrollFrame` registered), `3d091e2a9` (FUN_00139DC0 prep), `b0aaae03c` (batch notes batch 4). Batch results are in `camp-recoveries-5.md`.

## Done in this stretch (all MATCH verified)
0014b210, 00146710, 001474f0, 001496f0, 0014a490, 00148c10 (+19,596 B). Prep with no status change: `FUN_00139DC0` is now
`(CampPair origin, f32 alpha, s32 mode)` and the `reserved[0x10]` / `align[8]` padding fields are gone (the by-value pair supplies the
0x10 bytes); `D_005D80E4` is `const char*[][10]` (`FUN_0013BCB0` is a plain two-index read); `DAT_00833BA4[4]` is sized so it is
addressed absolutely (small objects go through `$gp`, arrays over 8 bytes through `lui`).

## Open work, biggest first
1. **00139fc0 (4,112 B)**: guarded draft in `_h_camp_comu.c` (nd 1596, 1027 of 1028 instructions, `opt_pulloutconstants off`), sharing the eight
   detail-card helpers with **0013afd0** (nd 681, 823 of 823, no pragma). Both are the same structure; the residual is colouring only:
   - retail colours extra/frame/selected/offset/entries s0..s4, this gives frame/selected/offset/entries/extra (extra has score 6 against
     frame's 13 in the colouring table, retail ranks it first);
   - retail keeps the two uninitialised sprite parents apart (s5 for badge/title, s7 for footer/portrait/ticker); this compile merges
     them. **Rule found:** two uninitialised `MaestroRenderNode*` locals stay in two registers only while the second one's first use is
     unconditional (0013afd0 keeps s5/s6; making its footer group conditional merges them, as 00139fc0's `if (frame >= 5)` footer does).
     No variable-identity change helps: MWCC splits webs before colouring (reusing one fade local, or the `extra` parameter for the
     fades, gave identical output).
   Next ideas: find a source form that makes the footer group's parent live from entry without a fake use (the original probably had the
   footer sprites in a callee whose parent argument was live from the start), then re-check the param order.
2. **0013afd0 residual**: `level`/`portrait` s0/s1 swapped in both id branches, ticker float temporaries rotated, prologue order
   (`sd $a0` before `mov.s $f23`), one missing y reload. Declaration-order permutations, helper parameter swaps and an explicit `x`
   local did not help. Using an `id` local in the two branches changes the whole allocation; it is only safe in the `0 / 0x1d` test.
3. **001380e0 / 001387b0** (nd 123 / 122, 435 of 435 instructions): register rotation only; retail keeps `entries` in s7 and the parent in
   s6, this puts the parent in s7 (the slot loop counter is coloured earlier than alpha/offset/count here). 60 random declaration
   permutations did not improve it (best 132).
4. **0012e3b0**: nd 4 (case 4 `opacity` s5 / `y` s3 are swapped; declaring y before x fixed x; no order of the four locals moves opacity).
5. **00137580 (2,912 B)** and **001355c0 (4,080 B)**: not started beyond m2c. 00137580 has irregular switches with gotos around five sprite
   rows and the same parent-forwarding calls; the old draft in git history (`45b5075fd^`) uses volatile and packed-position hacks, do not reuse.
   001355c0 is a task update state machine (switch on `task->state`, kernel calls).
6. **0012f6d0** (nd 459): loop-local saved-register order, two spilled colour-byte slots.
7. Guarded drafts: 0013fca0 (nd 1159); list pages 0013e710 / 0013d1a0 stay NONMATCHING (shifted `(row*13)<<1` was ruled out as steering).

## Findings worth keeping
- Calls to `func_001159f0` / `func_0018bc10`: float arguments do not consume integer registers, so the C order is the prototype order;
  m2c's order (alphaCutoff before x/y) is a register view, not the source order.
- A static inline helper that takes `CampPair position` by value gets its own stack copy per expansion; that is how retail's
  `sp1D0..sp210` per-group copies arise. The matching drafts use this instead of local alias temporaries.
- MWCC recomputes `entries[offset + selected]` after every control-flow join but CSEs it inside one region, so the number of raw
  occurrences in a region decides whether the earlier register is reused.
- The first thing to try on a stale guarded draft is deleting its pragmas: `opt_propagation off` / `opt_common_subs off` /
  `opt_dead_assignments off` sweeps were stale in every function of this batch.
- `datGetSocialLinkLevel((s16)*p)` fuses into `lh` when the load has a single use; with a second use the cast works on the register.
