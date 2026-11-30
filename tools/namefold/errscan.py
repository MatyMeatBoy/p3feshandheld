"""Compile units and parse mwcc errors into structured form.

usage: tools/namefold/errscan.py [--json out] src/a.c src/b.c ...      (or --failing build/fam.json)
"""
import json
import re
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
import verify as V  # noqa: E402

BLOCK = re.compile(r"### [^\n]*Compiler:\n((?:#(?!##)[^\n]*\n?)+)")


def parse(log):
    errors = []
    for m in BLOCK.finditer(log):
        lines = m.group(1).split("\n")
        where = None
        src_line = None
        msg = []
        number = None
        in_msg = False
        for ln in lines:
            t = ln[1:] if ln.startswith("#") else ln
            s = t.strip()
            if s.startswith("In:"):
                where = s[3:].strip()
            elif s.startswith("File:"):
                where = where or s[5:].strip()
            elif s.startswith("From:"):
                pass
            elif re.match(r"^\d+:", s) and not in_msg:
                number = int(s.split(":", 1)[0])
                src_line = s.split(":", 1)[1].strip()
            elif s.startswith("Error:"):
                in_msg = True
            elif in_msg and s:
                msg.append(s)
        errors.append({"where": (where or "").replace(chr(92), "/"), "line": number, "src": src_line, "msg": " ".join(msg)})
    return errors


def compile_log(name, cfg):
    cpath = (REPO / name).resolve()
    with tempfile.TemporaryDirectory() as td:
        ok, log = V.TC.compile_unit(cpath, cfg, Path(td) / "x.o", cwd=REPO)
    return ok, log


def main(argv):
    out = None
    units = []
    it = iter(argv)
    for a in it:
        if a == "--json":
            out = next(it)
        elif a == "--failing":
            d = json.load(open(next(it)))
            units = sorted({r["file"].replace(chr(92), "/") for r in d["results"] if r["status"] == "COMPILE_ERROR"})
        else:
            units.append(a)
    cfg = V.load_config()
    V.TC.reset_tables()
    V.TC.compiler_table()
    V.TC.flag_table()
    result = {}
    for u in units:
        ok, log = compile_log(u, cfg)
        result[u] = {"ok": ok, "errors": [] if ok else parse(log), "log": "" if ok else log}
        n = len(result[u]["errors"])
        print(u, "OK" if ok else "%d error(s)" % n)
    if out:
        json.dump(result, open(out, "w"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
