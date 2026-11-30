#!/usr/bin/env python3
"""verify.py's WRONG_SYMBOL check: data relocations must be able to encode retail's immediate."""

import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import verify  # noqa: E402

GP = 0x007D2CF0


def reloc(rtype, offset, symbol, retail_imm, addend):
    return {"r_type": rtype, "offset": offset, "symbol": symbol,
            "retail_imm": f"{retail_imm & 0xFFFF:#06x}", "addend": f"{addend & 0xFFFF:#06x}"}


def row(*relocs):
    return {"relocations": list(relocs)}


class ResolveSymbolTests(unittest.TestCase):
    def test_encoded_names_and_gp_offsets(self):
        table = {"gSomething": 0x700000}
        r = lambda name: verify.resolve_symbol(name, GP, table)  # noqa: E731
        self.assertEqual(r("gSomething"), 0x700000)
        self.assertEqual(r("D_007c0560"), 0x7C0560)
        self.assertEqual(r("DAT_007b47f0_abs"), 0x7B47F0)
        self.assertEqual(r("func_00531a10"), 0x531A10)
        self.assertEqual(r("s_E2003052800_ACSSBADX_Create___Wo_007c0560"), 0x7C0560)
        self.assertEqual(r("iGpffffb258"), GP - 0x4DA8)
        self.assertEqual(r("fGpffff8000"), GP - 0x8000)
        self.assertIsNone(r("localStatic"))
        self.assertIsNone(r("ADXCRS_Lock"))


class WrongSymbolTests(unittest.TestCase):
    def check(self, *relocs):
        return verify.wrong_symbol_relocations(row(*relocs), GP, {})

    def test_hi_lo_pair_on_the_right_symbol(self):
        # lui %hi(D_007c0560) / addiu %lo: retail 0x7c / 0x0560
        self.assertEqual(self.check(reloc(5, 0, "D_007c0560", 0x7C, 0),
                                    reloc(6, 4, "D_007c0560", 0x0560, 0)), [])

    def test_addend_makes_a_neighbouring_symbol_encode_retail(self):
        # retail reads D_007c0568; the unit names D_007c0560 + 8
        self.assertEqual(self.check(reloc(5, 0, "D_007c0560", 0x7C, 0),
                                    reloc(6, 4, "D_007c0560", 0x0568, 8)), [])

    def test_a_sibling_symbol_a_few_bytes_off_is_wrong(self):
        problems = self.check(reloc(5, 0, "D_007c0560", 0x7C, 0),
                              reloc(6, 4, "D_007c0560", 0x0598, 0))
        self.assertEqual(len(problems), 1)
        self.assertIn("%lo(D_007c0560+0x0) encodes 0x0560, retail 0x0598", problems[0])

    def test_hi_half_carries_across_a_32k_boundary(self):
        # retail reads 0x7c8010 = D_007c8000 + 0x10: %lo is 0x8010 (negative), so %hi is 0x7d
        self.assertEqual(self.check(reloc(5, 0, "D_007c8000", 0x7D, 0),
                                    reloc(6, 4, "D_007c8000", 0x8010, 0x10)), [])
        wrong = self.check(reloc(5, 0, "D_007c8000", 0x7C, 0),
                           reloc(6, 4, "D_007c8000", 0x8010, 0x10))
        self.assertEqual(len(wrong), 1)
        self.assertIn("%hi", wrong[0])

    def test_gp_relative(self):
        good = reloc(7, 0, "iGpffffb258", (-0x4DA8) & 0xFFFF, 0)
        self.assertEqual(self.check(good), [])
        sibling = reloc(7, 0, "iGpffffb25c", (-0x4DA8) & 0xFFFF, 0)
        self.assertEqual(len(self.check(sibling)), 1)
        # 64K away from the real one: the low half alone would agree
        far = reloc(7, 0, "D_00887300", 0x1234, 0)
        self.assertIn("out of reach", self.check(far)[0])

    def test_unknown_symbols_and_unrelocated_rows_are_skipped(self):
        self.assertEqual(self.check(reloc(6, 0, "localStatic", 0x1234, 0)), [])
        self.assertEqual(self.check({"r_type": 6, "offset": 0, "symbol": "D_007c0560"}), [])
        self.assertEqual(self.check(reloc(4, 0, "D_007c0560", 0, 0)), [])

    def test_decode_records_the_candidates_own_immediate(self):
        rels = [{"r_type": 6, "offset": 4, "symbol": "D_007c0560"}]
        body = struct.pack("<II", 0, 0x24420008)
        retail = struct.pack("<II", 0, 0x24420568)
        out = verify.decode_reloc_values(rels, retail, body)
        self.assertEqual(out[0]["retail_imm"], "0x0568")
        self.assertEqual(out[0]["addend"], "0x0008")


if __name__ == "__main__":
    unittest.main()
