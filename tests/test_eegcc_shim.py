"""Concurrent cold-start staging must not expose a half-installed compiler."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import eegcc_shim as shim


class CompilerStagingTests(unittest.TestCase):
    def test_concurrent_cold_publish_is_atomic(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            source = base / "compiler"
            stage = base / "stage"
            (source / "bin").mkdir(parents=True)
            (source / "lib").mkdir()
            (source / "bin" / "ee-gcc").write_bytes(b"driver")
            (source / "lib" / "cc1").write_bytes(b"cc1")
            stage.mkdir()
            # Old installers could leave just a bin directory. Never reuse it.
            (stage / "toolchain" / "bin").mkdir(parents=True)
            ready = threading.Barrier(3)
            release = threading.Event()
            copytree = shim.shutil.copytree

            def staged_copy(src, dst, *args, **kwargs):
                if Path(src) == source / "lib":
                    ready.wait(timeout=10)
                    self.assertTrue(release.wait(timeout=10))
                return copytree(src, dst, *args, **kwargs)

            with mock.patch.object(shim, "STAGE_WIN", stage), \
                    mock.patch.object(shim.shutil, "copytree", side_effect=staged_copy), \
                    ThreadPoolExecutor(max_workers=2) as pool:
                jobs = [pool.submit(shim._stage_toolchain, source) for _ in range(2)]
                try:
                    ready.wait(timeout=10)
                    self.assertEqual(list(stage.glob("toolchain-atomic-*")), [])
                finally:
                    release.set()
                first, second = [job.result(timeout=10) for job in jobs]
                self.assertEqual(first, second)
                self.assertEqual((first / "bin" / "ee-gcc").read_bytes(), b"driver")
                self.assertEqual((first / "lib" / "cc1").read_bytes(), b"cc1")
                self.assertEqual(list(stage.glob(".toolchain-stage-*")), [])


if __name__ == "__main__":
    unittest.main()
