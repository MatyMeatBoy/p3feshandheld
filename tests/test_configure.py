"""Tests for the ninja front end: configure.py, tools/ninja_syntax.py and the build stages."""
from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
import build  # noqa: E402
import ninja_syntax  # noqa: E402

_SPEC = importlib.util.spec_from_file_location("p3_configure", REPO / "configure.py")
configure = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(configure)


def _scratch() -> tempfile.TemporaryDirectory:
    """A scratch directory inside the repository (stages report repo-relative paths)."""
    (REPO / "build").mkdir(exist_ok=True)
    return tempfile.TemporaryDirectory(dir=REPO / "build")


def _block(addr: int, name: str) -> list[str]:
    """One splat function block as asm/code1.s lays it out."""
    return [
        f"nonmatching {name}, 0x8\n",
        f"glabel {name}\n",
        f"/* 0 {addr:X} 00000000 */  nop\n",
        f"/* 4 {addr + 4:X} 00000000 */  nop\n",
        f"endlabel {name}\n",
    ]


class NinjaSyntaxTests(unittest.TestCase):
    def test_paths_with_spaces_dollars_and_drive_letters_are_escaped(self) -> None:
        self.assertEqual(ninja_syntax.escape_path("C:/a b/$x.c"), "C$:/a$ b/$$x.c")

    def test_build_statement_lists_outputs_inputs_and_dependencies(self) -> None:
        out = io.StringIO()
        ninja_syntax.Writer(out).build(
            "o.o", "cc", "a b.c", implicit=["h.h"], implicit_outputs=["o.d"],
            variables={"flags": "-O2"})
        self.assertEqual(out.getvalue(), "build o.o | o.d: cc a$ b.c | h.h\n  flags = -O2\n")

    def test_long_statements_put_one_path_per_line(self) -> None:
        out = io.StringIO()
        ninja_syntax.Writer(out).build("out", "plan", [f"build/elig/{i}.json" for i in range(20)])
        self.assertGreater(out.getvalue().count("$\n"), 20)

    def test_rule_flags(self) -> None:
        out = io.StringIO()
        ninja_syntax.Writer(out).rule("configure", "python configure.py", generator=True, restat=True)
        self.assertIn("  generator = 1\n", out.getvalue())
        self.assertIn("  restat = 1\n", out.getvalue())


class DependencyTests(unittest.TestCase):
    MWCC_RULE = (
        "### mwccps2.exe Usage Warning:\n"
        "#   Environment variable 'MWCIncludes' not found\n"
        "btlFade.o: src\\Battle\\btlFade.c \\\n"
        "\tC:\\Program Files\\Persona 3\\include\\Battle\\btlFade.h \\\n"
        "\tC:\\Program Files\\Persona 3\\include\\Utils.h \n"
    )

    def test_mwcc_make_rule_is_read_line_by_line(self) -> None:
        self.assertEqual(build.parse_make_rule(self.MWCC_RULE), [
            "src\\Battle\\btlFade.c",
            "C:\\Program Files\\Persona 3\\include\\Battle\\btlFade.h",
            "C:\\Program Files\\Persona 3\\include\\Utils.h",
        ])

    WIBO_RULE = (
        "### mwccps2.exe Usage Warning:\n"
        "#   Environment variable 'MWCIncludes' not found\n"
        "btlFade.o: src\\Battle\\btlFade.c \\\n"
        "\tZ:\\home\\runner\\work\\p3\\p3\\include\\Battle\\btlFade.h \\\n"
        "\tZ:\\home\\runner\\work\\p3\\p3\\include\\Utils.h \n"
    )

    def test_wibo_root_drive_paths_become_linux_paths_on_a_posix_host(self) -> None:
        self.assertEqual(build.parse_make_rule(self.WIBO_RULE, posix=True), [
            "src\\Battle\\btlFade.c",
            "/home/runner/work/p3/p3/include/Battle/btlFade.h",
            "/home/runner/work/p3/p3/include/Utils.h",
        ])

    def test_only_the_root_drive_is_translated(self) -> None:
        for path in ("C:\\Program Files\\p3\\include\\Utils.h", "D:\\p3\\a.h", "src\\Battle\\btlFade.c",
                     "include/Utils.h", "/home/u/p3/include/Utils.h", "ZZ:\\a.h", "Z:a.h", "\\Z:\\a.h"):
            with self.subTest(path=path):
                self.assertEqual(build.wibo_posix_path(path, posix=True), path)
        self.assertEqual(build.wibo_posix_path("z:/home/u/a.h", posix=True), "/home/u/a.h")
        self.assertEqual(build.wibo_posix_path("Z:\\a b\\c.h", posix=True), "/a b/c.h")

    def test_on_windows_z_is_an_ordinary_drive(self) -> None:
        self.assertEqual(build.parse_make_rule(self.WIBO_RULE, posix=False), [
            "src\\Battle\\btlFade.c",
            "Z:\\home\\runner\\work\\p3\\p3\\include\\Battle\\btlFade.h",
            "Z:\\home\\runner\\work\\p3\\p3\\include\\Utils.h",
        ])

    def test_the_default_follows_the_host(self) -> None:
        expected = build.parse_make_rule(self.WIBO_RULE, posix=os.name != "nt")
        self.assertEqual(build.parse_make_rule(self.WIBO_RULE), expected)

    @unittest.skipIf(sys.platform == "win32", "wibo is a Linux host program; its Z: paths only reach a POSIX tree")
    def test_wibo_headers_in_the_repository_are_repository_relative_dependencies(self) -> None:
        """What ninja reads from the depfile: the headers named by wibo are the repository's own files."""
        with _scratch() as temporary:
            root = Path(temporary).resolve()
            (root / "include").mkdir()
            (root / "include" / "a.h").write_text("int a;\n")
            (root / "u.c").write_text('#include "a.h"\n')
            wibo_header = "Z:" + (root / "include" / "a.h").as_posix().replace("/", "\\")
            output = f"u.o: u.c \\\n\t{wibo_header} \n"
            config = {"mwcc": "/tc/mwccps2.exe", "compile_flags": []}
            argv = lambda c, src, out: ["/tc/mwccps2.exe", "-c", str(src), "-o", str(out)]
            with mock.patch.object(build, "REPO", root), \
                    mock.patch.object(build, "compile_argv", argv), \
                    mock.patch.object(build.subprocess, "run", lambda *a, **k: mock.Mock(returncode=0, stdout=output)):
                deps = build.unit_dependencies(config, root / "u.c")
            self.assertEqual(deps, ["u.c", "include/a.h"])

    def test_depfile_escapes_spaces_for_ninja(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            depfile = Path(temporary) / "x.o.d"
            build.write_depfile(depfile, "build/obj/x.o", ["src/a b.c", "include/x.h"])
            self.assertEqual(depfile.read_text(encoding="utf-8"),
                             "build/obj/x.o: src/a\\ b.c include/x.h\n")

    @unittest.skipUnless(sys.platform == "win32", "the mwcc -make fixture uses Windows paths")
    def test_dependency_query_swaps_the_object_for_mwcc_make(self) -> None:
        config = {"mwcc": "/tc/mwccps2.exe", "compile_flags": ["-O2", "-Iinclude"]}
        argv = lambda c, src, out: ["/tc/mwccps2.exe", "-O2", "-Iinclude", "-c", str(src), "-o", str(out)]
        seen = []

        def fake_run(command, **_kw):
            seen.append(command)
            return mock.Mock(returncode=0, stdout=self.MWCC_RULE.replace("C:\\Program Files\\Persona 3",
                                                                          str(REPO)))

        with mock.patch.object(build, "compile_argv", argv), \
                mock.patch.object(build.subprocess, "run", fake_run):
            deps = build.unit_dependencies(config, REPO / "src" / "Battle" / "btlFade.c")
        self.assertEqual(seen[0][0], "/tc/mwccps2.exe")
        self.assertIn("-make", seen[0])
        self.assertNotIn("-o", seen[0])
        self.assertEqual(deps[0], "src/Battle/btlFade.c")
        self.assertIn("include/Utils.h", deps)

    def test_unit_without_mwcc_falls_back_to_the_include_scan(self) -> None:
        with _scratch() as temporary:
            root = Path(temporary)
            (root / "inc").mkdir()
            (root / "inc" / "a.h").write_text("int a;\n")
            (root / "u.c").write_text('#include "inc/a.h"\n')
            config = {"mwcc": "x", "compile_flags": []}
            with mock.patch.object(build, "compile_argv",
                                   lambda c, s, o: ["python", "shim.py", "-c", str(s), "-o", str(o)]):
                deps = build.unit_dependencies(config, root / "u.c")
            names = [Path(d).name for d in deps]
            self.assertEqual(names, ["u.c", "a.h"])


class CarveTests(unittest.TestCase):
    """Chunking around C-owned ranges, on a synthetic code segment."""

    def setUp(self) -> None:
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        root = Path(self.dir.name).resolve()
        asm = root / "asm"
        asm.mkdir()
        for name, value in (("REPO", root), ("BUILD", root / "build"), ("GEN_ASM", root / "build" / "asm")):
            patcher = mock.patch.object(build, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        lines = ['.include "macro.inc"\n', ".set noat\n"]
        self.addresses = [0x100000, 0x100010, 0x100020, 0x100030, 0x100040]
        for addr in self.addresses:
            lines += _block(addr, f"func_{addr:08x}")
        (asm / "code1.s").write_text("".join(lines))
        patcher = mock.patch.object(build, "ASM", asm)
        patcher.start()
        self.addCleanup(patcher.stop)
        segments = [("code1", "code", 0x0, 0x50)]
        patcher = mock.patch.object(build, "SEGMENTS", segments)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_chunks_stop_at_c_ranges_and_are_named_by_first_address(self) -> None:
        cobj = dict(start=0x100020, end=0x100030, sections={})
        chunks = build.plan_chunks([cobj])
        self.assertEqual([c["name"] for c in chunks], ["code1_00100000", "code1_00100030"])
        self.assertEqual([c["first"] for c in chunks], [0x100000, 0x100030])
        self.assertTrue(all(c["src"].startswith("build/asm/") for c in chunks if c["kind"] == "code"))

    def test_naming_by_address_leaves_other_chunks_alone_when_a_tu_leaves(self) -> None:
        two = [dict(start=0x100010, end=0x100020, sections={}),
               dict(start=0x100030, end=0x100040, sections={})]
        names_two = {c["name"] for c in build.plan_chunks(two)}
        names_one = {c["name"] for c in build.plan_chunks(two[:1])}
        self.assertIn("code1_00100000", names_two & names_one)
        self.assertIn("code1_00100020", names_two)

    def test_a_segment_without_c_is_assembled_from_the_splat_file(self) -> None:
        (chunk,) = build.plan_chunks([])
        self.assertEqual((chunk["name"], chunk["src"], chunk["first"]), ("code1", "asm/code1.s", 0x100000))

    def test_carved_text_omits_the_c_blocks(self) -> None:
        preamble, bodies = build.carve_code("code1", 0, 0x50, [dict(start=0x100020, end=0x100030)])
        text = "".join(bodies[0]) + "".join(bodies[1])
        self.assertIn("func_00100010", text)
        self.assertNotIn("func_00100020", text)
        self.assertEqual(preamble[0], '.include "macro.inc"\n')

    def test_data_chunks_incbin_what_the_c_objects_do_not_own(self) -> None:
        self.assertEqual(build.data_pieces("data1", 0x100, 0x200, [(0x100000 + 0x140, 0x100000 + 0x180)]),
                         [(0x100, 0x140), (0x180, 0x200)])
        self.assertEqual(build.data_chunk_text("data1", 0x100, 0x140),
                         '.section .data1, "aw"\n.incbin "../image.bin", 0x100, 0x40\n')


class StageTests(unittest.TestCase):
    def test_checksum_stage_is_silent_on_match_and_names_the_file_on_mismatch(self) -> None:
        with _scratch() as temporary:
            root = Path(temporary)
            payload = root / "payload.bin"
            payload.write_bytes(b"retail")
            rel = payload.relative_to(REPO).as_posix()
            good = root / "good.sha1"
            good.write_text(f"{hashlib.sha1(b'retail').hexdigest()}  {rel}\n")
            stamp = root / "ok"
            out = io.StringIO()
            with mock.patch.object(sys, "stdout", out):
                self.assertEqual(build.stage_checksum([str(good), str(stamp)]), 0)
            self.assertEqual(out.getvalue(), "")
            self.assertTrue(stamp.is_file())

            bad = root / "bad.sha1"
            bad.write_text(f"{'0' * 40}  {rel}\n")
            stamp.unlink()
            out = io.StringIO()
            with mock.patch.object(sys, "stdout", out), mock.patch.object(sys, "stderr", io.StringIO()):
                self.assertEqual(build.stage_checksum([str(bad), str(stamp)]), 1)
            self.assertIn(f"{rel}: FAILED", out.getvalue())
            self.assertFalse(stamp.exists())

    def test_publish_leaves_an_identical_file_untouched(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "x"
            self.assertTrue(build.publish(path, b"one"))
            mtime = path.stat().st_mtime_ns
            self.assertFalse(build.publish(path, b"one"))
            self.assertEqual(path.stat().st_mtime_ns, mtime)
            self.assertTrue(build.publish(path, b"two"))

    def test_plan_entries_place_c_objects_and_chunks(self) -> None:
        plan = {"cobjs": [{"obj": "build/obj/link/a.c.o", "start": 0x100020,
                           "sections": {".sdata": [0x500000, 8]}}],
                "chunks": [{"name": "code1_00100000", "first": 0x100000, "section": ".text"}]}
        entries = build.plan_entries(plan)
        self.assertEqual([(a, o.name, s) for a, o, s in entries],
                         [(0x100020, "a.c.o", ".text"), (0x500000, "a.c.o", ".sdata"),
                          (0x100000, "code1_00100000.o", ".text")])

    def test_checked_in_checksum_names_the_retail_elf(self) -> None:
        line = (REPO / "config" / "checksum.sha1").read_text().strip()
        self.assertEqual(line, f"{build.RETAIL_SHA1}  build/SLUS_216.21")


class ConfigureTests(unittest.TestCase):
    def test_a_plan_for_another_candidate_set_is_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "build").mkdir()
            (root / "build" / "plan.json").write_text(json.dumps({"schema": 1, "units": ["src/a.c"]}))
            with mock.patch.object(configure, "ROOT", root):
                self.assertIsNotNone(configure.load_plan(["src/a.c"]))
                self.assertIsNone(configure.load_plan(["src/a.c", "src/b.c"]))

    def test_sources_are_ordered_by_posix_path_not_host_path_order(self) -> None:
        names = [p.as_posix() for p in configure.sources()]
        self.assertEqual(names, sorted(names))
        self.assertTrue(all(n.startswith("src/") and n.endswith(".c") for n in names))
        self.assertFalse(any(".permute_" in n or n.endswith(".match.c") for n in names))

    def test_python_command_runs_this_interpreter(self) -> None:
        import subprocess
        out = subprocess.run(f'{configure.python_command()} -c "import sys; print(sys.version_info[0])"',
                             shell=True, stdout=subprocess.PIPE, text=True)
        self.assertEqual(out.stdout.strip(), "3")


if __name__ == "__main__":
    unittest.main()
