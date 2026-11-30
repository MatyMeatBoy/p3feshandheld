"""unify_harvest.py UNIT...: compile units with their real toolchain and print every compile error compactly.

    python tools/unify_harvest.py src/Battle/btlVoice.c ...     (or `--units-from build/auto_check.json`)

The quickest check while hand-fixing a unit the driver left alone; tools/auto_unify.py imports compile_errors().
"""
import json
import re
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
import verify  # noqa: E402
import toolchain as TC  # noqa: E402

BLOCK = re.compile(r"#\s+(\d+):(.*)\n#\s+Error:[^\n]*\n((?:#\s{3}[^\n]*\n?)*)")


def compile_errors(unit: str, cfg):
    out = Path(tempfile.mkdtemp()) / "x.o"
    ok, log = TC.compile_unit(REPO / unit, cfg, out, cwd=REPO)
    errs = []
    cur_file = unit
    for chunk in re.split(r"(?=### )", log):
        mf = re.search(r"#\s+File:\s+(\S+)", chunk)
        if mf:
            cur_file = mf.group(1).replace(chr(92), "/")
        for m in re.finditer(r"#\s+(\d+):(.*)\n#\s+Error:[^\n]*\n((?:#   [^\n]*\n?)*)", chunk):
            msg = " ".join(x.lstrip("# ").strip() for x in m.group(3).splitlines())
            errs.append((cur_file, int(m.group(1)), m.group(2).strip(), msg))
    return ok, errs, log


def main():
    args = sys.argv[1:]
    units = []
    if args and args[0] == "--units-from":
        d = json.load(open(args[1]))
        seen = set()
        for r in d["results"]:
            if r["status"] == "COMPILE_ERROR":
                f = r["file"].replace(chr(92), "/")
                if f not in seen:
                    seen.add(f)
                    units.append(f)
    else:
        units = args
    cfg = verify.load_config()
    total = 0
    for u in units:
        ok, errs, log = compile_errors(u, cfg)
        if ok:
            continue
        print(f"== {u}: {len(errs)} error(s)")
        if not errs:
            print(log[-600:])
        for f, line, src, msg in errs[:25]:
            print(f"  {f}:{line}: {src[:110]}\n      {msg[:200]}")
        total += len(errs)
    print("errors:", total)


if __name__ == "__main__":
    main()
