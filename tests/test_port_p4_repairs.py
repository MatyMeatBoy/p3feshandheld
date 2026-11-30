#!/usr/bin/env python3
"""tools/port_p4.py repairs: struct recovery, constants, call targets, alias macros."""

import struct
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))

import c_items as C  # noqa: E402
import port_p4 as P  # noqa: E402


def port_with(items, text="// FUN_00000000\nint f(void)\n{\n\treturn RwGet(1);\n}"):
    pair = P.Pair(0, 0, 0, [], "f.c", 0)
    return P.Port(pair, "u.c", "f", list(items), text)


class StructRecoveryTests(unittest.TestCase):
    def test_forwarders_and_flat_words_become_members(self):
        layout = {}
        text = P.plan_object_access(
            "// FUN_005103C0\nUint32 func_005103c0(Uint32 a0, Uint32 a1)\n{\n"
            "\treturn g(*(Uint32 *)((Uint8 *)a0 + 0x48), a1);\n}", layout)
        self.assertIn("a0->field_48", text)
        self.assertIn("@STRUCT:a0@ *a0", text)
        self.assertEqual(layout, {"a0": {0x48: "Uint32"}})
        layout = {}
        text = P.plan_object_access(
            "// FUN_004be3f8\nvoid f(Uint32 *object)\n{\n\tobject[3] = 0;\n\tobject[0x10 / 4] = 1;\n}", layout)
        self.assertEqual(layout, {"object": {12: "Uint32", 16: "Uint32"}})
        self.assertIn("object->field_0c = 0;", text)
        self.assertIsNone(P.plan_object_access("// FUN_00000000\nvoid f(Uint32 *p)\n{\n\tp[i] = 0;\n}", {}))
        definition = P.struct_text("Obj", {4: "Uint32", 12: "Uint32"})
        self.assertIn("Uint8 pad_00[0x4];", definition)
        self.assertIn("Uint8 pad_08[0x4];", definition)

    def test_const_source_and_array_parameters(self):
        layouts = {}
        text = P.plan_object_access(
            "// FUN_005321A8\nUint32 f(Uint32 *object, const Uint32 *source)\n{\n"
            "\tobject[1] = source[2];\n\treturn 1;\n}", layouts)
        self.assertIn("const @STRUCT:source@ *source", text)
        self.assertEqual(sorted(layouts), ["object", "source"])
        arrays = P.array_params("// FUN_0054CCC0\nvoid f(ADXPD pd, Sint16 *d0, Sint16 *d1)\n{\n"
                                "\tpd->a = d0[0];\n\tpd->b = d0[1];\n\td1[1] = 0;\n}")
        self.assertIn("Sint16 d0[2], Sint16 d1[2]", arrays)

    def test_immediate_patch_rewrites_one_constant(self):
        lui = (15 << 26) | (5 << 16) | 0xFF00
        cand = struct.pack("<II", lui, (13 << 26) | (5 << 21) | (5 << 16) | 0x0C03)
        retail = struct.pack("<II", lui, (13 << 26) | (5 << 21) | (5 << 16) | 0x0601)
        text = "// FUN_0059CC70\nx f(void)\n{\n\treturn g(0xff000c03);\n}"
        fixed, why = P.immediate_patch(cand, [], retail, text)
        self.assertEqual(why, "ok")
        self.assertIn("0xff000601", fixed)
        load = (35 << 26) | (4 << 21) | (2 << 16)
        fixed, why = P.immediate_patch(struct.pack("<I", load | 0x46), [], struct.pack("<I", load | 0x40), text)
        self.assertIsNone(fixed)
        self.assertEqual(why, "struct offset differs")

    def test_immediate_patch_rewrites_a_lone_lui_constant(self):
        # lui alone builds 0x180000 in retail and 0x80000 in the twin; no ori follows
        lui = lambda imm: struct.pack("<I", (15 << 26) | (7 << 16) | imm)
        text = "// FUN_002C25E0\nx f(void)\n{\n\treturn g(0x80000);\n}"
        fixed, why = P.immediate_patch(lui(0x8), [], lui(0x18), text)
        self.assertEqual(why, "ok")
        self.assertIn("0x180000", fixed)
        # lui + an unchanged ori: the low half is kept
        ori = struct.pack("<I", (13 << 26) | (7 << 21) | (7 << 16) | 0x0010)
        text = "// FUN_002C25E0\nx f(void)\n{\n\treturn g(0x80010);\n}"
        fixed, why = P.immediate_patch(lui(0x8) + ori, [], lui(0x18) + ori, text)
        self.assertEqual(why, "ok")
        self.assertIn("0x180010", fixed)

    def test_sp_names_do_not_match_speed(self):
        self.assertEqual(P.plausibility_issues("void f(int speed){ g(speed); }"), [])
        self.assertIn("m2c_name", P.plausibility_issues("void f(void){ int sp1C; }"))


class CallTargetTests(unittest.TestCase):
    HEADER = ("#ifdef __cplusplus\nextern \"C\"\n{\n#endif\n"
              "/* Matrix multiply */\nextern RwMatrix *\nRwMatrixMultiply(RwMatrix * out,\n"
              "                 const RwMatrix * a);\n"
              "static int helper(void) { return RwMatrixMultiply(0, 0) != 0; }\n"
              "extern RWASMAPI(void) RwOther(int x);\n")

    def test_find_prototype_reads_a_header_declaration(self):
        self.assertEqual(P.find_prototype(self.HEADER, "RwMatrixMultiply"),
                         "RwMatrix * RwMatrixMultiply(RwMatrix * out, const RwMatrix * a)")
        self.assertEqual(P.find_prototype(self.HEADER, "RwOther"), "RWASMAPI(void) RwOther(int x)")
        self.assertIsNone(P.find_prototype(self.HEADER, "helper"))
        self.assertIsNone(P.find_prototype(self.HEADER, "NoSuchFunction"))

    def test_decl_item_name_is_the_one_before_the_parameter_list(self):
        item = C.split_items("extern RWASMAPI(void) RwMatrixMultiply(RwMatrix *d, const RwMatrix *a);")[0]
        self.assertEqual(item.defines, {"RwMatrixMultiply"})

    def test_conflicting_alias_macros_are_spelled_out_per_port(self):
        a = port_with([(3, -1, "#define RwGet func_00001000")])
        b = port_with([(3, -1, "#define RwGet func_00002000")])
        P.resolve_alias_conflicts([a, b])
        self.assertIn("func_00001000(1)", a.function_text)
        self.assertIn("func_00002000(1)", b.function_text)
        self.assertEqual(a.items, [])
        self.assertEqual(a.alias_decls, [("RwGet", "func_00001000")])
        same_a = port_with([(3, -1, "#define RwGet func_3")])
        same_b = port_with([(3, -1, "#define RwGet func_3")])
        P.resolve_alias_conflicts([same_a, same_b])
        self.assertEqual(len(same_a.items), 1)               # agreeing ports keep the shared macro

    def test_p4_names_are_not_adopted_for_a_second_address(self):
        p3 = P.P3.__new__(P.P3)
        p3.markers = {0x5465D0: ("u.c", {"name": "adxstm_stop_nw", "addr": 0x5465D0})}
        p3.symbols = {}
        p3._bound = None
        self.assertEqual(p3.name_at(0x5465A0, "adxstm_stop_nw", True), "func_005465a0")
        self.assertEqual(p3.name_at(0x5465D0, "adxstm_stop_nw", True), "adxstm_stop_nw")
        self.assertEqual(p3.name_at(0x600000, "AnotherName", True), "AnotherName")

    def test_one_unresolvable_name_for_two_retail_targets_is_flagged(self):
        def row(addr, symbol, target):
            return {"addr": f"{addr:08x}", "name": f"f{addr:x}", "status": "MATCH", "file": "u.c",
                    "relocations": [{"type": "R_MIPS_26", "symbol": symbol, "offset": 8,
                                     "retail_target": f"{target:#010x}"}]}
        p3 = P.P3.__new__(P.P3)
        p3.markers = {}
        p3.symbols = {}
        p3.status = {0x600000: row(0x600000, "Lib_Lock", 0x5617C0)}     # elsewhere in the tree
        settler = P.Settler.__new__(P.Settler)
        settler.p3 = p3
        settler._sym_targets = None
        same = [row(0x500000, "Lib_Lock", 0x5617C0)]
        self.assertEqual(settler.inconsistent_calls(same, {0x500000}), {})
        other = [row(0x500000, "Lib_Lock", 0x539848)]
        self.assertEqual(len(settler.inconsistent_calls(other, {0x500000})), 1)
        # a name that resolves (func_XXXXXXXX) is the audit's business, not this check's
        self.assertEqual(settler.inconsistent_calls([row(0x500000, "func_00539848", 0x539848)], {0x500000}), {})
        # two ports of one unit disagreeing about one name are both flagged
        both = [row(0x500000, "Wrap", 0x5A0000), row(0x500010, "Wrap", 0x5B0000)]
        self.assertEqual(len(settler.inconsistent_calls(both, {0x500000, 0x500010})), 2)

    def test_repair_points_a_call_at_the_function_retail_calls(self):
        p3 = P.P3.__new__(P.P3)
        p3.markers = {0x4C2200: ("rwplcore.c", {"name": "RwMatrixMultiply", "addr": 0x4C2200}),
                      0x4C2F30: ("rwplcore.c", {"name": "FUN_004c2f30", "addr": 0x4C2F30})}
        p3.symbols = {0x4C2F30: "RwMatrixMultiply"}
        p3._bound = None
        settler = P.Settler.__new__(P.Settler)
        settler.p3 = p3
        names = {"RwMatrixMultiply": 0x4C2200}
        # P3's C already uses the name for the wrong function: the call gets the placeholder
        self.assertEqual(settler.p3_name_for(0x4C2F30, names), "func_004c2f30")
        self.assertEqual(settler.p3_name_for(0x4C2200, names), "RwMatrixMultiply")


if __name__ == "__main__":
    unittest.main()
