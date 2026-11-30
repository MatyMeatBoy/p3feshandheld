from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[1]
MODULE_PATH = REPO / "tools" / "build.py"
SPEC = importlib.util.spec_from_file_location("p3_build", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
build = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(build)


class LinkObjectTests(unittest.TestCase):
    def test_a_unit_is_a_candidate_whatever_its_nonmatching_functions_are(self) -> None:
        markers = [dict(name="a", nonmatching=False, stub=False, addr=0x100000),
                   dict(name="b", nonmatching=True, stub=False, addr=0x100010),
                   dict(name="c", nonmatching=False, stub=True, addr=0x100020)]
        self.assertTrue(build.is_candidate(markers))
        self.assertTrue(build.unit_has_asm(markers))
        self.assertFalse(build.is_candidate([dict(name=None, nonmatching=False, stub=False, addr=0x100000)]))

    def test_function_runs_split_where_a_window_is_missing(self) -> None:
        windows = {0x100000: 0x20, 0x100020: 0x10, 0x100040: 0x30}
        self.assertEqual(build.function_runs([0x100040, 0x100000, 0x100020], windows),
                         [(0x100000, 0x100030), (0x100040, 0x100070)])

    def test_every_run_of_a_unit_is_placed_at_its_own_address(self) -> None:
        cobj = {"start": 0x100000, "end": 0x100070, "obj": "build/obj/link/a.c.o", "sections": {},
                "runs": [dict(start=0x100000, end=0x100030, section=".text__0"),
                         dict(start=0x100040, end=0x100070, section=".text__1")]}
        entries = build.plan_entries({"cobjs": [cobj], "chunks": []})
        self.assertEqual([(a, o.name, s) for a, o, s in entries],
                         [(0x100000, "a.c.o", ".text__0"), (0x100040, "a.c.o", ".text__1")])
        # two units may not claim one run
        other = dict(cobj, src="src/b.c", runs=[dict(start=0x100060, end=0x100080, section=".text__0")])
        kept, dropped = build.drop_overlapping([dict(cobj, src=build.REPO / "src/a.c"),
                                                dict(other, src=build.REPO / "src/b.c")])
        self.assertEqual((kept, len(dropped)), ([], 2))


if __name__ == "__main__":
    unittest.main()
