"""tools/data_base_map.py: full constants, derived registers (constant + index), hi-only bases, BIG/OWN classification."""
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import data_base_map as M

BASE = 0x100000


def i_type(op, rs, rt, imm):
    return (op << 26) | (rs << 21) | (rt << 16) | (imm & 0xFFFF)


def r_type(rs, rt, rd, fn):
    return (rs << 21) | (rt << 16) | (rd << 11) | fn


def run(words, lo, hi):
    data = b"".join(struct.pack("<I", w) for w in words)
    return M.scan(data, lo, hi, base=BASE, text=(BASE, BASE + len(data)))


class DataBaseMapTests(unittest.TestCase):
    def test_pointer_then_field_is_a_full_base_with_a_displacement(self):
        words = [i_type(0x0F, 0, 2, 0x0083), i_type(0x09, 2, 2, 0x6458),   # lui/addiu 0x836458
                 i_type(0x24, 2, 3, 0x24)]                                  # lbu $v1, 0x24($v0)
        hits = run(words, 0x836200, 0x83AA98)
        self.assertEqual([(h[1], h[2], h[3], h[4], h[5]) for h in hits if h[1] == "lbu"],
                         [("lbu", 0x83647C, 0x836458, 0x24, "full")])

    def test_constant_plus_index_is_derived_and_keeps_the_member_displacement(self):
        words = [i_type(0x0F, 0, 5, 0x0083), i_type(0x09, 5, 5, 0x6200),   # $a1 = 0x836200
                 r_type(5, 4, 6, 0x21),                                      # addu $a2, $a1, $a0 (unknown index)
                 i_type(0x20, 6, 3, 0x5A7)]                                  # lb $v1, 0x5a7($a2)
        hits = [h for h in run(words, 0x836200, 0x83AA98) if h[5] == "derived"]
        self.assertEqual(len(hits), 1)
        self.assertEqual((hits[0][3], hits[0][4]), (0x836200, 0x5A7))

    def test_hi_only_base_is_reported_as_such(self):
        words = [i_type(0x0F, 0, 2, 0x0083), i_type(0x23, 2, 3, 0x6794)]   # lui $v0, 0x83 ; lw $v1, 0x6794($v0)
        hits = run(words, 0x836200, 0x83AA98)
        self.assertEqual([h[5] for h in hits], ["hi"])
        self.assertEqual(hits[0][2], 0x836794)

    def test_jal_resets_the_registers(self):
        words = [i_type(0x0F, 0, 2, 0x0083), i_type(0x09, 2, 2, 0x6458), (3 << 26) | 0, i_type(0x24, 2, 3, 0x24)]
        self.assertEqual([h for h in run(words, 0x836200, 0x83AA98) if h[1] == "lbu"], [])

    def test_classify_big_and_own(self):
        hits = [(0x100100, "lb", 0x8367A7, 0x836200, 0x5A7, "derived"), (0x100200, "addr", 0x8367A7, 0x8367A7, 0, "addr")]
        table = M.classify(hits, [0x100000, 0x100180], 0x836200, [("dates", 0x8367A7, 0x400)])
        self.assertEqual(table["dates"], ({0x100000}, {0x100180}))


if __name__ == "__main__":
    unittest.main()
