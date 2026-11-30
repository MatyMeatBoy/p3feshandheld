"""tools/data_access_map.py: lui/addiu-built and gp-relative accesses, address-of rows, resets at jal."""
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import data_access_map as D

BASE = 0x100000
GP = 0x7D2CF0


def i_type(op, rs, rt, imm):
    return (op << 26) | (rs << 21) | (rt << 16) | (imm & 0xFFFF)


def image(words):
    return b"".join(struct.pack("<I", w) for w in words)


class DataAccessMapTests(unittest.TestCase):
    def run_scan(self, words, lo, hi):
        data = image(words)
        return D.scan(data, lo, hi, GP, base=BASE, text=(BASE, BASE + len(data)))

    def test_lui_addiu_then_store(self):
        words = [i_type(0x0F, 0, 2, 0x007C),                  # lui   v0, 0x7c
                 i_type(0x09, 2, 2, 0xE6A8 - 0x10000),         # addiu v0, v0, -0x1958 -> 0x7be6a8
                 i_type(0x2B, 2, 3, 4)]                        # sw    v1, 4(v0)
        hits = self.run_scan(words, 0x7BE000, 0x7C0000)
        self.assertEqual([(h[1], h[2], h[3]) for h in hits], [("addr", 0x7BE6A8, 0), ("sw", 0x7BE6AC, 4)])

    def test_gp_relative_load_store_and_address(self):
        words = [i_type(0x23, 28, 2, -0x4600),                 # lw    v0, -0x4600($gp)  -> 0x7ce6f0
                 i_type(0x28, 28, 3, -0x4624),                 # sb    v1, -0x4624($gp)  -> 0x7ce6cc
                 i_type(0x09, 28, 4, -0x4618)]                 # addiu a0, $gp, -0x4618  -> 0x7ce6d8
        hits = self.run_scan(words, 0x7CE6A0, 0x7CE700)
        self.assertEqual([(h[1], h[2], h[3]) for h in hits],
                         [("lw", 0x7CE6F0, 4), ("sb", 0x7CE6CC, 1), ("addr", 0x7CE6D8, 0)])

    def test_jal_resets_tracked_bases_and_loads_clear_them(self):
        words = [i_type(0x0F, 0, 2, 0x007C),
                 (3 << 26) | 0x100,                            # jal
                 i_type(0x2B, 2, 3, 0),                        # base forgotten: no hit
                 i_type(0x0F, 0, 4, 0x007C),
                 i_type(0x23, 4, 4, 0),                        # lw a0, 0(a0): a hit, then a0 is cleared
                 i_type(0x23, 4, 5, 8)]                        # base cleared: no hit
        hits = self.run_scan(words, 0x7C0000, 0x7D0000)
        self.assertEqual([(h[1], h[2]) for h in hits], [("lw", 0x7C0000)])


if __name__ == "__main__":
    unittest.main()
