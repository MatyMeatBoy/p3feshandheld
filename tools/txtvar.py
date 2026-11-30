"""Score text variants of a file (pragma on/off, declaration changes) without editing it.

    python tools/txtvar.py UNIT SRC FUNC ADDR OLD NEW [OLD NEW ...] [-- OLD NEW ...]

Each group of OLD/NEW pairs (separated by `--`) is applied to SRC (the token NL stands for a newline), the function is
scored with tools/fnalign.py on UNIT, then SRC is restored.  Environment CAND=cand.c MARK=FUN_XXXXXXXX splices that
candidate over MARK first (so variants of a candidate can be scored in the real unit).
"""
import sys, subprocess, re, os

unit, src, func, addr = sys.argv[1:5]
args = sys.argv[5:]
variants = []
cur = []
for a in args:
    if a == '--':
        variants.append(cur)
        cur = []
    else:
        cur.append(a)
variants.append(cur)
orig = open(src, 'rb').read()
try:
    if os.environ.get('CAND'):
        subprocess.run([sys.executable, 'tools/fn_splice.py', 'put', src, os.environ['MARK'], os.environ['CAND']],
                       capture_output=True)
    text = open(src, 'rb').read().decode('latin-1')
    crlf = '\r\n' in text
    t0 = text.replace('\r\n', '\n')
    for v in variants:
        t = t0
        for k in range(0, len(v), 2):
            old = v[k].replace('NL', '\n')
            new = v[k + 1].replace('NL', '\n')
            assert old in t, old
            t = t.replace(old, new, 1)
        open(src, 'wb').write((t.replace('\n', '\r\n') if crlf else t).encode('latin-1'))
        r = subprocess.run([sys.executable, 'tools/fnalign.py', unit, func, '--addr', addr, '--quiet'],
                           capture_output=True, text=True)
        m = re.search(r'edit instructions: (\d+)', r.stdout + r.stderr)
        print(v[:2], '->', m.group(0) if m else ('ERR ' + (r.stdout + r.stderr)[-300:]))
finally:
    open(src, 'wb').write(orig)
