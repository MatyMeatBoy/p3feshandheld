"""tools/data_define.py: initialiser text from retail bytes, the extern becomes the definition, spellings follow."""
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import data_define as D

BASE = 0x100000


def image(at, data):
    buf = bytearray(0x1000)
    buf[at - BASE:at - BASE + len(data)] = data
    return bytes(buf)


class DataDefineTests(unittest.TestCase):
    def test_float_literal_is_the_shortest_that_round_trips(self):
        self.assertEqual(D.float_literal(0.5), "0.5f")
        self.assertEqual(D.float_literal(1.0), "1.0f")
        self.assertEqual(D.float_literal(struct.unpack("<f", struct.pack("<f", 3.1))[0]), "3.1f")

    def test_vector_scalar_and_s16_array(self):
        img = image(0x100100, struct.pack("<3f", 0.0, 1.0, 0.0)) 
        text = D.render(img, {"addr": "00100100", "name": "sUp", "type": "RwV3d", "count": 1})
        self.assertEqual(text, "static const RwV3d sUp = { 0.0f, 1.0f, 0.0f }; // 00100100\n")
        img = image(0x100200, struct.pack("<4h", 10, -1, 3, 0))
        text = D.render(img, {"addr": "00100200", "name": "sT", "type": "s16", "count": 4})
        self.assertIn("static const s16 sT[4] =", text)
        self.assertIn("10, -1, 3, 0,", text)

    def test_two_columns(self):
        img = image(0x100300, struct.pack("<4i", 1, 2, 3, 4))
        text = D.render(img, {"addr": "00100300", "name": "sP", "type": "s32", "count": 4, "cols": 2})
        self.assertIn("sP[2][2]", text)
        self.assertIn("{ 1, 2 },\n    { 3, 4 },", text)

    def test_a_word_that_looks_like_an_address_is_refused(self):
        img = image(0x100400, struct.pack("<2I", 0x683DC0, 5))
        with self.assertRaises(ValueError):
            D.render(img, {"addr": "00100400", "name": "sX", "type": "u32", "count": 2})

    def test_extern_becomes_the_definition_and_every_spelling_follows(self):
        img = image(0x100500, struct.pack("<2h", 7, 8))
        owner = Path("a.c")
        texts = {owner: "extern const s16 D_00100500[];\nvoid f(void) { x = D_00100500[0]; }\n",
                 Path("b.c"): "extern s16 DAT_00100500[];\nint g(void) { return DAT_00100500[1]; }\n"}
        out = D.apply_entries([{"addr": "00100500", "name": "sTab", "type": "s16", "count": 2}], img, texts, owner)
        self.assertIn("static const s16 sTab[2] =", out[owner])
        self.assertIn("x = sTab[0];", out[owner])
        self.assertNotIn("extern", out[Path("b.c")])
        self.assertIn("sTab[1]", out[Path("b.c")])

    def test_a_zero_initialised_object_is_a_static_with_its_address(self):
        img = image(0x100600, bytes(8))
        text = D.render(img, {"addr": "00100600", "name": "sCount", "type": "u32", "bss": True})
        self.assertEqual(text, "static u32 sCount; // 00100600\n")
        text = D.render(img, {"addr": "00100600", "name": "sList", "type": "KwlnTask*", "count": 3, "bss": True})
        self.assertEqual(text, "static KwlnTask* sList[3]; // 00100600\n")

    def test_the_decompilers_role_alias_goes_with_the_extern(self):
        img = image(0x100700, bytes(4))
        owner = Path("a.c")
        texts = {owner: "extern u32 D_00100700;\n#define sEnabled D_00100700\nvoid f(void) { sEnabled = 1; }\n"}
        out = D.apply_entries([{"addr": "00100700", "name": "sEnabled", "type": "u32", "bss": True}], img, texts, owner)
        self.assertEqual(out[owner], "static u32 sEnabled; // 00100700\nvoid f(void) { sEnabled = 1; }\n")

    def test_an_anchor_places_a_table_the_code_reaches_through_another_base(self):
        img = image(0x100800, struct.pack("<2h", 7, 8))
        owner = Path("a.c")
        texts = {owner: "int x;\n// FUN_00171110\nint f(int id) { return D_00100000[id]; }\n"}
        out = D.apply_entries([{"addr": "00100800", "name": "sTab", "type": "s16", "count": 2, "anchor": "00171110"}], img, texts, owner)
        self.assertEqual(out[owner].index("static const s16 sTab[2]") < out[owner].index("// FUN_00171110"), True)
        self.assertIn("D_00100000[id]", out[owner])

    def test_a_table_only_another_table_points_to_is_defined_right_before_it(self):
        img = image(0x100900, struct.pack("<2h", 7, 8))
        owner = Path("a.c")
        texts = {owner: "static const int sSchedule[1] = { 0 }; // 00100a00\n// FUN_00171110\nint f(void) { return 0; }\n"}
        out = D.apply_entries([{"addr": "00100900", "name": "sSteps", "type": "s16", "count": 2, "before": "sSchedule"}], img, texts, owner)
        self.assertLess(out[owner].index("static const s16 sSteps[2]"), out[owner].index("static const int sSchedule"))
        self.assertNotIn("extern", out[owner])

    @unittest.skipIf(not (Path(__file__).resolve().parents[1] / "image.bin").is_file(), "needs image.bin, which configure.py extracts from your own retail SLUS_216.21")
    def test_a_single_pointer_is_written_with_the_star_against_the_name(self):
        buf = bytearray(0x1000)
        buf[0xb00:0xb04] = struct.pack("<I", 0x100c00)
        buf[0xc00:0xc08] = b"Support\0"
        text = D.render(bytes(buf), {"addr": "00100b00", "name": "sLabel", "type": "const char *", "count": 1, "const": False,
                                     "pointers": {"00100c00": "\"Support\""}})
        self.assertEqual(text, "static const char *sLabel = \"Support\"; // 00100b00\n")


if __name__ == "__main__":
    unittest.main()
