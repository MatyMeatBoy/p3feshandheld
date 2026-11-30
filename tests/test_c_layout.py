#!/usr/bin/env python3
"""tools/c_layout.py: struct layouts from source text and member mapping by layout equality."""

import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))

import c_layout as L  # noqa: E402

DEFS = {
    "RwV3d": "typedef struct RwV3d { f32 x; f32 y; f32 z; } RwV3d;",
    "BtlPacket4": ("typedef struct BtlPacket {\n    u32 flags;       /* 0x00 */\n    s16 delay;\n    u8 pad6[2];\n"
                   "    void (*initFunc)(void *);\n    RwV3d pos;\n    u8 bytes[3];\n} BtlPacket;"),
    "BtlPacket3": "typedef struct BtlPacket { u32 state; s16 wait; s16 unk6; void *init; RwV3d pos; u8 b[3]; } BtlPacket;",
    "Mixed": ("typedef struct Mixed { u8 a; u32 w; union { u32 whole; u8 byte[4]; }; "
              "struct { u16 x, y; } pt; u8 *p, q; } Mixed;"),
    "Bits": "typedef struct Bits { u32 a : 3; } Bits;",
    "Unknown": "typedef struct Unknown { Mystery m; } Unknown;",
    "Alias": "typedef f32 Alias;",
    "UsesAlias": "typedef struct UsesAlias { Alias a; Alias b[2]; } UsesAlias;",
}


class LayoutTests(unittest.TestCase):
    def test_natural_alignment_arrays_pointers_and_nested_types(self):
        layout = L.layout_of("BtlPacket4", DEFS)
        self.assertEqual(layout.size, 28)
        self.assertEqual({f.name: (f.offset, f.size) for f in layout.fields},
                         {"flags": (0, 4), "delay": (4, 2), "pad6": (6, 2), "initFunc": (8, 4),
                          "pos": (12, 12), "bytes": (24, 3)})

    def test_anonymous_members_are_flattened_and_alignment_is_applied(self):
        layout = L.layout_of("Mixed", DEFS)
        fields = {f.name: (f.offset, f.size) for f in layout.fields}
        self.assertEqual(fields["w"], (4, 4))
        self.assertEqual(fields["whole"], (8, 4))                      # anonymous union at 8
        self.assertEqual(fields["byte"], (8, 4))
        self.assertEqual(fields["pt"], (12, 4))
        self.assertEqual(fields["p"], (16, 4))
        self.assertEqual(fields["q"], (20, 1))                         # `u8 *p, q;`: q is a byte
        self.assertEqual(layout.size, 24)

    def test_typedef_chains(self):
        layout = L.layout_of("UsesAlias", DEFS)
        self.assertEqual((layout.size, [(f.name, f.offset, f.size) for f in layout.fields]),
                         (12, [("a", 0, 4), ("b", 4, 8)]))

    def test_what_is_not_understood_is_none(self):
        self.assertIsNone(L.layout_of("Bits", DEFS))
        self.assertIsNone(L.layout_of("Unknown", DEFS))
        self.assertIsNone(L.layout_of("Missing", DEFS))


class MemberMapTests(unittest.TestCase):
    def setUp(self):
        self.l4 = L.layout_of("BtlPacket4", DEFS)
        self.l3 = L.layout_of("BtlPacket3", DEFS)

    def test_members_map_by_offset_and_size(self):
        self.assertEqual(L.member_map(self.l4, self.l3, "flags"), "state")
        self.assertEqual(L.member_map(self.l4, self.l3, "delay"), "wait")
        self.assertEqual(L.member_map(self.l4, self.l3, "initFunc"), "init")
        self.assertEqual(L.member_map(self.l4, self.l3, "pos"), "pos")
        self.assertIsNone(L.member_map(self.l4, self.l3, "nothing"))
        self.assertTrue(L.layouts_equal(self.l4, self.l3))

    def test_size_mismatch_is_not_a_mapping(self):
        small = L.Layout(8, 4, [L.Field("flags", 0, 2)])
        self.assertIsNone(L.member_map(self.l4, small, "flags"))

    def test_find_equal_type_needs_a_unique_layout_with_shared_names(self):
        defs3 = {"BtlPacket": DEFS["BtlPacket3"], "Other": "typedef struct Other { u32 a; u32 b; u32 c; } Other;"}
        # `pos` is the only shared name: 1 of 6 is not half
        self.assertIsNone(L.find_equal_type("BtlPacket4", self.l4, defs3))
        renamed = {"BtlPacketX": "typedef struct BtlPacketX { u32 flags; s16 delay; s16 unk6; void *init; "
                                 "RwV3d pos; u8 bytes[3]; } BtlPacketX;"}
        self.assertEqual(L.find_equal_type("BtlPacket4", self.l4, {**DEFS, **renamed}), "BtlPacketX")


class ConstantTests(unittest.TestCase):
    def test_enum_constants_and_macro_bounds(self):
        self.assertEqual(L.enum_constants("typedef enum { A, B = 5, C, D = B + 2 } E;"), {"A": 0, "B": 5, "C": 6, "D": 7})
        self.assertEqual(L.enum_constants("typedef struct S { int a; } S;"), {})
        defs = {"@COUNT": "#define COUNT 3", "@TWICE": "#define TWICE (COUNT * 2)",
                "Row": "typedef struct Row { u16 v[TWICE]; u8 w[COUNT]; } Row;"}
        layout = L.layout_of("Row", defs)
        self.assertEqual([(f.name, f.offset, f.size) for f in layout.fields], [("v", 0, 12), ("w", 12, 3)])

    def test_function_pointer_typedef_is_a_pointer(self):
        defs = {"Func": "typedef u32 (*Func)(void *);", "Holder": "typedef struct Holder { u8 a; Func f; } Holder;"}
        layout = L.layout_of("Holder", defs)
        self.assertEqual([(f.name, f.offset, f.size) for f in layout.fields], [("a", 0, 1), ("f", 4, 4)])


if __name__ == "__main__":
    unittest.main()
