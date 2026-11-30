#!/usr/bin/env python3
"""Per-unit compiler / flag selection (tools/toolchain.py)."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))

import toolchain as TC  # noqa: E402


class TableCase(unittest.TestCase):
    """Run against scratch config tables instead of the committed ones."""

    def tables(self, compilers="", cflags=""):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        directory = Path(root.name)
        (directory / "compilers.txt").write_text(compilers)
        (directory / "cflags.txt").write_text(cflags)
        patches = (
            mock.patch.object(TC, "COMPILERS_PATH", directory / "compilers.txt"),
            mock.patch.object(TC, "CFLAGS_PATH", directory / "cflags.txt"),
        )
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)
        TC.reset_tables()
        self.addCleanup(TC.reset_tables)


class ParsingTests(TableCase):
    def unit(self, relative):
        return REPO / relative

    def test_unlisted_unit_is_the_default(self):
        self.tables()
        unit = self.unit("src/rw/rwcore.c")
        self.assertEqual(TC.unit_compiler_id(unit), "mwcc-b210")
        self.assertEqual(TC.unit_flags(unit), ["-O2", "-Iinclude"])
        self.assertTrue(TC.is_default_unit(unit))

    def test_entry_without_evidence_is_rejected(self):
        self.tables(compilers="src/a.c  ee-gcc2.96\n")
        with self.assertRaisesRegex(TC.ToolchainError, "no evidence comment"):
            TC.compiler_table()

    def test_empty_evidence_is_rejected(self):
        self.tables(cflags="src/a.c  -O2,p  #   \n")
        with self.assertRaisesRegex(TC.ToolchainError, "no evidence comment"):
            TC.flag_table()

    def test_unknown_compiler_id_is_rejected(self):
        self.tables(compilers="src/a.c  mwcc-b999  # nope\n")
        with self.assertRaisesRegex(TC.ToolchainError, "unknown compiler id"):
            TC.compiler_table()

    def test_compiler_and_directory_entries(self):
        self.tables(compilers=(
            "src/cri/gcc/  ee-gcc2.96  # sd saves\n"
            "src/cri/gcc/odd.c  mwcc-b210  # exception\n"))
        self.assertEqual(TC.unit_compiler_id(self.unit("src/cri/gcc/x.c")), "ee-gcc2.96")
        self.assertEqual(TC.unit_compiler_id(self.unit("src/cri/gcc/odd.c")), "mwcc-b210")
        self.assertEqual(TC.unit_compiler_id(self.unit("src/cri/other.c")), "mwcc-b210")

    def test_opt_level_replaces_default_and_other_flags_append(self):
        self.tables(cflags=(
            "src/rw/b119/  -nosyspath -DRWBUILDNUMBER=55  # dir flags\n"
            "src/rw/b119/a.c  -O4,p -inline auto  # speed level\n"))
        unit = self.unit("src/rw/b119/a.c")
        self.assertEqual(TC.unit_flags(unit), [
            "-O4,p", "-Iinclude", "-nosyspath", "-DRWBUILDNUMBER=55", "-inline", "auto"])
        other = self.unit("src/rw/b119/b.c")
        self.assertEqual(TC.unit_flags(other), [
            "-O2", "-Iinclude", "-nosyspath", "-DRWBUILDNUMBER=55"])

    def test_speed_unit_is_still_b210_but_not_default(self):
        self.tables(cflags="src/a.c  -O2,p  # alignment nop after a filled back-edge delay slot\n")
        unit = self.unit("src/a.c")
        self.assertEqual(TC.unit_compiler_id(unit), "mwcc-b210")
        self.assertEqual(TC.unit_flags(unit), ["-O2,p", "-Iinclude"])
        self.assertFalse(TC.is_default_unit(unit))

    def test_gcc_flags_keep_only_gcc_options_and_no_implicit_include(self):
        self.tables(cflags=(
            "src/a.c  -Isrc/cri/re4 -Iinclude/cri/ps2 -O4 -inline auto -DX=1 "
            "-fno-optimize-sibling-calls -nosyspath  # headers\n"))
        self.assertEqual(TC.gcc_flags(self.unit("src/a.c")), [
            "-Isrc/cri/re4", "-Iinclude/cri/ps2", "-O4", "-DX=1",
            "-fno-optimize-sibling-calls"])

    def test_scratch_copy_uses_the_original_units_entries(self):
        self.tables(compilers="src/a.c  mwcc-b119  # twin config\n")
        with tempfile.TemporaryDirectory() as scratch:
            copy = Path(scratch) / "a.c"
            copy.write_text("int a;")
            with mock.patch.dict(os.environ, {"P3_CC_MWCC_B119": sys.executable}):
                command = TC.compile_command(copy, {}, "out.o", unit=self.unit("src/a.c"))
        self.assertEqual(command, [sys.executable, "-O2", "-Iinclude", "-DNON_MATCHING", "-c", str(copy),
                                   "-o", "out.o"])


class BinaryLookupTests(TableCase):
    def test_unconfigured_compiler_is_an_error_not_a_fallback(self):
        self.tables(compilers="src/a.c  mwcc-b119  # twin config\n")
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("P3_CC_MWCC_B119", None)
            with self.assertRaisesRegex(TC.ToolchainError, "P3_CC_MWCC_B119"):
                TC.compiler_binary(REPO / "src/a.c", {"mwcc": sys.executable})

    def test_compilers_map_and_environment_override(self):
        self.tables(compilers="src/a.c  mwcc-b119  # twin config\n")
        cfg = {"compilers": {"mwcc-b119": sys.executable}}
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("P3_CC_MWCC_B119", None)
            self.assertEqual(TC.compiler_binary(REPO / "src/a.c", cfg), sys.executable)
        with mock.patch.dict(os.environ, {"P3_CC_MWCC_B119": __file__}):
            self.assertEqual(TC.compiler_binary(REPO / "src/a.c", cfg), __file__)

    def test_default_compiler_uses_the_flat_mwcc_key(self):
        self.tables()
        cfg = {"mwcc": sys.executable}
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("P3_CC_MWCC_B210", None)
            self.assertEqual(TC.compiler_binary(REPO / "src/rw/rwcore.c", cfg), sys.executable)

    def test_environment_name(self):
        self.assertEqual(TC.env_name("ee-gcc2.96"), "P3_CC_EE_GCC2_96")
        self.assertEqual(TC.env_name("mwcc-b119"), "P3_CC_MWCC_B119")


class CommittedConfigTests(unittest.TestCase):
    def test_committed_tables_validate(self):
        TC.reset_tables()
        self.assertEqual(TC.check(verbose=False), 0)


if __name__ == "__main__":
    unittest.main()
