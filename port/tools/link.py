"""Link the ARMv7 port executable from the census objects (build/port-obj) and the runtime.

Usage: python link.py <decomp> [--out build/p3fes]

Generates in build/port-link/:
  symbols.ld  absolute symbols: retail data by name or address (D_/DAT_/gp-relative), and every
              C-defined data object that has a retail address (the game's data lives in the
              mapped retail image, so C definitions are redirected there)
  aliases     FUN_/func_ names resolved to the C function at the same retail address
  fntable.c   retail entry address -> ARM function, for the entry trampolines
  stubs.c     everything still missing, logged on first use (the port's to-do list)
"""
import argparse
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from census import SYSROOT  # noqa: E402
from symbols import load_addresses  # noqa: E402

PORT = Path(__file__).resolve().parent.parent
GP = 0x007D2CF0
CLANG = "G:/Otros ordenadores/Mi PC/P4GA36-TRASLADO/P4GA36-TRASLADO/Laboratorio/LLVM/bin/clang.exe"
NM = "C:/Program Files/LLVM/bin/llvm-nm.exe"
DYNA = Path("D:/01Claude/Dynabrothers1+2")
SDL_INCLUDE = DYNA / "build/r36s/sdl2/include"
SDL_LIB = DYNA / "local/goodluckos/a33/usr/lib/libSDL2-2.0.so.0.3200.10"
ARM = ["--target=arm-linux-gnueabihf", "-mcpu=cortex-a7", "-mfpu=neon-vfpv4", "-mfloat-abi=hard", "-marm",
       f"--sysroot={SYSROOT}"]


def nm(objs, types="TDBRCV"):
    defined, undefined = {}, set()
    for obj in objs:
        out = subprocess.run([NM, str(obj)], capture_output=True, text=True).stdout
        for line in out.splitlines():
            parts = line.split()
            if len(parts) == 3 and parts[1] in types:
                defined.setdefault(parts[2], parts[1])
            elif len(parts) == 2 and parts[0] == "U":
                undefined.add(parts[1])
    return defined, undefined


def address_in_name(name):
    m = re.match(r"^(?:[A-Za-z]*Gp|gp0x)(ffff[0-9a-fA-F]{4})$", name)
    if m:
        off = int(m.group(1), 16) - 0x100000000
        return GP + off
    if name.startswith("PTR_"):
        hexes = re.findall(r"_([0-9a-fA-F]{8})(?=_|$)", name)
        return int(hexes[-1], 16) if hexes else None
    m = re.match(r"^(?:D|DAT|lbl|LAB|FUN|func|jtbl)_([0-9a-fA-F]{8})(?:_\w+)?$", name)
    return int(m.group(1), 16) if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("decomp", type=Path)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    out = args.out or args.decomp / "build/p3fes"
    work = args.decomp / "build/port-link"
    work.mkdir(parents=True, exist_ok=True)
    objs = sorted((args.decomp / "build/port-obj").glob("*.o"))

    # Runtime objects.
    runtime = []
    for src in sorted(list((PORT / "runtime").glob("*.c")) + list((PORT / "runtime").glob("*.S"))):
        obj = work / (src.stem + ".rt.o")
        subprocess.run([CLANG, *ARM, "-O2", "-std=gnu17", "-Wall", "-D_FILE_OFFSET_BITS=64", "-I", str(SDL_INCLUDE), "-c", str(src), "-o", str(obj)], check=True)
        runtime.append(obj)
    # Port-only game code (Spanish movie subtitles, ...), built against the game's headers.
    tree = args.decomp / "build/port"
    for src in sorted((PORT / "game").glob("*.c")):
        obj = work / (src.stem + ".game.o")
        subprocess.run([CLANG, *ARM, "-O2", "-std=gnu17", "-w", "-fno-builtin", "-DP3_PORT", "-DNON_MATCHING",
                        "-include", str(PORT / "include/p3port_pre.h"), "-I", str(PORT / "include"),
                        "-I", str(tree / "include"), "-c", str(src), "-o", str(obj)], check=True)
        runtime.append(obj)

    defined, undefined = nm(objs + runtime)
    libc = set()
    for lib in ("libc.a", "libm.a", "libpthread.a"):
        libc |= set(nm([Path(SYSROOT) / "usr/lib/arm-linux-gnueabihf" / lib], "TDBRCVWiSG")[0])
    libc |= {"__clear_cache", "__aeabi_unwind_cpp_pr0"}
    sdl = subprocess.run([NM, "-D", "--defined-only", str(SDL_LIB)], capture_output=True, text=True).stdout
    libc |= {line.split()[-1] for line in sdl.splitlines() if line.split()}
    addr_of = load_addresses(args.decomp)
    missing = sorted(n for n in undefined if n not in defined and n not in libc and not n.startswith("__aeabi"))

    by_addr = {}
    for name, kind in defined.items():
        if kind == "T" and name in addr_of:
            by_addr.setdefault(addr_of[name], name)

    lines, aliases, stubs_fn, stubs_data = [], [], [], []
    for name in missing:
        a = addr_of.get(name, address_in_name(name))
        if a is not None and a in by_addr:
            aliases.append((name, by_addr[a]))
        elif a is not None and (a >= 0x5A2000 or re.match(r"^(D_|DAT_|PTR_|gp0x|[a-z]*Gp)", name)
                                or not re.match(r"^(FUN|func|LAB)_", name) and not name[0].isupper() and a > 0x5A2000):
            lines.append(f"{name} = 0x{a:08x};")
        elif a is not None and a >= 0x77F710 and a < 0x781000:
            stubs_fn.append(name)
        elif name.startswith(("D_", "DAT_", "g", "s", "k", "u", "b", "c", "i")) and a is None and not name.startswith(("sce", "sif")):
            stubs_data.append(name)
        else:
            stubs_fn.append(name)

    # C-defined data with a retail address: point the symbol at the retail copy.
    redirected = 0
    for name, kind in defined.items():
        if kind in "DBRC" and name in addr_of and addr_of[name] >= 0x5A2000:
            lines.append(f"{name} = 0x{addr_of[name]:08x};")
            redirected += 1
    for alias, target in aliases:
        lines.append(f"{alias} = {target};")
    (work / "symbols.ld").write_text("\n".join(lines) + "\n")

    fn = [(addr_of[n], n) for n, k in defined.items() if k == "T" and n in addr_of and addr_of[n] < 0x5A2000]
    with (work / "fntable.c").open("w") as f:
        f.write('#include "p3_runtime.h"\n')
        for _, n in fn:
            f.write(f"extern void {n}(void);\n")
        f.write("const struct p3_fn_entry p3_fntable[] = {\n")
        for a, n in sorted(fn):
            f.write(f"    {{0x{a:08x}u, {n}}},\n")
        f.write("};\nconst unsigned p3_fntable_count = sizeof p3_fntable / sizeof p3_fntable[0];\n")

    # Functions with a retail address run in the interpreter (runtime/mips.c) through an entry
    # thunk; the rest log their first calls.
    interp = [(n, addr_of.get(n, address_in_name(n))) for n in stubs_fn]
    interp = [(n, a) for n, a in interp if a is not None and 0x100000 <= a < 0x5A2000]
    interp_names = {n for n, _ in interp}
    with (work / "interp_stubs.S").open("w") as f:
        f.write("    .syntax unified\n    .arm\n    .text\n")
        for n, a in interp:
            f.write(f"    .global {n}\n    .type {n}, %function\n{n}:\n"
                    f"    movw ip, #0x{a & 0xFFFF:x}\n    movt ip, #0x{a >> 16:x}\n    b p3_interp_entry\n")
    with (work / "stubs.c").open("w") as f:
        f.write('#include "p3_runtime.h"\n')
        for n in stubs_fn:
            if n not in interp_names:
                f.write(f"unsigned long {n}(void) {{ static unsigned c; p3_stub_hit(\"{n}\", &c); return 0; }}\n")
        for n in stubs_data:
            f.write(f"__attribute__((aligned(16))) unsigned char {n}[4096];\n")

    extra = []
    for src in ("fntable.c", "stubs.c", "interp_stubs.S"):
        obj = work / (src + ".o")
        subprocess.run([CLANG, *ARM, "-O1", "-w", "-fno-builtin", "-I", str(PORT / "runtime"), "-c", str(work / src), "-o", str(obj)],
                       check=True)
        extra.append(obj)
    r = subprocess.run([CLANG, *ARM, "-fuse-ld=lld", "-pthread", "-no-pie", "-Wl,--image-base=0x48000000", "-Wl,--allow-shlib-undefined",
                        f"--gcc-install-dir={Path(SYSROOT) / 'usr/lib/gcc/arm-linux-gnueabihf/10'}", "-static-libgcc",
                        "-Wl,--allow-multiple-definition", f"-Wl,-Map={out}.map", "-o", str(out), *map(str, runtime + objs + extra), str(SDL_LIB),
                        str(work / "symbols.ld"), "-lm", "-lpthread"], capture_output=True, text=True)
    print(f"aliases={len(aliases)} absolute={len(lines) - len(aliases) - redirected} redirected_data={redirected} "
          f"trampolines={len(fn)} interpreted={len(interp)} stub_functions={len(stubs_fn) - len(interp)} "
          f"stub_data={len(stubs_data)}")
    if r.returncode:
        print(r.stderr[-3000:])
        raise SystemExit(1)
    print(f"linked {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
