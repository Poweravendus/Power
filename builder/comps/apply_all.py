"""Re-apply the agreed edits to the user's Power_Comps_Master (any version): links are found by file name.
 1 CESC: FY27E-FY30E PAT/EBITDA from CESC model, FY30 CAGRs, RoE FY28E, valuation from CESC Vln, ND/EBITDA cache
 2 Adani Power: PAT/EBITDA/RoE from Power Sector_Comps 'PPT Slide' (Bloomberg)
 3 RoE row 25 = FY27E for all companies
 4 CESC dividend yield = DPS / CMP from the CESC model"""
import sys, re, openpyxl
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch'); sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/link')
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/compsdata')
from xlsxpatch import Book, q; import linktools as L; from lxml import etree
from check_links import model
SRC, SECTOR, OUT = sys.argv[1:4]
b = Book(SRC)
idx = {v[2].split('\\')[-1].split('/')[-1].replace('%20', ' '): k for k, v in L.ext_links(b).items()}
CE, PS_, AC, NG, AG = idx['CESC_1.xlsm'], idx['Power Sector_Comps.xlsx'], idx['ACME solar_1.xlsx'], idx['NTPC Green.xlsx'], idx['Adani Green.xlsx']
print('link numbers: CESC', CE, 'PSC', PS_, 'ACME', AC, 'NTPC Green', NG, 'Adani Green', AG)
V = openpyxl.load_workbook(SRC, data_only=True); OV = V['Orderbook Orderinflow']
cesc = model('CESC.xlsm'); CC, CVl = cesc['Consolidated'], cesc['Vln']
PS = openpyxl.load_workbook(SECTOR, data_only=True)['PPT Slide']; assert str(PS['B8'].value).startswith('Adani Power')
ob = {}
def put(sheet, ref, formula, value):
    st = b.get_cell(sheet, ref); s = st.get('s') if st is not None else None
    c = b.set_cell(sheet, ref, formula=formula, style=s)
    if value is not None: v = etree.SubElement(c, q('v')); v.text = repr(float(value))
    print(f'  {sheet[:10]:10} {ref:5} {formula[:55]:55} {round(value, 4) if isinstance(value, float) else value}')
def ext(i, sh, ref, val): L.set_ext_cache(b, i, sh, ref, val); return val
# 1 CESC
for col, mc in zip('PQRS', 'WXYZ'):
    for r, mr in ((7, 80), (21, 45)):
        v = ext(CE, 'Consolidated', f'{mc}{mr}', CC[f'{mc}{mr}'].value); put('Orderbook Orderinflow', f'{col}{r}', f'[{CE}]Consolidated!{mc}{mr}', v); ob[f'{col}{r}'] = v
for r in (7, 21):
    o = OV[f'O{r}'].value
    put('Orderbook Orderinflow', f'U{r}', f'(Q{r}/O{r})^(1/2)-1', (ob[f'Q{r}'] / o) ** .5 - 1)
    put('Orderbook Orderinflow', f'V{r}', f'(S{r}/O{r})^(1/4)-1', (ob[f'S{r}'] / o) ** .25 - 1)
    put('Orderbook Orderinflow', f'W{r}', f'P{r}/N{r}', ob[f'P{r}'] / OV[f'N{r}'].value)
cg = lambda r, a, n: (ob[f'{a}{r}'] / OV[f'O{r}'].value) ** (1 / n) - 1
put('Comparison_1', 'J20', "'Orderbook Orderinflow'!U21", cg(21, 'Q', 2)); put('Comparison_1', 'J21', "'Orderbook Orderinflow'!$V$21", cg(21, 'S', 4))
put('Comparison_1', 'J23', "'Orderbook Orderinflow'!U7", cg(7, 'Q', 2)); put('Comparison_1', 'J24', "'Orderbook Orderinflow'!$V$7", cg(7, 'S', 4))
put('Comparison_1', 'J26', "'Orderbook Orderinflow'!Q79", OV['Q79'].value)
for r, ref in ((59, 'F11'), (60, 'G11'), (63, 'F18'), (64, 'G18'), (67, 'F27'), (68, 'G27')):
    put('Comparison_1', f'J{r}', f'[{CE}]Vln!${ref[0]}${ref[1:]}', ext(CE, 'Vln', ref, CVl[ref].value))
put('Comparison_1', 'J30', "+(69273+199965.7-49296)/'Orderbook Orderinflow'!Q21", (69273 + 199965.7 - 49296) / ob['Q21'])
# 2 Adani Power
for col, pc, ec in zip('NOPQRS', 'RSTUVW', 'LMNOPQ'):
    for r, sc in ((14, pc), (28, ec)):
        x = ext(PS_, 'PPT Slide', f'{sc}8', PS[f'{sc}8'].value); put('Orderbook Orderinflow', f'{col}{r}', f"'[{PS_}]PPT Slide'!${sc}$8*1000", x * 1000); ob[f'{col}{r}'] = x * 1000
for r in (14, 28):
    put('Orderbook Orderinflow', f'U{r}', f'(Q{r}/O{r})^(1/2)-1', (ob[f'Q{r}'] / ob[f'O{r}']) ** .5 - 1)
    put('Orderbook Orderinflow', f'V{r}', f'(S{r}/O{r})^(1/4)-1', (ob[f'S{r}'] / ob[f'O{r}']) ** .25 - 1)
for ref, f, r, a, n in (('I20', "'Orderbook Orderinflow'!U28", 28, 'Q', 2), ('I21', "'Orderbook Orderinflow'!$V$28", 28, 'S', 4),
                        ('I23', "'Orderbook Orderinflow'!U14", 14, 'Q', 2), ('I24', "'Orderbook Orderinflow'!$V$14", 14, 'S', 4)):
    put('Comparison_1', ref, f, (ob[f'{a}{r}'] / ob[f'O{r}']) ** (1 / n) - 1)
put('Comparison_1', 'I26', f"'[{PS_}]PPT Slide'!$BK$8", ext(PS_, 'PPT Slide', 'BK8', PS['BK8'].value))
put('Comparison_1', 'I30', "+(114856.7+777415-154696)/'Orderbook Orderinflow'!Q28", (114856.7 + 777415 - 154696) / ob['Q28'])
# 3 RoE FY27E
for col, r in (('D', 75), ('E', 74), ('F', 73), ('J', 79), ('K', 72), ('M', 76), ('N', 77), ('O', 78)):
    put('Comparison_1', f'{col}25', f"'Orderbook Orderinflow'!P{r}", OV[f'P{r}'].value)
put('Comparison_1', 'G25', f'[{AC}]Consolidated!$M$243', ext(AC, 'Consolidated', 'M243', model('ACME solar_1.xlsx')['Consolidated']['M243'].value))
put('Comparison_1', 'L25', f'[{NG}]Consol!$H$227', ext(NG, 'Consol', 'H227', model('NTPC Green.xlsx')['Consol']['H227'].value))
put('Comparison_1', 'I25', f"'[{PS_}]PPT Slide'!$BJ$8", ext(PS_, 'PPT Slide', 'BJ8', PS['BJ8'].value))
st = b.get_cell('Comparison_1', 'C25'); b.set_cell('Comparison_1', 'C25', string='ROE (FY27E)', style=st.get('s') if st is not None else None)
# 4 CESC dividend yield
cmp_ = ext(CE, 'Vln', 'C3', CVl['C3'].value)
for col, mc in (('O', 'V'), ('P', 'W'), ('Q', 'X')):
    dps = ext(CE, 'Consolidated', f'{mc}89', CC[f'{mc}89'].value or 0)
    put('Orderbook Orderinflow', f'{col}35', f'[{CE}]Consolidated!{mc}89/[{CE}]Vln!$C$3', dps / cmp_)
    if col == 'P': y27 = dps / cmp_
put('Comparison_1', 'J28', "'Orderbook Orderinflow'!P35", y27)
b.save(OUT); print('saved', OUT)
