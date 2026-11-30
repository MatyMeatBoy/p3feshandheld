"""Register substitutions (retail -> ours) over the aligned instructions of the last tools/arm_edits.py run.
usage: python tools/reg_pairs.py [TOP_N] [RETAIL_LO RETAIL_HI]"""
import json, re, difflib, collections, sys
d = json.load(open('build/_dump_arm.json'))
ret, obj = d['retail'], d['object']
def norm(x):
    x = re.sub(r'\$(s\d|t\d|v\d|a\d|f\d+|fp)\b', 'R', x)
    x = re.sub(r'-?0x[0-9A-Fa-f]+\(\$sp\)', 'S($sp)', x)
    x = re.sub(r'\$sp, -?0x[0-9A-Fa-f]+', '$sp, S', x)
    x = re.sub(r'\.\+\d+', '.+N', x)
    x = re.sub(r'(-?0x[0-9A-Fa-f]+)\(\$gp\)', 'K($gp)', x)
    x = re.sub(r'(-?0x[0-9A-Fa-f]+)\(\$v0\)', 'K($v0)', x)
    x = re.sub(r'lui \$(\w+), 0x(0|69|7B|7C)$', 'lui $\1, K', x)
    x = re.sub(r'addiu \$(\w+), \$(\w+), -?0x[0-9A-Fa-f]+$', lambda m: m.group(0) if m.group(2) == 'zero' or m.group(2) == 'sp' else 'addiu R, R, K', x)
    return x
mr, mo = [norm(x) for x in ret], [norm(x) for x in obj]
sm = difflib.SequenceMatcher(None, mr, mo, autojunk=False)
cnt = collections.Counter()
regre = re.compile(r'\$(?:s\d|t\d|v\d|a\d|f\d+|fp)\b')
lo = int(sys.argv[2]) if len(sys.argv) > 2 else 0
hi = int(sys.argv[3]) if len(sys.argv) > 3 else 10**9
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag != 'equal' or i1 < lo or i1 >= hi:
        continue
    for k in range(i2 - i1):
        a, b = ret[i1 + k], obj[j1 + k]
        ra, rb = regre.findall(a), regre.findall(b)
        if len(ra) == len(rb):
            for x, y in zip(ra, rb):
                if x != y:
                    cnt[(x, y)] += 1
tot = sum(cnt.values())
print('register mismatches (retail -> ours):', tot)
for (x, y), n in cnt.most_common(int(sys.argv[1]) if len(sys.argv) > 1 else 25):
    print('  %s -> %s : %d' % (x, y, n))
