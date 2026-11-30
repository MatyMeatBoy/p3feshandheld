"""tools/plausibility_audit.py: a 64-bit integer (u64, s64, long) in a MATCH definition's signature (the wide_sig check)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import plausibility_audit as P  # noqa: E402


class Sites(unittest.TestCase):
    def test_a_u64_return_and_parameter(self):
        self.assertEqual(P.wide_sig_sites("u64 FUN_1(NmContext *ctx, u64 unused)\n{\n return 0;\n}\n"), ["u64", "u64"])

    def test_long_and_the_long_long_spellings(self):
        self.assertEqual(P.wide_sig_sites("void f(long enabled)\n{\n}\n"), ["long"])
        self.assertEqual(P.wide_sig_sites("s64 f(unsigned long long x, signed long y)\n{\n}\n"),
                         ["s64", "unsigned long long", "signed long"])

    def test_narrow_and_qword_types_are_clean(self):
        self.assertEqual(P.wide_sig_sites("u32 f(s32 a, u16 b, f32 c)\n{\n}\n"), [])
        self.assertEqual(P.wide_sig_sites("void f(u_long128 q, u128 r)\n{\n}\n"), [])

    def test_a_pointer_to_u64_data_is_not_a_64_bit_integer(self):
        self.assertEqual(P.wide_sig_sites("void f(u64* out, const u64 *in)\n{\n}\n"), [])
        self.assertEqual(P.wide_sig_sites("u64* f(void)\n{\n}\n"), [])

    def test_only_the_signature_is_read(self):
        self.assertEqual(P.wide_sig_sites("u32 f(void)\n{\n    u64 wide = 0;\n    long n = 1;\n    return (u32)wide + n;\n}\n"), [])

    def test_preprocessor_lines_before_the_head_are_not_signature(self):
        self.assertEqual(P.wide_sig_sites("#pragma opt_loop_invariants on\nvoid f(void)\n{\n}\n"), [])


class Allowlist(unittest.TestCase):
    def test_an_allowlisted_function_counts_zero_and_is_marked_used(self):
        P.WIDE_SIG_USED.clear()
        body = "u64 f(void)\n{\n return 0;\n}\n"
        saved = P._wide_sig_allowlist
        P._wide_sig_allowlist = lambda: {("src/x.c", "0016c2f0"): "a real 64-bit mask"}
        try:
            self.assertEqual(P.wide_sig_count(body, "src/x.c", "0016C2F0"), 0)
            self.assertIn(("src/x.c", "0016c2f0"), P.WIDE_SIG_USED)
            self.assertEqual(P.wide_sig_count(body, "src/y.c", "0016c2f0"), 1)
        finally:
            P._wide_sig_allowlist = saved


if __name__ == "__main__":
    unittest.main()
