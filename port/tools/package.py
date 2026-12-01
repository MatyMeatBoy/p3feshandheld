"""Package the GA36 build: python package.py <decomp> <out.zip>"""
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

root, out = Path(sys.argv[1]), Path(sys.argv[2])
pkg = Path(__file__).resolve().parent.parent / "package"
entries = [("ports/p3fes/p3fes", (root / "build/p3fes").read_bytes(), 0o755),
           ("ports/p3fes/run.sh", (pkg / "run.sh").read_bytes().replace(b"\r\n", b"\n"), 0o755),
           ("ports/p3fes/LEEME.txt", (pkg / "LEEME.txt").read_bytes(), 0o644)]
with ZipFile(out, "w", compression=ZIP_DEFLATED) as z:
    for name, data, mode in entries:
        e = ZipInfo(name)
        e.create_system = 3
        e.external_attr = (0o100000 | mode) << 16
        z.writestr(e, data, compress_type=ZIP_DEFLATED)
print(out, out.stat().st_size)
