#!/usr/bin/env python3

import contextlib
import hashlib
import io
import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import progress


class EssentialScopeTests(unittest.TestCase):
    def setUp(self):
        self.windows = {
            0x00100000: 8,
            0x00100010: 12,
            0x00100020: 16,
            0x00100030: 20,
        }
        self.report = {
            "summary": {"MATCH": 2, "NONMATCHING": 2},
            "results": [
                {
                    "file": "src/Main/main.c",
                    "addr": "00100000",
                    "name": "game_entry",
                    "status": "MATCH",
                    "object_size": 8,
                    "window": 8,
                },
                {
                    "file": "src/rw/rwcore.c",
                    "addr": "00100010",
                    "name": "rw_entry",
                    "status": "MATCH",
                    "object_size": 12,
                    "window": 12,
                },
                {
                    "file": "src/sce/libmc2.c",
                    "addr": "00100020",
                    "name": "sce_entry",
                    "status": "NONMATCHING",
                    "object_size": 16,
                    "window": 16,
                },
                {
                    "file": "src/Battle/battle.c",
                    "addr": "00100030",
                    "name": "battle_entry",
                    "status": "NONMATCHING",
                    "object_size": 20,
                    "window": 20,
                },
            ],
        }

    def test_primary_scope_excludes_vendor_functions(self):
        metrics, matching_badge, linked_badge = progress.make_metrics(
            self.report, self.windows, None, "report.json", "linked.json",
        )

        self.assertEqual(metrics["total"], 2)
        self.assertEqual(metrics["matching"]["count"], 1)
        self.assertEqual(metrics["scope"]["name"], "essential")
        self.assertEqual(metrics["scope"]["label"], "Essential Persona-specific functions")
        self.assertFalse(metrics["gate"]["complete"])
        self.assertEqual(metrics["gate"]["remaining"], 1)
        self.assertEqual(metrics["matching"]["percent"], 50.0)
        self.assertEqual(metrics["matching"]["matched_body_bytes"], 8)
        self.assertEqual(metrics["whole_executable"]["total"], 4)
        self.assertEqual(metrics["whole_executable"]["matching"]["count"], 2)
        self.assertEqual(metrics["whole_executable"]["matching"]["matched_body_bytes"], 20)
        self.assertEqual(metrics["status_counts"], {"MATCH": 1, "NONMATCHING": 1})
        self.assertEqual(metrics["whole_executable"]["status_counts"], {
            "MATCH": 2,
            "NONMATCHING": 2,
        })
        self.assertEqual(matching_badge["message"], "1/2 (50.000%)")
        self.assertEqual(linked_badge["message"], "0/2 (0.000%)")

    def test_function_override_controls_gate_scope(self):
        policy = progress.provenance.load_scope_policy()
        policy["overrides"] = {
            ("src/rw/rwcore.c", 0x00100010): {
                "file": "src/rw/rwcore.c",
                "addr": "00100010",
                "name": "rw_entry",
                "scope": "essential",
                "reason": "Persona-specific middleware glue",
            },
        }
        results = progress.report_results(self.report, self.windows)
        diagnostics = progress.scope_diagnostics(
            results, self.windows, "essential", policy,
        )
        self.assertEqual(diagnostics["unique_known_addresses"], 3)
        self.assertEqual(diagnostics["matched_addresses"], {0x00100000, 0x00100010})

    def test_generated_endpoints_validate_with_whole_image_backup(self):
        linked_report = {
            "schema_version": 1,
            "build_succeeded": True,
            "image_sha1": "image",
            "retail_sha1": "retail",
            "function_total": 4,
            "linked_tu_count": 1,
            "linked_function_count": 1,
            "linked_functions": [{
                "address": "00100000",
                "name": "game_entry",
                "file": "src/Main/main.c",
            }],
        }
        linked_report = progress.validate_linked_report(linked_report, self.windows)
        metrics, matching_badge, linked_badge = progress.make_metrics(
            self.report, self.windows, linked_report, "report.json", "linked.json",
        )
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            progress.write_endpoints(output, metrics, matching_badge, linked_badge)
            progress.validate_endpoints(output, self.windows)

        self.assertEqual(metrics["linked"]["count"], 1)
        self.assertEqual(metrics["whole_executable"]["linked"]["count"], 1)

    def test_byte_progress_weights_functions_by_retail_window(self):
        groups = progress.byte_progress(self.report["results"], self.windows)

        self.assertEqual(groups["game_code"], {
            "functions": 2, "matching": 1, "bytes": 28, "matching_bytes": 8, "percent": 28.571,
        })
        self.assertEqual(groups["vendor"], {
            "functions": 2, "matching": 1, "bytes": 28, "matching_bytes": 12, "percent": 42.857,
        })
        self.assertEqual(groups["executable"], {
            "functions": 4, "matching": 2, "bytes": 56, "matching_bytes": 20, "percent": 35.714,
        })
        badge = progress.bytes_badge("game code (bytes)", groups["game_code"])
        self.assertEqual(badge["message"], "28.57% (0/0 KiB)")
        self.assertEqual(badge["color"], "yellow")

    def test_byte_badge_files_must_agree_with_the_metrics(self):
        metrics, matching_badge, linked_badge = progress.make_metrics(
            self.report, self.windows, None, "report.json", "linked.json",
        )
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            progress.write_endpoints(output, metrics, matching_badge, linked_badge)
            progress.validate_byte_progress(output, metrics["bytes"], 4, 4)
            (output / "game_code.json").write_text("{}", encoding="utf-8")
            with self.assertRaises(progress.ProgressError):
                progress.validate_byte_progress(output, metrics["bytes"], 4, 4)

    def test_readme_must_quote_the_metrics(self):
        metrics, _matching, _linked = progress.make_metrics(
            self.report, self.windows, None, "report.json", "linked.json",
        )
        with tempfile.TemporaryDirectory() as directory:
            readme = Path(directory) / "README.md"
            readme.write_text("nothing here", encoding="utf-8")
            with self.assertRaises(progress.ProgressError):
                progress.validate_readme(readme, metrics)
            game, whole = metrics["bytes"]["game_code"], metrics["bytes"]["executable"]
            readme.write_text(
                f"**{game['percent']:.2f}%** ({game['matching_bytes'] / 1024:,.0f} of {game['bytes'] / 1024:,.0f} KiB) "
                f"{game['matching']:,} of {game['functions']:,}\n"
                f"**{whole['percent']:.2f}%** ({whole['matching_bytes'] / 1024:,.0f} of {whole['bytes'] / 1024:,.0f} KiB) "
                f"{whole['matching']:,} of {whole['functions']:,}\n",
                encoding="utf-8",
            )
            progress.validate_readme(readme, metrics)


def small_metrics():
    fixture = EssentialScopeTests("test_primary_scope_excludes_vendor_functions")
    fixture.setUp()
    return progress.make_metrics(fixture.report, fixture.windows, None, "report.json", "linked.json")[0]


def stale_text(spots, eol="\n"):
    """The spots with a 0 for every number, one per line."""
    return eol.join(re.sub(r"\{\w+\}", "0", spot) for spot in spots) + eol


STALE_STATUSES = ("Essential statuses: 0 `MATCH`. Whole-executable statuses: 0 `MATCH`. Matched body bytes (the compiled object sizes,\n"
                  "not the retail windows) are 0 in the essential scope and 0 executable-wide.\n")


class FigureTests(unittest.TestCase):
    """--write-readme rewrites the figures README.md and docs/progress.md quote; --readme validates them."""

    def setUp(self):
        self.metrics = small_metrics()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.readme = Path(self.tmp.name) / "README.md"
        self.doc = Path(self.tmp.name) / "docs" / "progress.md"
        self.doc.parent.mkdir()
        self.readme.write_bytes(stale_text(progress.README_SPOTS, "\r\n").encode("utf-8"))
        self.doc.write_bytes((stale_text(progress.PROGRESS_DOC_SPOTS) + STALE_STATUSES).encode("utf-8"))

    def test_every_spot_is_rewritten_and_the_line_endings_stay(self):
        changed = progress.write_readme(self.readme, self.metrics)
        self.assertEqual(changed, [self.readme, self.doc])
        readme = self.readme.read_bytes().decode("utf-8")
        self.assertNotIn("**0.00%**", readme)
        self.assertEqual(readme.count("\r\n"), readme.count("\n"))               # still CRLF throughout
        self.assertNotIn("\r", self.doc.read_bytes().decode("utf-8"))            # still LF
        game = self.metrics["bytes"]["game_code"]
        self.assertIn(f"**{game['matching_bytes'] / game['bytes'] * 100:.2f}%**", readme)
        self.assertIn("Whole-executable statuses: 2 `MATCH` and 2 `NONMATCHING`.", self.doc.read_text(encoding="utf-8").replace("\n", " "))
        progress.validate_readme(self.readme, self.metrics)

    def test_a_second_write_changes_nothing(self):
        progress.write_readme(self.readme, self.metrics)
        before = (self.readme.read_bytes(), self.doc.read_bytes())
        self.assertEqual(progress.write_readme(self.readme, self.metrics), [])
        self.assertEqual((self.readme.read_bytes(), self.doc.read_bytes()), before)

    def test_a_sentence_wrapped_somewhere_else_is_still_found_and_keeps_its_wrapping(self):
        text = self.readme.read_bytes().decode("utf-8").replace("\r\n", "\n")
        text = text.replace("of its bytes match.", "of its\nbytes\nmatch.")
        self.readme.write_bytes(text.replace("\n", "\r\n").encode("utf-8"))
        progress.write_readme(self.readme, self.metrics)
        rewritten = self.readme.read_bytes().decode("utf-8")
        self.assertIn("of its\r\nbytes\r\nmatch.", rewritten)
        self.assertNotIn("0% of its", rewritten)

    def test_validate_names_the_stale_figure(self):
        progress.write_readme(self.readme, self.metrics)
        self.doc.write_text(self.doc.read_text(encoding="utf-8").replace("| 2 (50.0%) |", "| 9 (50.0%) |")
                            .replace("| Essential (`config/function_scope.json`) | 2 |", "| Essential (`config/function_scope.json`) | 99 |"),
                            encoding="utf-8")
        with self.assertRaisesRegex(progress.ProgressError, r"progress\.md quotes stale figures.*Essential"):
            progress.validate_readme(self.readme, self.metrics)

    def test_a_stale_status_paragraph_is_flagged_but_wrapping_is_not(self):
        progress.write_readme(self.readme, self.metrics)
        text = self.doc.read_text(encoding="utf-8")
        flat = progress.STATUS_PARAGRAPH.sub(lambda found: " ".join(found.group(0).split()), text)   # one long line
        self.doc.write_text(flat, encoding="utf-8")
        progress.validate_readme(self.readme, self.metrics)
        self.doc.write_text(flat.replace("2 `MATCH` and 2 `NONMATCHING`", "3 `MATCH` and 1 `NONMATCHING`"), encoding="utf-8")
        with self.assertRaisesRegex(progress.ProgressError, "statuses"):
            progress.validate_readme(self.readme, self.metrics)

    def test_a_spot_that_is_gone_is_an_error_not_a_silent_skip(self):
        self.readme.write_bytes(stale_text(progress.README_SPOTS[:-1], "\r\n").encode("utf-8"))
        with self.assertRaisesRegex(progress.ProgressError, "has no place for"):
            progress.write_readme(self.readme, self.metrics)

    def test_without_a_docs_page_only_the_readme_is_handled(self):
        self.doc.unlink()
        self.assertEqual(progress.write_readme(self.readme, self.metrics), [self.readme])
        progress.validate_readme(self.readme, self.metrics)


class CheckDirTests(unittest.TestCase):
    """--check-dir: the committed snapshot is what the build measures, so CI can reproduce the published figures."""

    def setUp(self):
        fixture = EssentialScopeTests("test_primary_scope_excludes_vendor_functions")
        fixture.setUp()
        self.windows, self.report = fixture.windows, fixture.report
        self.linked = progress.validate_linked_report({
            "schema_version": 1, "build_succeeded": True, "image_sha1": "image", "retail_sha1": "retail",
            "function_total": 4, "linked_tu_count": 1, "linked_function_count": 1,
            "linked_functions": [{"address": "00100000", "name": "game_entry", "file": "src/Main/main.c"}],
        }, self.windows)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.measure()
        progress.write_endpoints(self.dir, *self.measured)

    def measure(self, report=None, linked=None):
        self.measured = progress.make_metrics(
            self.report if report is None else report, self.windows,
            self.linked if linked is None else linked, "build/verify_report.json", "build/linked_report.json")
        return self.measured

    def problems(self):
        return progress.check_endpoints(self.dir, *self.measured)

    def test_the_snapshot_written_from_a_build_is_what_that_build_measures(self):
        self.assertEqual(self.problems(), [])

    def test_the_paths_a_run_read_its_reports_from_are_not_compared(self):
        metrics, matching, linked = self.measured
        metrics["source"]["verifier_report"] = chr(92).join(("build", "merged516.json"))
        metrics["source"]["linked_report"] = "/home/runner/work/x/build/linked_report.json"
        self.assertEqual(progress.check_endpoints(self.dir, metrics, matching, linked), [])

    def test_a_function_the_build_no_longer_matches_is_named(self):
        regressed = json.loads(json.dumps(self.report))
        regressed["results"][0]["status"] = "NONMATCHING"
        self.measure(report=regressed, linked=dict(self.linked, linked_function_count=0, linked_tu_count=0, linked_functions=[]))
        found = " | ".join(self.problems())
        self.assertIn("only in the committed snapshot (00100000)", found)
        self.assertIn("matching.json", found)
        self.assertIn("game_code.json", found)

    def test_a_function_the_snapshot_does_not_claim_is_named(self):
        improved = json.loads(json.dumps(self.report))
        improved["results"][3]["status"] = "MATCH"
        self.measure(report=improved)
        self.assertIn("only in this build (00100030)", " | ".join(self.problems()))

    def test_a_function_that_stopped_linking_is_named(self):
        unlinked = dict(self.linked, linked_function_count=0, linked_tu_count=0, linked_functions=[])
        self.measure(linked=unlinked)
        found = " | ".join(self.problems())
        self.assertIn("linked.addresses: 1 only in the committed snapshot (00100000)", found)

    def test_a_different_image_hash_is_a_difference(self):
        self.measure(linked=dict(self.linked, image_sha1="other"))
        self.assertTrue(any("hashes.image_sha1" in line for line in self.problems()))

    def test_a_missing_snapshot_file_is_an_error(self):
        (self.dir / "linked.json").unlink()
        with self.assertRaisesRegex(progress.ProgressError, "committed linked.json is missing"):
            self.problems()

    def test_a_hand_edited_badge_is_a_difference(self):
        path = self.dir / "game_code.json"
        edited = json.loads(path.read_text(encoding="utf-8"))
        edited["message"] = "100.00% (0/0 KiB)"
        path.write_text(json.dumps(edited), encoding="utf-8")
        self.assertTrue(any(line.startswith("game_code.json: message:") for line in self.problems()))

    def test_the_command_line_checks_and_refuses_to_mix_modes(self):
        report, linked = self.dir / "report.json", self.dir / "linked_report.json"
        report.write_text(json.dumps(self.report), encoding="utf-8")
        linked.write_text(json.dumps(self.linked), encoding="utf-8")
        argv = ["progress.py", "--report", str(report), "--linked-report", str(linked), "--check-dir", str(self.dir)]
        saved = sys.argv
        try:
            with mock.patch.object(progress, "load_windows", return_value=self.windows):
                sys.argv = argv
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    progress.main()
                self.assertIn("is what this build measures", out.getvalue())
                (self.dir / "linked.json").write_text("{}", encoding="utf-8")
                with contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as stop:
                    progress.main()
                self.assertEqual(stop.exception.code, 2)
                self.assertIn("is not what this build measures", err.getvalue())
                for extra in (["--write-dir", str(self.dir)], ["--json"]):
                    sys.argv = argv + extra
                    with contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit):
                        progress.main()
                    self.assertIn("--check-dir only reads", err.getvalue())
                sys.argv = argv[:3] + ["--check-dir", str(self.dir)]
                with contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit):
                    progress.main()
                self.assertIn("needs the --report and --linked-report", err.getvalue())
        finally:
            sys.argv = saved


class LinkedReportFreshnessTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.plan = self.dir / "plan.json"
        self.plan.write_text('{"cobjs": []}\n', encoding="utf-8")
        self.path = self.dir / "linked_report.json"
        self.path.write_text("{}", encoding="utf-8")

    def sha(self):
        return hashlib.sha1(self.plan.read_bytes()).hexdigest()

    def test_a_report_of_the_current_plan_is_fresh(self):
        progress.check_linked_fresh(self.path, {"plan_sha1": self.sha()})

    def test_a_report_of_an_older_plan_is_stale(self):
        report = {"plan_sha1": self.sha()}
        self.plan.write_text('{"cobjs": [1]}\n', encoding="utf-8")
        with self.assertRaisesRegex(progress.ProgressError, "stale.*ninja report"):
            progress.check_linked_fresh(self.path, report)

    def test_a_report_without_a_plan_hash_is_compared_by_age(self):
        old = self.plan.stat().st_mtime - 100
        os.utime(self.path, (old, old))
        with self.assertRaisesRegex(progress.ProgressError, "stale"):
            progress.check_linked_fresh(self.path, {})
        new = self.plan.stat().st_mtime + 100
        os.utime(self.path, (new, new))
        progress.check_linked_fresh(self.path, {})

    def test_a_report_without_its_plan_beside_it_is_not_checked(self):
        self.plan.unlink()
        progress.check_linked_fresh(self.path, {"plan_sha1": "0" * 40})

    def test_the_function_total_message_says_what_to_do(self):
        report = {"schema_version": 1, "build_succeeded": True, "image_sha1": "a", "retail_sha1": "b", "function_total": 5,
                  "linked_tu_count": 0, "linked_function_count": 0, "linked_functions": []}
        with self.assertRaisesRegex(progress.ProgressError, "stale.*5 functions.*has 2.*ninja report"):
            progress.validate_linked_report(report, {0x100000: 4, 0x100010: 4})

    def test_the_build_records_its_plan_hash(self):
        import build
        out = self.dir / "out.json"
        build.write_progress_report(out, "image", "retail", 3, [], [], plan_sha1="abc123")
        self.assertEqual(json.loads(out.read_text(encoding="utf-8"))["plan_sha1"], "abc123")
        build.write_progress_report(out, "image", "retail", 3, [], [])
        self.assertNotIn("plan_sha1", json.loads(out.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
