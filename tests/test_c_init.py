"""tools/c_init.py and the struct path of tools/data_define.py: initialiser text written from retail bytes through a type."""
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import c_init as CI
import data_define as D

BASE = 0x100000

HEADER = """
typedef struct Pair { u8 value; u8 weight; } Pair;
typedef struct Row {
    u8 min;
    u8 max;
    Pair points[2];
    u16 id;
    s16 delta;
    f32 scale;
} Row;
typedef u8 ActionRow[4];
typedef struct Named {
    char text[8];
    s32 count;
} Named;
typedef struct Labelled {
    const char *label;
    void (*fn)(void);
    u32 flags;
} Labelled;
typedef struct Bits { s16 a : 4; s16 b : 12; } Bits;
typedef union Either { s32 i; f32 f; } Either;
typedef struct Window { s16 days; union { s16 packed; Bits view; }; s16 tail; } Window;
typedef struct Padded { u8 a; s32 b; } Padded;
typedef enum Mode { MODE_A, MODE_B } Mode;
typedef struct WithMode { Mode mode; s32 n; } WithMode;
"""


def image(at, data):
    buf = bytearray(0x2000)
    buf[at - BASE:at - BASE + len(data)] = data
    return bytes(buf)


@unittest.skipIf(not (Path(__file__).resolve().parents[1] / "image.bin").is_file(), "needs image.bin, which configure.py extracts from your own retail SLUS_216.21")
class CInitTests(unittest.TestCase):
    def setUp(self):
        self.defs = CI.load_defs([HEADER])
        self.none = CI.default_resolver(b"", {}, {})

    def render(self, kind, img, at, count):
        return CI.render_elements(img, at, CI.type_node(kind, self.defs), count, self.none)

    def test_layout_follows_natural_alignment(self):
        row = CI.type_node("Row", self.defs)
        self.assertEqual((row.size, row.align), (16, 4))
        self.assertEqual([(n, o) for n, _, o in row.fields], [("min", 0), ("max", 1), ("points", 2), ("id", 6), ("delta", 8), ("scale", 12)])
        self.assertEqual(CI.type_node("Padded", self.defs).size, 8)
        self.assertEqual(CI.type_node("ActionRow", self.defs).size, 4)
        self.assertEqual(CI.type_node("WithMode", self.defs).size, 8)

    def test_struct_rows_with_nested_arrays_and_floats(self):
        data = bytes([1, 25, 3, 4, 0, 0]) + struct.pack("<Hh2xf", 300, -2, 0.5)
        data += bytes([2, 3, 5, 6, 7, 8]) + struct.pack("<Hh2xf", 0, 0, 1.0)
        text = self.render("Row", image(0x100100, data), 0x100100, 2)
        self.assertEqual(text, "{\n    { 1, 25, { { 3, 4 }, { 0, 0 } }, 0x12c, -2, 0.5f },\n"
                               "    { 2, 3, { { 5, 6 }, { 7, 8 } }, 0, 0, 1.0f },\n}")

    def test_a_typedef_array_row_and_an_all_zero_row(self):
        text = self.render("ActionRow", image(0x100200, bytes([1, 2, 3, 4, 0, 0, 0, 0])), 0x100200, 2)
        self.assertEqual(text, "{\n    { 1, 2, 3, 4 },\n    { 0, 0, 0, 0 },\n}")
        text = self.render("Row", image(0x100300, bytes(32)), 0x100300, 2)
        self.assertEqual(text, "{\n    { 0 },\n    { 0 },\n}")

    def test_char_array_is_a_string_and_a_dirty_tail_is_not(self):
        text = self.render("Named", image(0x100400, b"Arqa\0\0\0\0" + struct.pack("<i", 7)), 0x100400, 1)
        self.assertEqual(text, '{\n    { "Arqa", 7 },\n}')
        text = self.render("Named", image(0x100500, b"Ab\0cd\0\0\0" + struct.pack("<i", 7)), 0x100500, 1)
        self.assertEqual(text, "{\n    { { 65, 98, 0, 99, 100, 0, 0, 0 }, 7 },\n}")

    def test_pointers_come_from_the_plan_strings_and_registered_functions(self):
        img = bytearray(0x4A1000)
        img[0x600:0x60c] = struct.pack("<3I", 0x5A0010, 0x100200, 5)
        img[0x5A0010 - BASE:0x5A0010 - BASE + 4] = b"POS\0"
        resolver = CI.default_resolver(bytes(img), {}, {0x100200: "FooBar"})
        node = CI.type_node("Labelled", self.defs)
        self.assertEqual(CI.value_text(node, bytes(img), 0x600, resolver), '{ "POS", FooBar, 5 }')
        img2 = image(0x100600, struct.pack("<3I", 0x6AF930, 0, 1))
        with self.assertRaises(ValueError):
            CI.render_value(node, img2, 0x600, CI.default_resolver(img2, {}, {}))
        resolver = CI.default_resolver(img2, {"006af930": "sLines"}, {})
        self.assertEqual(CI.value_text(node, img2, 0x600, resolver), "{ sLines, 0, 1 }")

    def test_a_packed_word_with_a_bitfield_view_is_written_through_its_first_member(self):
        img = image(0x100900, struct.pack("<3h", 7, 4568, -1))
        self.assertEqual(self.render("Window", img, 0x100900, 1), "{\n    { 7, 4568, -1 },\n}")

    def test_bitfields_are_decoded_from_the_lowest_bit_with_their_sign(self):
        img = image(0x100A00, struct.pack("<2H", (5 << 4) | 13, 0xFFFF))
        self.assertEqual(self.render("Bits", img, 0x100A00, 2), "{" + chr(10) + "    { -3, 5 }," + chr(10) + "    { -1, -1 }," + chr(10) + "}")

    def test_what_cannot_be_written_truthfully_is_refused(self):
        with self.assertRaises(ValueError):
            CI.type_node("Either", self.defs)
        with self.assertRaises(ValueError):
            CI.type_node("NoSuchType", self.defs)
        with self.assertRaises(ValueError):
            self.render("Padded", image(0x100700, bytes([1, 9, 0, 0]) + struct.pack("<i", 2)), 0x100700, 1)
        with self.assertRaises(ValueError):
            self.render("WithMode", image(0x100800, struct.pack("<2I", 0x683DC0, 1)), 0x100800, 1)

    def test_an_inline_array_type_is_a_table_of_strings(self):
        img = image(0x100B00, b"ENV_001.ADX" + bytes(5) + bytes(16))
        node = CI.type_node("char[16]", self.defs)
        self.assertEqual((node.kind, node.count, node.size), ("array", 16, 16))
        self.assertEqual(CI.render_elements(img, 0x100B00, node, 2, self.none), '{\n    "ENV_001.ADX",\n    "",\n}')

    def test_an_enum_member_is_a_word(self):
        text = self.render("WithMode", image(0x100900, struct.pack("<2i", 1, 4)), 0x100900, 1)
        self.assertEqual(text, "{\n    { 1, 4 },\n}")


@unittest.skipIf(not (Path(__file__).resolve().parents[1] / "image.bin").is_file(), "needs image.bin, which configure.py extracts from your own retail SLUS_216.21")
class StructDefineTests(unittest.TestCase):
    def test_a_struct_table_and_a_single_struct_are_defined_from_the_image(self):
        D._DEFS.clear()
        D._DEFS.update(CI.load_defs([HEADER]))
        img = image(0x100A00, bytes([1, 2, 3, 4, 5, 6]) + struct.pack("<Hh2xf", 9, -1, 2.0))
        text = D.render(img, {"addr": "00100a00", "name": "sRows", "type": "Row", "count": 1, "array": True})
        self.assertEqual(text, "static const Row sRows[1] = // 00100a00\n{\n    { 1, 2, { { 3, 4 }, { 5, 6 } }, 9, -1, 2.0f },\n};\n")
        text = D.render(img, {"addr": "00100a00", "name": "sRow", "type": "Row", "count": 1, "const": False})
        self.assertEqual(text, "static Row sRow = { 1, 2, { { 3, 4 }, { 5, 6 } }, 9, -1, 2.0f }; // 00100a00\n")
        D._DEFS.clear()


if __name__ == "__main__":
    unittest.main()
