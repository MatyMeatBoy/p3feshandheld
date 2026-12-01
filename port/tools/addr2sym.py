"""Map ARM addresses of the linked port to symbols: python addr2sym.py build/p3fes.map 0x... [...]"""
import bisect
import re
import sys

syms = []
for line in open(sys.argv[1]).read().splitlines():
    p = line.split()
    if len(p) >= 5 and re.fullmatch(r"[0-9a-f]{8}", p[0]) and p[-1].isidentifier():
        syms.append((int(p[0], 16), p[-1]))
syms.sort()
keys = [s[0] for s in syms]
for x in sys.argv[2:]:
    a = int(x, 16)
    i = bisect.bisect_right(keys, a) - 1
    print(f"{a:08x} {syms[i][1]}+0x{a - syms[i][0]:x}")
