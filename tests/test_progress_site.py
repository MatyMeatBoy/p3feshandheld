#!/usr/bin/env python3
"""tools/progress_site.py: the Pages site built from the committed progress/ snapshots.

Nothing here needs the compiler or the retail image: the generator reads progress/*.json,
tools/slus21621_functions.json and the `// FUN_` markers in src/, all of which are committed.
"""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import progress  # noqa: E402
import progress_site as site  # noqa: E402

COMMIT = "0123456789abcdef0123456789abcdef01234567"
DATE = "2026-05-01T12:00:00+00:00"


def entry(commit, date, matching=10):
    return {
        "commit": commit, "date": date,
        "game_code": {"functions": 20, "matching": matching, "bytes": 200, "matching_bytes": matching * 10},
        "executable": {"functions": 40, "matching": matching, "bytes": 400, "matching_bytes": matching * 10},
        "essential": {"total": 30, "matching": matching, "linked": matching - 1},
    }


class HistoryTests(unittest.TestCase):
    def test_new_commit_is_appended_in_date_order(self):
        old = [entry("a", "2026-01-01T00:00:00+00:00"), entry("c", "2026-03-01T00:00:00+00:00")]
        merged = site.merge_history(old, entry("b", "2026-02-01T00:00:00+00:00"))
        self.assertEqual([e["commit"] for e in merged], ["a", "b", "c"])

    def test_rerun_of_the_same_commit_replaces_its_entry(self):
        old = [entry("a", "2026-01-01T00:00:00+00:00", 5), entry("b", "2026-02-01T00:00:00+00:00", 6)]
        merged = site.merge_history(old, entry("b", "2026-02-01T00:00:00+00:00", 9))
        self.assertEqual([(e["commit"], e["game_code"]["matching"]) for e in merged], [("a", 5), ("b", 9)])

    def test_empty_history_starts_fresh(self):
        self.assertEqual(len(site.merge_history([], entry("a", DATE))), 1)

    def test_chart_waits_for_a_second_point(self):
        self.assertNotIn("<svg", site.chart([entry("a", DATE)]))
        chart = site.chart([entry("a", "2026-01-01T00:00:00+00:00", 2), entry("b", "2026-02-01T00:00:00+00:00", 8)])
        self.assertEqual(chart.count("<polyline"), 3)
        self.assertNotIn("<script", chart)


class TabulateTests(unittest.TestCase):
    windows = {0x100000: 8, 0x100010: 16, 0x100020: 32, 0x100030: 64, 0x100040: None}
    markers = {
        0x100000: "src/Main/a.c",
        0x100010: "src/Main/a.c",
        0x100020: "src/Main/Battle/b.c",
        0x100030: "src/rw/b119/core/c.c",
        0x100040: "src/crt0.c",
        0x100050: "src/Main/gone.c",  # not a retail function window: ignored
    }

    def test_group_is_the_files_directory(self):
        self.assertEqual(site.group_of("src/Main/Battle/b.c"), "src/Main/Battle")
        self.assertEqual(site.group_of("src/crt0.c"), "src")

    def test_vendor_categories_follow_the_path_prefix(self):
        self.assertEqual(site.category_of("src/Main/a.c"), "game_code")
        self.assertEqual(site.category_of("src/rw/b119/core/c.c"), "rw")
        self.assertEqual(site.category_of("src/cri/libadxe/x.c"), "cri")
        self.assertEqual(site.category_of("src/crt0.c"), "sdk")
        self.assertEqual(site.category_of("src/lib/gcc/libgcc/x.c"), "sdk")

    def test_totals_weigh_each_function_by_its_window(self):
        table = site.tabulate(self.markers, self.windows, {0x100000, 0x100020, 0x100030}, {0x100000})
        self.assertEqual(table["whole"], {"functions": 5, "matching": 3, "linked": 1, "bytes": 120, "matching_bytes": 104})
        self.assertEqual(table["files"]["src/Main/a.c"],
                         {"functions": 2, "matching": 1, "linked": 1, "bytes": 24, "matching_bytes": 8})
        self.assertEqual(table["groups"]["src/Main/Battle"]["matching_bytes"], 32)
        self.assertEqual(table["categories"]["rw"]["bytes"], 64)
        self.assertEqual(table["categories"]["sdk"]["bytes"], 0)  # a window of None weighs nothing
        self.assertEqual(sum(table["categories"][k]["functions"] for k in table["categories"]), 5)

    def test_scan_markers_reads_the_marker_line_and_ignores_other_mentions(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "src"
            (src / "Main").mkdir(parents=True)
            (src / "Main" / "a.c").write_bytes(
                b"// FUN_00100000\r\nvoid a(void) {}\r\n// FUN_0010001C NONMATCHING\r\nvoid b(void) {}\r\n"
                b"/* see // FUN_00100020 in prose */\r\n")
            self.assertEqual(site.scan_markers(src), {0x100000: "src/Main/a.c", 0x10001C: "src/Main/a.c"})

    def test_drift_names_each_disagreement(self):
        metrics = {"bytes": {"executable": {"functions": 5, "bytes": 120, "matching": 3, "matching_bytes": 104}}}
        table = site.tabulate(self.markers, self.windows, {0x100000, 0x100020, 0x100030}, set())
        self.assertEqual(site.drift(metrics, table), [])
        table["whole"]["bytes"] += 4
        self.assertEqual(len(site.drift(metrics, table)), 1)
        self.assertIn("function bytes", site.drift(metrics, table)[0])


class RenderTests(unittest.TestCase):
    def test_page_escapes_the_repository_and_commit(self):
        metrics = json.loads((ROOT / "progress" / "metrics.json").read_text(encoding="utf-8"))
        table = site.tabulate({}, {}, set(), set())
        page = site.render(metrics, table, [entry("a", DATE)], 'https://example.org/"x', 'abc"<b>', DATE)
        self.assertNotIn('"x/commit', page)
        self.assertNotIn("<b>", page)
        self.assertIn("&quot;", page)


class SnapshotSiteTests(unittest.TestCase):
    """Build the real site from the committed snapshots and check it says what the snapshots say."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name) / "site"
        cls.data = site.build_site(ROOT / "progress", cls.out, None, "https://github.com/Megami-Decomps/p3fes-decomp",
                                   COMMIT, DATE)
        cls.metrics = cls.data["metrics"]

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_writes_the_four_badges_the_readme_uses(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        wanted = sorted(set(re.findall(r"%2Fbadges%2F(\w+)\.json", readme)))
        self.assertEqual(wanted, sorted(site.BADGES))
        for name in wanted:
            badge = json.loads((self.out / "badges" / f"{name}.json").read_text(encoding="utf-8"))
            self.assertEqual(badge, json.loads((ROOT / "progress" / f"{name}.json").read_text(encoding="utf-8")))
            self.assertEqual(badge["schemaVersion"], 1)
            self.assertTrue(badge["label"] and badge["message"] and badge["color"])

    def test_readme_points_at_the_site_root(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("https://megami-decomps.github.io/p3fes-decomp/", readme)

    def test_table_totals_equal_the_snapshot(self):
        self.assertEqual(site.drift(self.metrics, self.data["table"]), [])
        game = self.metrics["bytes"]["game_code"]
        got = self.data["table"]["categories"]["game_code"]
        self.assertEqual((got["functions"], got["matching"], got["bytes"], got["matching_bytes"]),
                         (game["functions"], game["matching"], game["bytes"], game["matching_bytes"]))
        vendor = self.metrics["bytes"]["vendor"]
        parts = [self.data["table"]["categories"][k] for k in ("rw", "cri", "sdk")]
        self.assertEqual(sum(p["bytes"] for p in parts), vendor["bytes"])
        self.assertEqual(sum(p["matching_bytes"] for p in parts), vendor["matching_bytes"])

    def test_linked_count_equals_the_snapshot(self):
        whole = self.metrics["whole_executable"]["linked"]["count"]
        self.assertEqual(self.data["table"]["whole"]["linked"], whole)

    def test_page_carries_the_headline_and_every_file(self):
        page = (self.out / "index.html").read_text(encoding="utf-8")
        game = self.metrics["bytes"]["game_code"]
        self.assertIn(f"{game['matching_bytes'] / game['bytes'] * 100:.2f}%", page)
        self.assertIn(f"{game['matching']:,} / {game['functions']:,} functions", page)
        self.assertIn(COMMIT[:12], page)
        self.assertIn(f"{len(self.data['table']['files'])} source files", page)
        self.assertNotIn("http://", page.replace("http://www.w3.org/", ""))  # no external assets

    def test_history_has_the_snapshot_and_rerun_replaces_it(self):
        history = json.loads((self.out / "history.json").read_text(encoding="utf-8"))
        self.assertEqual([e["commit"] for e in history], [COMMIT])
        self.assertEqual(history[0]["essential"]["matching"], self.metrics["matching"]["count"])
        with tempfile.TemporaryDirectory() as tmp:
            previous = Path(tmp) / "history.json"
            previous.write_text(json.dumps(history), encoding="utf-8")
            site.build_site(ROOT / "progress", Path(tmp) / "again", previous, None, COMMIT, DATE)
            site.build_site(ROOT / "progress", Path(tmp) / "next", previous, None, "f" * 40, "2026-06-01T00:00:00+00:00")
            again = json.loads((Path(tmp) / "again" / "history.json").read_text(encoding="utf-8"))
            nxt = json.loads((Path(tmp) / "next" / "history.json").read_text(encoding="utf-8"))
        self.assertEqual(len(again), 1)
        self.assertEqual([e["commit"] for e in nxt], [COMMIT, "f" * 40])

    def test_invalid_snapshot_stops_the_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            broken = Path(tmp) / "progress"
            broken.mkdir()
            for path in (ROOT / "progress").glob("*.json"):
                (broken / path.name).write_bytes(path.read_bytes())
            (broken / "matching.json").write_text("{}", encoding="utf-8")
            with self.assertRaises(SystemExit) as caught:
                site.build_site(broken, Path(tmp) / "out", None, None, COMMIT, DATE)
            self.assertIn("invalid snapshot", str(caught.exception))
            self.assertFalse((Path(tmp) / "out").exists())

    def test_command_line_writes_the_site(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = subprocess.run([sys.executable, str(ROOT / "tools" / "progress_site.py"), "--out", tmp,
                                  "--commit", COMMIT, "--date", DATE],
                                 capture_output=True, text=True, cwd=ROOT)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(sorted(p.name for p in Path(tmp).iterdir()), ["badges", "history.json", "index.html", "metrics.json"])


class WorkflowTests(unittest.TestCase):
    def test_pages_workflow_builds_with_the_generator_and_splits_build_from_deploy(self):
        text = (ROOT / ".github" / "workflows" / "progress-pages.yml").read_text(encoding="utf-8")
        self.assertIn("tools/progress_site.py", text)
        self.assertIn("workflow_dispatch", text)
        self.assertRegex(text, r"push:\s*\n\s*branches: \[main\]")
        self.assertIn("actions/upload-pages-artifact@v5", text)
        self.assertIn("actions/deploy-pages@v5", text)
        build, deploy = text.split("\n  deploy:")
        self.assertNotIn("pages: write", build)
        self.assertIn("pages: write", deploy)


if __name__ == "__main__":
    unittest.main()
