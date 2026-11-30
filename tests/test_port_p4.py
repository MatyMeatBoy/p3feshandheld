#!/usr/bin/env python3
"""tools/c_items.py and the pure helpers of tools/port_p4.py."""

import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))

import c_items as C  # noqa: E402
import port_p4 as P  # noqa: E402

SAMPLE = """#include "cri_xpt.h"
#define FOO func_0012abcd
#define BAR(x) ((x) + FOO)
typedef struct { int a; } Obj;
extern Uint8 D_00756980[];
extern void func_004be0d0(Uint32 *object);
static Sint32 counter = 0;
static const Sint16 tbl[4] = { 1, 2, 3, 4 };

// 100% matching!
// FUN_004BDDA8
#pragma schedule on
Uint32 *Create(Uint32 *object, Uint32 size)
{
	if (object == NULL) { /* } */ func_004be0d0(D_00756980); return NULL; }
	return object;
}
#pragma schedule off

#ifdef NON_MATCHING
int hidden(void) { return 0; }
#endif
"""


class ItemTests(unittest.TestCase):
    def setUp(self):
        self.items = C.split_items(SAMPLE)

    def test_kinds_and_definitions(self):
        kinds = [(i.kind, sorted(i.defines)) for i in self.items]
        self.assertIn(("pp", ["FOO"]), kinds)
        self.assertIn(("type", ["Obj"]), kinds)
        self.assertIn(("decl", ["D_00756980"]), kinds)
        self.assertIn(("decl", ["func_004be0d0"]), kinds)
        self.assertIn(("data", ["counter"]), kinds)
        self.assertIn(("data", ["tbl"]), kinds)
        self.assertIn(("func", ["Create"]), kinds)

    def test_marker_attaches_to_the_function_not_the_pragma(self):
        func = next(i for i in self.items if i.kind == "func" and "Create" in i.defines)
        self.assertEqual(func.marker, 0x4BDDA8)

    def test_macro_uses_and_conditional_groups(self):
        bar = next(i for i in self.items if "BAR" in i.defines)
        self.assertIn("FOO", bar.uses)
        hidden = next(i for i in self.items if "hidden" in i.defines)
        self.assertTrue(hidden.cond)
        create = next(i for i in self.items if "Create" in i.defines)
        self.assertFalse(create.cond)

    def test_kr_definition_is_one_function_item(self):
        text = ("int x;\n// FUN_00100010\nu8 *Create(object, size)\nu8 *object;\nu32 size;\n"
                "{\n  if (object) { return object; }\n  return 0;\n}\nint y;\n")
        items = C.split_items(text)
        kinds = [(i.kind, sorted(i.defines)) for i in items]
        self.assertEqual(kinds, [("decl", ["x"]), ("func", ["Create"]), ("decl", ["y"])])
        self.assertEqual(items[1].marker, 0x100010)
        self.assertEqual((items[1].start, items[1].end), (2, 8))

    def test_braces_in_comments_do_not_end_a_function(self):
        func = next(i for i in self.items if "Create" in i.defines)
        self.assertIn("return object;", func.text)


class HelperTests(unittest.TestCase):
    def test_retarget_skips_comments_and_strings_and_drops_volatile(self):
        text = 'void f(volatile int *p) { /* func_1 */ g("func_1"); func_1(p); }'
        out = P.retarget_text(text, {"func_1": "func_2"})
        self.assertEqual(out, 'void f(int *p) { /* func_1 */ g("func_1"); func_2(p); }')

    def test_prototype_and_extern_data(self):
        items = C.split_items("static Sint32 helper(Sint32 a)\n{\n\treturn a;\n}\n"
                              "static const Sint16 tbl[4] = { 1, 2, 3, 4 };\n")
        self.assertEqual(P.Lifter._prototype(items[0]), "extern Sint32 helper(Sint32 a);")
        self.assertEqual(P.Lifter._extern_data(items[1]), "extern const Sint16 tbl[4];")

    def test_placeholder_names(self):
        self.assertIsNotNone(P.PLACEHOLDER.match("func_004bd6a0"))
        self.assertIsNotNone(P.PLACEHOLDER.match("D_00756980"))
        self.assertIsNone(P.PLACEHOLDER.match("ADXCRS_Lock"))

    def test_include_path_normalisation(self):
        self.assertEqual(P.normalize("src/cri/../../include/a/./b.h"), "include/a/b.h")

    def test_plausibility_screen(self):
        flagged = {
            "raw_offset": "u8 *f(u8 *p){ *(s32 *)((u8 *)(p) + 0x7C) = 1; return p; }",
            "m2c_name": "void f(s32 arg0, s32 temp_2){ g(arg0); }",
            "ghidra_name": "void f(int param_1){ int iVar1; }",
            "flat_array": "void f(Uint32 *object){ object[1] = 0; }",
            "goto": "void f(void){ goto end; end:; }",
        }
        for name, source in flagged.items():
            self.assertIn(name, P.plausibility_issues(source), source)
        for source in ("void f(ADXB adxb){ adxb->nch = 2; }",
                       "void f(Uint8 *buf){ buf[1] = buf[0]; }",
                       "void f(Sint16 *pcm){ *pcm = 0; pcm[0] = 1; }"):
            self.assertEqual(P.plausibility_issues(source), [], source)

    def test_register_and_volatile_are_dropped(self):
        out = P.retarget_text("void f(volatile int *p) { register int t = *p; g(t); }", {})
        self.assertEqual(out, "void f(int *p) { int t = *p; g(t); }")

    def test_asm_and_register_binding_screen(self):
        self.assertTrue(P.ASM_BODY.search(C.blank_out('void f(void){ __asm__("nop"); }')))
        self.assertTrue(P.SCREEN.search("register int x asm(\"s0\");"))
        self.assertIsNone(P.ASM_BODY.search(C.blank_out("int f(int a){ return a; }")))

    def test_replace_with_prototype_keeps_neighbours(self):
        source = ("int keep(void) { return 1; }\n"
                  "// FUN_00532118 NONMATCHING\n"
                  "long Moved(long a,\n  int b)\n{\n  if (a) { return b; }\n  return 0;\n}\n"
                  "int after(void) { return 2; }\n")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "x.c"
            path.write_text(source, newline="")
            self.assertTrue(P.replace_with_prototype(path, 0x532118))
            text = path.read_text()
        self.assertIn("long Moved(long a, int b);", text)
        self.assertIn("int keep(void) { return 1; }", text)
        self.assertIn("int after(void) { return 2; }", text)
        self.assertNotIn("FUN_00532118", text)
        self.assertNotIn("return b;", text)

    def test_replace_with_prototype_preserves_crlf(self):
        source = "// FUN_00100000\r\nint f(void)\r\n{\r\n  return 1;\r\n}\r\nint g(void);\r\n"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "x.c"
            path.write_bytes(source.encode())
            self.assertTrue(P.replace_with_prototype(path, 0x100000))
            data = path.read_bytes()
        self.assertEqual(data, b"int f(void);\r\nint g(void);\r\n")


if __name__ == "__main__":
    unittest.main()
