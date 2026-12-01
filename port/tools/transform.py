"""Mirror src/ and include/ into a port tree with mechanical, semantics-preserving rewrites.

The decomp stays byte-matching for MWCC; the port compiles the mirror with clang.
Rules:
- `#pragma push/pop` (MWCC) become `#pragma pack(push/pop)`.
- Inline EE/VU0 assembly becomes C on include/ps2_vu0.h (tools/asm2c.py).
- `(...)` prototypes (MWCC old-style "any arguments") become `()` (unprototyped in C17).
"""
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from asm2c import translate  # noqa: E402

RULES = [
    (re.compile(r"\(\s*\.\.\.\s*\)"), "()"),
    # MWCC `#pragma push/pop` saves all options; clang needs the pack stack named.
    (re.compile(r"^([ \t]*)#pragma push[ \t]*$", re.M), r"\g<1>#pragma pack(push)"),
    (re.compile(r"^([ \t]*)#pragma pop[ \t]*$", re.M), r"\g<1>#pragma pack(pop)"),
]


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
            text = f.read_text(encoding="utf-8", errors="surrogateescape")
            for pattern, repl in RULES:
                text, n = pattern.subn(repl, text)
                count += n
            text, n, errs = translate(text, f.relative_to(root).as_posix())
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
