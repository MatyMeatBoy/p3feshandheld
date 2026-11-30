"""Per-arm edit tracking for a big switch function that cannot be diffed as a whole yet (FUN_0022fa80 is the user).
usage: python tools/arm_edits.py FILE FUNC --starts i0,i1,... [--names n0,n1,...] [--show ARM|a:b] [--limit N] [--noregs] [--nosp]
  --starts  retail instruction indices where each arm begins (jump-table targets minus the function address, divided by 4)
  --noregs  mask register names, --nosp  mask stack offsets (compare the structure before the register allocation settles)
Runs tools/fnalign.py --dump, aligns retail/object with difflib on instruction strings (relocation immediates masked),
prints the edits per retail case range, optionally the first N differing hunks inside one arm or an index range."""
import difflib
import json
import re
import subprocess
import sys

FILE = sys.argv[1]
FUNC = sys.argv[2]
args = sys.argv[3:]
starts = []
names_arg = None
show = None
limit = 40
noregs = False
nosp = False
i = 0
while i < len(args):
    a = args[i]
    if a == '--show':
        show = args[i + 1]; i += 1
    elif a == '--limit':
        limit = int(args[i + 1]); i += 1
    elif a == '--starts':
        starts = [int(x) for x in args[i + 1].split(',')]; i += 1
    elif a == '--names':
        names_arg = args[i + 1].split(','); i += 1
    elif a == '--noregs':
        noregs = True
    elif a == '--nosp':
        nosp = True
    i += 1

r = subprocess.run([sys.executable, 'tools/fnalign.py', FILE, FUNC, '--dump', 'build/_dump_arm.json', '--quiet'],
                   capture_output=True, text=True)
if 'error' in (r.stdout + r.stderr).lower() and 'Error:' in (r.stdout + r.stderr):
    print((r.stdout + r.stderr)[-3000:])
    sys.exit(1)
d = json.load(open('build/_dump_arm.json'))
ret, obj = d['retail'], d['object']


def mask(seq):
    out = []
    for k, x in enumerate(seq):
        nxt = seq[k + 1] if k + 1 < len(seq) else ''
        m = re.match(r'lui \$(\w+), 0x[0-9A-Fa-f]+$', x)
        if m and not nxt.startswith('mtc1'):
            x = 'lui $%s, K' % m.group(1)
        elif re.match(r'addiu \$(\w+), \$(\w+), -?0x[0-9A-Fa-f]+$', x) and k > 0 and seq[k - 1].startswith('lui') and not seq[k - 1].startswith('lui $v0, 0x4') and True:
            if re.match(r'lui \$\w+, 0x(0|69|7B|7C)$', seq[k - 1]):
                x = re.sub(r', -?0x[0-9A-Fa-f]+$', ', K', x)
        x = re.sub(r'(-?0x[0-9A-Fa-f]+)\(\$gp\)', 'K($gp)', x)
        x = re.sub(r'\.\+\d+', '.+N', x)
        if nosp:
            x = re.sub(r'-?0x[0-9A-Fa-f]+\(\$sp\)', 'S($sp)', x)
            x = re.sub(r'\$sp, -?0x[0-9A-Fa-f]+', '$sp, S', x)
        if noregs:
            x = re.sub(r'\$(s\d|t\d|v\d|a\d|f\d+)', 'R', x)
        out.append(x)
    return out


mr, mo = mask(ret), mask(obj)
sm = difflib.SequenceMatcher(None, mr, mo, autojunk=False)
ops = sm.get_opcodes()
bounds = [0] + starts + [len(ret)]
names = ['prologue'] + (names_arg or ['arm%d' % k for k in range(len(starts))])
cnt = [0] * len(names)
for tag, i1, i2, j1, j2 in ops:
    if tag == 'equal':
        continue
    n = max(i2 - i1, j2 - j1)
    # attribute to the arm of i1
    arm = 0
    for k in range(len(names)):
        if bounds[k] <= i1 < bounds[k + 1] or (k == len(names) - 1 and i1 >= bounds[k]):
            arm = k
    cnt[arm] += n
print('retail %d object %d  total edits %d' % (len(ret), len(obj), sum(cnt)))
for k, nm in enumerate(names):
    print('  %-9s size %4d edits %4d' % (nm, bounds[k + 1] - bounds[k], cnt[k]))
if show:
    if ':' in show:
        a, b = [int(x) for x in show.split(':')]
    else:
        k = names.index(show) if show in names else int(show) + 1
        a, b = bounds[k], bounds[k + 1]
    shown = 0
    for tag, i1, i2, j1, j2 in ops:
        if tag == 'equal' or i2 <= a or i1 >= b:
            continue
        print('%s retail[%d:%d] object[%d:%d]' % (tag, i1, i2, j1, j2))
        for x in ret[i1:i2][:8]:
            print('   R', x)
        for x in obj[j1:j2][:8]:
            print('   O', x)
        shown += 1
        if shown >= limit:
            break
