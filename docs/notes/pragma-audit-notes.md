# Pragma audit notes

Measured on an earlier batch tip (p3fes-complete f846525c9 merged; line numbers are that tree's). Semantics: `docs/notes/prototype-unification-3.md`
batch 8. **Rule:** re-verify against the latest p3fes-complete before landing; a region a matched function depends on becomes that
function's own push/pop with a measured note, never a plain delete.

## 1. Pragma lines that wrap only INCLUDE_ASM stubs (safe to delete together)
Each list was applied to a scratch copy of the whole unit and verified: status and nd identical for every function, and the effective
state and the owning pragma line of every C function unchanged (`python tools/pragma_sim.py --cmp/--origins OLD NEW`). Delete the
whole list for a file at once (it keeps push/pop pairs balanced).

| file | lines |
|---|---|
| src/Camp/_h_camp_comu.c | 409, 591, 600, 688, 693, 695, 696, 699, 700, 703, 706, 829, 830, 833, 834, 957, 958, 963, 964, 970, 973, 1028, 1525, 1527, 1528, 1532, 1533, 1534, 1558, 1560, 1561, 1565, 1566, 1567, 1575, 1577, 1578, 1581, 1582, 1583, 2899, 2903, 2905, 2906, 2909, 2910, 2911, 2916, 2918, 2921, 2922, 2927, 2931, 2932, 2944, 2945, 2946, 3148, 3151, 3180, 3183, 3195 |
| src/Camp/_h_camp_fr_status.c | 1303, 1307, 1424, 1425, 1429, 1430, 1457, 1461, 1463, 1464, 1477, 1479, 1480, 1481, 1483, 1486, 1503, 1508, 1518, 1521 |
| src/Camp/_h_camp_persona.c | 354, 357 |
| src/Camp/_h_camp_system.c | 3105, 3108, 3114, 3118, 3123, 3125, 3126 (3123-3126 are `opt_loop_invariants on`, `opt_propagation off`, `schedule on` running to the end of the file past an unbalanced `push`; they cover one NONMATCHING function only) |
| src/Camp/_h_camp_status.c | 885, 887, 1594, 1600, 1609, 1617, 1618 |
| src/Camp/h_camp.c | 1106, 1360, 1363, 1428, 1431 |
| src/Yajima/y_stparts.c | 5948, 5950, 5951, 5956, 5957, 5958, 6403, 6404, 7004, 7421, 7422, 7426, 7427, 7428, 7430, 7434, 7653, 7654, 7656, 7660, 7880 |
| src/Event/mt_evtMain.c | 3557, 3562, 4109, 4114, 4116, 4121, 5542, 5547 |
| src/Main/Battle/Cmd/bsa_main.c | 79 (`optimization_level 2` above a stub, running to the end of the file; covers five MATCH functions that do not need it) |
| src/Main/Battle/Panel/bcm_panel.c | 1007, 1014, 1220, 1221, 1224, 1225, 1794, 1796, 1799, 1800, 1813, 1814, 1817, 1818, 1854, 1855, 1858, 1859 |
| src/Yajima/y_misc.c, src/Graphics/Model/mdlEffect.c, src/Battle/btlAction.c, src/Kosaka/Field/k_event.c | none that is safe: every candidate is the opener or closer of a neighbouring C function's own region |

## 2. Regions that run past the functions that need them
Measured by deleting the opener (and its closer) and verifying the unit; "needs it" = the function got worse without it.
- src/Battle/btlAction.c:6742 `opt_loop_invariants on` (restored by a later reset; 12 functions): only btlActionUpdateStateRoundUp
  (NONMATCHING, nd 4 -> 859 without) needs it. The other 11 do not.
- src/Graphics/Model/mdlEffect.c:9712 `opt_loop_invariants on` (re-exposed by a stray reset; 4 functions): none needs it.
- src/Yajima/y_stparts.c:6602 `opt_propagation off` (leaks from a stub into 9 functions): only FUN_00453d90 and FUN_00454520 need it.
- src/Yajima/y_stparts.c:8014 `opt_loop_invariants on` (9 functions): only FUN_00459e00 needs it.
- src/Camp/_h_camp_status.c:1959 `opt_propagation off` (re-exposed by an unbalanced pop/reset; 1 NONMATCHING function): not measured.
- src/Camp/_h_camp_system.c: the unbalanced `#pragma push` at the end of the file (three knobs on from line 3123 on) is the only open region.
