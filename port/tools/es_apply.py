"""Wrap the Spanish executable's changed constants in the decomp's C with P3_ES(retail, spanish).

Usage: python es_apply.py <decomp> SLUS_216.21 SLUS_216.21.es [--write]

For each changed instruction that only changes an immediate (lui of a float's upper half,
addiu/ori/li of an integer), find the function's C body and the literal with the retail value.
A pair is applied only when the number of matching literals in the body equals the number of
changed instructions for that (retail, spanish) pair, so nothing ambiguous is touched.
Everything else is printed for manual porting.
"""
import argparse
from pathlib import Path
import re
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from es_diff import CODE_RANGES, BASE, FILE_OFF, functions, owner  # noqa: E402

import capstone  # noqa: E402


def imm_change(old, new):
    """(kind, retail, spanish) for an immediate-only change, else None."""
    if old.mnemonic == "lui" and new.mnemonic == "lui" and old.op_str.split(",")[0] == new.op_str.split(",")[0]:
        f = lambda i: struct.unpack("<f", struct.pack("<I", (int(i.op_str.split(",")[1], 0) & 0xFFFF) << 16))[0]
        return ("float", f(old), f(new))
    imm_ops = ("addiu", "ori", "li", "addi", "slti", "sltiu", "andi")
    if old.mnemonic in imm_ops and new.mnemonic in imm_ops:
        ro = [x.strip() for x in old.op_str.split(",")]
        rn = [x.strip() for x in new.op_str.split(",")]
        if ro[0] == rn[0]:
            return ("int", int(ro[-1], 0), int(rn[-1], 0))
    return None


def float_literals(v):
    s = repr(float(v))
    if s.endswith(".0"):
        n = s[:-2]
        forms = [n + ".0f", n + ".0F", n + ".f", s + "f", f"(f32){n}", f"(float){n}", f"(f32) {n}"]
    else:
        forms = [s + "f"]
    return sorted(set(forms), key=len, reverse=True)


def int_literals(v):
    return [f"0x{v:x}", f"0x{v:X}", str(v)]


def find_body(src_root, name):
    pat = re.compile(r"^[^\n;{}]*\b" + re.escape(name) + r"\s*\([^;{]*\)\s*\{", re.M)
    for f in sorted(src_root.rglob("*.c")):
        text = f.read_text(encoding="utf-8", errors="surrogateescape")
        m = pat.search(text)
        if m:
            depth, i = 0, m.end() - 1
            while i < len(text):
                if text[i] == "{":
                    depth += 1
                elif text[i] == "}":
                    depth -= 1
                    if depth == 0:
                        return f, m.end(), i
                i += 1
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("decomp", type=Path)
    ap.add_argument("usa", type=Path)
    ap.add_argument("es", type=Path)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    a, b = args.usa.read_bytes(), args.es.read_bytes()
    addrs, starts = functions(args.decomp, a)
    md = capstone.Cs(capstone.CS_ARCH_MIPS, capstone.CS_MODE_MIPS32 + capstone.CS_MODE_LITTLE_ENDIAN)
    per_func = {}
    for lo, hi in CODE_RANGES:
        for addr in range(lo, hi, 4):
            o = FILE_OFF + addr - BASE
            if a[o:o + 4] != b[o:o + 4]:
                io = next(md.disasm(a[o:o + 4], addr), None)
                inew = next(md.disasm(b[o:o + 4], addr), None)
                ch = imm_change(io, inew) if io and inew else None
                per_func.setdefault(owner(addrs, starts, addr), []).append(
                    (addr, ch, f"{io.mnemonic} {io.op_str}" if io else "?", f"{inew.mnemonic} {inew.op_str}" if inew else "?"))

    from symbols import load_addresses
    addr_of = load_addresses(args.decomp)
    names_at = {}
    for n, ad in addr_of.items():
        names_at.setdefault(ad, []).append(n)
    applied, manual = 0, []
    edits = {}
    for func, rows in per_func.items():
        candidates = [func] + [n for n in names_at.get(addr_of.get(func, -1), []) if n != func]
        body = None
        for cand in candidates:
            body = find_body(args.decomp / "src", cand)
            if body:
                func = cand
                break
        pairs = {}
        for addr, ch, o, n in rows:
            if ch:
                pairs.setdefault(ch, []).append(addr)
            else:
                manual.append((func, addr, o, n))
        if not body:
            for ch, ad in pairs.items():
                manual.extend((func, x, f"{ch[0]} {ch[1]}", f"{ch[2]} (no C body)") for x in ad)
            continue
        f, start, end = body
        text = edits.get(f) or f.read_text(encoding="utf-8", errors="surrogateescape")
        # body offsets may shift after earlier edits in the same file: re-find
        body = find_body_in_text(text, func)
        start, end = body
        segment = text[start:end]
        for (kind, old, new), ad in pairs.items():
            if old == new:
                continue
            forms = float_literals(old) if kind == "float" else int_literals(old)
            rx = re.compile(r"(?<![\w.])(" + "|".join(re.escape(x) for x in forms) + r")(?![\w.])")
            hits = [m for m in rx.finditer(segment) if "P3_ES(" not in segment[max(0, m.start() - 6):m.start()]]
            done = sum(segment.count(f"P3_ES({x}, ") for x in forms)
            if done == len(ad) and not hits:
                applied += len(ad)
                continue
            if len(hits) + done == len(ad) and hits:
                rep = (lambda m: f"P3_ES({m.group(1)}, {new!r}f)") if kind == "float" else (lambda m: f"P3_ES({m.group(1)}, " + (f"0x{new:x}" if m.group(1).lower().startswith("0x") else str(new)) + ")")
                segment = rx.sub(lambda m: m.group(0) if "P3_ES(" in segment[max(0, m.start() - 6):m.start()] else rep(m), segment)
                applied += len(ad)
            else:
                manual.extend((func, x, f"{kind} {old}", f"{new} (C literals found: {len(hits)}, expected {len(ad)})") for x in ad)
        text = text[:start] + segment + text[end:]
        if '#include "p3_lang.h"' not in text:
            text = '#include "p3_lang.h"\n' + text
        edits[f] = text
    if args.write:
        for f, text in edits.items():
            f.write_text(text, encoding="utf-8", errors="surrogateescape")
    print(f"applied={applied} manual={len(manual)} files={len(edits)}")
    for row in manual:
        print("manual", row[0], f"0x{row[1]:08x}", row[2], "->", row[3])


def find_body_in_text(text, name):
    pat = re.compile(r"^[^\n;{}]*\b" + re.escape(name) + r"\s*\([^;{]*\)\s*\{", re.M)
    m = pat.search(text)
    depth, i = 0, m.end() - 1
    while i < len(text):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return m.end(), i
        i += 1


if __name__ == "__main__":
    main()
