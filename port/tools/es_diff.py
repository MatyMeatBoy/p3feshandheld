"""Report how the Spanish (TraduSquare v1.1b) executable differs from retail USA in code.

Usage: python es_diff.py <decomp> SLUS_216.21 SLUS_216.21.es [--md out.md]

Data differences (strings, tables) come for free: the port maps the chosen language's ELF
image. Code differences must be reproduced in C behind the language switch, so this lists
every changed instruction grouped by the function that owns it, plus the code the patch
adds in its own segment (.custom_data at 0x9acc80).
"""
import argparse
import bisect
from pathlib import Path
import re
import struct

import capstone

BASE, FILE_OFF = 0x100000, 0x80
CODE_RANGES = ((0x100000, 0x5A2000), (0x77F710, 0x781000))  # code1, code2 (splat yaml + 0x100000)


def functions(decomp, elf=None):
    """Sorted function starts and their names. Besides the symbol files and the source markers,
    every `jal` target in the retail code is a start, so a change is never attributed to the
    function before an unnamed one."""
    starts = {}
    for fname in ("symbol_addrs.txt", "symbols_recovered.txt"):
        for line in (decomp / "config" / fname).read_text(encoding="utf-8").splitlines():
            m = re.match(r"\s*(\w+)\s*=\s*0x([0-9a-fA-F]+)\s*;.*type:func", line)
            if m:
                starts.setdefault(int(m.group(2), 16), m.group(1))
    for f in (decomp / "src").rglob("*.c"):
        for m in re.finditer(r"^//\s*(?:FUN|func)_([0-9a-fA-F]{8})\b", f.read_text(encoding="utf-8", errors="replace"), re.M):
            a = int(m.group(1), 16)
            starts.setdefault(a, f"FUN_{a:08x}")
    if elf is not None:
        for lo, hi in CODE_RANGES:
            for addr in range(lo, hi, 4):
                w = struct.unpack_from("<I", elf, FILE_OFF + addr - BASE)[0]
                if w >> 26 == 3:  # jal
                    t = (addr & 0xF0000000) | ((w & 0x03FFFFFF) << 2)
                    if lo <= t < hi:
                        starts.setdefault(t, f"sub_{t:08x}")
    addrs = sorted(starts)
    return addrs, starts


def owner(addrs, starts, a):
    i = bisect.bisect_right(addrs, a) - 1
    return starts[addrs[i]] if i >= 0 else "?"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("decomp", type=Path)
    ap.add_argument("usa", type=Path)
    ap.add_argument("es", type=Path)
    ap.add_argument("--md", type=Path)
    args = ap.parse_args()
    a, b = args.usa.read_bytes(), args.es.read_bytes()
    addrs, starts = functions(args.decomp, a)
    md = capstone.Cs(capstone.CS_ARCH_MIPS, capstone.CS_MODE_MIPS32 + capstone.CS_MODE_LITTLE_ENDIAN)

    def dis(data, addr):
        insns = list(md.disasm(data, addr))
        return f"{insns[0].mnemonic} {insns[0].op_str}" if insns else f".word 0x{struct.unpack('<I', data)[0]:08x}"

    changed = {}
    for lo, hi in CODE_RANGES:
        for addr in range(lo, hi, 4):
            o = FILE_OFF + addr - BASE
            if a[o:o + 4] != b[o:o + 4]:
                changed.setdefault(owner(addrs, starts, addr), []).append(
                    (addr, dis(a[o:o + 4], addr), dis(b[o:o + 4], addr)))
    lines = [f"# Spanish executable: code changes\n",
             f"{sum(len(v) for v in changed.values())} instructions in {len(changed)} functions.\n"]
    for func, rows in sorted(changed.items(), key=lambda kv: kv[1][0][0]):
        lines.append(f"\n## {func} (0x{rows[0][0]:08x})\n")
        for addr, old, new in rows:
            lines.append(f"- `0x{addr:08x}` `{old}` → `{new}`")
    # The added segment: second program header of the Spanish ELF.
    phoff = struct.unpack_from("<I", b, 0x1C)[0]
    _, off, va, _, fs, _, _, _ = struct.unpack_from("<8I", b, phoff + 32)
    lines.append(f"\n## Added segment 0x{va:08x}, {fs} bytes\n\n```")
    for insn in md.disasm(b[off:off + fs], va):
        lines.append(f"{insn.address:08x}  {insn.mnemonic:8s} {insn.op_str}")
    lines.append("```")
    text = "\n".join(lines) + "\n"
    if args.md:
        args.md.write_text(text, encoding="utf-8")
    print(lines[1].strip())


if __name__ == "__main__":
    main()
