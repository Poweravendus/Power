"""KUSUM A/B/C additions (Power_Data_PPT 'RE Model' row 36): FY27E 6,000 -> 5,000MW, FY28E 5,000 -> 4,000MW (user approved 23-Dec-26).
Steps: ppt  SRC OUT              edit row 36
       dsm  DSM RECALC_PPT OUT   refresh the model's link cache for the RE Model cells it reads
       json DATA.json RECALC_PPT refresh data.json 're_model' from the recalculated sheet"""
import sys, re, json, openpyxl
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch'); sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/link')
from xlsxpatch import Book, q; import linktools as L; from lxml import etree
step = sys.argv[1]
if step == 'ppt':
    b = Book(sys.argv[2])
    for ref, v in (('G36', 5000), ('H36', 4000)):
        st = b.get_cell('RE Model', ref); b.set_cell('RE Model', ref, value=v, style=st.get('s') if st is not None else None)
    b.save(sys.argv[3]); print('RE Model G36=5000, H36=4000')
elif step == 'dsm':
    dsm, rec, out = sys.argv[2:5]
    R = openpyxl.load_workbook(rec, data_only=True, keep_links=False)
    b = Book(dsm); idx = {v[2].split('\\')[-1].split('/')[-1].replace('%20', ' '): k for k, v in L.ext_links(b).items()}
    k = idx['Power_Data_PPT.xlsx']
    F = openpyxl.load_workbook(dsm); refs = set()
    for ws in F.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str) and f'[{k}]' in c.value:
                    refs.update(re.findall(r"\[%d\]'?([^'!]+)'?!\$?([A-Z]+)\$?(\d+)" % k, c.value))
    n = 0
    for sh, col, r in refs:
        if sh not in R.sheetnames: print('  skip (sheet not in Power_Data_PPT):', sh, col + r); continue
        v = R[sh][f'{col}{r}'].value
        if isinstance(v, (int, float)): L.set_ext_cache(b, k, sh, f'{col}{r}', v); n += 1
    b.save(out); print('link cache cells refreshed', n)
elif step == 'json':
    dj, rec = sys.argv[2:4]
    D = json.load(open(dj)); ws = openpyxl.load_workbook(rec, data_only=True, keep_links=False)['RE Model']
    hr = next(r for r in range(1, 12) if any(str(ws.cell(r, c).value).strip() in ('FY27', 'FY27E') for c in range(1, 20)))
    cols = {str(ws.cell(hr, c).value).strip().rstrip('E'): c for c in range(1, ws.max_column + 1) if str(ws.cell(hr, c).value).strip().startswith('FY')}
    ch = 0
    for r, d in D['re_model'].items():
        for fy in list(d):
            if fy.startswith('FY') and fy in cols:
                v = ws.cell(int(r), cols[fy]).value
                if v != d[fy] and isinstance(v, (int, float)): d[fy] = v; ch += 1
    json.dump(D, open(dj, 'w')); print('re_model values changed', ch, '| header row', hr)
