import struct
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build


class BuildRelocationTests(unittest.TestCase):
    def _relocate(self, words, records, address):
        code = struct.pack("<" + "I" * len(words), *words)
        obj = SimpleNamespace(data=code, endian="<")
        section = {"idx": 1, "type": 1, "offset": 0, "size": len(code)}
        relocs = [dict(offset=offset, r_type=kind, symbol="state")
                  for offset, kind in records]
        with patch.object(build, "section_reloc_records", return_value=relocs), \
             patch.object(build, "_placed_symbol_addresses", return_value={"state": address}):
            relocated = build._relocated_section_bytes(obj, section, 0, None, {}, 0, {})
        return struct.unpack("<" + "I" * len(words), relocated)

    def test_hoisted_hi16_uses_its_stream_order_lo16(self):
        # Code order: HI, HI, LO, LO. Relocation stream: HI, LO, HI, LO.
        # The two word offsets straddle the carry threshold at the chosen base.
        code = (0x3c030000, 0x3c020000, 0x8c67001c, 0x8c440018)
        relocs = ((0, 5), (8, 6), (4, 5), (12, 6))
        self.assertEqual(self._relocate(code, relocs, 0x957fe4),
                         (0x3c030096, 0x3c020095, 0x8c678000, 0x8c447ffc))

    def test_hoisted_hi16_does_not_read_an_already_relocated_low_addend(self):
        # Actual instruction/addend pattern from fmGslCont's cache initializer.
        code = (0x3c030000, 0x3c020000, 0x8c67001c, 0x8c440018)
        relocs = ((0, 5), (8, 6), (4, 5), (12, 6))
        self.assertEqual(self._relocate(code, relocs, 0x95aea0),
                         (0x3c030096, 0x3c020096, 0x8c67aebc, 0x8c44aeb8))

    def test_multiple_hi16_relocations_can_share_one_lo16(self):
        code = (0x3c030000, 0x3c020001, 0x8c67001c)
        relocs = ((0, 5), (4, 5), (8, 6))
        self.assertEqual(self._relocate(code, relocs, 0x957fe4),
                         (0x3c030096, 0x3c020097, 0x8c678000))


if __name__ == "__main__":
    unittest.main()
