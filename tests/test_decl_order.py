"""tools/decl_order.py: function extent and leading-declaration split (no compiler needed)."""
from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("p3_decl_order", REPO / "tools" / "decl_order.py")
assert SPEC is not None and SPEC.loader is not None
do = importlib.util.module_from_spec(SPEC)
sys.modules["p3_decl_order"] = do
SPEC.loader.exec_module(do)

SRC = """\
int before(void)
{
    return 1;
}

// FUN_00123456 NONMATCHING
void func_00123456(int a)
{
    // Residual: note
    f32 layout[4][2];
    BtlAction* entry;
    s32 i;

    i = 0;
    entry = NULL;
}

// FUN_00123500
void after(void)
{
}
"""


class DeclOrderTest(unittest.TestCase):
    def test_function_extent(self):
        a, e = do.find_function(SRC, "FUN_00123456")
        fn = SRC[a:e]
        self.assertTrue(fn.startswith("// FUN_00123456 NONMATCHING"))
        self.assertTrue(fn.endswith("}\n"))
        self.assertNotIn("after", fn)

    def test_leading_declarations(self):
        a, e = do.find_function(SRC, "FUN_00123456")
        head, lines, idx = do.split_declarations(SRC[a:e])
        self.assertEqual([lines[i].strip() for i in idx], ["f32 layout[4][2];", "BtlAction* entry;", "s32 i;"])
        self.assertTrue(head.rstrip().endswith("{"))


if __name__ == "__main__":
    unittest.main()
