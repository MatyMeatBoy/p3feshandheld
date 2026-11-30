"""tools/unify_prep.py and the pure helpers of tools/auto_unify.py."""
from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, REPO / "tools" / filename)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


prep = load("p3_unify_prep", "unify_prep.py")
auto = load("p3_auto_unify", "auto_unify.py")


class RenameFamily(unittest.TestCase):
    SRC = (
        '#include "a.h"\n'
        "extern int FUN_00198590();\n"
        "u32 func_00198590(void);\n"
        "void f(void)\n{\n"
        "    FUN_00198590();\n"
        "    x = func_00198590();\n"
        "}\n"
    )

    def test_declarations_go_and_statement_calls_stay(self):
        out = prep.rename_family(self.SRC, ["FUN_00198590", "func_00198590"], "kwlnGetMainCamera", "Kernel/Kwln/kwln.h")
        self.assertNotIn("extern int", out)
        self.assertNotIn("u32 func_", out)
        self.assertIn("    kwlnGetMainCamera();", out)          # a call statement is not a declaration
        self.assertIn("x = kwlnGetMainCamera();", out)
        self.assertTrue(out.startswith('#include "Kernel/Kwln/kwln.h"\n#include "a.h"'))

    def test_include_not_duplicated(self):
        once = prep.rename_family(self.SRC, ["FUN_00198590"], "kwlnGetMainCamera", "Kernel/Kwln/kwln.h")
        twice = prep.rename_family(once, ["FUN_00198590"], "kwlnGetMainCamera", "Kernel/Kwln/kwln.h")
        self.assertEqual(twice.count('#include "Kernel/Kwln/kwln.h"'), 1)


class VoidCast(unittest.TestCase):
    def test_call_arg_span_handles_nesting(self):
        text = "f(a, g(b, c), (d + e))"
        open_paren = text.index("(")
        b, e = prep.call_arg_span(text, open_paren, 2)
        self.assertEqual(text[b:e].strip(), "g(b, c)")
        b, e = prep.call_arg_span(text, open_paren, 3)
        self.assertEqual(text[b:e].strip(), "(d + e)")
        self.assertIsNone(prep.call_arg_span(text, open_paren, 4))

    def test_wrap_arg_forms(self):
        self.assertEqual(prep.wrap_arg("RpSkyRenderStateSet(2, 0x44);", "RpSkyRenderStateSet", 2, "void*"),
                         "RpSkyRenderStateSet(2, (void*)0x44);")
        self.assertEqual(prep.wrap_arg("RpSkyRenderStateSet(3, a ? 1 : 2);", "RpSkyRenderStateSet", 2, "void*"),
                         "RpSkyRenderStateSet(3, (void*)(a ? 1 : 2));")
        already = "RpSkyRenderStateSet(2, (void*)0x44);"
        self.assertEqual(prep.wrap_arg(already, "RpSkyRenderStateSet", 2, "void*"), already)


class AutoUnifyHelpers(unittest.TestCase):
    def test_guard_name(self):
        self.assertEqual(auto.guard_name("include/Battle/btlTarget.h"), "BATTLE_BTLTARGET_H")

    def test_strip_arg_casts(self):
        line = "    x = FUN_001234((u32)ptr, (s32)n);"
        out = auto.strip_arg_casts(line, {"FUN_001234"})
        self.assertNotIn("(u32)", out)
        self.assertIn("FUN_001234(", out)


if __name__ == "__main__":
    unittest.main()
