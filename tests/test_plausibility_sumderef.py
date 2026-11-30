"""tools/plausibility_audit.py: a pointer cast dereferenced over an offset sum (the sum_deref check)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import plausibility_audit as P  # noqa: E402


def sites(body):
    return P.sum_deref_sites(body)


class OffsetSum(unittest.TestCase):
    def test_a_global_plus_a_scaled_index_plus_a_literal(self):
        found = sites("unit = *(BtlUnit**)(DAT_007ce3ec + (u16)index * 8 + 0x150);")
        self.assertEqual(len(found), 1)
        self.assertIn("0x150", found[0])

    def test_a_literal_after_a_shift_and_the_global_in_the_middle(self):
        body = "*(u32*)(((unit->charId != 0x119) << 2) + DAT_007ce3ec + 0xb58) = 1;"
        self.assertEqual(len(sites(body)), 1)
        self.assertEqual(len(sites("if (*(u32*)(((a != 1) << 2) + g + 0xb58) != 0) { x = 1; }")), 1)

    def test_the_shortest_spelling_and_a_negative_offset(self):
        self.assertEqual(len(sites("x = *(u8 *)(p + 1);")), 1)
        self.assertEqual(len(sites("x = *(u8 *)(buf - 1);")), 1)

    def test_a_member_access_through_the_cast(self):
        self.assertEqual(len(sites("x = ((Rec*)(base + 0x20))->field;")), 1)
        self.assertEqual(len(sites("x = ((Rec*)(base + i * 8 + 0x20))[2].field;")), 1)
        self.assertEqual(len(sites("x = ((Rec*)(base + 0x20)).field;")), 1)

    def test_an_integer_that_holds_an_address(self):
        self.assertEqual(len(sites("*(u32*)((s32)p + 0x14) = 0;")), 1)
        self.assertEqual(len(sites("v = *(u16*)(FUN_001b9120() + 0x1058);")), 1)
        self.assertEqual(len(sites("v = *(u16*)(*(u8**)&gThing + 8);")), 1)

    def test_a_sum_without_a_literal_is_no_raw_offset(self):
        self.assertEqual(sites("x = *(u32*)(p + i);"), [])
        self.assertEqual(sites("x = *(Hdr**)(p + sizeof(Hdr));"), [])

    def test_a_zero_literal_is_no_offset(self):
        self.assertEqual(sites("x = *(u32*)(p + 0);"), [])

    def test_a_pointer_computation_that_is_not_dereferenced(self):
        self.assertEqual(sites("x = (T*)(p + 0x20);"), [])
        self.assertEqual(sites("f((T*)(p + 0x20), 1);"), [])

    def test_a_multiplication_is_no_dereference(self):
        self.assertEqual(sites("x = a * (b + 4);"), [])
        self.assertEqual(sites("x = a[i] * (c)(d + 1);"), [])

    def test_a_dereference_after_a_control_header_or_keyword(self):
        self.assertEqual(len(sites("for (; i < 11; i++) *(u32*)(base + i * 4 + 0x46c4) = 0;")), 1)
        self.assertEqual(len(sites("if (x) *(u32*)(p + 8) = 0; else *(u32*)(p + 12) = 1;")), 2)
        self.assertEqual(len(sites("return *(u32*)(p + 8);")), 1)
        self.assertEqual(len(sites("y = (int)*(u16*)(p + 2);")), 1)

    def test_a_negative_literal_alone_is_no_sum(self):
        self.assertEqual(sites("x = *(int*)(-4);"), [])
        self.assertEqual(sites("x = *(int*)(-4 + i);"), [])

    def test_the_body_scan_reports_the_function(self):
        body = "void f(void)\n{\n    unit = *(BtlUnit**)(g + i * 8 + 0x150);\n    unit2 = gBtl->unitLists[i].head;\n}\n"
        self.assertEqual(P.sum_deref_count(body, "x.c", "00000000"), 1)
        self.assertEqual(len(P.SUM_DEREF_SITES[("x.c", "00000000")]), 1)

    def test_a_clean_body(self):
        body = "void f(void)\n{\n    unit = gBtl->unitLists[i].head;\n    x = *(u32*)(p + i);\n}\n"
        self.assertEqual(P.sum_deref_count(body, "y.c", "00000001"), 0)
        self.assertNotIn(("y.c", "00000001"), P.SUM_DEREF_SITES)



class StrideSum(unittest.TestCase):
    """A base plus index terms scaled by a literal, with no literal offset term (pure stride math)."""

    def test_a_base_with_two_scaled_indices(self):
        found = sites("v = *(u16*)(D_007FD6C8 + pcId * 0x364 + equipmentIdx * 0x14);")
        self.assertEqual(len(found), 1)
        self.assertIn("0x364", found[0])

    def test_a_base_with_one_scaled_index(self):
        self.assertEqual(len(sites("v = *(u32*)(base + i * 4);")), 1)
        self.assertEqual(len(sites("v = *(f32*)(p + 4 * i);")), 1)
        self.assertEqual(len(sites("v = *(s8 *)(table + socialLink * 4);")), 1)

    def test_a_shifted_index(self):
        self.assertEqual(len(sites("v = *(u32*)(p + (i << 2));")), 1)
        self.assertEqual(len(sites("v = *(u32*)(p + ((i) * 4));")), 1)

    def test_a_member_access_over_a_strided_sum(self):
        self.assertEqual(len(sites("x = ((Rec*)(base + i * 0x2c))->field;")), 1)
        self.assertEqual(len(sites("x = ((Rec*)(node + channelIndex * 0x10)).data;")), 1)

    def test_a_scaled_index_alone_or_without_a_base_is_no_stride_sum(self):
        self.assertEqual(sites("v = *(T*)(i * 4 + j * 8);"), [])
        self.assertEqual(sites("v = *(T*)(i * 4);"), [])

    def test_a_sum_without_a_literal_scale_is_clean(self):
        self.assertEqual(sites("v = *(u32*)(p + i);"), [])
        self.assertEqual(sites("v = *(u32*)(p + i * stride);"), [])
        self.assertEqual(sites("v = *(u32*)(p + (i + j));"), [])
        self.assertEqual(sites("v = *(Hdr**)(p + sizeof(Hdr));"), [])

    def test_a_pointer_computation_that_is_not_dereferenced(self):
        self.assertEqual(sites("p = (T*)(base + i * 0x2c);"), [])
        self.assertEqual(sites("f((T*)(base + i * 4), 1);"), [])

class Gate(unittest.TestCase):
    def test_a_grandfathered_body_may_not_hide_one(self):
        flagged = {"0027d8d0": ("src/Battle/battle.c", {"sum_deref": 1, "raw_offset": 1})}
        self.assertEqual(set(P.ungrandfathered(flagged, {"0027d8d0"})), {"0027d8d0"})
        flagged = {"0027d8d0": ("src/Battle/battle.c", {"raw_offset": 1})}
        self.assertEqual(P.ungrandfathered(flagged, {"0027d8d0"}), {})


if __name__ == "__main__":
    unittest.main()
