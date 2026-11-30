"""Print the argument setup before every `jal TARGET` inside a function.

    python build/argsetup.py TARGET FUNC [--back N]

TARGET is the retail label (`scrSetIntReturnVal`, `func_002c0e30`, ...) and FUNC is
the enclosing function's label (`func_002c8310`) or its address in hex.  For every
call the preceding N instructions are printed, so a call site can be typed from
retail's a0-a3 / f12 setup without reading the listing by hand.
"""
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ASM = [REPO / 'asm/code1.s', REPO / 'asm/code2.s']
LINE = re.compile(r'/\*\s*([0-9A-Fa-f]+)\s+([0-9A-Fa-f]{8})\s+([0-9A-Fa-f]{8})\s*\*/\s*(\S+)(.*)$')
LABEL = re.compile(r'^(?:glabel|endlabel|nonmatching)\s+(\S+)')


def load():
    insns, labels, cur = [], {}, None
    for path in ASM:
        if not path.exists():
            continue
        for line in path.read_text(encoding='latin-1', errors='replace').split('\n'):
            m = LABEL.match(line.strip())
            if m:
                cur = m.group(1).rstrip(',')
                labels.setdefault(cur, len(insns))
                continue
            m = LINE.search(line)
            if m:
                insns.append((int(m.group(1), 16), m.group(4), m.group(5).strip(), cur))
    return insns, labels


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    target, func = argv[0], argv[1]
    back = int(argv[argv.index('--back') + 1]) if '--back' in argv else 8
    insns, labels = load()
    if re.fullmatch(r'(?:0x)?[0-9A-Fa-f]{6,8}', func):
        start = int(func, 16)
    else:
        if func not in labels:
            sys.exit(f'label {func} not found')
        start = insns[labels[func]][0]
    idx = next(i for i, ins in enumerate(insns) if ins[0] == start)
    end = len(insns)
    for name, i in labels.items():
        if i > idx and insns[i][0] > start:
            end = i
            break
    hits = [i for i in range(idx, end) if insns[i][1] == 'jal' and target.lower() in insns[i][2].lower()]
    print(f'{func} @ {start:08x} .. {insns[end-1][0]:08x}: {len(hits)} call(s) to {target}')
    for h in hits:
        print(f'  call at {insns[h][0]:08x}')
        for k in range(max(idx, h - back), h + 1):
            a, mn, ops, _ = insns[k]
            print(f'    {a:08x}  {mn:10s} {ops}')


if __name__ == '__main__':
    main(sys.argv[1:])
