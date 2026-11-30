"""extractfn.py FUN_XXXXXXXX OUT.c: copy the marker line and the function definition of one NONMATCHING function out of its source file
(searches src/**.c) so it can be edited and scored with probefn.py.  A function written as `#ifdef NON_MATCHING ... #else INCLUDE_ASM #endif`
is copied through its #endif."""
import sys, re, glob
name, out = sys.argv[1], sys.argv[2]
for f in glob.glob('src/**/*.c', recursive=True):
    t = open(f, encoding='latin-1', newline='').read().replace('\r\n', '\n')
    m = re.search(r'^// FUN_%s NONMATCHING\n' % name[4:].upper(), t, re.M)
    if not m:
        continue
    if t[m.end():].startswith('#ifdef NON_MATCHING'):
        j = t.index('\n#endif\n', m.end()) + 8
    else:
        j = t.index('\n}\n', m.end()) + 3
    open(out, 'w', encoding='latin-1').write(t[m.start():j])
    print(f, m.start(), j)
    break
