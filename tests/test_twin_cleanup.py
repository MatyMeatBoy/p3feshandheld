#!/usr/bin/env python3
"""The pure helpers of tools/twin_cleanup.py (no compiler, retail image or P4 checkout)."""

import struct
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))

import twin_cleanup as T  # noqa: E402

UNIT = """#include "a.h"
#include "b.h"
extern u64 FUN_00100000();
void helper(int param_1);

// FUN_00100010
void helper(int param_1)
{
  FUN_00100000(param_1, 2);
}

#pragma push
// FUN_00100040
#pragma opt_propagation off
u32 other(int a)
{
  return helper(a) + 1;
}
#pragma pop

// FUN_00100080
s32 egyptian(u8 *p) {
    return FUN_00100000(p);
}
"""


class GrandfatheredTests(unittest.TestCase):
    TEXT = "# comment\n00100010 src/a.c raw_offset\n00100040 src/a.c goto,raw_offset\n00100080 src/b.c ghidra_name\n"

    def test_read(self):
        table = T.read_grandfathered(self.TEXT)
        self.assertEqual(table[0x100040], ("src/a.c", "goto,raw_offset"))
        self.assertEqual(len(table), 3)

    def test_inline_helper_entries_are_not_functions(self):
        text = "# c\n00100010 src/a.c raw_offset\ninline:src/a.c:helper src/a.c goto\n"
        self.assertEqual(list(T.read_grandfathered(text)), [0x100010])
        self.assertIn("inline:src/a.c:helper", T.drop_grandfathered(text, [0x100010]))

    def test_drop_keeps_comments_and_other_lines(self):
        out = T.drop_grandfathered(self.TEXT, [0x100040])
        self.assertIn("# comment", out)
        self.assertNotIn("00100040", out)
        self.assertIn("00100010", out)
        self.assertIn("00100080", out)


class SpanTests(unittest.TestCase):
    def test_spans_allman_pragma_and_egyptian_brace(self):
        spans = T.find_spans(UNIT)
        self.assertEqual({a: s.name for a, s in spans.items()},
                         {0x100010: "helper", 0x100040: "other", 0x100080: "egyptian"})
        lines = UNIT.split("\n")
        other = spans[0x100040]
        self.assertTrue(lines[other.start].startswith("u32 other"))      # pragma between marker and head skipped
        self.assertEqual(lines[other.end], "}")
        self.assertTrue(lines[spans[0x100080].start].startswith("s32 egyptian"))

    def test_signature_of_one_line(self):
        text = "// FUN_00100010\nvoid f(u8 *a,\n       int b)\n{\n}"
        self.assertEqual(T.signature_of(text), "void f(u8 *a, int b)")
        self.assertEqual(T.signature_of("// FUN_1\ns32 g(void) {\n  return 0;\n}"), "s32 g(void)")

    def test_bare_function_drops_neighbouring_pragmas(self):
        lifted = "/* schedule bracket */\n#pragma pop\n// FUN_00100010\nvoid f(void)\n{\n}\n#pragma schedule off"
        self.assertEqual(T.bare_function(lifted), "// FUN_00100010\nvoid f(void)\n{\n}")

    def test_replace_function_takes_the_old_push_pop_with_it(self):
        text = UNIT.replace("#pragma push\n// FUN_00100040\n#pragma opt_propagation off",
                            "// FUN_00100040\n#pragma push\n#pragma opt_propagation off")
        out = T.replace_function(text, 0x100040, "// FUN_00100040\nu32 other(s32 a)\n{\n  return a;\n}")
        self.assertNotIn("#pragma pop", out)
        self.assertNotIn("opt_propagation", out)
        self.assertIn("u32 other(s32 a)", out)
        self.assertIn("// FUN_00100080", out)                       # the neighbour is untouched

    def test_replace_function_leaves_unrelated_pragmas(self):
        out = T.replace_function(UNIT, 0x100010, "// FUN_00100010\nvoid helper(u8 *p)\n{\n}")
        self.assertIn("#pragma push", out)
        self.assertIn("#pragma pop", out)
        self.assertIsNone(T.replace_function(UNIT, 0x999999, "x"))

    def test_rename_skips_markers_and_partial_words(self):
        text = "// FUN_00100010\nvoid FUN_00100010(int a);\nFUN_00100010_p(1);\nx = FUN_00100010(2);\n"
        out = T.rename_identifier(text, "FUN_00100010", "Real")
        self.assertIn("// FUN_00100010\n", out)
        self.assertIn("void Real(int a);", out)
        self.assertIn("FUN_00100010_p(1);", out)                   # an alias is a different identifier
        self.assertIn("x = Real(2);", out)


class DeclarationTests(unittest.TestCase):
    def test_find_and_replace_file_scope_declaration(self):
        i = T.find_declaration(UNIT, "FUN_00100000")
        self.assertEqual(UNIT.split("\n")[i], "extern u64 FUN_00100000();")
        queue = []
        out = T.set_declaration(UNIT, "FUN_00100000", "void FUN_00100000(int a, int b);", queue)
        self.assertIn("void FUN_00100000(int a, int b);", out)
        self.assertNotIn("extern u64 FUN_00100000();", out)
        self.assertEqual(queue, [])

    def test_a_call_inside_a_body_is_not_a_declaration(self):
        self.assertIsNone(T.find_declaration("void f(void)\n{\n  g(1);\n}\n", "g"))

    def test_missing_declaration_is_queued_once(self):
        queue = []
        T.set_declaration(UNIT, "nothing", "void nothing(void);", queue)
        T.set_declaration(UNIT, "nothing", "void nothing(void);", queue)
        self.assertEqual(queue, ["void nothing(void);"])

    def test_existing_signature_prefers_the_definition(self):
        self.assertEqual(T.existing_signature(UNIT, "helper"), "void helper(int param_1)")
        self.assertEqual(T.existing_signature(UNIT, "FUN_00100000"), "extern u64 FUN_00100000()")
        self.assertIsNone(T.existing_signature(UNIT, "nope"))

    def test_preamble_block_goes_after_the_last_include(self):
        out = T.insert_preamble(UNIT, ['#include "gen.h"', "void x(void);"])
        lines = out.split("\n")
        self.assertEqual(lines[2], '#include "gen.h"')
        self.assertEqual(lines[3], "void x(void);")
        self.assertEqual(T.insert_preamble(UNIT, []), UNIT)


class DiagnosticTests(unittest.TestCase):
    LOG = """### mwccps2.exe Compiler:
#      In: include\\Graphics\\fooTwinTypes.h
#    From: src\\Graphics\\foo.c
# -----------------------------
#       9:  typedef int (*cb)(Bad *x);
#   Error:                       ^
#   ';' expected
### mwccps2.exe Compiler:
#    File: src\\Graphics\\foo.c
# -----------------------------
#     120:  x = g(a);
#   Error:       ^
#   illegal implicit conversion from 'int' to
#   'unsigned char *'
"""

    def test_unit_and_header_errors(self):
        errors = T.parse_mwcc_errors(self.LOG, "foo.c")
        self.assertEqual(errors[0][0], -9)                            # header line, negated
        self.assertEqual(errors[1][0], 120)
        self.assertEqual(errors[1][1], "illegal implicit conversion from 'int' to 'unsigned char *'")


class CallAdaptationTests(unittest.TestCase):
    def test_split_signature(self):
        self.assertEqual(T.split_signature("extern void f(u8 *a, const s32 n, f32 x);", "f"),
                         ("void", ["u8 *", "const s32", "f32"]))
        self.assertEqual(T.split_signature("u32 f();", "f"), ("u32", None))
        self.assertEqual(T.split_signature("void f(void);", "f"), ("void", []))
        self.assertEqual(T.split_signature("int f(unsigned int, short *);", "f"), ("int", ["unsigned int", "short *"]))
        self.assertIsNone(T.split_signature("int g(int);", "f"))

    def test_castable(self):
        self.assertTrue(T.castable("u8 *"))
        self.assertTrue(T.castable("u32"))
        self.assertTrue(T.castable("unsigned int"))
        self.assertFalse(T.castable("f32"))
        self.assertFalse(T.castable(None))

    def adapt(self, text, old, new, name="g"):
        spans = list(T.find_spans(text).values())
        return T.adapt_calls(text, spans, name, old, new)

    def test_arguments_cast_to_the_new_parameters_and_result_to_the_old_return(self):
        text = "// FUN_00100010\nvoid f(int a, int b)\n{\n  u32 r;\n  r = g(a, b + 1);\n  g(a, b);\n}\n"
        out = self.adapt(text, "u32 g(int x, int y)", "u8 *g(u8 *x, int y)")
        self.assertIn("  u8 *r;", out)                               # the local takes the new return type
        self.assertIn("r = g((u8 *)a, b + 1);", out)                 # so the result is not cast back
        self.assertIn("  g((u8 *)a, b);", out)                        # a statement keeps no result cast

    def test_a_result_used_as_an_argument_is_still_cast_to_the_old_type(self):
        text = "// FUN_00100010\nvoid f(int a)\n{\n  use(g(a));\n}\n"
        out = self.adapt(text, "u32 g(int x)", "u8 *g(int x)")
        self.assertIn("use((u32)g(a));", out)

    def test_function_pointer_typedefs_are_castable_parameters(self):
        T.FUNCTION_POINTER_TYPES.clear()
        T.FUNCTION_POINTER_TYPES.update(T.FUNCTION_POINTER_TYPEDEF.findall(
            "typedef u32 (*FormationPredicate)(BtlAction* unit, u32 selector);\ntypedef struct S S;"))
        self.assertEqual(T.FUNCTION_POINTER_TYPES, {"FormationPredicate"})
        self.assertTrue(T.castable("FormationPredicate"))
        self.assertFalse(T.castable("S"))
        T.FUNCTION_POINTER_TYPES.clear()

    def test_a_block_scope_declaration_is_not_a_call(self):
        text = "// FUN_00100010\nvoid f(int a)\n{\n    extern u32 g(void);\n    u32 r = g();\n}\n"
        out = self.adapt(text, "u8 *g(void)", "u32 g(void)")
        self.assertIn("    extern u32 g(void);", out)
        self.assertIn("u32 r = (u8 *)g();", out)

    def test_an_explicit_cast_already_converts_the_result(self):
        text = "// FUN_00100010\nvoid f(void)\n{\n    char *p = (char *)g();\n    u64 q = g();\n}\n"
        out = self.adapt(text, "u64 g(void)", "u8 *g(void)")
        self.assertIn("char *p = (char *)g();", out)             # not (char *)(u64)g()
        self.assertIn("u64 q = (u64)g();", out)
        self.assertTrue(T.preceded_by_cast("x = (u8 *)"))
        self.assertFalse(T.preceded_by_cast("if (a)"))
        self.assertFalse(T.preceded_by_cast("foo(a)"))

    def test_equal_prototypes_change_nothing(self):
        text = "// FUN_00100010\nvoid f(int a)\n{\n  g(a);\n}\n"
        self.assertEqual(self.adapt(text, "void g(int x)", "void g(int y)"), text)

    def test_argument_count_mismatch_is_left_alone(self):
        text = "// FUN_00100010\nvoid f(int a)\n{\n  g(a);\n}\n"
        self.assertEqual(self.adapt(text, "void g(int x, int y)", "void g(u8 *x, u8 *y)"), text)

    def test_multi_line_calls_and_nested_parentheses(self):
        text = "// FUN_00100010\nvoid f(int a)\n{\n  g(h(a,\n      2), a);\n}\n"
        out = self.adapt(text, "void g(int x, int y)", "void g(void *x, void *y)")
        self.assertIn("g((void *)(h(a,\n      2)), (void *)a);", out)

    def test_fixups_repoint_a_call(self):
        out = T.apply_fixups("a = StoreQuadA(x);\nStoreQuadA_p(y);", [("StoreQuadA", "StoreQuadB")])
        self.assertEqual(out, "a = StoreQuadB(x);\nStoreQuadA_p(y);")


class RetypeTests(unittest.TestCase):
    def test_assigned_locals_take_the_new_return_type(self):
        body = "void f(void)\n{\n    u64 a = 0;\n    u32 b;\n    a = g();\n    b = h();\n}\n"
        out, done = T.retype_assigned_locals(body, "g", "BtlAction *")
        self.assertEqual(done, ["a"])
        self.assertIn("    BtlAction *a = 0;", out)
        self.assertIn("    u32 b;", out)

    def test_pointer_only_differences_keep_the_units_prototype(self):
        self.assertTrue(T.pointer_compatible("extern u8 *f(u8 *a, s32 n);", "BtlAction *f(BtlAction *a, s32 n)", "f"))
        self.assertTrue(T.pointer_compatible("extern u8 *f();", "BtlAction *f(void)", "f"))
        self.assertFalse(T.pointer_compatible("extern u8 *f();", "u64 f()", "f"))
        self.assertFalse(T.pointer_compatible("void f(u8 *a);", "void f(u32 a)", "f"))


class GotoStructureTests(unittest.TestCase):
    DIAMOND = ("// FUN_00100010\nu32 f(void)\n{\n    u32 shift;\n    if (g()->unit->genus != 0)\n        goto nonzero;\n"
               "    shift = 1;\n    goto done;\nnonzero:\n    shift = 0;\ndone:\n    return shift;\n}\n")

    def test_a_goto_diamond_becomes_if_else_with_the_condition_flipped(self):
        out = T.structure_gotos(self.DIAMOND)
        self.assertIn("    if (g()->unit->genus == 0) {\n        shift = 1;\n    } else {\n        shift = 0;\n    }\n    return shift;", out)
        self.assertNotIn("goto", out)

    def test_a_block_that_only_held_the_diamond_is_dropped(self):
        text = self.DIAMOND.replace("    u32 shift;\n", "    u32 shift;\n    {\n").replace("    return shift;", "        ;\n    }\n    return shift;")
        text = text.replace("done:\n        ;", "done:\n        ;")
        out = T.structure_gotos(text)
        self.assertNotIn("goto", out)
        self.assertEqual(out.count("{"), 3)                       # function, if, else: no bare block

    def test_a_forward_skip_becomes_an_if(self):
        text = "// FUN_00100010\nvoid f(void)\n{\n    if (a == 0)\n        goto skip;\n    x = 1;\nskip:\n    return;\n}\n"
        out = T.structure_gotos(text)
        self.assertIn("    if (a != 0) {\n        x = 1;\n    }\n    return;", out)

    def test_a_label_used_twice_is_left_alone(self):
        text = self.DIAMOND.replace("    return shift;", "    if (z) goto done;\n    return shift;")
        self.assertEqual(T.structure_gotos(text), text)

    def test_negation(self):
        self.assertEqual(T.negate_condition("a->b != 0"), "a->b == 0")
        self.assertEqual(T.negate_condition("x <= y"), "x > y")
        self.assertEqual(T.negate_condition("a & 1"), "!(a & 1)")
        self.assertEqual(T.negate_condition("a == b && c"), "!(a == b && c)")


class SteerCastTests(unittest.TestCase):
    def test_a_pointer_cast_over_a_byte_pointer_cast_loses_the_inner_one(self):
        self.assertEqual(T.strip_steer_casts("m = (Model*)((u8 *)((Obj *)p)->model);"),
                         "m = (Model*)(((Obj *)p)->model);")
        self.assertEqual(T.strip_steer_casts("q = (Foo *)(void *)x;"), "q = (Foo *)x;")

    def test_other_casts_stay(self):
        text = "n = (s32)(u8 *)p; r = (u8 *)q; f((Foo *)g(x));"
        self.assertEqual(T.strip_steer_casts(text), text)


class LineEndingTests(unittest.TestCase):
    def test_unchanged_lines_keep_their_ending_and_new_ones_take_the_majority(self):
        original = b"a\nb\r\nc\nd\n"
        self.assertEqual(T.restore_line_endings(original, "a\nB\nc\nx\nd\n"), b"a\nB\nc\nx\nd\n")
        self.assertEqual(T.restore_line_endings(original, "a\nb\nc\nd\n"), original)

    def test_crlf_majority_and_missing_final_newline(self):
        self.assertEqual(T.restore_line_endings(b"a\r\nb\r\n", "a\nb\nc\n"), b"a\r\nb\r\nc\r\n")
        self.assertEqual(T.restore_line_endings(b"a\nb", "a\nb"), b"a\nb")


class FloatPatchTests(unittest.TestCase):
    BODY = struct.pack("<2I", 0x3C024248, 0x44820000)      # lui $v0, 0x4248 (50.0f); mtc1
    RETAIL = struct.pack("<2I", 0x3C024220, 0x44820000)    # lui $v0, 0x4220 (40.0f); mtc1

    def test_the_single_literal_is_respelled(self):
        self.assertEqual(T.float_patch(self.BODY, [], self.RETAIL, "r = 50.0f * (a / b);"),
                         ("r = 40.0f * (a / b);", "ok"))

    def test_ambiguous_or_missing_literal_is_refused(self):
        self.assertIsNone(T.float_patch(self.BODY, [], self.RETAIL, "r = 50.0f + 50.0f;")[0])
        self.assertIsNone(T.float_patch(self.BODY, [], self.RETAIL, "r = 7.0f;")[0])

    def test_other_instruction_differences_are_refused(self):
        retail = struct.pack("<2I", 0x3C024248, 0x44830000)    # mtc1 with another register
        self.assertIsNone(T.float_patch(self.BODY, [], retail, "r = 50.0f;")[0])


class HoistTests(unittest.TestCase):
    def test_block_scope_externs_move_to_file_scope(self):
        text = ("// FUN_00100010\nvoid f(int a)\n{\n    extern s32 elementBit(s16 element);\n    extern f32 iGpffff8170;\n"
                "    extern void (*tbl[])(void *);\n    g(a);\n}")
        out, hoisted = T.hoist_block_externs(text)
        self.assertEqual(out, "// FUN_00100010\nvoid f(int a)\n{\n    g(a);\n}")
        self.assertEqual([(k, n) for k, n, _d in hoisted],
                         [("proto", "elementBit"), ("data", "iGpffff8170"), ("data", "tbl")])
        self.assertEqual(hoisted[0][2], "extern s32 elementBit(s16 element);")

    def test_file_scope_externs_stay(self):
        text = "extern int x;\n// FUN_00100010\nvoid f(void)\n{\n}"
        self.assertEqual(T.hoist_block_externs(text), (text, []))


class StructCompletionTests(unittest.TestCase):
    def test_typedef_becomes_a_struct_definition(self):
        text = "/* layout */\ntypedef struct Foo {\n    u32 a; /* +0 */\n    u8 pad4[4];\n} Foo, *PFoo;"
        self.assertEqual(T.struct_completion(text, "Foo"),
                         "/* layout */\nstruct Foo {\n    u32 a; /* +0 */\n    u8 pad4[4];\n};")

    def test_untagged_or_unrelated_typedef_has_no_completion(self):
        self.assertIsNone(T.struct_completion("typedef struct { int a; } Bar;", "Bar"))
        self.assertIsNone(T.struct_completion("typedef struct Foo Foo;", "Foo"))


class ExternIndexTests(unittest.TestCase):
    def test_extern_data_function_pointer_tables_and_prototypes(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "include").mkdir()
            (root / "src").mkdir()
            (root / "include" / "a.h").write_text(
                "#define X 1\nextern f32 D_00713D10[4];\nextern void (*jtbl_008873EC[])(void *);\n"
                "void *Alloc(u32 size);\ntypedef int T;\n    indented(void);\n")
            (root / "include" / "c.h").write_text("extern s32 (**D_00882204[])(s32, s32);\n")
            (root / "src" / "b.c").write_text("extern u8 D_1;\nstatic void s(void);\nint x = 1;\n")
            index = T.extern_index(root)
        self.assertEqual(index["D_00713D10"], ("data", "extern f32 D_00713D10[4];"))
        self.assertEqual(index["jtbl_008873EC"][0], "data")
        self.assertEqual(index["Alloc"], ("proto", "void *Alloc(u32 size);"))
        self.assertEqual(index["D_1"], ("data", "extern u8 D_1;"))
        self.assertEqual(index["D_00882204"][0], "data")          # a pointer table, not a function named s32
        self.assertNotIn("s32", index)
        self.assertNotIn("s", index)
        self.assertNotIn("indented", index)


class HeaderPathTests(unittest.TestCase):
    def test_generated_header_sits_beside_the_unit_in_include(self):
        path, include = T.header_path_for("src/Graphics/Model/mdlEffect.c")
        self.assertEqual(include, "Graphics/Model/mdlEffectTwinTypes.h")
        self.assertEqual(path, REPO / "include" / "Graphics" / "Model" / "mdlEffectTwinTypes.h")
        self.assertEqual(T.header_path_for("src/y_misc.c")[1], "y_miscTwinTypes.h")


if __name__ == "__main__":
    unittest.main()
