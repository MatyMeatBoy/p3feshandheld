"""tools/protos_lint.py: the -requireprotos diagnostics parser."""
from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
SPEC = importlib.util.spec_from_file_location("p3_protos_lint", REPO / "tools" / "protos_lint.py")
assert SPEC is not None and SPEC.loader is not None
lint = importlib.util.module_from_spec(SPEC)
sys.modules["p3_protos_lint"] = lint
SPEC.loader.exec_module(lint)

LOG = r"""### <mwcc>/mwccps2.exe Usage Warning:
#   Environment variable 'MWCIncludes' not found
### <mwcc>/mwccps2.exe Compiler:
#    File: src\Battle\x.c
# ------------------------
#       1: int f(void){ return g(1); }
# Warning:            ^
#   function has no prototype
### <mwcc>/mwccps2.exe Compiler:
#       1: int f(void){ return g(1); }
#   Error:                     ^
#   function has no prototype
### <mwcc>/mwccps2.exe Compiler:
#       3: int k(void){ return h(2); }
# Warning:            ^
#   function has no prototype
### <mwcc>/mwccps2.exe Compiler:
#     812: x = y(2, 3);
#   Error:       ^
#   illegal implicit conversion from 'int' to 'void *'
"""


class ParseTest(unittest.TestCase):
    def test_only_missing_prototypes_are_diagnostics(self):
        ds = lint.parse_log(LOG)
        self.assertEqual([(d["kind"], d["line"]) for d in ds], [("warning", 1), ("error", 1), ("warning", 3)])
        self.assertTrue(all(d["file"] == "src/Battle/x.c" for d in ds))

    def test_error_is_the_undeclared_call_and_warning_is_knr(self):
        ds = lint.parse_log(LOG)
        self.assertEqual(sum(d["kind"] == "error" for d in ds), 1)
        self.assertEqual(sum(d["kind"] == "warning" for d in ds), 2)

    def test_empty_log(self):
        self.assertEqual(lint.parse_log("### x\n#   Environment variable 'MWCIncludes' not found\n"), [])


if __name__ == "__main__":
    unittest.main()
