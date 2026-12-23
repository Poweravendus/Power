"""Refresh Solar_Demand_Supply.xlsx's link cache from the recalculated demand-supply model, so the file opens with current solar additions."""
import sys, re, openpyxl
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch'); sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/link')
from xlsxpatch import Book; import linktools as L
SRC, DSM_RECALC, OUT = sys.argv[1:4]
R = openpyxl.load_workbook(DSM_RECALC, data_only=True, keep_links=False)
b = Book(SRC); F = openpyxl.load_workbook(SRC); refs = set()
for ws in F.worksheets:
    for row in ws.iter_rows():
        for c in row:
            if isinstance(c.value, str) and '[1]' in c.value: refs.update(re.findall(r"\[1\]'?([^'!]+)'?!\$?([A-Z]+)\$?(\d+)", c.value))
n = 0
for sh, col, r in refs:
    v = R[sh][f'{col}{r}'].value
    if isinstance(v, (int, float)): L.set_ext_cache(b, 1, sh, f'{col}{r}', v); n += 1
b.save(OUT); print('refreshed', n)
