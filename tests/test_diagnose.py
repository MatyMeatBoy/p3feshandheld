import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import diagnose as D
import fndiff
import probe_subs


class ClassificationTests(unittest.TestCase):
    def kinds(self, retail, obj, rel=()):
        return {hint.kind for hint in D.classify(retail, obj, rel)}

    def test_load_order_and_address_inputs(self):
        retail = ["lw $v0, 4($s0)", "lw $v1, 8($s0)", "addu $v0, $v0, $v1", "jr $ra", "nop"]
        obj = ["lw $v1, 8($s0)", "lw $v0, 4($s0)", "addu $v0, $v1, $v0", "jr $ra", "nop"]
        self.assertTrue({"load_order", "address_order"} <= self.kinds(retail, obj))

    def test_load_before_index_shift(self):
        retail = ["sll $v1, $a0, 2", "lw $v0, -0x6294($gp)", "addu $v0, $v1, $v0"]
        obj = ["lw $v1, 0x0($gp)", "sll $v0, $a0, 2", "addu $v0, $v1, $v0"]
        self.assertIn("load_order", self.kinds(retail, obj, {0}))

    def test_consistent_saved_register_swap(self):
        self.assertTrue(D.register_swap(["lw $s0, 0x4($s1)", "lw $s1, 0x8($s0)"],
                                        ["lw $s1, 0x4($s0)", "lw $s0, 0x8($s1)"]))
        self.assertFalse(D.register_swap(["lw $s0, 0x4($s1)", "lw $s1, 0x8($s0)"],
                                         ["lw $s1, 0x4($s0)", "lw $s1, 0x8($s1)"]))
        self.assertNotIn("saved_registers", self.kinds(["lw $v1, 4($a0)"], ["lw $v0, 4($a0)"]))

    def test_register_width_frame_and_constant(self):
        retail = ["addiu $sp, $sp, -0x30", "lh $v0, 8($a0)", "dsra32 $a1, $v0, 0x10", "daddiu $a0, $zero, 0x1", "jal"]
        obj = ["addiu $sp, $sp, -0x20", "lhu $v0, 8($a0)", "addiu $a0, $zero, 0x1", "jal"]
        self.assertTrue({"frame", "extension", "constant", "call_setup"} <= self.kinds(retail, obj))

    def test_cop2_registers_are_not_call_setup(self):
        retail = ["jal", "nop", "qmfc2.ni $a1, $vf0", "pextuw $a0, $zero, $a1"]
        obj = ["jal", "nop", "qmfc2.ni $a3, $vf0", "pextuw $a2, $zero, $a3"]
        self.assertIn("asm_operands", self.kinds(retail, obj))
        self.assertNotIn("call_setup", self.kinds(retail, obj))

    def test_zero_branch_does_not_request_duplicating_null_test(self):
        retail = ["jal", "nop", "bnez $v0, .+5", "nop", "bnez $v0, .+5", "nop"]
        obj = ["jal", "nop", "bnez $v0, .+5", "nop"]
        self.assertTrue({"null_test", "branch_order"} <= self.kinds(retail, obj))
        source = D.Source("u32 f(void)\n{\n    R* res = get();\n    if (res == NULL) {\n        return 0;\n    }\n    return res->flags;\n}", [])
        self.assertEqual(source.candidates({"null_test"}), {})

    def test_materialised_boolean_and_relocated_load(self):
        self.assertIn("boolean_value", self.kinds(["sltu $v0, $zero, $v0", "bnez $v0, .+5"], ["bnez $v0, .+5"]))
        diff = fndiff.FunctionDiff(0x100000, bytes.fromhex("0000828f0800e003"),
                                   bytes.fromhex("34a2828f0800e00300000000"),
                                   [{"offset": 0, "r_type": 7}])
        self.assertEqual(D.classify(*D.decode_diff(diff)), [])


class StarterTests(unittest.TestCase):
    def variants(self, source, decls, kinds):
        groups = D.Source(source, decls).candidates(kinds)
        for group in probe_subs.normalise(groups).values():
            for edits in group.values():
                # Starter anchors are real and unique, and parse exactly as probe_subs expects.
                for _, old, new in edits:
                    self.assertEqual(source.count(old), 1)
                    self.assertNotEqual(old, new)
                self.assertNotEqual(probe_subs.apply_edits(source, source, edits), source)
        return groups

    def test_decl_order_does_not_edit_aggregate_layout(self):
        body = """u32 scan(Scan* root)
{
    struct {
        int first;
        int second;
    } frame;
    u32 sequence;
    u32* item;

    item = root->entry;
    return group(item, sequence, &frame);
}"""
        groups = self.variants(body, [], {"saved_registers"})
        self.assertEqual(list(groups["declaration_order"]), ["item_before_sequence"])

    def test_array_type_and_field_staging(self):
        body = """u32 get(Work* work, Frame* frame, s32 index)
{
    work->posX = frame->values[0];
    work->posY = frame->values[1];
    return work->slots[index];
}"""
        groups = self.variants(body, ["    f32 values[3];\n    u32 slots[10];"], {"address_order", "load_order"})
        self.assertIn("const u32* slotsSlot = &work->slots[index];", next(iter(groups["element_address"].values()))[1])
        self.assertIn("f32 posYValue = frame->values[1];", next(iter(groups["stage_loads_review_aliasing"].values()))[1])

    def test_no_type_guess_for_ambiguous_member(self):
        body = "u32 get(Work* work, s32 index)\n{\n    return work->slots[index];\n}"
        groups = D.Source(body, ["u32 slots[3];\ns32 slots[3];"]).candidates({"address_order"})
        self.assertEqual(groups, {})

    def test_named_global_type_disambiguates_indexed_field(self):
        body = "u32 get(s32 index)\n{\n    return menu->values[index];\n}"
        types = """extern const EvtMenuData* menu;
struct EvtMenuData {
    u32 values[10];
};
struct OtherMenu {
    s32 values[3];
};"""
        groups = self.variants(body, [types], {"address_order"})
        self.assertIn("const u32* valuesSlot = &menu->values[index];", next(iter(groups["element_address"].values()))[1])

    def test_stage_actual_callee_arg(self):
        body = "void run(Work* work)\n{\n    play(work->id, 2, work->onFrames);\n    mix(work->id, bump());\n}"
        variants = self.variants(body, ["u32 id;\ns8 onFrames;"], {"call_setup"})["stage_call_argument"]
        self.assertTrue(all(label.startswith("play_") for label in variants))
        self.assertTrue(any("s8 onFramesArg = work->onFrames;" in edit[1] for edit in variants.values()))

    def test_width_and_literal_candidates_use_real_source_types(self):
        body = """void run(Work* work)
{
    s32 duration = work->delay;
    f32 distance = 1;
    play(duration, distance);
}"""
        groups = self.variants(body, ["s16 delay;"], {"extension", "constant"})
        self.assertEqual(groups["field_snapshot_width_review_promotions"]["duration"][1],
                         "    s16 duration = work->delay;")
        self.assertIn("1.0f", next(iter(groups["float_literal"].values()))[1])

    def test_early_return_and_switch_edits(self):
        body = """u32 get(Work* work)
{
    if (work == NULL) {
        return 0;
    } else {
        return work->id;
    }
    switch (work->x) {
    case 0:
        break;
    case -1:
        work->flags |= 4;
        break;
    }
}"""
        groups = self.variants(body, [], {"branch_order"})
        self.assertIn("work != NULL", next(iter(groups["branch_layout"].values()))[1])
        self.assertTrue(next(iter(groups["switch_case_order"].values()))[1].lstrip().startswith("case -1:"))

    def test_cli_excludes_nonmatching_fallback_and_does_not_write_source(self):
        raw = (b"// FUN_00101000 NONMATCHING\r\n#ifdef NON_MATCHING\r\n"
               b"u32 scan(void)\r\n{\r\n    u32 sequence;\r\n    u32* item;\r\n"
               b"    return 0;\r\n}\r\n#else\r\nINCLUDE_ASM(\"demo\", scan);\r\n#endif\r\n")
        with tempfile.TemporaryDirectory() as temp:
            src, spec = Path(temp) / "test.c", Path(temp) / "diag.json"
            src.write_bytes(raw)
            diff = fndiff.FunctionDiff(0x101000, bytes.fromhex("e0ffbd27"), bytes.fromhex("d0ffbd27"), [])
            with patch.object(D.fndiff, "load_function_diff", return_value=diff) as load_diff:
                with contextlib.redirect_stderr(io.StringIO()) as diag:
                    self.assertEqual(D.main([str(src), "0x00101000", "--spec", str(spec)]), 0)
                load_diff.assert_called_once_with(src, "scan", 0x101000)
            output = json.loads(spec.read_text())
            self.assertIn("frame:", diag.getvalue())
            self.assertIn("item_before_sequence", output["declaration_order"])
            self.assertNotIn("INCLUDE_ASM", spec.read_text())
            self.assertEqual(src.read_bytes(), raw)


if __name__ == "__main__":
    unittest.main()
