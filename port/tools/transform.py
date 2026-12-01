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
    # Only names of functions: `extern code DAT_...;` is a real function-pointer variable.
    (re.compile(r"^extern\s+code\s+((?!DAT_|D_|PTR_|gp|[a-z]Gp)\w+)\s*;", re.M), r"extern int \g<1>();"),
    # Ghidra's `u64 param_N` is one EE register; on ARM a u64 takes two argument registers.
    # The drafts pass 32-bit values through them, so keep one register per parameter.
    (re.compile(r"\bu64(\s+param_\d+)"), r"u32\g<1>"),
]
STRUCT_TAG = re.compile(r"\bstruct\s+([A-Za-z_]\w*)")
NONMATCHING = re.compile(r"^//\s*(?:FUN|func)_([0-9a-fA-F]{8})\b[^\n]*\bNONMATCHING\b[^\n]*\n", re.M)
KEEP_C = set()  # functions whose unverified C the port still uses (none yet)


def drop_unverified(text):
    """Turn every NONMATCHING definition into a declaration: retail bytes are the reference, so
    the interpreter runs them (and the Spanish executable's own code when it is loaded) until
    the C is verified. Returns (text, count)."""
    out, pos, count = [], 0, 0
    for m in NONMATCHING.finditer(text):
        if m.start() < pos:
            continue
        # The definition: first `name(...)` header after the marker that is followed by `{`.
        sub = text[m.end():]
        hm = re.match(r"((?:[ \t]*(?:#pragma[^\n]*|//[^\n]*)?\n)*)([^;{}#]*?\b(\w+)\s*\([^;{}]*\)\s*)\{", sub, re.S)
        if not hm or hm.group(3) in KEEP_C or hm.group(3) in ("if", "while", "for", "switch"):
            continue
        start = m.end() + hm.start(2)
        brace = m.end() + hm.end() - 1
        depth, i = 0, brace
        while i < len(text):
            c = text[i]
            if c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0:
                    break
            elif c in "\"'":
                q, i = c, i + 1
                while i < len(text) and text[i] != q:
                    i += 2 if text[i] == "\\" else 1
            elif text.startswith("//", i):
                i = text.find("\n", i)
                continue
            elif text.startswith("/*", i):
                i = text.find("*/", i) + 1
            i += 1
        header = re.sub(r"^\s*static\s+", "", text[start:brace].strip())
        header = re.sub(r"\b(inline|__inline)\b\s*", "", header)
        out.append(text[pos:start])
        out.append(header + ";\n")
        pos = i + 1
        count += 1
    out.append(text[pos:])
    return "".join(out), count

asm_errors = []
dropped = [0]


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
                text, n = drop_unverified(text)
                dropped[0] += n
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
    print(f"asm_untranslated={len(asm_errors)} unverified_to_interpreter={dropped[0]}")
