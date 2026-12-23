"""BESS database: Adani Green FY27E additions (BESS Estimates H65) = FY27 YTD commissioned (=G65), so FY27E capacity = 10,142MWh
as commissioned on 8-Dec-26 (user approved 23-Dec-26). Then refresh the demand-supply model's link cache for row 185 (BESS Estimates row 51)."""
import sys, openpyxl
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch'); sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/link')
from xlsxpatch import Book, q; import linktools as L; from lxml import etree
step = sys.argv[1]
if step == 'bess':
    SRC, OUT = sys.argv[2:4]
    b = Book(SRC); st = b.get_cell('BESS Estimates', 'H65')
    c = b.set_cell('BESS Estimates', 'H65', formula='G65', style=st.get('s') if st is not None else None)
    v = etree.SubElement(c, q('v')); v.text = '8766'
    b.save(OUT); print('H65 =G65')
elif step == 'dsm':
    SRC, BESS_RECALC, OUT = sys.argv[2:5]
    nb = openpyxl.load_workbook(BESS_RECALC, data_only=True)['BESS Estimates']
    b = Book(SRC)
    idx = {v[2].split('\\')[-1].split('/')[-1].replace('%20', ' '): k for k, v in L.ext_links(b).items()}
    k = next(i for n, i in idx.items() if 'BESS' in n); print('link', k, [n for n in idx if 'BESS' in n])
    for col in 'HIJKLM':
        val = nb[f'{col}51'].value
        if isinstance(val, (int, float)): L.set_ext_cache(b, k, 'BESS Estimates', f'{col}51', val); print(col, round(val, 1))
    b.save(OUT)
