#!/usr/bin/env python3
"""Drop a unit's own duplicate prototypes/typedefs in place (tools/protos.py handles the parts).

    python tools/unit_protos.py UNIT PART [PART ...]

Edits the text by deleting the item ranges it rejects, so everything between the items
(includes at the end of the unit, banners, pragma blocks) stays where it is.
"""
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import protos  # noqa: E402


def main():
    unit = Path(sys.argv[1])
    parts = [Path(p) for p in sys.argv[2:]]
    texts = {p: p.read_bytes().decode("latin-1") for p in [unit] + parts}
    defs = {}
    for p, t in texts.items():
        for _s, _e, item, kind in protos.top_level_items(t):
            if kind != "block":
                continue
            sig = protos.definition_signature(item)
            if sig:
                defs.setdefault(sig[0], (p, sig[1]))
    print(f"definitions: {len(defs)}")

    t = texts[unit]
    drops, kept, in_block = [], set(), False
    for start, end, item, kind in protos.top_level_items(t):
        if protos.MARK in item:
            in_block = True
            continue
        if kind != "stmt":
            continue
        name = protos.prototype_name(item)
        keys = protos.typedef_keys(item)
        if name and name in defs and not in_block:
            drops.append((start, end))
            continue
        if keys and keys & kept:
            drops.append((start, end))
            continue
        kept |= keys
        if name or keys:
            in_block = False
    if drops:
        out, last = [], 0
        for start, end in sorted(drops):
            out.append(t[last:start])
            last = end
        out.append(t[last:])
        t = "".join(out)
        unit.write_bytes(t.encode("latin-1"))
    print(f"{unit.name}: dropped {len(drops)} statement(s)")


if __name__ == "__main__":
    main()
