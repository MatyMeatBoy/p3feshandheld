#!/usr/bin/env python3
"""Splice candidate function bodies into the real unit, score each one, restore the file.

    python tools/inplace.py UNIT SRC MARK FUNC ADDR CAND.c [CAND.c ...]

UNIT   the translation unit to compile (src/uttmx.c for a unity member such as src/h_cutin.c, else the file itself)
SRC    the file that holds the function (its original bytes are restored afterwards, line endings included)
MARK   the `// FUN_XXXXXXXX` marker name of the function (tools/fn_splice.py put MARK semantics)
FUNC   the symbol name, ADDR the retail address (hex, no 0x)

Prints `edit instructions: N` per candidate (tools/fnalign.py).  Use it when a scratch copy cannot be compiled alone:
unity members, units whose neighbours the candidate calls, files with mixed line endings.  Never leaves the tree
modified; do not run it while a full `tools/verify.py` is in progress.
"""
import re
import subprocess
import sys


def main():
    if len(sys.argv) < 7:
        sys.exit(__doc__)
    unit, src, mark, func, addr = sys.argv[1:6]
    cands = sys.argv[6:]
    orig = open(src, 'rb').read()
    try:
        for cand in cands:
            open(src, 'wb').write(orig)
            r = subprocess.run([sys.executable, 'tools/fn_splice.py', 'put', src, mark, cand], capture_output=True, text=True)
            if r.returncode:
                print(cand, 'splice failed', (r.stdout + r.stderr)[-200:])
                continue
            r = subprocess.run([sys.executable, 'tools/fnalign.py', unit, func, '--addr', addr, '--quiet'],
                               capture_output=True, text=True)
            out = r.stdout + r.stderr
            m = re.search(r'edit instructions: (\d+)', out)
            print(cand, '->', m.group(0) if m else 'ERR ' + out[-300:])
    finally:
        open(src, 'wb').write(orig)


if __name__ == '__main__':
    main()
