#!/usr/bin/env python3
"""tools/cast_polish.py: the casts of a lifted P4 body that change nothing."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import cast_polish as P  # noqa: E402

WRAPPER = ("// FUN_002C25E0\ns32 btlCond_FRHP(u8 *action, u32 conditionValue) {\n"
           "    return (int)func_002c1080((int)((int)action), (u32)conditionValue, "
           "(u32)((1 << ((u8)((BtlAction *)action)->unit->genus)) & 0xFFFF), (u32)0x180000, (u16)0, "
           "(code *)((code)btlCond_MYHANSYA));\n}\n")


class PolishTests(unittest.TestCase):
    def test_literal_casts(self):
        self.assertEqual(P.drop_literal_casts("f((u32)0, (u16)0x10, (s32)-1, (float)3, (u32)x)"),
                         "f(0, 0x10, (s32)-1, (float)3, (u32)x)")

    def test_double_and_round_trip_casts(self):
        self.assertEqual(P.drop_double_casts("f((int)((int)a), (s32)((int)b))"), "f((int)a, (s32)((int)b))")
        self.assertEqual(P.drop_pointer_round_trips("g((BtlAction *)((s32)formation))"), "g((BtlAction *)formation)")

    def test_identity_casts_need_the_declared_type(self):
        text = "// FUN_00100010\nu32 f(u32 flags, s32 count) {\n    u16 id;\n    return (u32)flags + (u32)count + (u16)id;\n}\n"
        out = P.strip_identity_casts(text)
        self.assertIn("return flags + (u32)count + id;", out)

    def test_member_casts(self):
        out = P.drop_member_casts("x = (u8)((BtlAction *)a)->unit->genus + (u16)(b)->unit->charId;"
                                  " f((code *)((code)g));")
        self.assertEqual(out, "x = ((BtlAction *)a)->unit->genus + b->unit->charId; f((code *)g);")

    def test_a_cast_parameter_takes_its_type(self):
        text = "// FUN_00100010\nu32 f(u8 *x, u32 y) {\n    return g((BtlAction *)x) + ((BtlAction *)x)->flags + h((int)x);\n}\n"
        out = P.retype_cast_parameters(text, {"BtlAction"})
        self.assertIn("u32 f(BtlAction *x, u32 y)", out)
        self.assertIn("return g(x) + (x)->flags + h((int)x);", out)

    def test_two_pointee_types_leave_the_parameter_alone(self):
        text = "// FUN_00100010\nu32 f(u8 *x) {\n    return g((BtlAction *)x) + h((BtlUnit *)x);\n}\n"
        self.assertEqual(P.retype_cast_parameters(text, {"BtlAction", "BtlUnit"}), text)

    def test_a_bare_use_leaves_the_parameter_alone(self):
        text = "// FUN_00100010\nu32 f(u8 *x) {\n    return g((BtlAction *)x) + k(x);\n}\n"
        self.assertEqual(P.retype_cast_parameters(text, {"BtlAction"}), text)

    def test_the_whole_wrapper(self):
        out = P.polish_function(WRAPPER, {"BtlAction"})
        self.assertIn("s32 btlCond_FRHP(BtlAction *action, u32 conditionValue)", out)
        self.assertIn("func_002c1080((int)action, conditionValue, (u32)((1 << (action->unit->genus)) & 0xFFFF), "
                      "0x180000, 0, (code *)btlCond_MYHANSYA)", out)

    def test_the_declarator_is_never_touched(self):
        text = "// FUN_00100010\nu32 f(u32 x) {\n    return 0;\n}\n"
        self.assertEqual(P.polish_function(text), text)


if __name__ == "__main__":
    unittest.main()
