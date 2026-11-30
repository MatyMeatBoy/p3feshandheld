"""Give every canonical name a header prototype in each header that had one for its legacy spelling.

For each name N deleted from the registry whose declaration was in header F at REF (the tip the tree was merged
with), find the canonical name C registered at the same address. If F does not declare C now:
  - F is in include/Event/Fcl (pure renames only) and N is still declared there: N is respelled C in place;
  - N is still declared in F (a unit still spells it): C's declaration is added after N's;
  - N's line is gone: N's declaration, spelled C, is put back at its old place.
Every header it touches must then verify (the includers are re-verified by the caller).

usage: python tools/namefold/hdrfix.py REF [--dry]
"""
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import name_dupes as D  # noqa: E402
import greedy as G  # noqa: E402

ref = sys.argv[1]
dry = "--dry" in sys.argv
NL = G.NL

gone = {}
for rel in D.REGISTRY:
    text = subprocess.run(["git", "show", ref + ":" + rel], cwd=REPO, capture_output=True).stdout.decode("latin-1")
    for line in text.splitlines():
        p = D.parse_entry(line)
        if p:
            gone.setdefault(p[0], p[1])
table = D.by_address(D.read_registry(REPO))
legacy = {n: a for n, a in gone.items() if a in table and n not in table[a]}
canon = {n: sorted(table[a])[0] for n, a in legacy.items()}
spelled = D.count_uses(set(legacy), REPO, roots=("src",))


def signature(text, name):
    """A parameter-name-free spelling of a declaration, to tell a harmless repeat from a different type."""
    flat = " ".join(text.split())
    m = re.match(r"(.*?)" + re.escape(name) + r"\s*\((.*)\)\s*;", flat)
    if not m:
        return flat
    params = []
    for part in m.group(2).split(","):
        part = part.strip()
        part = re.sub(r"\s*[A-Za-z_]\w*$", "", part) if re.search(r"[\w\*\]]\s+\**\s*[A-Za-z_]\w*$", part) else part
        params.append(re.sub(r"\s*\*\s*", "*", part).replace("const ", "").strip())
    ret = re.sub(r"\s*\*\s*", "*", m.group(1).replace("extern", "")).strip()
    return ret + "(" + ",".join(params) + ")"


def declared_elsewhere_differently(c, new_decl, own):
    """True when another header declares C with a different parameter/return signature than NEW_DECL."""
    want = signature(new_decl, c)
    for h, text in others.items():
        if h == own or c not in text:
            continue
        lines = text.split(NL)
        span = find_decl(lines, c)
        if span and signature(NL.join(lines[j - 1] for j in sorted(span)), c) != want:
            return True
    return False


def find_decl(lines, name):
    for i, ln in enumerate(lines, 1):
        if re.search(G.WORD % re.escape(name), ln):
            span = G.decl_span(lines, i, name)
            if span:
                return span
    return None


others = {h.relative_to(REPO).as_posix(): G.read(h) for h in (REPO / "include").rglob("*.h")}
added = []
for h in sorted((REPO / "include").rglob("*.h")):
    rel = h.relative_to(REPO).as_posix()
    old = subprocess.run(["git", "show", ref + ":" + rel], cwd=REPO, capture_output=True)
    if old.returncode:
        continue
    old_lines = old.stdout.decode("latin-1").split(NL)
    text = G.read(h)
    cur = text.split(NL)
    for i, ln in enumerate(old_lines, 1):
        for n, c in canon.items():
            if n not in ln or not re.search(G.WORD % re.escape(n), ln):
                continue
            span = G.decl_span(old_lines, i, n)
            if not span or min(span) != i:
                continue
            if find_decl(cur, c):
                continue
            decl = NL.join(old_lines[j - 1] for j in sorted(span))
            new_decl = re.sub(G.WORD % re.escape(n), c, decl)
            if declared_elsewhere_differently(c, new_decl, rel):
                print("skip (another header declares", c, "with another type)", rel)
                continue
            here = find_decl(cur, n)
            still = spelled[n]["code"] + spelled[n]["comment"]
            if here and rel.startswith("include/Event/Fcl/") and not still:
                first = min(here)
                cur[first - 1:max(here)] = new_decl.split(NL)
                how = "respelled"
            elif here:
                cur[max(here):max(here)] = new_decl.split(NL)
                how = "added after the legacy line"
            else:
                anchor = old_lines[i - 2] if i >= 2 else None
                idx = None
                if anchor is not None and anchor.strip():
                    for j, cl in enumerate(cur):
                        if cl == anchor:
                            idx = j + 1
                            break
                if idx is None:
                    idx = len(cur)
                    while idx > 0 and not cur[idx - 1].strip():
                        idx -= 1
                cur[idx:idx] = new_decl.split(NL)
                how = "put back"
            others[rel] = NL.join(cur)
            added.append((rel, n, c, how))
            print(how, rel, ":", n, "->", c)
    if not dry and NL.join(cur) != text:
        G.write(h, NL.join(cur))
print(len(added), "declaration(s) touched")
