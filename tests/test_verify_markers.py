#!/usr/bin/env python3

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from reconcile_function_boundaries import reconciled_windows
import verify
from verify import MarkerError, scan_markers


class MarkerScannerTests(unittest.TestCase):
    def scan(self, source: str):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "markers.c"
            path.write_text(source)
            return scan_markers(path)

    def test_braces_in_literals_and_comments_do_not_swallow_next_marker(self):
        markers = self.scan(
            """// FUN_00100000 NONMATCHING
int first(char value)
{
    /* Neither } nor { changes function depth. */
    return value < '{' && value != '}';
}
// FUN_00100020 NONMATCHING
int second(void)
{
    return 2;
}
"""
        )

        self.assertEqual([marker["name"] for marker in markers], ["first", "second"])
        self.assertEqual([marker["addr"] for marker in markers], [0x00100000, 0x00100020])

    def test_empty_marker_does_not_inherit_following_definition(self):
        markers = self.scan(
            """// FUN_00100000 NONMATCHING
// FUN_00100010 NONMATCHING
int second(void)
{
    return 2;
}
"""
        )

        self.assertEqual(len(markers), 2)
        self.assertIsNone(markers[0]["name"])
        self.assertEqual(markers[1]["name"], "second")

    def test_a_marker_followed_by_a_typedef_fails_loudly(self):
        source = "\n".join([
            "// FUN_00100000",
            "typedef struct NotAFunction { int a; } NotAFunction;",
            "",
            "void later(void)",
            "{",
            "}",
            "",
        ])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "markers.c"
            path.write_text(source)
            with self.assertRaises(MarkerError) as raised:
                scan_markers(path)
        self.assertIn("// FUN_00100000 is not followed by its function definition",
                      str(raised.exception))
        self.assertIn("typedef struct NotAFunction", str(raised.exception))
        self.assertEqual(raised.exception.line, 1)
        self.assertEqual(raised.exception.path.name, "markers.c")

    def test_a_marker_followed_by_a_data_object_fails_loudly(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "markers.c"
            path.write_text("// FUN_00100020" + chr(10) + "int gData;" + chr(10))
            with self.assertRaises(MarkerError) as raised:
                scan_markers(path)
        self.assertIn("found: int gData;", str(raised.exception))
        self.assertEqual(raised.exception.line, 1)

    def test_comments_directives_and_empty_markers_stay_allowed(self):
        source = "\n".join([
            "// FUN_00100000 NONMATCHING",
            "/* a comment */",
            "#pragma push",
            "#ifdef NON_MATCHING",
            "int f(void)",
            "{",
            "    return 1;",
            "}",
            "#endif",
            "// FUN_00100020",
            "// FUN_00100030",
            "int g(void)",
            "{",
            "    return 2;",
            "}",
            "",
        ])
        markers = self.scan(source)
        self.assertEqual([marker["name"] for marker in markers], ["f", None, "g"])


class VerifyResultCountTests(unittest.TestCase):
    def test_marked_unit_disappearing_after_census_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            unit = root / "bp_root.c"
            unit.write_text("// FUN_00100000\nvoid f(void) {}\n")
            marker_counts = {unit: len(scan_markers(unit))}
            # A concurrent source write can make the second marker scan empty.
            unit.write_text("")
            with mock.patch.object(verify, "REPO", root):
                with self.assertRaisesRegex(verify.ResultCountError,
                                           r"bp_root.c:.*counted 1.*returned 0"):
                    verify.verify_units([unit], marker_counts, {}, None, [], root)

    def test_partial_unit_is_not_silently_reported(self):
        unit = Path("src/unit.c")
        with mock.patch.object(verify, "verify_file", return_value=[{"status": "MATCH"}]):
            with self.assertRaisesRegex(verify.ResultCountError, r"counted 3.*returned 1"):
                verify.verify_units([unit], {unit: 3}, {}, None, [], Path("unused"))

    def test_intentionally_unmarked_unit_is_allowed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            unit = root / "unmarked.c"
            unit.write_text("/* No marked functions in this unit. */\n")
            with mock.patch.object(verify, "REPO", root):
                self.assertEqual(verify.verify_units([unit], {unit: 0}, {}, None, [], root), [])


class VerificationSnapshotTests(unittest.TestCase):
    def test_flags_changed_after_census_do_not_publish_a_mixed_report(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            src = root / "src"
            tools = root / "tools"
            config = root / "config"
            for folder in (src, tools, config):
                folder.mkdir()
            unit = src / "unit.c"
            unit.write_text("// FUN_00100000\nvoid f(void) {}\n")
            (tools / "slus21621_functions.json").write_text('{"windows": {"00100000": 16}}')
            flags = config / "cflags.txt"
            flags.write_text("# default\n")
            report = root / "report.json"

            def compile_with_concurrent_edit(*args):
                flags.write_text('src/unit.c -inline auto # retail inlines the callee\n')
                return [{"file": "src/unit.c", "status": "MATCH"}]

            with mock.patch.object(verify, "REPO", root), \
                    mock.patch.object(verify, "TOOLS", tools), \
                    mock.patch.object(verify.SU, "unit_sources", return_value=[unit]), \
                    mock.patch.object(verify, "load_config", return_value={"retail_elf": "unused"}), \
                    mock.patch.object(verify, "RetailElf"), \
                    mock.patch.object(verify, "verify_file", side_effect=compile_with_concurrent_edit), \
                    mock.patch.object(verify.TC, "flag_table", return_value=[]), \
                    mock.patch.object(verify.TC, "compiler_table", return_value=[]), \
                    mock.patch.object(sys, "argv", ["verify.py", "--json", str(report)]):
                with self.assertRaisesRegex(SystemExit, r"inputs changed.*cflags.txt.*partial report"):
                    verify.main()
            self.assertFalse(report.exists())

    def test_input_snapshot_detects_new_header_but_ignores_build_outputs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "include").mkdir()
            (root / "build").mkdir()
            with mock.patch.object(verify, "REPO", root), mock.patch.object(verify, "TOOLS", root / "tools"):
                original = verify.input_snapshot()
                (root / "build" / "output.o").write_bytes(b"object")
                verify.check_snapshot(original, verify.input_snapshot())
                (root / "include" / "header.h").write_text("#define FLAG 1\n")
                with self.assertRaisesRegex(verify.VerificationInputError, r"header\.h"):
                    verify.check_snapshot(original, verify.input_snapshot())

    def test_failed_json_does_not_replace_prior_report(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            report = root / "report.json"
            verify.write_report(report, {"results": []})
            before = report.read_bytes()
            with self.assertRaises(TypeError):
                verify.write_report(report, {"results": object()})
            self.assertEqual(report.read_bytes(), before)
            self.assertEqual(list(root.iterdir()), [report])


class BoundaryReconciliationTests(unittest.TestCase):
    def test_source_boundary_splits_original_window(self):
        windows = reconciled_windows({0x1000: 0x100, 0x1100: 0x20}, {0x1040})

        self.assertEqual(windows["00001000"], 0x40)
        self.assertEqual(windows["00001040"], 0xC0)
        self.assertEqual(windows["00001100"], 0x20)

    def test_original_terminal_window_is_not_extended_across_gap(self):
        # The original window ends at 0x1020. verify.py derives an upper bound
        # from `entry + window`, so the marker at 0x1010 is sized against that
        # end, not against the next entry across the unmapped gap.
        windows = reconciled_windows(
            {0x1000: 0x20, 0x20000: 0x40},
            {0x1010},
        )

        self.assertEqual(windows["00001000"], 0x10)
        self.assertEqual(windows["00001010"], 0x10)
        self.assertEqual(windows["00020000"], 0x40)


if __name__ == "__main__":
    unittest.main()
