"""tools/pragma_scope.py: the b210 pragma model (measured by tools/pragma_lab.py) and the scope findings it drives."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import pragma_scope as PS  # noqa: E402

FN = "// FUN_{addr:08x}\nvoid f{addr:x}(void)\n{{\n}}\n"


def scan(*items):
    """items: pragma lines ('push', 'opt_loop_invariants on', ...) and 'F' for one function."""
    out, n = [], 0
    for it in items:
        if it == "F":
            n += 1
            out.append(FN.format(addr=0x100000 + 0x100 * n))
        else:
            out.append(f"#pragma {it}\n")
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "t.c"
        path.write_text("".join(out), encoding="utf-8")
        return PS.scan_unit(path)


def kinds(findings):
    return sorted(f["kind"] for f in findings)


class ScopedFormsAreClean(unittest.TestCase):
    def test_push_on_pop(self):
        self.assertEqual(scan("F", "push", "opt_loop_invariants on", "F", "pop", "F"), [])

    def test_on_then_its_own_reset(self):
        self.assertEqual(scan("F", "opt_loop_invariants on", "F", "F", "opt_loop_invariants reset", "F"), [])

    def test_nested_island_closed_by_reset(self):
        self.assertEqual(scan("opt_loop_invariants on", "F", "opt_loop_invariants off", "F",
                              "opt_loop_invariants reset", "F", "opt_loop_invariants reset", "F"), [])

    def test_a_single_trailing_function_may_leave_its_on_open(self):
        self.assertEqual(scan("F", "opt_loop_invariants on", "F"), [])

    def test_level_pragma_pair_is_clean(self):
        self.assertEqual(scan("F", "push", "optimization_level 0", "F", "pop", "F"), [])
        self.assertEqual(scan("F", "optimization_level 0", "F", "optimization_level 2", "F"), [])


class Findings(unittest.TestCase):
    def test_bare_on_covering_two_functions_to_the_end_of_the_file(self):
        f = scan("F", "opt_loop_invariants on", "F", "F")
        self.assertEqual(kinds(f), ["open"])
        self.assertIn("covers 2 functions", f[0]["detail"])

    def test_stale_reset_after_a_push_on_pop_block_re_exposes_on(self):
        # b210: pop restores the knob value, not the reset stack, so the reset pops the dead entry of the block
        f = scan("opt_loop_invariants on", "F", "opt_loop_invariants off", "push", "opt_loop_invariants on", "F", "pop",
                 "opt_loop_invariants reset", "F", "F")
        leak = [x for x in f if x["kind"] == "leak"]
        self.assertEqual(len(leak), 1)
        self.assertEqual(leak[0]["knob"], "opt_loop_invariants")
        self.assertEqual(len(leak[0]["functions"]), 2)

    def test_a_stale_reset_that_no_function_sees_is_not_a_finding(self):
        self.assertEqual(scan("opt_loop_invariants on", "push", "opt_loop_invariants on", "pop", "opt_loop_invariants reset",
                              "opt_loop_invariants reset", "F"), [])

    def test_pop_without_push_and_push_without_pop(self):
        self.assertEqual(kinds(scan("F", "pop", "F")), ["unbalanced"])
        self.assertEqual(kinds(scan("F", "push", "opt_loop_invariants on", "F")), ["unbalanced"])

    def test_a_level_pragma_ends_a_bare_on(self):
        # `optimization_level 2` re-applies the level's defaults to every knob: the on is gone
        self.assertEqual(scan("opt_loop_invariants on", "F", "optimization_level 2", "F", "F"), [])

    def test_bare_on_runs_into_the_next_part(self):
        with tempfile.TemporaryDirectory() as td:
            unit, part = Path(td) / "u.c", Path(td) / "p.c"
            part.write_text(FN.format(addr=0x200000), encoding="utf-8")
            unit.write_text(FN.format(addr=0x100100) + "#pragma opt_loop_invariants on\n" + FN.format(addr=0x100200)
                            + '#include "p.c"\n', encoding="utf-8")
            f = PS.scan_unit(unit)
        self.assertEqual(kinds(f), ["open"])
        self.assertIn("a part follows", f[0]["detail"])


class Model(unittest.TestCase):
    def test_reset_pops_the_stack_and_pop_restores_values_only(self):
        s = PS.Sim()
        loc = lambda n: ("t.c", n)  # noqa: E731
        s.event("opt_loop_invariants", "on", loc(1))
        s.event("push", "", loc(2))
        s.event("opt_loop_invariants", "on", loc(3))
        s.event("pop", "", loc(4))
        self.assertEqual(s.real["opt_loop_invariants"][0], "on")
        s.event("opt_loop_invariants", "off", loc(5))
        self.assertNotIn("opt_loop_invariants", s.real_state())
        s.event("reset", "opt_loop_invariants", loc(6))      # pops the `off`: back to on
        self.assertEqual(s.real_state()["opt_loop_invariants"][0], "on")
        s.event("reset", "opt_loop_invariants", loc(7))      # pops the dead entry of the push block: still on
        self.assertEqual(s.real_state()["opt_loop_invariants"][0], "on")

    def test_level_pragma_resets_every_knob_and_leaves_the_stacks(self):
        s = PS.Sim()
        s.event("opt_loop_invariants", "on", ("t.c", 1))
        s.event("opt_propagation", "off", ("t.c", 2))
        s.event("optimization_level", "2", ("t.c", 3))
        self.assertEqual(s.real_state(), {})
        self.assertEqual(len(s.kst["opt_loop_invariants"]), 1)


if __name__ == "__main__":
    unittest.main()
