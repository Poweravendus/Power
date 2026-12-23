"""CESC dividend yield in 'Orderbook Orderinflow' row 35 (FY26-FY28E): DPS (Consolidated row 89) / CMP (Vln C3) from the CESC model."""
import sys, openpyxl
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch'); sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/link')
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/compsdata')
from xlsxpatch import Book, q; import linktools as L; from lxml import etree
from check_links import model
SRC, OUT = sys.argv[1:3]
b = Book(SRC); m = model('CESC.xlsm'); cmp_ = m['Vln']['C3'].value
L.set_ext_cache(b, 9, 'Vln', 'C3', cmp_)
def put(sheet, ref, formula, value):
    st = b.get_cell(sheet, ref); s = st.get('s') if st is not None else None
    c = b.set_cell(sheet, ref, formula=formula, style=s)
    v = etree.SubElement(c, q('v')); v.text = repr(float(value)); print(sheet[:10], ref, formula, round(value, 4))
for col, mc in (('O', 'V'), ('P', 'W'), ('Q', 'X')):
    dps = m['Consolidated'][f'{mc}89'].value or 0
    L.set_ext_cache(b, 9, 'Consolidated', f'{mc}89', dps)
    put('Orderbook Orderinflow', f'{col}35', f'[9]Consolidated!{mc}89/[9]Vln!$C$3', dps / cmp_)
    if col == 'P': p35 = dps / cmp_
put('Comparison_1', 'J28', "'Orderbook Orderinflow'!P35", p35)
b.save(OUT)
