"""Comparison_1 row 25: ROE moved from FY26 to FY27E for all companies (label too)."""
import sys, openpyxl
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch'); sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/link')
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/compsdata')
from xlsxpatch import Book, q; import linktools as L; from lxml import etree
from check_links import model
SRC, SECTOR, OUT = sys.argv[1:4]
b = Book(SRC); V = openpyxl.load_workbook(SRC, data_only=True); OV = V['Orderbook Orderinflow']
PS = openpyxl.load_workbook(SECTOR, data_only=True)['PPT Slide']
def put(ref, formula, value):
    st = b.get_cell('Comparison_1', ref); s = st.get('s') if st is not None else None
    c = b.set_cell('Comparison_1', ref, formula=formula, style=s)
    v = etree.SubElement(c, q('v')); v.text = repr(float(value)); print(ref.ljust(4), formula.ljust(36), round(value, 4))
for col, r in (('D', 75), ('E', 74), ('F', 73), ('J', 79), ('K', 72), ('M', 76), ('N', 77), ('O', 78)):
    put(f'{col}25', f"'Orderbook Orderinflow'!P{r}", OV[f'P{r}'].value)
v = model('ACME solar_1.xlsx')['Consolidated']['M243'].value; L.set_ext_cache(b, 27, 'Consolidated', 'M243', v); put('G25', '[27]Consolidated!$M$243', v)
v = model('NTPC Green.xlsx')['Consol']['H227'].value; L.set_ext_cache(b, 28, 'Consol', 'H227', v); put('L25', '[28]Consol!$H$227', v)
v = PS['BJ8'].value; L.set_ext_cache(b, 10, 'PPT Slide', 'BJ8', v); put('I25', "'[10]PPT Slide'!$BJ$8", v)
st = b.get_cell('Comparison_1', 'C25'); b.set_cell('Comparison_1', 'C25', string='ROE (FY27E)', style=st.get('s') if st is not None else None)
b.save(OUT); print('H25 (Adani Green) kept: FY27E already')
