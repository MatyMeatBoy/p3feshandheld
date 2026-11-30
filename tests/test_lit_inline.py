#!/usr/bin/env python3
"""tools/lit_inline.py: gp-relative placeholder names and scalar char objects whose address is a string."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

if not (Path(__file__).resolve().parents[1] / "image.bin").is_file():
    raise unittest.SkipTest("needs image.bin, which configure.py extracts from your own retail SLUS_216.21")

import lit_inline as L  # noqa: E402


class GpNameTests(unittest.TestCase):
    def test_a_gp_relative_name_is_the_gp_plus_its_signed_offset(self):
        self.assertEqual(L.name_address("gp0xffff9484"), 0x7CC174)
        self.assertEqual(L.name_address("uGpffffb59c"), 0x7CE28C)
        self.assertEqual(L.name_address("D_007CC174"), 0x7CC174)

    def test_a_scalar_char_whose_address_is_taken_becomes_the_literal(self):
        text = "extern u8 gp0xffff9484;\nvoid f(void) { puts(&gp0xffff9484); }\n"
        names = L.plan(text, "src/not_a_real_unit.c")
        self.assertEqual(names, [("gp0xffff9484", b"%s")])
        out = L.apply(text, names)
        self.assertIn('puts("%s")', out)
        self.assertNotIn("gp0x", out)

    def test_a_scalar_read_by_value_is_a_variable_and_stays(self):
        text = "extern u8 gp0xffff9484;\nvoid f(void) { x = gp0xffff9484; }\n"
        self.assertEqual(L.plan(text, "src/not_a_real_unit.c"), [])


if __name__ == "__main__":
    unittest.main()
