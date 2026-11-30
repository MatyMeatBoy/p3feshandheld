"""Per-function arm tooling for the giant y_stparts FUN_0043ca30: run from the repo root with P3_SRC=src/Yajima/y_stparts.c (default). See docs/notes/y-stparts-member-screen-recoveries-1.md."""
from pathlib import Path
import concurrent.futures as cf, os, itertools, subprocess, sys, tempfile, re
sys.path.insert(0, 'tools')
import lever_lib as L
p=Path(os.environ.get('P3_SRC','src/Yajima/y_stparts.c')).resolve()
base,nl=L.read_source(p)
def _inline_parts(text):
    # unity roots (fclFacility.c) #include their part files as "../src/...": inline them so a marker in a part file is found and the scratch compile does not need the relative path
    def rep(m):
        f=Path('include')/m.group(1)
        return f.read_bytes().decode('latin-1').replace('\r\n','\n')
    return re.sub(r'^#include "(\.\./src/[^"]+\.c)"\s*$',rep,text,flags=re.M)
base=_inline_parts(base)
env=L.Env.get()
objdir=Path('build').resolve()/'batch_obj'
objdir.mkdir(exist_ok=True)
marker_map={m['name']:m['addr'] for m in L.verify.scan_markers(p)}
_ctr=itertools.count()

def compile_in_build(text):
    # This TU's quoted includes all resolve through -Iinclude. Keep experiments
    # out of src/ so symnames and Ninja never see transient input files.
    import toolchain
    scratch=objdir/f'.permute_lever_{os.getpid()}_{next(_ctr)}.c'
    obj=scratch.with_suffix('.o')
    scratch.write_bytes(text.encode('latin-1'))
    try:
        cmd=toolchain.compile_command(scratch,env.cfg,obj,unit=p)
        proc=subprocess.run(cmd,cwd=Path('.').resolve(),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        return (L.ObjectFile(obj) if proc.returncode==0 and obj.is_file() else None,proc.stdout)
    finally:
        scratch.unlink(missing_ok=True)
        obj.unlink(missing_ok=True)

def replace(a,f,h, code=base):
    old=f'// FUN_{a.upper()} NONMATCHING\nINCLUDE_ASM("Graphics/Model/mdlEffect", {f});'
    assert code.count(old)==1, f
    return code.replace(old,h,1)

def sweep(a,f,variants, top=12, log='probe', diff=True, jobs=5):
    addr=int(a,16); w=env.window(addr)
    def one(item):
        k,v=item
        obj,err=compile_in_build(v)
        if obj is None: return (k,None,L._first_error(err),None)
        return (k,L.score_symbol(env,obj,f,addr,w,marker_map),None,obj)
    with cf.ThreadPoolExecutor(max_workers=jobs) as pool:
        results=list(pool.map(one,variants.items()))
    results.sort(key=lambda x: (1,1000000,1000000) if x[1] is None else (0,x[1]['nd'],x[1]['edits']))
    if results[0][1] is None: print('ALL ERRORS: ',results[0][2]); return results
    for k,sc,err,obj in results[:top]:
        print(k,sc if sc else err)
    k,sc,err,obj=results[0]
    Path(f'build/batch_{log}_best.c').write_bytes(variants[k].encode('latin-1'))
    if diff:
        b,rels=obj.function(f); r=L.retail_stream(env,addr,w,len(b)); print('Reloc symbols:',[v['target'] for v in rels] if rels and 'target' in rels[0] else rels)
        pairs=L.align(L.decode(r,addr), L.decode(b), {v['offset']//4 for v in rels})[0]
        for tag,i1,i2,j1,j2 in pairs:
            if tag=='reloc': continue
            win=max(i2-i1,j2-j1)
            for z in range(win):
                i=(i1+z)*4; j=(j1+z)*4
                print(f'{i:4x} {L.decode(r[i:i+4],addr+i)[0] if i<(i2*4) else "":38} {(b[j:j+4].hex() + " " + L.decode(b[j:j+4])[0]) if j<(j2*4) else ""}')
    return results
