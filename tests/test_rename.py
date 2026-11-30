#!/usr/bin/env python3
"""tools/rename.py: plan validation, the placeholder spellings, the live-owner skip and the collision check."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import rename


class PlanTests(unittest.TestCase):
    def write(self, entries):
        handle = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8")
        json.dump(entries, handle)
        handle.close()
        return handle.name

    def test_addresses_are_normalised_and_source_defaults_to_inferred(self):
        plan = rename.load_plan(self.write([{"addr": "0x3C2350", "new": "comuTimerCreateRevMailSeqTask", "reason": "inferred: x"}]))
        self.assertEqual(plan[0]["addr"], "003c2350")
        self.assertEqual(plan[0]["source"], "inferred")

    def test_bad_plans_are_rejected(self):
        for entries in (
            [{"addr": "00100000", "new": "int", "reason": "x"}],
            [{"addr": "00100000", "new": "a b", "reason": "x"}],
            [{"addr": "00100000", "new": "fooBar", "reason": "x"}, {"addr": "00100010", "new": "fooBar", "reason": "x"}],
            [{"addr": "00100000", "new": "fooBar", "reason": "x"}, {"addr": "0x100000", "new": "bazQux", "reason": "x"}],
        ):
            with self.assertRaises(rename.PlanError):
                rename.load_plan(self.write(entries))


class ScanTests(unittest.TestCase):
    PLAN = [{"addr": "00100000", "new": "fooCreate", "source": "inferred", "reason": "inferred: x"}]

    def test_both_placeholder_spellings_in_code_and_comments_are_renamed_but_not_markers_or_strings(self):
        texts = {
            "src/a.c": '// FUN_00100000\nvoid FUN_00100000(void) { puts("func_00100000"); } /* see func_00100000 */\n',
            "src/b.c": "extern void func_00100000(void);\n",
        }
        kept, mapping, skipped, collisions = rename.scan(self.PLAN, texts, [])
        self.assertEqual(mapping, {"FUN_00100000": "fooCreate", "func_00100000": "fooCreate"})
        self.assertEqual((len(kept), skipped, collisions), (1, [], []))
        changed, counts = rename.rewrite(texts, mapping)
        self.assertIn("// FUN_00100000\nvoid fooCreate(void)", changed["src/a.c"])
        self.assertIn('"func_00100000"', changed["src/a.c"])
        self.assertIn("see fooCreate", changed["src/a.c"])
        self.assertEqual(sum(counts.values()), 3)

    def test_a_reference_in_a_live_owners_file_skips_the_entry(self):
        texts = {"src/a.c": "void FUN_00100000(void) {}\n", "src/Event/Fcl/x.c": "extern void FUN_00100000(void);\n"}
        kept, mapping, skipped, _collisions = rename.scan(self.PLAN, texts, ["src/Event/Fcl/"])
        self.assertEqual(kept, [])
        self.assertEqual(mapping, {})
        self.assertEqual(skipped, [{"addr": "00100000", "new": "fooCreate", "files": ["src/Event/Fcl/x.c"]}])

    def test_a_new_name_in_use_is_a_collision_unless_registered_at_that_address(self):
        texts = {"src/a.c": "void FUN_00100000(void) {}\nvoid fooCreate(void);\n"}
        _kept, _mapping, _skipped, collisions = rename.scan(self.PLAN, texts, [])
        self.assertEqual(collisions, [("src/a.c", "fooCreate")])
        _kept, _mapping, _skipped, collisions = rename.scan(self.PLAN, texts, [], {("fooCreate", 0x100000)})
        self.assertEqual(collisions, [])

    def test_exclude_file_comments_and_blank_lines(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as handle:
            handle.write("# lane\nsrc/Event/Fcl/\n\nh_dbprt.c  # live\n")
        self.assertEqual(rename.read_exclude(handle.name), ["src/Event/Fcl/", "h_dbprt.c"])


if __name__ == "__main__":
    unittest.main()
