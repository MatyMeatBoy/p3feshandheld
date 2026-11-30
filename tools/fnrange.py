"""Per-function ranges of a source file: marker -> (name, signature, body text)."""
import re
from pathlib import Path

MARK = re.compile(r"^[ \t]*//[ \t]*FUN_([0-9A-Fa-f]{8})\b([^\n]*)", re.M)


def strip_noise(text):
    """Same length text with comments and the insides of strings/chars blanked (newlines kept)."""
    out = []
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        two = text[i:i + 2]
        if two == "/*":
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append("".join(ch if ch == "\n" else " " for ch in text[i:j]))
            i = j
        elif two == "//":
            j = text.find("\n", i)
            j = n if j < 0 else j
            out.append(" " * (j - i))
            i = j
        elif c in "\"'":
            q = c
            j = i + 1
            while j < n and text[j] != q:
                if text[j] == chr(92):
                    j += 1
                if j < n and text[j] == "\n":
                    break
                j += 1
            j = min(j + 1, n)
            out.append(q + " " * (j - i - 2) + q if j - i >= 2 else text[i:j])
            i = j
        else:
            out.append(c)
            i += 1
    return "".join(out)


def functions(path):
    """{addr(int): dict(name, start, end, sig, body, tag, line)} for the markers of PATH."""
    raw = Path(path).read_bytes().decode("latin-1").replace("\r\n", "\n")
    clean = strip_noise(raw)
    res = {}
    for m in MARK.finditer(raw):
        addr = int(m.group(1), 16)
        pos = m.end()
        # find the opening brace of the definition: first `{` before the next `;` at paren depth 0
        depth = 0
        j = pos
        brace = None
        while j < len(clean):
            ch = clean[j]
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            elif ch == ";" and depth == 0:
                break
            elif ch == "{" and depth == 0:
                brace = j
                break
            j += 1
        if brace is None:
            continue
        d = 0
        k = brace
        while k < len(clean):
            if clean[k] == "{":
                d += 1
            elif clean[k] == "}":
                d -= 1
                if d == 0:
                    break
            k += 1
        sig_text = raw[pos:brace]
        sigm = re.search(r"([A-Za-z_]\w*)\s*\([^;{]*\)\s*$", re.sub(r"\s+", " ", clean[pos:brace]).strip())
        name = sigm.group(1) if sigm else None
        res[addr] = dict(name=name, start=pos, end=k + 1, sig=re.sub(r"\s+", " ", sig_text).strip(), body=raw[brace:k + 1],
                         tag=m.group(2).strip(), line=raw.count("\n", 0, m.start()) + 1, rawbody=raw[brace:k + 1])
    return res
