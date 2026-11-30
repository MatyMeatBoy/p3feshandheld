#!/usr/bin/env python3
"""tools/data_audit.py: which statics it audits."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import data_audit as A  # noqa: E402


class DefinitionTests(unittest.TestCase):
    def write(self, text):
        path = Path(tempfile.mkdtemp()) / "a.c"
        path.write_bytes(text.replace("\n", "\r\n").encode("latin-1"))
        return path

    def test_data_define_forms_are_found(self):
        path = self.write(
            "static const FclShopListEntry sEntries[7] = // 006a99d0\n{\n    { 1, 0 },\n};\n"
            "static const RwV3d sStart = { 0.0f, 60.0f, -100.0f }; // 0067f5b8\n"
            "static s32 sCounter; // 007ce00c\n"
            "static const char *sName = \"Support\"; // 007cc410\n")
        self.assertEqual(A.definitions(path), [("sEntries", 0x6A99D0), ("sName", 0x7CC410), ("sStart", 0x67F5B8)])

    def test_a_zero_initialised_object_and_an_uncommented_table_are_not_audited(self):
        path = self.write("static u32 sBss; // 007ce018\nstatic const u8 sTable[2] = { 1, 2 };\nstatic u8 sLocal[4] = { 0 }; // note\n")
        self.assertEqual(A.definitions(path), [])


if __name__ == "__main__":
    unittest.main()
