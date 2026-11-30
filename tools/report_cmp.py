"""report_cmp.py NEW.json [BASE.json]: list every function whose status or nd differs between two tools/verify.py reports.

    python tools/report_cmp.py build/full.json build/baseline_full.json

Prints COMPILE_ERROR units (with the first error) and one line per difference; `differences: 0` is the goal. A NONMATCHING -> MATCH
line is an improvement, a MATCH -> anything line is a regression. Functions that exist in only one report are ignored, and so
are SKIPPED rows (a unit whose compiler was not configured where that report was made says nothing about the function);
`skipped (not compared): N` counts them.
"""
import json
import sys
from pathlib import Path

new_path = sys.argv[1]
base_path = sys.argv[2] if len(sys.argv) > 2 else str(Path(__file__).resolve().parents[1] / 'build' / 'baseline_full.json')


def key(x):
    return (x['addr'], str(x.get('source') or x['file']).replace(chr(92), '/'))


new = json.load(open(new_path))['results']
base = {}
for x in json.load(open(base_path))['results']:
    if isinstance(x.get('addr'), str):
        base[key(x)] = x
bad = 0
skipped = 0
for x in new:
    if x['status'] == 'COMPILE_ERROR':
        print('COMPILE_ERROR', x['file'])
        print(str(x.get('detail'))[:700])
        bad += 1
        break
    b = base.get(key(x))
    if x['status'] == 'SKIPPED' or (b and b['status'] == 'SKIPPED'):
        skipped += 1
        continue
    if b and (b['status'] != x['status'] or b.get('normalized_diff') != x.get('normalized_diff')):
        print(x['addr'], x['name'], b['status'], b.get('normalized_diff'), '->', x['status'], x.get('normalized_diff'))
        bad += 1
if skipped:
    print('skipped (not compared):', skipped)
print('differences:', bad)
