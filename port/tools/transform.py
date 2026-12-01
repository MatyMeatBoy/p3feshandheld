"""Mirror src/ and include/ into a port tree with mechanical, semantics-preserving rewrites.

The decomp stays byte-matching for MWCC; the port compiles the mirror with clang.
Rules:
- port_patches.PATCHES: exact source fixes for C that MWCC accepts and clang rejects.
- `#pragma push/pop` (MWCC) become `#pragma pack(push/pop)`.
- `(...)` prototypes (MWCC old-style "any arguments") become `()` (unprototyped in C17).
- Every struct tag a .c file names is declared at file scope first (prototype-scope tags).
- Inline EE/VU0 assembly becomes C on include/ps2_vu0.h (tools/asm2c.py).
"""
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from asm2c import translate  # noqa: E402
from port_patches import PATCHES  # noqa: E402

RULES = [
    (re.compile(r"\(\s*\.\.\.\s*\)"), "()"),
    # MWCC `#pragma push/pop` saves all options; clang needs the pack stack named.
    (re.compile(r"^([ \t]*)#pragma push[ \t]*$", re.M), r"\g<1>#pragma pack(push)"),
    (re.compile(r"^([ \t]*)#pragma pop[ \t]*$", re.M), r"\g<1>#pragma pack(pop)"),
    # Ghidra drafts declare callees as `extern code f;` and call `((code)f)(...)`: MWCC links the
    # symbol as the function, C would load the variable. Declare a function instead.
    (re.compile(r"^extern\s+code\s+(\w+)\s*;", re.M), r"extern int \g<1>();"),
    # Ghidra's `u64 param_N` is one EE register; on ARM a u64 takes two argument registers.
    # The drafts pass 32-bit values through them, so keep one register per parameter.
    (re.compile(r"\bu64(\s+param_\d+)"), r"u32\g<1>"),
]
STRUCT_TAG = re.compile(r"\bstruct\s+([A-Za-z_]\w*)")

asm_errors = []


def transform(root, out):
    count = 0
    for sub in ("src", "include"):
        for f in (root / sub).rglob("*"):
            if not f.is_file():
                continue
            dest = out / sub / f.relative_to(root / sub)
            dest.parent.mkdir(parents=True, exist_ok=True)
            if f.suffix not in (".c", ".h"):
                shutil.copyfile(f, dest)
                continue
            text = f.read_text(encoding="utf-8", errors="surrogateescape").replace("\r\n", "\n")
            rel = f.relative_to(root).as_posix()
            for path, old, new in PATCHES:
                if path == rel:
                    if old not in text:
                        raise SystemExit(f"port patch no longer applies: {path}: {old[:60]!r}")
                    count += text.count(old)
                    text = text.replace(old, new)
            for pattern, repl in RULES:
                text, n = pattern.subn(repl, text)
                count += n
            if f.suffix == ".c":
                tags = sorted(set(STRUCT_TAG.findall(text)))
                if tags:
                    text = "".join(f"struct {t};" for t in tags) + "\n" + text
            text, n, errs = translate(text, rel)
            count += n
            asm_errors.extend(errs)
            if not dest.exists() or dest.read_text(encoding="utf-8", errors="surrogateescape") != text:
                dest.write_text(text, encoding="utf-8", errors="surrogateescape")
    return count


if __name__ == "__main__":
    root = Path(sys.argv[1]).resolve()
    out = Path(sys.argv[2]).resolve()
    print(f"rewrites={transform(root, out)}")
    for e in asm_errors:
        print("asm:", e)
    print(f"asm_untranslated={len(asm_errors)}")
