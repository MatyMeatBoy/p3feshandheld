#!/usr/bin/env python3
"""A unit whose compiler is not configured is SKIPPED, not a failure (tools/verify.py and its consumers).

A clone that has only the default compiler (b210) cannot compile the CRI units, which config/compilers.txt gives to
ee-gcc 2.96.  Their functions must report SKIPPED (never COMPILE_ERROR, never a match), a run in which that is the
only thing wrong must exit 0, and the audits that read the report must leave those units out rather than fail."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
import literal_audit as L  # noqa: E402
import progress  # noqa: E402
import toolchain as TC  # noqa: E402
import verify  # noqa: E402

CRI_UNIT = REPO / "src" / "cri" / "libadxe" / "adx_amp.c"       # config/compilers.txt: ee-gcc2.96
DEFAULT_UNIT = REPO / "src" / "mc.c"


def no_environment_compiler():
    """The tests configure compilers through the cfg dict; a developer's P3_CC_* variable must not leak in."""
    return mock.patch.dict("os.environ", {TC.env_name("ee-gcc2.96"): ""})


def row(status, **extra):
    return dict(file="src/x.c", addr="00100000", name="f", status=status, **extra)


class CompilerUnavailableTests(unittest.TestCase):
    def setUp(self):
        TC.reset_tables()
        patch = no_environment_compiler()
        patch.start()
        self.addCleanup(patch.stop)

    def test_an_unconfigured_compiler_is_reported_with_its_reason(self):
        reason = TC.compiler_unavailable(CRI_UNIT, {})
        self.assertIsNotNone(reason)
        self.assertIn("ee-gcc2.96", reason)
        self.assertIn("not configured", reason)

    def test_the_default_compiler_is_never_a_reason_to_skip(self):
        self.assertIsNone(TC.compiler_unavailable(DEFAULT_UNIT, {}))

    def test_a_configured_compiler_is_available(self):
        with tempfile.TemporaryDirectory() as root:
            self.assertIsNone(TC.compiler_unavailable(CRI_UNIT, {"compilers": {"ee-gcc2.96": root}}))

    def test_asking_for_the_binary_anyway_still_raises(self):
        with self.assertRaises(TC.CompilerNotConfigured):
            TC.compiler_binary(CRI_UNIT, {})
        self.assertTrue(issubclass(TC.CompilerNotConfigured, TC.ToolchainError))


class VerifyFileTests(unittest.TestCase):
    def setUp(self):
        TC.reset_tables()
        patch = no_environment_compiler()
        patch.start()
        self.addCleanup(patch.stop)

    def rows(self, unit, cfg):
        markers = verify.scan_markers(unit)
        boundaries = sorted({m["addr"] for m in markers} | {m["addr"] + 0x40 for m in markers})
        with tempfile.TemporaryDirectory() as objdir:
            return markers, verify.verify_file(unit, cfg, None, boundaries, Path(objdir))

    def test_every_compiled_row_of_an_unconfigured_unit_is_skipped(self):
        markers, rows = self.rows(CRI_UNIT, {})
        self.assertEqual(len(rows), len(markers))
        self.assertTrue(rows)
        for entry in rows:
            self.assertEqual(entry["status"], "SKIPPED", entry)
            self.assertEqual(entry["compiler"], "ee-gcc2.96")
            self.assertIn("not configured", entry["detail"])
            self.assertNotIn("relocations", entry)

    def test_skipped_rows_keep_the_row_shape_of_a_compiled_unit(self):
        _markers, rows = self.rows(CRI_UNIT, {})
        for entry in rows:
            self.assertRegex(entry["addr"], r"^[0-9a-f]{8}$")
            self.assertIn("name", entry)
            self.assertIn("window", entry)


class FailingRowsTests(unittest.TestCase):
    def test_skipped_is_not_a_failure(self):
        for status in ("MATCH", "STUB", "NONMATCHING", "SKIPPED"):
            self.assertEqual(verify.failing_rows([row(status)]), [], status)

    def test_real_failures_still_fail(self):
        for status in ("COMPILE_ERROR", "SIZE_MISMATCH", "MISMATCH", "NO_SYMBOL", "UNKNOWN_ADDR",
                       "WRONG_SYMBOL", "STALE_NONMATCHING"):
            self.assertEqual(len(verify.failing_rows([row("MATCH"), row(status)])), 1, status)


class LiteralAuditTests(unittest.TestCase):
    def setUp(self):
        patch = no_environment_compiler()
        patch.start()
        self.addCleanup(patch.stop)

    def audit(self, rows, unmarked):
        compiled = []

        def fake_unit_task(args):
            compiled.append(args[0])
            return args[0], [], [], None, []

        with mock.patch.object(L, "_unit_task", fake_unit_task), \
                mock.patch.object(L, "retail_image", lambda retail: b""), \
                mock.patch.object(TC, "unit_key", TC.unit_key):
            TC.reset_tables()
            result = L.audit_report(rows, {}, None, 0, jobs=1, unmarked=unmarked)
        return result, compiled

    def rows(self):
        cri = dict(row("SKIPPED"), file="src\\cri\\libadxe\\adx_amp.c")
        game = dict(row("NONMATCHING"), file="src\\mc.c")
        return [cri, game]

    def test_a_unit_without_its_compiler_is_left_out_of_the_unmarked_pass(self):
        result, compiled = self.audit(self.rows(), unmarked=True)
        self.assertEqual(compiled, ["src\\mc.c"])
        self.assertEqual(list(result["uncompiled"]), ["src\\cri\\libadxe\\adx_amp.c"])
        self.assertIn("not configured", result["uncompiled"]["src\\cri\\libadxe\\adx_amp.c"])
        self.assertEqual(result["errors"], [])

    def test_a_matched_row_of_such_a_unit_does_not_make_the_audit_fail(self):
        reloc = dict(r_type=min(L.CODE_DATA_RELOCS), symbol="x", symbol_record=dict(shndx=1, info=1))
        rows = [dict(self.rows()[0], status="MATCH", relocations=[reloc])]
        result, compiled = self.audit(rows, unmarked=False)
        self.assertEqual(compiled, [])
        self.assertEqual(result["errors"], [])
        self.assertEqual(len(result["uncompiled"]), 1)


class ProgressTests(unittest.TestCase):
    def test_skipped_rows_are_counted_as_rows_and_never_as_matches(self):
        windows = {0x100000: 16, 0x100010: 16}
        results = [dict(file="src/a.c", addr="00100000", status="MATCH", object_size=16),
                   dict(file="src/cri/b.c", addr="00100010", status="SKIPPED")]
        diagnostics = progress.scope_diagnostics(results, windows)
        self.assertEqual(diagnostics["status_counts"], {"MATCH": 1, "SKIPPED": 1})
        self.assertEqual(diagnostics["matched_addresses"], {0x100000})
        self.assertEqual(diagnostics["matched_body_bytes"], 16)
        self.assertEqual(diagnostics["rows"], 2)

    def test_the_report_loader_warns_about_skipped_rows(self):
        report = dict(results=[dict(file="src/a.c", addr="00100000", status="SKIPPED")])
        with mock.patch("sys.stderr") as stderr:
            progress.report_results(report, {})
        written = "".join(call.args[0] for call in stderr.write.call_args_list)
        self.assertIn("SKIPPED", written)


if __name__ == "__main__":
    unittest.main()
