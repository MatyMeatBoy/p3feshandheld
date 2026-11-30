"""Tests for units and their `#include "x.c"` parts (tools/srcunits.py, docs/tu_split.md)."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
import lever_lib as L  # noqa: E402
import unit_parts as UP  # noqa: E402
import srcunits as SU  # noqa: E402
import verify  # noqa: E402

UNIT = """\
#include "type.h"

// FUN_00100000
int first(int x)
{
    return x;
}

#include "../src/A/_unit_part.c"

// FUN_00100100
int last(int x)
{
    return x + 3;
}
"""

PART = """\
/* part */
#include "../src/A/_unit_nested.c"

// FUN_00100040 NONMATCHING
int second(int x)
{
    return x + 1;
}
"""

NESTED = """\
// FUN_00100020
int nested(void)
{
    return 2;
}
"""


class PartsTree(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        (self.root / "src" / "A").mkdir(parents=True)
        (self.root / "include").mkdir()
        self.unit = self.root / "src" / "A" / "unit.c"
        self.part = self.root / "src" / "A" / "_unit_part.c"
        self.nested = self.root / "src" / "A" / "_unit_nested.c"
        self.other = self.root / "src" / "A" / "other.c"
        self.unit.write_text(UNIT)
        self.part.write_text(PART)
        self.nested.write_text(NESTED)
        self.other.write_text('#include <stdio.h>\n#include "x.h"\n\n// FUN_00200000\nint other(void)\n{\n    return 0;\n}\n')
        self.patches = [mock.patch.object(SU, "REPO", self.root), mock.patch.object(SU, "SRC", self.root / "src"),
                        mock.patch.object(L, "REPO", self.root)]
        for p in self.patches:
            p.start()
        SU.invalidate()
        SU._cache.clear()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        SU.invalidate()
        SU._cache.clear()
        self.tmp.cleanup()

    def test_parts_are_found_and_excluded_from_units(self):
        self.assertEqual([l for l, _p in SU.include_parts(self.unit)], [9])
        self.assertEqual(SU.parts(), {self.part, self.nested})
        self.assertEqual(SU.unit_sources(), [self.other, self.unit])
        self.assertEqual(SU.unit_of(self.nested), self.unit)
        self.assertEqual(SU.unit_of(self.other), self.other)
        self.assertEqual(SU.unit_files(self.unit), [self.unit, self.part, self.nested])

    def test_include_name_is_relative_to_include_dir(self):
        self.assertEqual(SU.include_name(self.part), "../src/A/_unit_part.c")

    def test_scan_markers_follows_parts_in_include_order(self):
        marks = verify.scan_markers(self.unit)
        self.assertEqual([m["name"] for m in marks], ["first", "nested", "second", "last"])
        self.assertEqual([m.get("source") for m in marks],
                         [None, "src/A/_unit_nested.c", "src/A/_unit_part.c", None])
        self.assertEqual([m["line"] for m in marks], [3, 1, 4, 11])  # each line counts in its own file
        self.assertTrue(marks[2]["nonmatching"])
        self.assertEqual([m["name"] for m in verify.scan_markers(self.unit, follow_parts=False)], ["first", "last"])
        self.assertEqual([m["name"] for m in verify.scan_markers(self.part, follow_parts=False)], ["second"])

    def test_find_function_returns_the_part_and_its_unit(self):
        site = L.find_function(self.unit, function="second")
        self.assertEqual(site.path, self.part)
        self.assertEqual(site.unit, self.unit)
        self.assertIn("return x + 1;", site.region)
        self.assertEqual(L.find_function(self.part, function="second").path, self.part)  # through the part
        spliced = site.splice("int second(int x)\n{\n    return 9;\n}")
        self.assertIn("return 9;", spliced)
        self.assertEqual({m["name"] for m in site.markers()}, {"first", "nested", "second", "last"})
        self.assertEqual(L.find_function(self.unit, function="last").path, self.unit)

    def test_scratch_include_rewrite_points_the_unit_at_the_scratch_part(self):
        seen = {}

        def fake_run(argv, **kwargs):
            scratch = Path(argv[argv.index("-c") + 1])
            seen["unit"] = scratch.read_text()
            seen["unit_name"] = scratch.name
            raise RuntimeError("stop after capturing the scratch unit")

        import toolchain  # compile_text takes the unit's real command; the binary need not exist here
        with mock.patch.object(L.subprocess, "run", fake_run), \
                mock.patch.object(toolchain, "compiler_binary", lambda *_a: "mwcc"), \
                self.assertRaises(RuntimeError):
            L.compile_text(self.part, "int second(int x) { return 1; }\n", {"mwcc": "mwcc"}, self.tmp.name)
        self.assertTrue(seen["unit_name"].startswith(".permute_lever_"))
        # only the include of the edited part changed: the scratch part is spelled relative to include/
        self.assertIn('#include "../src/A/.permute_lever_', seen["unit"])
        self.assertIn("_unit_part.c\"", seen["unit"])
        self.assertNotIn("#include \"../src/A/_unit_part.c\"", seen["unit"])


class SplitRoundTrip(unittest.TestCase):
    """unit_parts.py: expand and split give back the same text (docs/tu_split.md, section 5)."""

    TEXT = "\n".join([
        '#include "type.h"', "",
        "// FUN_00100000", "int a(void)", "{", "    return 1;", "}", "",
        "#pragma opt_dead_assignments off",
        "// FUN_00100040", "int b(void)", "{", "    return 2;", "}", "",
        "// FUN_00100080", "int c(void)", "{", "    return 3;", "}", ""])

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        (self.root / "src" / "A").mkdir(parents=True)
        (self.root / "include").mkdir()
        self.unit = self.root / "src" / "A" / "u.c"
        self.unit.write_text(self.TEXT, newline="\n")
        self.patches = [mock.patch.object(SU, "REPO", self.root), mock.patch.object(SU, "SRC", self.root / "src"),
                        mock.patch.object(L, "REPO", self.root)]
        for p in self.patches:
            p.start()
        SU.invalidate()
        SU._cache.clear()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        SU.invalidate()
        SU._cache.clear()
        self.tmp.cleanup()

    def run_tool(self, *argv):
        with mock.patch.object(sys, "argv", ["unit_parts.py", *argv]):
            UP.main()

    def test_split_then_expand_returns_the_text_and_resplit_is_stable(self):
        text = self.root / "orig.c"
        text.write_text(self.TEXT, newline="\n")
        self.run_tool("split", str(self.unit), "--text", str(text),
                      "--part", "src/A/_u_b.c:0x100040", "--part", "src/A/_u_c.c:0x100080")
        SU.invalidate()
        part_b, part_c = self.root / "src" / "A" / "_u_b.c", self.root / "src" / "A" / "_u_c.c"
        self.assertEqual(SU.parts(), {part_b, part_c})
        # the cut falls after the previous function's brace, so the pragma leads into b's part
        self.assertIn("#pragma opt_dead_assignments off", part_b.read_text())
        self.assertNotIn("FUN_00100040", self.unit.read_text())
        out = self.root / "exp.c"
        self.run_tool("expand", str(self.unit), "-o", str(out))
        self.assertEqual(out.read_text(), self.TEXT)
        before = {p: p.read_text() for p in (self.unit, part_b, part_c)}
        self.run_tool("split", str(self.unit), "--text", str(out))
        self.assertEqual({p: p.read_text() for p in before}, before)


if __name__ == "__main__":
    unittest.main()
