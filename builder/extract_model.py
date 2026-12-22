"""Refresh outlook/data.json 'model' (Model with Storage rows 1-299) and 'nuclear' (UC rows 173-184) from the user's recalculated model."""
import json, sys, datetime as dt, openpyxl
src = sys.argv[1]
wb = openpyxl.load_workbook(src, data_only=True)
D = json.load(open('outlook/data.json')); old = D['model']
W = wb['Model with Storage']; fc = D['fycols']
new = {}
for r in range(1, 300):
    lab = W.cell(r, 2).value
    vals = {fy: W.cell(r, c).value for fy, c in fc.items()}
    if lab is None and all(v is None for v in vals.values()): continue
    new[str(r)] = {'label': lab, **vals}
ch = []
for r, d in new.items():
    o = old.get(r, {})
    for fy in fc:
        a, b = o.get(fy), d.get(fy)
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            if abs(a - b) > 1e-6 * max(1, abs(a)): ch.append((int(r), fy, a, b))
        elif a != b: ch.append((int(r), fy, a, b))
D['model'] = new
U = wb['Under Construction Power Plants']; nuc = []
for r in range(173, 185):
    unit = U.cell(r, 7).value; mw = U.cell(r, 8).value
    if not unit or not isinstance(mw, (int, float)): continue
    our = U.cell(r, 12).value; cea = U.cell(r, 11).value
    fy = f"FY{(our.year + (1 if our.month >= 4 else 0)) % 100:02d}" if isinstance(our, dt.datetime) else None
    nuc.append({'kind': 'nuclear', 'sector': U.cell(r, 2).value, 'dev': U.cell(r, 4).value, 'plant': U.cell(r, 5).value, 'unit': unit, 'mw': mw,
                'cea': cea.isoformat() if isinstance(cea, dt.datetime) else cea, 'our': our.isoformat() if isinstance(our, dt.datetime) else our, 'fy': fy})
D['nuclear'] = nuc; D['model_src'] = src
json.dump(D, open('outlook/data.json', 'w'), default=str)
big = [c for c in ch if isinstance(c[2], (int, float)) and isinstance(c[3], (int, float)) and abs(c[2] - c[3]) > 0.005 * max(1, abs(c[2]))]
print('rows', len(new), 'cells changed', len(ch), 'changed >0.5%', len(big)); [print(' ', x) for x in big[:30]]
print('nuclear', [(n['unit'], n['fy']) for n in nuc])
