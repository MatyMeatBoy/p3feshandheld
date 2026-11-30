"""gen_deferred_doc.py [--new-only] [TITLE]: render build/proto_deferred.json (written by tools/auto_unify.py) as a playbook section on stdout.

--new-only skips the addresses listed in build/deferred_documented.json."""
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
d = json.load(open(REPO / 'build' / 'proto_deferred.json'))
if '--new-only' in sys.argv:
    sys.argv.remove('--new-only')
    done = set(json.load(open(REPO / 'build' / 'deferred_documented.json')))
    d = {k: v for k, v in d.items() if k not in done}
title = sys.argv[1] if len(sys.argv) > 1 else 'Deferred prototype unification (auto driver)'


def short_err(e):
    # keep: the source line and the compiler message
    parts = [p.strip() for p in e.split('|') if p.strip() and not set(p.strip()) <= set('-^ ')]
    parts = [p for p in parts if 'mwccps2.exe' not in p and 'Error:' != p.strip()]
    s = ' '.join(parts)
    s = re.sub(r'\s+', ' ', s)
    s = s.replace('Error:', '').strip()
    return s[:150]


rows_status, rows_compile, rows_other = [], [], []
for addr, v in sorted(d.items()):
    det = v['detail']
    name = v['name']
    defn = v['definition'] or {}
    where = f"{defn.get('file', '?')}"
    if v['reason'] in ('no-header', 'rename-definition', 'no-proto', 'edit-failed', 'fcl'):
        rows_other.append(f"- `{addr}` `{name}` ({v['units']} TUs): {v['reason']}: {str(det)[:140]}")
        continue
    st = [x for x in det if x['kind'] == 'status']
    nd = [x for x in det if x['kind'] == 'nd']
    cp = [x for x in det if x['kind'] == 'compile']
    if st or nd:
        parts = []
        for x in st[:3]:
            parts.append(f"`{x['name']}` ({x['file'].replace('src/', '')}) {x['old']} -> {x['new']}"
                         + (f"; {x['diff']}" if x.get('diff') else ''))
        for x in nd[:2]:
            parts.append(f"`{x['name']}` nd {x['old']} -> {x['new']}")
        rows_status.append(f"- `{addr}` `{name}` ({v['units']} TUs): " + ' | '.join(parts))
    else:
        errs = '; '.join(f"{x['file'].replace('src/', '')}: {short_err(x['error'])}" for x in cp[:2])
        rows_compile.append(f"- `{addr}` `{name}` ({v['units']} TUs, {len(cp)} unit(s) fail): {errs}")

print(f"## {title}\n")
print("Generated from `build/proto_deferred.json` by the unification driver: each entry is a function whose\n"
      "definition prototype could not be shared without moving a MATCH (instruction evidence) or without the\n"
      "callers' variables/fields being retyped (the compile error is the evidence). Landed functions are not\n"
      "listed.\n")
print("### A MATCH depends on the local declaration\n")
print('\n'.join(rows_status) or '(none)')
print("\n### Callers pass handles/values of the wrong type (compile error with the real prototype)\n")
print('\n'.join(rows_compile) or '(none)')
print("\n### Not attempted\n")
print('\n'.join(rows_other) or '(none)')
