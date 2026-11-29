"""Restructure 29-Nov-2026: compare two rs_scen_dump.py outputs cell by cell, scenario by scenario, on the sheets of the
ORIGINAL model (new sheets ignored). Text cells on the engine sheet whose wording was changed on purpose (A1, A2) are listed
separately. Exit code 1 if any numeric value differs by more than 1e-9.
Usage: python3 -I rs_compare.py <before.json> <after.json> [sheet,sheet,... to skip]"""
import json, sys
a, b = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
skip = set(sys.argv[3].split(',')) if len(sys.argv) > 3 else set()
bad = 0
for nm in a:
    ca, cb = a[nm]['cells'], b[nm]['cells']
    n_num = n_txt = 0; diffs = []; txt = []
    for k, va in ca.items():
        if k.split('!')[0] in skip: continue
        vb = cb.get(k)
        if isinstance(va, (int, float)) and not isinstance(va, bool):
            n_num += 1
            if not isinstance(vb, (int, float)) or abs(va - vb) > 1e-9: diffs.append((k, va, vb))
        else:
            n_txt += 1
            if va != vb: txt.append(k)
    bad += len(diffs)
    print(f'{nm}: {n_num} numeric cells compared, {len(diffs)} differ (max |diff| '
          f'{max([abs(x[1] - x[2]) for x in diffs if isinstance(x[2], (int, float))] or [0]):.2e}); {n_txt} text cells, changed: {txt[:12]}')
    for d in diffs[:15]: print('   ', d)
sys.exit(1 if bad else 0)
