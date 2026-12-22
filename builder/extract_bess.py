"""Extract India BESS Database (user's file) into outlook/data.json keys bess_est2, bess_hist, bess_ops, bess_cea2."""
import json, sys, openpyxl, datetime
src = sys.argv[1]
wb = openpyxl.load_workbook(src, data_only=True)
D = json.load(open('outlook/data.json'))
def cv(v): return v.isoformat(sep=' ') if isinstance(v, datetime.datetime) else v
ws = wb['BESS Estimates']
hdr = {c: ws.cell(6, c).value for c in range(4, ws.max_column + 1)}
est = {}
for r in range(5, ws.max_row + 1):
    lab = ws.cell(r, 2).value
    if lab is None: continue
    est[str(r)] = {'label': lab, 'vals': {hdr[c]: cv(ws.cell(r, c).value) for c in hdr if hdr[c]}}
D['bess_est2'] = est
h = wb['Historical Analysis']; hist = {}
for r in range(4, h.max_row + 1):
    vals = [cv(h.cell(r, c).value) for c in range(2, 11)]
    if any(v is not None for v in vals): hist[str(r)] = vals
D['bess_hist'] = hist
op = wb['Operational']
c0 = next(c for c in range(1, 6) if op.cell(4, c).value == 'Player')
ops = []
for r in range(5, op.max_row + 1):
    row = [cv(op.cell(r, c).value) for c in range(c0, c0 + 16)]
    if row[0] and isinstance(row[8], (int, float)): ops.append(row)
D['bess_ops'] = ops
cea = wb['CEA']; D['bess_cea2'] = [[cv(cea.cell(r, c).value) for c in range(1, 10)] for r in range(1, cea.max_row + 1)]
D['bess_src'] = src
json.dump(D, open('outlook/data.json', 'w'), default=str)
print('est rows', len(est), 'hist rows', len(hist), 'ops', len(ops), 'header', hdr)
