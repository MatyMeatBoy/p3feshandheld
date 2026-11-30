#!/usr/bin/env python3
"""Instruction-aligned edit script of one function against retail.

fndiff.py compares word N of the object with word N of retail. That is the right
report for "how far is this from matching" but the wrong one when a candidate is
one instruction short or long: every later word differs and the real edit is
buried under shifted rows. This tool aligns the two instruction streams
(difflib, branch targets made instruction-relative, jump and relocated operands
ignored) and prints the edit script: which retail instructions are missing,
which extra ones the object has, and which really differ. A difference that is
only a relocated immediate is reported as `reloc-only` and is not an edit.

Rank candidates by `edit instructions`, not by fndiff's word count: a function
whose edit count exceeds its instruction count has the right code in the wrong
places; an `sq`/`sd`/`lq` row now decodes (rabbitizer R5900), so prologues are
compared instead of hidden behind `??`.

Usage:
  python tools/fnalign.py src/Event/Fcl/fclShopMisc.c FUN_00401170
  python tools/fnalign.py FILE FUNC --candidate body.c   # splice a definition, do not write FILE
  python tools/fnalign.py FILE FUNC --quiet              # summary line only
  python tools/fnalign.py FILE FUNC --levenshtein        # + minimal edit distance (needs rapidfuzz)
  python tools/fnalign.py FILE FUNC --dump out.json      # both decoded streams
  python tools/fnalign.py FILE FUNC --addr 00401170      # override the marker address

--candidate FILE holds the complete replacement definition (header through
closing brace). The tracked source is never written; the scratch copy is built
beside it as .permute_lever_*.c and removed.
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lever_lib as L  # noqa: E402


def compile_function(source, function, candidate_text, env):
    """-> (body, relocations) for FUNCTION, compiling SOURCE (candidate spliced in if given)."""
    with tempfile.TemporaryDirectory(prefix="p3fnalign_") as td:
        if candidate_text is None:
            obj, log = L.verify.compile_object(L.SU.unit_of(Path(source).resolve()), env.cfg, td)
        else:
            site = L.find_function(source, function)
            obj, log = L.compile_text(site.path, site.splice(candidate_text), env.cfg, td)  # a part compiles via its unit
        if obj is None:
            L.die(log.strip() or "compiler produced no object")
        try:
            return obj.function(function)
        except KeyError:
            L.die(f"symbol not present in object: {function}")


def levenshtein(retail, candidate, relocated):
    """Minimal insert/delete/replace count; linker-owned operands compare without immediates."""
    from rapidfuzz.distance import Levenshtein

    def owned(text):
        m = text.partition(" ")[0]
        return m in ("lui", "jal") or "($gp)" in text or "$gp," in text

    return Levenshtein.distance(
        [L.strip_immediates(t) if owned(t) else t for t in retail],
        [L.strip_immediates(t) if (i in relocated or owned(t)) else t for i, t in enumerate(candidate)])


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file")
    ap.add_argument("function")
    ap.add_argument("--addr", help="retail address (hex); default: from the // FUN_ marker")
    ap.add_argument("--candidate", help="file with a replacement definition to splice in")
    ap.add_argument("--quiet", action="store_true", help="print only the summary")
    ap.add_argument("--levenshtein", action="store_true")
    ap.add_argument("--dump", help="write both decoded streams as JSON")
    args = ap.parse_args()

    env = L.Env.get()
    source = Path(args.file).resolve()
    if args.addr:
        addr = int(args.addr, 16)
    else:
        addr = L.find_function(source, args.function).addr
    candidate = None
    if args.candidate:
        candidate = Path(args.candidate).read_bytes().decode("latin-1").replace("\r\n", "\n").rstrip("\n")
    window = env.window(addr)
    body, rels = compile_function(source, args.function, candidate, env)
    retail_bytes = L.trim_zero_tail(env.retail.bytes_at(addr, window), len(body))
    retail_text, object_text = L.decode(retail_bytes, addr), L.decode(body, 0)
    relocated = {r["offset"] // 4 for r in rels}
    script, edits, reloc_only = L.align(retail_text, object_text, relocated)

    print(f"{args.function} @ {addr:#010x}  retail {len(retail_text)} instrs  object {len(object_text)} instrs")
    if not args.quiet:
        for tag, i1, i2, j1, j2 in script:
            print(f"{'reloc-only' if tag == 'reloc' else tag:<10} retail[{i1}:{i2}] object[{j1}:{j2}]")
            for t in retail_text[i1:i2]:
                print(f"   retail  {t}")
            for t in object_text[j1:j2]:
                print(f"   object  {t}")
    print(f"\nedit instructions: {edits}" + (f" (plus {reloc_only} reloc-only)" if reloc_only else ""))
    if args.levenshtein:
        print(f"levenshtein: {levenshtein(retail_text, object_text, relocated)}")
    if args.dump:
        Path(args.dump).write_text(json.dumps(
            {"retail": retail_text, "object": object_text, "relocated": sorted(relocated)}))


if __name__ == "__main__":
    main()
