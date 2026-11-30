"""tools/fix_data_symbols.py: spelling, declaration lookup, simultaneous renames."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import fix_data_symbols as F  # noqa: E402

GP = 0x7D2CF0


def fixer():
    obj = F.Fixer.__new__(F.Fixer)
    obj.gp, obj.table, obj.recovered, obj.manual = GP, {}, {}, []
    return obj


class Spelling(unittest.TestCase):
    def test_abs_suffix_and_case_follow_the_old_name(self):
        self.assertEqual(F.spelling("D_005DBFD0_abs", 0x5DBF40, GP, {}), "D_005DBF40_abs")
        self.assertEqual(F.spelling("DAT_0095897a_abs", 0x958972, GP, {}), "DAT_00958972_abs")
        self.assertEqual(F.spelling("D_00713f1c", 0x69C65C, GP, {}), "D_0069c65c")

    def test_gp_names_use_the_offset_from_gp(self):
        self.assertEqual(F.spelling("iGpffffb6fc", GP - 0x48F0, GP, {}), "iGpffffb710")

    def test_function_kinds_are_kept_and_recovered_names_win(self):
        self.assertEqual(F.spelling("FUN_003c0c30", 0x3BF510, GP, {}), "FUN_003bf510")
        self.assertEqual(F.spelling("DAT_007cca60", 0x7CCA68, GP, {0x7CCA68: "gThing"}), "gThing")


class Declarations(unittest.TestCase):
    TEXT = (
        "#pragma alias D_00713D54 DAT_0069c514\n"
        "extern void (*D_00713D54[])(u8 *emitter, f32 scale);\n"
        "extern u32 DAT_00957bd0;\n"
        "extern u8 DAT_00957bd0_abs[];\n"
        "void f(void) { D_00713D54[0](0, 1.0f); }\n"
    )

    def test_finds_function_pointer_arrays_and_skips_pragmas(self):
        self.assertEqual(F.find_declaration(self.TEXT, "D_00713D54"), "void (*D_00713D54[])(u8 *emitter, f32 scale)")
        self.assertEqual(F.find_declaration(self.TEXT, "DAT_00957bd0_abs"), "u8 DAT_00957bd0_abs[]")
        self.assertIsNone(F.find_declaration(self.TEXT, "D_missing"))

    def test_declares_only_rejects_multi_declarator_lines(self):
        self.assertTrue(F.declares_only("extern u32 A;", "A"))
        self.assertTrue(F.declares_only("extern void (*A[])(int, int);", "A"))
        self.assertFalse(F.declares_only("extern u32 A, B;", "A"))

    def test_unused_declarations_and_pragmas_are_retired(self):
        lines = ["#pragma alias OLD DAT_1", "extern u8 OLD[];", "extern u8 NEW[];", "void f(void) { g(NEW); }"]
        self.assertEqual(F.retire_declarations(lines, {"OLD"}), "extern u8 NEW[];\nvoid f(void) { g(NEW); }")
        used = lines[:3] + ["void f(void) { g(OLD); }"]
        self.assertIn("extern u8 OLD[];", F.retire_declarations(used, {"OLD"}))


class Apply(unittest.TestCase):
    SOURCE = (
        "extern u8 D_005DBF40_abs[];\n"
        "extern u8 D_005DBF70_abs[];\n"
        "// FUN_00168220\n"
        "void f(void)\n"
        "{\n"
        "    g(D_005DBF40_abs);\n"
        "    h(D_005DBF70_abs);\n"
        "}\n"
    )

    def edit(self, source, mapping):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "x.c"
            path.write_bytes(source.encode())
            edited = fixer().apply(path, [({"addr": "0x168220"}, mapping)])
            return edited, path.read_text()

    def test_a_swap_does_not_chain(self):
        edited, text = self.edit(self.SOURCE, {"D_005DBF40_abs": "D_005DBF70_abs", "D_005DBF70_abs": "D_005DBF40_abs"})
        self.assertEqual(edited, [0x168220])
        self.assertIn("g(D_005DBF70_abs);", text)
        self.assertIn("h(D_005DBF40_abs);", text)

    def test_a_new_symbol_is_declared_like_the_old_one_and_the_old_one_retired(self):
        edited, text = self.edit(self.SOURCE, {"D_005DBF40_abs": "D_006AF620_abs"})
        self.assertEqual(edited, [0x168220])
        self.assertIn("extern u8 D_006AF620_abs[];", text)
        self.assertNotIn("extern u8 D_005DBF40_abs[];", text)
        self.assertIn("g(D_006AF620_abs);", text)

    def test_mixed_line_endings_survive(self):
        source = self.SOURCE.replace("\n", "\r\n")
        _, text = self.edit(source, {"D_005DBF40_abs": "D_006AF620_abs"})
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "x.c"
            path.write_bytes(source.encode())
            fixer().apply(path, [({"addr": "0x168220"}, {"D_005DBF40_abs": "D_006AF620_abs"})])
            raw = path.read_bytes()
        self.assertEqual(raw.count(b"\r\n"), raw.count(b"\n"))


if __name__ == "__main__":
    unittest.main()
