"""fn_splice: whole-definition replacement that keeps line endings and surrounding pragmas."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import fn_splice

SOURCE = (
    "#pragma push\n"
    "#pragma opt_loop_invariants on\n"
    "// FUN_00100010 NONMATCHING\n"
    "INCLUDE_ASM(\"Module/unit\", func_00100010);\n"
    "#pragma pop\n"
    "\n"
    "// FUN_00100020\n"
    "int other(int x)\n"
    "{\n"
    "    if (x) {\n"
    "        return 1;\n"
    "    }\n"
    "    return 0;\n"
    "}\n"
    "\n"
    "// FUN_00100040 NONMATCHING\n"
    "void last(void)\n"
    "{\n"
    "}\n"
)

STUB_BODY = "// FUN_00100010\nint stub(void)\n{\n    return 4;\n}\n"

GUARDED = (
    "// FUN_00100050 NONMATCHING\n"
    "#ifdef NON_MATCHING\n"
    "int g(void)\n"
    "{\n"
    "    return 1;\n"
    "}\n"
    "#else\n"
    "int g(void);\n"
    "INCLUDE_ASM(\"M/u\", g);\n"
    "#endif\n"
    "\n"
    "// FUN_00100060\n"
    "int h(void)\n"
    "{\n"
    "}\n"
)


class SpliceTests(unittest.TestCase):
    def test_function_span_finds_marker_to_closing_brace(self):
        start, end, line = fn_splice.function_span(SOURCE, "FUN_00100020")
        self.assertTrue(SOURCE[start:end].startswith("// FUN_00100020\nint other"))
        self.assertTrue(SOURCE[start:end].endswith("    return 0;\n}\n"))
        self.assertEqual(line, "// FUN_00100020\n")

    def test_marker_is_case_insensitive_and_allows_trailing_text(self):
        _, _, line = fn_splice.function_span(SOURCE, "fun_00100040")
        self.assertEqual(line, "// FUN_00100040 NONMATCHING\n")

    def test_include_asm_stub_is_one_statement(self):
        new = fn_splice.splice(SOURCE, "FUN_00100010", STUB_BODY)
        self.assertIn("int stub(void)\n{\n    return 4;\n}\n#pragma pop\n", new)
        self.assertNotIn("INCLUDE_ASM", new)
        self.assertTrue(new.startswith("#pragma push\n#pragma opt_loop_invariants on\n"))
        self.assertIn("int other(int x)\n{\n    if (x) {", new)  # the next function is untouched

    def test_guarded_form_runs_to_its_endif(self):
        new = fn_splice.splice(GUARDED, "FUN_00100050", "// FUN_00100050\nint g(void)\n{\n    return 2;\n}\n")
        self.assertIn("return 2;", new)
        self.assertNotIn("#ifdef", new)
        self.assertNotIn("#endif", new)
        self.assertIn("// FUN_00100060\nint h(void)", new)

    def test_candidate_without_marker_keeps_the_files_marker_line(self):
        new = fn_splice.splice(SOURCE, "FUN_00100040", "int last(void)\n{\n    return 2;\n}")
        self.assertIn("// FUN_00100040 NONMATCHING\nint last(void)\n{\n    return 2;\n}\n", new)
        self.assertNotIn("void last", new)

    def test_crlf_and_lf_are_preserved_per_file(self):
        crlf = SOURCE.replace("\n", "\r\n")
        new = fn_splice.splice(crlf, "FUN_00100020", "// FUN_00100020\nint other(int x)\n{\n    return x;\n}\n")
        self.assertNotIn("\n", new.replace("\r\n", ""))
        self.assertIn("{\r\n    return x;\r\n}\r\n", new)
        lf = fn_splice.splice(SOURCE, "FUN_00100020",
                              "// FUN_00100020\r\nint other(int x)\r\n{\r\n    return x;\r\n}\r\n")
        self.assertNotIn("\r", lf)

    def test_missing_marker_raises(self):
        with self.assertRaises(fn_splice.SpliceError):
            fn_splice.function_span(SOURCE, "FUN_00999999")

    def test_put_command_writes_file_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "unit.c"
            target.write_bytes(SOURCE.replace("\n", "\r\n").encode("latin-1"))
            cand = Path(tmp) / "cand.c"
            cand.write_text("// FUN_00100020\nint other(int x)\n{\n    return -x;\n}\n")
            args = type("Args", (), {"file": str(target), "marker": "FUN_00100020", "candidate": str(cand)})
            self.assertEqual(fn_splice.put(args), 0)
            data = target.read_bytes()
            self.assertIn(b"return -x;\r\n}\r\n", data)
            self.assertNotIn(b"return 1;", data)


if __name__ == "__main__":
    unittest.main()
