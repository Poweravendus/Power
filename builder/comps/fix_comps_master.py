"""Edit the user's Power_Comps_Master_1 in place (XML level, links kept):
 CESC  - FY27E-FY30E PAT/EBITDA from the CESC model (Consolidated rows 80/45), FY30 CAGRs, RoE FY28E, valuation rows from CESC Vln.
 Adani Power - FY25-FY30E PAT/EBITDA, RoE from Power Sector_Comps 'PPT Slide' (Bloomberg), FY30 CAGRs."""
import sys, openpyxl
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch'); sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/link')
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/compsdata')
from xlsxpatch import Book, q; import linktools as L; from lxml import etree
from check_links import model
SRC, SECTOR, OUT = sys.argv[1:4]
b = Book(SRC)
V = openpyxl.load_workbook(SRC, data_only=True); OV, CV = V['Orderbook Orderinflow'], V['Comparison_1']
cesc = model('CESC.xlsm'); CC, CVl = cesc['Consolidated'], cesc['Vln']
PS = openpyxl.load_workbook(SECTOR, data_only=True)['PPT Slide']
CESC_IDX, PSC_IDX = 9, 10
def put(sheet, ref, formula, value):
    st = b.get_cell(sheet, ref); s = st.get('s') if st is not None else None
    c = b.set_cell(sheet, ref, formula=formula, style=s)
    if value is not None:
        v = etree.SubElement(c, q('v')); v.text = repr(float(value))
    log.append((sheet, ref, formula, value))
log = []; ob = {}
# ---- CESC
for col, mcol in zip('PQRS', 'WXYZ'):
    for r, mr in ((7, 80), (21, 45)):
        val = CC[f'{mcol}{mr}'].value; L.set_ext_cache(b, CESC_IDX, 'Consolidated', f'{mcol}{mr}', val)
        put('Orderbook Orderinflow', f'{col}{r}', f'[{CESC_IDX}]Consolidated!{mcol}{mr}', val); ob[f'{col}{r}'] = val
for r in (7, 21):
    o = OV[f'O{r}'].value
    put('Orderbook Orderinflow', f'U{r}', f'(Q{r}/O{r})^(1/2)-1', (ob[f'Q{r}'] / o) ** 0.5 - 1)
    put('Orderbook Orderinflow', f'V{r}', f'(S{r}/O{r})^(1/4)-1', (ob[f'S{r}'] / o) ** 0.25 - 1)
    put('Orderbook Orderinflow', f'W{r}', f'P{r}/N{r}', ob[f'P{r}'] / OV[f'N{r}'].value)
u21, v21 = (ob['Q21'] / OV['O21'].value) ** 0.5 - 1, (ob['S21'] / OV['O21'].value) ** 0.25 - 1
u7, v7 = (ob['Q7'] / OV['O7'].value) ** 0.5 - 1, (ob['S7'] / OV['O7'].value) ** 0.25 - 1
put('Comparison_1', 'J20', "'Orderbook Orderinflow'!U21", u21); put('Comparison_1', 'J21', "'Orderbook Orderinflow'!$V$21", v21)
put('Comparison_1', 'J23', "'Orderbook Orderinflow'!U7", u7); put('Comparison_1', 'J24', "'Orderbook Orderinflow'!$V$7", v7)
put('Comparison_1', 'J26', "'Orderbook Orderinflow'!Q79", OV['Q79'].value)
for r, ref in ((59, 'F11'), (60, 'G11'), (63, 'F18'), (64, 'G18'), (67, 'F27'), (68, 'G27')):
    val = CVl[ref].value; L.set_ext_cache(b, CESC_IDX, 'Vln', ref, val)
    put('Comparison_1', f'J{r}', f'[{CESC_IDX}]Vln!${ref[0]}${ref[1:]}', val)
# ND/EBITDA uses FY28E EBITDA (Orderbook Q21): refresh its cached value
num30 = 69273 + 199965.7 - 49296
put('Comparison_1', 'J30', "+(69273+199965.7-49296)/'Orderbook Orderinflow'!Q21", num30 / ob['Q21'])
# ---- Adani Power from Power Sector_Comps 'PPT Slide' row 8 (Rs bn -> Rs mn)
assert str(PS['B8'].value).startswith('Adani Power')
for col, pc, ec in zip('NOPQRS', ['R', 'S', 'T', 'U', 'V', 'W'], ['L', 'M', 'N', 'O', 'P', 'Q']):
    for r, sc in ((14, pc), (28, ec)):
        x = PS[f'{sc}8'].value; L.set_ext_cache(b, PSC_IDX, 'PPT Slide', f'{sc}8', x)
        put('Orderbook Orderinflow', f'{col}{r}', f"'[{PSC_IDX}]PPT Slide'!${sc}$8*1000", x * 1000); ob[f'{col}{r}'] = x * 1000
for r in (14, 28):
    put('Orderbook Orderinflow', f'U{r}', f'(Q{r}/O{r})^(1/2)-1', (ob[f'Q{r}'] / ob[f'O{r}']) ** 0.5 - 1)
    put('Orderbook Orderinflow', f'V{r}', f'(S{r}/O{r})^(1/4)-1', (ob[f'S{r}'] / ob[f'O{r}']) ** 0.25 - 1)
put('Comparison_1', 'I20', "'Orderbook Orderinflow'!U28", (ob['Q28'] / ob['O28']) ** 0.5 - 1)
put('Comparison_1', 'I21', "'Orderbook Orderinflow'!$V$28", (ob['S28'] / ob['O28']) ** 0.25 - 1)
put('Comparison_1', 'I23', "'Orderbook Orderinflow'!U14", (ob['Q14'] / ob['O14']) ** 0.5 - 1)
put('Comparison_1', 'I24', "'Orderbook Orderinflow'!$V$14", (ob['S14'] / ob['O14']) ** 0.25 - 1)
for ref, sc in (('I25', 'BI'), ('I26', 'BK')):
    x = PS[f'{sc}8'].value; L.set_ext_cache(b, PSC_IDX, 'PPT Slide', f'{sc}8', x)
    put('Comparison_1', ref, f"'[{PSC_IDX}]PPT Slide'!${sc}$8", x)
num30a = 114856.7 + 777415 - 154696
put('Comparison_1', 'I30', "+(114856.7+777415-154696)/'Orderbook Orderinflow'!Q28", num30a / ob['Q28'])
b.save(OUT)
for x in log: print(x[0][:10], x[1].ljust(5), x[2][:52].ljust(52), round(x[3], 4) if isinstance(x[3], float) else x[3])
