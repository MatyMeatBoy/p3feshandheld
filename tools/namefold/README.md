# namefold: re-running "one name per address" on a new tree

Scratch pipeline that did the renames of docs/notes/one-name-per-address.md. It is not part of the gates; the gate is
`python tools/name_dupes.py --gate`. Run from the repository root with a clean tree (commit first), one full verify
at a time; every step compiles and verifies only the units it touches.

```sh
python tools/verify.py --json build/base_full.json                 # baseline of the tree you start from
python tools/name_dupes.py                                          # the census
python tools/namefold/greedy.py --keep-headers ADDR...             # rename (addresses: name_dupes --json), per unit
python tools/namefold/leftover.py [BASE]                            # names deleted from the registry and still spelled
python tools/namefold/mkresidual.py                                 # leftover -> build/greedy_residual.jsonl
python tools/namefold/retry.py                                      # fold the residual pairs, repeat to a fixpoint
python tools/namefold/hdrclean.py                                   # header declarations nobody spells any more
python tools/namefold/classify.py && python tools/namefold/mkallow.py   # reasons -> config/name_dupes_allowlist.txt
```

`greedy.py` applies every rename at once, verifies the affected units, and redoes a failing unit name by name; a
rename that fails is retried after dropping the unit's own one-line or wrapped `extern` of the legacy spelling (only
lines that spelled the legacy name before, so the real prototype is never the one removed). A pair that still fails
stays spelled the old way (the residual list). `src/Event/Fcl` and `include/Event/Fcl` take pure renames only.
Verify reports are re-requested up to four times because another worktree's cleanup can kill a run.

Two gates the pass can regress without changing a function's status: `python tools/protos_lint.py --gate` (a header's
only declaration was the legacy spelling and the renamed calls now see none; `hdrfix.py REF` puts it back, same
signature only) and `python tools/defuse_check.py --gate` (two same-named call sites whose arity differs from the
definition; the unit keeps the legacy spelling and the allowlist says why). Run both after every pass.
