"""Compile every game unit of the port tree and classify the symbols nothing defines.

Usage: python symbols.py <decomp> [--clang C] [--nm N] [--json out.json]

The undefined set is the port's to-do list: what the platform layer, the renderer, the
audio backend and the decomp itself still have to provide. Categories:
  data      retail data reached by address (D_/DAT_/gp...), served from the mapped ELF image
  asm       game functions still INCLUDE_ASM-only in the decomp (need C)
  rw        RenderWare API (replaced by librw)
  cri       CRI ADX/Sofdec middleware (replaced by host audio/video)
  sce       PS2 SDK and kernel (replaced by the platform layer)
  libc      C runtime (host libc)
  game      other game symbols (named functions/data not yet in C)
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from census import REPLACED, SYSROOT, units  # noqa: E402

PORT = Path(__file__).resolve().parent.parent
LIBC = set("""memcpy memmove memset memcmp strlen strcpy strncpy strcat strcmp strncmp strchr strrchr strstr
sprintf snprintf vsprintf vsnprintf printf sscanf atoi atof strtol strtoul qsort malloc free calloc realloc abs labs
sinf cosf tanf atanf atan2f sqrtf powf expf logf fabsf floorf ceilf fmodf acosf asinf sin cos sqrt pow atan2 fabs floor
ceil fmod exp log ldexp frexp modf copysign copysignf rand srand toupper tolower isdigit isspace isalpha
strcasecmp __aeabi_memcpy __aeabi_memset __aeabi_memclr __aeabi_memcpy4 __aeabi_memclr4 __aeabi_memset4 __aeabi_memmove
__aeabi_idiv __aeabi_uidiv __aeabi_idivmod __aeabi_uidivmod __aeabi_ldivmod __aeabi_uldivmod __aeabi_d2f __aeabi_f2d
__aeabi_l2f __aeabi_ul2f __aeabi_f2lz __aeabi_f2ulz __aeabi_llsl __aeabi_llsr __aeabi_lasr __aeabi_lmul __aeabi_memmove4
__aeabi_memcpy8 __aeabi_memclr8 __aeabi_memset8 __aeabi_memmove8 __aeabi_d2iz __aeabi_d2uiz __aeabi_i2d __aeabi_ui2d
__aeabi_l2d __aeabi_ul2d __aeabi_d2lz __aeabi_d2ulz __aeabi_dadd __aeabi_dsub __aeabi_dmul __aeabi_ddiv __aeabi_dcmplt
__aeabi_dcmpgt __aeabi_dcmpeq __aeabi_dcmple __aeabi_dcmpge __aeabi_dcmpun""".split())


def classify(name, asm_names):
    if re.match(r"^(D_|DAT_|gp0x|PTR_|s__|lbl_|jtbl_|D9_|D_PCR)", name):
        return "data"
    if name in asm_names:
        return "asm"
    if re.match(r"^(Rw|Rp|Rt|_rw|rw|_rp|_rt|Rx|RwEngine|RpSkin|RpHAnim|RpMatFX|RpUV)", name):
        return "rw"
    if re.match(r"^(ADX|adx|SFD|sfd|mw|MW|cvFs|CRI|cri|Sj|sj|DTX|dtx|LSC|lsc|PS2PSJ|ps2psj|SJ|ahx|AHX)", name):
        return "cri"
    if re.match(r"^(sce|_sce|Sif|sif|Cd|cd|Pad|pad|DI|EI|FlushCache|iFlushCache|Create|Start|Delete|Wakeup|Sleep|Signal|Wait|Poll|"
                r"Add|Enable|Disable|iSignal|iWakeup|GetThread|ChangeThread|RotateThread|SetAlarm|ReleaseAlarm|"
                r"ExitThread|Get|Set|i[A-Z]|_[A-Z])", name):
        return "sce"
    if name in LIBC or name.startswith("__"):
        return "libc"
    if re.match(r"^(FUN|func)_[0-9a-fA-F]{8}", name):
        return "asm"
    return "game"


def load_addresses(decomp):
    """name -> retail address from symbol_addrs, symbols_recovered, source markers and aliases."""
    addr = {}
    for fname in ("symbol_addrs.txt", "symbols_recovered.txt"):
        for line in (decomp / "config" / fname).read_text(encoding="utf-8").splitlines():
            m = re.match(r"\s*(\w+)\s*=\s*0x([0-9a-fA-F]+)\s*;", line)
            if m:
                addr.setdefault(m.group(1), int(m.group(2), 16))
    # `// FUN_xxxxxxxx` marker directly above a named definition.
    for f in (decomp / "src").rglob("*.c"):
        text = f.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"^//\s*(?:FUN|func)_([0-9a-fA-F]{8})\b[^\n]*\n(?:[^\n]*\n){0,1}?[^\n(]*?\b(\w+)\s*\(", text, re.M):
            addr.setdefault(m.group(2), int(m.group(1), 16))
    for line in (decomp / "config/symbol_aliases.txt").read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*(\w+)\s*=\s*(\w+)", line)
        if m and m.group(2) in addr:
            addr.setdefault(m.group(1), addr[m.group(2)])
    return addr


def asm_only(decomp):
    """Function names whose body is still only INCLUDE_ASM (no C draft compiled for the port)."""
    names = set()
    for f in (decomp / "src").rglob("*.c"):
        for m in re.finditer(r'INCLUDE_ASM\(\s*"[^"]*"\s*,\s*(\w+)\s*\)', f.read_text(encoding="utf-8", errors="replace")):
            names.add(m.group(1))
    return names


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("decomp", type=Path)
    ap.add_argument("--clang", default="G:/Otros ordenadores/Mi PC/P4GA36-TRASLADO/P4GA36-TRASLADO/Laboratorio/LLVM/bin/clang.exe")
    ap.add_argument("--nm", default="C:/Program Files/LLVM/bin/llvm-nm.exe")
    ap.add_argument("--json", type=Path)
    args = ap.parse_args()
    tree = args.decomp / "build/port"
    objdir = args.decomp / "build/port-obj"
    objdir.mkdir(parents=True, exist_ok=True)

    def build(f):
        obj = objdir / (f.relative_to(tree).as_posix().replace("/", "__") + ".o")
        r = subprocess.run([args.clang, "--target=arm-linux-gnueabihf", "-mcpu=cortex-a7", "-mfpu=neon-vfpv4",
                            "-mfloat-abi=hard", "-fno-builtin", "-std=gnu17", "-O1", "-w", f"--sysroot={SYSROOT}",
                            "-Wno-error=implicit-function-declaration", "-Wno-error=int-conversion",
                            "-Wno-error=incompatible-pointer-types", "-Wno-error=return-mismatch",
                            "-include", str(PORT / "include/p3port_pre.h"), "-DNON_MATCHING", "-DP3_PORT",
                            "-I", str(PORT / "include"), "-I", str(tree / "include"), "-I", str(tree),
                            "-c", str(f), "-o", str(obj)], capture_output=True, text=True, errors="replace")
        if r.returncode:
            print(f"skip {f.relative_to(tree)}: {r.stderr.strip().splitlines()[0][:160] if r.stderr.strip() else ''}")
            obj.unlink(missing_ok=True)
            return None
        return obj

    with ThreadPoolExecutor(16) as pool:
        objs = [o for o in pool.map(build, units(tree / "src")) if o]
    defined, undefined, refs = set(), set(), {}
    for obj in objs:
        out = subprocess.run([args.nm, "--defined-only", "-g", "-U", str(obj)], capture_output=True, text=True).stdout
        out_u = subprocess.run([args.nm, "--undefined-only", str(obj)], capture_output=True, text=True).stdout
        for line in out.splitlines():
            parts = line.split()
            if parts:
                defined.add(parts[-1])
        for line in out_u.splitlines():
            parts = line.split()
            if parts:
                undefined.add(parts[-1])
                refs.setdefault(parts[-1], set()).add(obj.stem)
    missing = sorted(undefined - defined)
    # Resolve by retail address: FUN_/func_ names, aliases and recovered symbols that name an
    # address some compiled C function already defines.
    addr_of = load_addresses(args.decomp)
    by_addr = {}
    for name in defined:
        if name in addr_of:
            by_addr.setdefault(addr_of[name], name)
    aliases = {}
    for name in missing:
        a = addr_of.get(name)
        if a is None:
            m = re.match(r"^(?:FUN|func|LAB)_([0-9a-fA-F]{8})$", name)
            a = int(m.group(1), 16) if m else None
        if a is not None and a in by_addr:
            aliases[name] = by_addr[a]
    missing = [n for n in missing if n not in aliases]
    print(f"aliases_by_address={len(aliases)}")
    (args.decomp / "build/port-aliases.txt").write_text("".join(f"{k}={v}\n" for k, v in sorted(aliases.items())))
    asm_names = asm_only(args.decomp)
    cats = {}
    for name in missing:
        cats.setdefault(classify(name, asm_names), []).append(name)
    print(f"objects={len(objs)} defined={len(defined)} missing={len(missing)}")
    for cat, names in sorted(cats.items(), key=lambda kv: -len(kv[1])):
        print(f"{cat:5s} {len(names):5d}  e.g. {', '.join(names[:6])}")
    if args.json:
        args.json.write_text(json.dumps({c: {n: sorted(refs[n]) for n in v} for c, v in cats.items()}, indent=1))


if __name__ == "__main__":
    main()
