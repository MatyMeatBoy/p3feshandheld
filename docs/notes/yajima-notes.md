# Yajima notes

Tip: see `git log -1` on a work branch; it contains `p3fes-complete` up to the green tip.
Inventory with levers and measured dead ends: `docs/notes/yajima-recoveries-2.md` (batches 7-10)
and `docs/notes/yajima-recoveries-1.md` (batches 1-6).

## Recovered this assignment (MATCH)
Batches 7-8 (in `p3fes-complete` since): 24,144 B. Batch 9-10 since: `FUN_00369320` 1,408,
`FUN_003674b0` 1,392, `FUN_0036d5f0` 1,056, `FUN_0036db20` 1,568, `FUN_0036be60` 3,532,
`FUN_003638e0` 2,944, `FUN_00361350` 1,248. `mt_evtMain.c` is 116 MATCH of 117.

## Still open in the batch (closest first)
- `bppMain0020edf0` (bpp_main.c): 2 edits, one `beq` operand order.
- `FUN_003aee20` (frTagTable.c): 1 edit (retail copies the compare constant `$v1` into `passed`; needs
  `opt_common_subs` on for the constant and off for the cursor reloads; no source form found).
- `FUN_0038e860` (mt_evtLoadSave.c): 1 edit (second file handle test register).
- `FUN_0036e2f0` (mt_evtMain.c): 11 edits; residual written in the function comment (entry address
  `poll + i*12` with the array offset folded into displacements, one `addu` operand order).
- `btlActionUpdateStateEscape` 00296890 (3,056 B): 20 edits, pure `$s0`/`$s2`/`$s6` colouring; the
  constant `1` held in a saved register is numbered differently. Needs the simplify-order replay
  (`docs/matching-levers.md` F.10 and an earlier batch's `ra_sim.py`, which needs the mwccps2-debugger checkout).
- `bpTexApplyActions` 00257130 (3,024 B, 116 edits, colouring only), `bpTexUpdateNode` 002564c0
  (2,656 B, 20 edits, a six-instruction self-copy of the normalised vector), `bpTexShuffleNodes` 26,
  `FUN_003c5d40` 8, `FUN_003aea50` 7.
- Large untouched: `bpp_panel.c FUN_0022fa80` (13,344 B; `build/m2c/func_0022fa80.c`, old typed body in
  `build/_bpp_old.c` from git `5723f94ac^`; earlier width experiments reached nd ~10,300 and are
  recorded in the comment above the function), `0022c8a0`, gc_pose `0024dc90`, sfl_root `001f3270`,
  k_fldFrame `001ae580`, `K_FldEvent_UpdateFldEventTask` (20 KB, 945 edits).

## Habits that paid off here
- The m2c draft's call arguments beyond what the assembly sets explicitly are leftover registers;
  take arity from the real callee (`FUN_003638e0`: only FUN_00394070 consumes `blend`).
- A switch's source case order is the reverse of the compare chain (fallthrough groups too); the
  bodies follow in source order. A lone `bne -1, default` is an `if` inside the default arm.
- `pragma_search.py FILE FUNC --max-combo 2` first: it found `opt_loop_invariants on`,
  `opt_dead_assignments off` and `opt_common_subs off` as the levers for several functions; the
  inline helper `evtChildBlock` for kind 11 only was needed on top of `opt_dead_assignments off`.
- An s32 field passed to a u32 parameter (or a pointer cast to int) hoists the argument load above the
  other argument moves; give the callee the matching types.
- Payload reads go through the per-kind structs (`payload.kindX.member`); no offset-named views
  (gate in `plausibility_audit --unions`). `build/hdrparse.py`, `plan.py`, `apply.py`,
  `convert_draft.py`, `add_members.py` are the folding tools (kept for reference).
- Check `git diff --stat` for whole-file diffs before committing: three commits flipped
  `mt_evtMain.c`/`mt_evtMenu.h` to LF; read and write with bytes and keep CRLF.
