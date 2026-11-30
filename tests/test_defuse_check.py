#!/usr/bin/env python3
"""tools/defuse_check.py: MATCH definitions against their call sites, compared by retail address."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import defuse_check as G  # noqa: E402


def write(root, rel, text):
    path = Path(root) / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("latin-1"))


def tree(files, allow=None):
    root = tempfile.mkdtemp()
    for rel, text in files.items():
        write(root, rel, text)
    if allow is not None:
        write(root, G.ALLOWLIST, allow)
    return Path(root)


DEF = "// FUN_001a7020\nvoid func_001a7020(void)\n{\n}\n"


class SpellingTests(unittest.TestCase):
    def test_a_call_spelled_like_the_definition_is_compared(self):
        root = tree({"src/a.c": DEF, "src/b.c": "void f(void) { func_001a7020(1); }\n"})
        failing, allowed, stale = G.check(root)
        self.assertEqual([(sig[0], sig[1], sites) for sig, sites in failing], [("arity 1!=0", "func_001a7020", [("src/b.c", 1)])])

    def test_a_call_spelled_with_the_other_prefix_is_compared_too(self):
        root = tree({"src/a.c": DEF, "src/b.c": "void f(void) { FUN_001a7020(1); }\n"})
        failing, _allowed, _stale = G.check(root)
        self.assertEqual([(sig[0], sig[1]) for sig, _ in failing], [("arity 1!=0", "FUN_001a7020")])

    def test_upper_case_digits_resolve_to_the_same_address(self):
        root = tree({"src/a.c": "// FUN_001A7020\nvoid FUN_001A7020(void)\n{\n}\n", "src/b.c": "void f(void) { func_001a7020(1, 2); }\n"})
        self.assertEqual(len(G.check(root)[0]), 1)

    def test_the_same_spelling_still_conflicts(self):
        root = tree({"src/a.c": DEF, "src/b.c": "void f(void) { func_001a7020(1); }\n", "src/c.c": "void g(void) { func_001a7020(); }\n"})
        failing, _a, _s = G.check(root)
        self.assertEqual(sum(len(sites) for _, sites in failing), 1)

    def test_void_used_is_found_through_another_spelling(self):
        root = tree({"src/a.c": DEF, "src/b.c": "void f(void) { int x; x = FUN_001a7020(); }\n"})
        failing, _a, _s = G.check(root)
        self.assertEqual([sig[0] for sig, _ in failing], ["void_used"])

    def test_a_nonmatching_definition_constrains_nothing(self):
        root = tree({"src/a.c": "// FUN_001a7020 NONMATCHING\nvoid func_001a7020(void)\n{\n}\n", "src/b.c": "void f(void) { FUN_001a7020(1); }\n"})
        self.assertEqual(G.check(root)[0], [])


class KandRTests(unittest.TestCase):
    def test_a_kr_declaration_under_either_spelling_suppresses_the_file(self):
        root = tree({"src/a.c": DEF, "src/b.c": "extern void FUN_001a7020();\nvoid f(void) { func_001a7020(1); }\n"})
        self.assertEqual(G.check(root)[0], [])

    def test_a_kr_declaration_in_one_file_does_not_cover_another(self):
        root = tree({"src/a.c": DEF, "src/b.c": "extern void FUN_001a7020();\nvoid f(void) { func_001a7020(1); }\n",
                     "src/c.c": "void f(void) { FUN_001a7020(1); }\n"})
        failing, _a, _s = G.check(root)
        self.assertEqual([sites for _, sites in failing], [[("src/c.c", 1)]])

    def test_a_declaration_is_not_a_call(self):
        root = tree({"src/a.c": DEF, "src/b.c": "extern void FUN_001a7020(int);\n"})
        self.assertEqual(G.check(root)[0], [])


class AllowlistTests(unittest.TestCase):
    FILES = {"src/a.c": DEF, "src/b.c": "void f(void) { FUN_001a7020(1); }\n"}

    def test_a_listed_site_is_tolerated_whichever_spelling_it_uses(self):
        root = tree(self.FILES, "# c\nsrc/b.c | 001a7020 | retail passes the argument\n")
        failing, allowed, stale = G.check(root)
        self.assertEqual((failing, allowed, stale), ([], 1, []))

    def test_a_line_without_a_reason_is_ignored(self):
        root = tree(self.FILES, "src/b.c | 001a7020 |\n")
        self.assertEqual(len(G.check(root)[0]), 1)

    def test_a_stale_line_is_reported(self):
        root = tree({"src/a.c": DEF, "src/b.c": "void f(void) { func_001a7020(); }\n"}, "src/b.c | 001a7020 | gone\n")
        failing, allowed, stale = G.check(root)
        self.assertEqual((failing, allowed, stale), ([], 0, [("src/b.c", 0x1A7020)]))

    def test_a_listed_file_does_not_cover_other_files(self):
        root = tree(dict(self.FILES, **{"src/c.c": "void g(void) { func_001a7020(2); }\n"}), "src/b.c | 001a7020 | one file\n")
        failing, allowed, _s = G.check(root)
        self.assertEqual([sites for _, sites in failing], [[("src/c.c", 1)]])
        self.assertEqual(allowed, 1)


if __name__ == "__main__":
    unittest.main()
