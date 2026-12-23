"""Current model numbers for the covered companies (Rs bn, FY25-FY30E).
 Companies in Power Sector Comps 'Model Estimates': that sheet's own links, re-read from the current models (link_check.json).
 Adani Green, NHPC, SJVN, CESC: read straight from the model rows Comps Master links to."""
import sys, json, re, openpyxl
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/compsdata')
from check_links import model
SECTOR, LINKCHK, OUT = sys.argv[1:4]
YRS = ['FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
chk = {r['cell']: r for r in json.load(open(LINKCHK))['sector'] if r['sheet'] == 'Model Estimates'}
ws = openpyxl.load_workbook(SECTOR, data_only=True)['Model Estimates']
blocks = {}
cur = None
for c in range(5, ws.max_column + 1):
    t = ws.cell(3, c).value
    if t: cur = str(t).split(' (')[0].split(',')[0].strip()
    y = ws.cell(6, c).value
    if cur and y in YRS: blocks.setdefault(cur, {})[y] = c
KEY = {'Sales': 'rev', 'EBITDA': 'eb', 'PAT': 'pat', 'EPS': 'eps', 'BVPS': 'bv', 'RoE': 'roe'}
NAME = {'NTPC Ltd.': 'NTPC', 'Power Grid': 'Power Grid', 'Tata Power': 'Tata Power', 'JSW Energy': 'JSW Energy', 'NTPC Green': 'NTPC Green',
        'Torrent Power': 'Torrent Power', 'Acme Solar': 'Acme Solar', 'Clean Max': 'Clean Max', 'Premier': 'Premier Energies', 'Indian Energy': 'IEX', 'Coal India': 'Coal India'}
out, srcs = {}, {}
for r in range(7, 18):
    nm = str(ws.cell(r, 2).value)
    k = next((v for p, v in NAME.items() if nm.startswith(p)), None)
    if not k: continue
    d = {}; st = set()
    for blk, key in KEY.items():
        d[key] = {}
        for y, c in blocks[blk].items():
            cell = ws.cell(r, c).coordinate; e = chk.get(cell)
            if e and e['status'] in ('ok', 'DIFF'): d[key][y] = e['now']; st.add('model')
            else:
                v = ws.cell(r, c).value; d[key][y] = v if isinstance(v, (int, float)) else None
                st.add('not re-read' if (e and e['status'] == 'not checked') else 'sheet')
    out[k] = d; srcs[k] = 'Model Estimates (' + ','.join(sorted(st)) + ')'
ROWS = {'Adani Green': ('Adani Green.xlsx', 'Consolidated', 'N', {'rev': 8, 'eb': 18}),
        'NHPC': ('NHPC.xlsx', 'Consol', 'T', {'rev': 14, 'eb': 26}),
        'SJVN': ('SJVN.xlsx', 'New Consol', 'P', {'rev': 7, 'eb': 15}),
        'CESC': ('CESC.xlsm', 'Consolidated', 'V', {'rev': 12, 'eb': 45, 'pat': 80})}
M = openpyxl.load_workbook('/tmp/claude-0/s/825975579187/scratchpad/compsdata/master.xlsx')['Orderbook Orderinflow']
PATROW = {'Adani Green': 13, 'NHPC': 8, 'SJVN': 9, 'CESC': 7}
from openpyxl.utils import column_index_from_string as ci, get_column_letter as gl
for k, (fn, sh, c26, rows) in ROWS.items():
    w = model(fn)[sh]
    if 'pat' not in rows:   # PAT row = the row Comps Master links for FY26 PAT
        f = M[f'O{PATROW[k]}'].value; m = re.search(r"!\$?([A-Z]+)\$?(\d+)", f); assert m.group(1) == c26, (k, f); rows = dict(rows, pat=int(m.group(2)))
    d = {}
    for key, rr in rows.items():
        d[key] = {}
        for i, y in enumerate(YRS):
            v = w[f'{gl(ci(c26) - 1 + i)}{rr}'].value
            d[key][y] = v / 1000 if isinstance(v, (int, float)) else None
    out[k] = d; srcs[k] = f'{fn} {sh} rows {rows}'
json.dump({'data': out, 'src': srcs}, open(OUT, 'w'), indent=1)
for k in out: print(k.ljust(14), srcs[k][:60], '| EBITDA', [round(out[k]['eb'][y] or 0, 1) for y in YRS], '| PAT', [round(out[k]['pat'][y] or 0, 1) for y in YRS])
