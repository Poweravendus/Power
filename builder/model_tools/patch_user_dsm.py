"""Patch the user's demand-supply model (22-Dec-26, user approved): BESS link shift + approved nuclear dates."""
import sys, re, datetime as dt, openpyxl
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch'); sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/link')
from xlsxpatch import Book
import linktools as LT
from openpyxl.formula.translate import Translator
from openpyxl.utils import get_column_letter as gl
SRC, BESS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
m = Book(SRC); W = 'Model with Storage'; U = 'Under Construction Power Plants'; C = 'Change_Log'
wb = openpyxl.load_workbook(SRC); ucf = wb[U]
# 1) BESS: AC185:AH185 FY27E..FY32E = BESS Estimates H51:M51 (FY27YTD column G inserted)
idx = [i for i, v in LT.ext_links(m).items() if 'India_BESS_Database' in v[2]][0]
be = openpyxl.load_workbook(BESS, data_only=True)['BESS Estimates']
assert [be.cell(6, c).value for c in range(8, 14)] == ['FY27E', 'FY28E', 'FY29E', 'FY30E', 'FY31E', 'FY32E']
for mc, bc in zip(['AC', 'AD', 'AE', 'AF', 'AG', 'AH'], 'HIJKLM'):
    LT.set_ext_cache(m, idx, 'BESS Estimates', f'{bc}51', be[f'{bc}51'].value, add_sheet=False)
    m.set_cell(W, f'{mc}185', formula=f"'[{idx}]BESS Estimates'!{bc}51", style=m.get_cell(W, f'{mc}185').get('s'))
# 2) Nuclear dates (approved 22-Dec-26)
assert all(ucf.cell(184, c).value in (None, '') for c in range(2, 13)), 'row 184 not empty'
for ci in range(13, 33):
    col = gl(ci); v = ucf[f'{col}183'].value
    if isinstance(v, str) and v.startswith('='):
        m.set_cell(U, f'{col}184', formula=Translator(v, origin=f'{col}183').translate_formula(f'{col}184')[1:], style=m.get_cell(U, f'{col}183').get('s'))
for col, val in (('B', 'Central'), ('C', 'Tamil Nadu'), ('D', 'BHAVINI'), ('E', 'Prototype Fast Breeder Reactor, Kalpakkam'), ('G', 'PFBR')):
    m.set_cell(U, f'{col}184', string=val, style=m.get_cell(U, f'{col}183').get('s'))
m.set_cell(U, 'H184', value=500, style=m.get_cell(U, 'H183').get('s'))
m.set_cell(U, 'K184', value=(dt.date(2026, 12, 31) - dt.date(1899, 12, 30)).days, style=m.get_cell(U, 'K183').get('s'))
m.set_cell(U, 'L184', formula='K184+30*9', style=m.get_cell(U, 'L183').get('s'))
for ref, f in (('L174', 'K174+30*12'), ('L175', 'K175+30*12'), ('L176', 'K176+30*24'), ('L177', 'K177+30*24'), ('L178', 'DATE(2032,9,30)'),
               ('L179', 'DATE(2033,9,30)'), ('L182', 'DATE(2032,11,30)'), ('L183', 'DATE(2033,5,31)')):
    m.set_cell(U, ref, formula=f, style=m.get_cell(U, ref).get('s'))
n261 = 0
for ci in range(7, 15):
    col = gl(ci); v = ucf[f'{col}261'].value
    if isinstance(v, str) and re.search(r'173:[A-Z]+183', v):
        m.set_cell(U, f'{col}261', formula=re.sub(r'([A-Z]+)173:([A-Z]+)183', r'\g<1>173:\g<2>184', v[1:]), style=m.get_cell(U, f'{col}261').get('s')); n261 += 1
assert n261 >= 6, n261
m.set_cell(W, 'AK120', string='<< Nuclear: RAPP-8 and PFBR FY28, Kudankulam-3 FY29, Kudankulam-4 FY30, Kudankulam 5-6 FY32-33, Gorakhpur 1-2 and Mahi Banswara 1-2 FY33-34 (Nuclear_Database.xlsx)',
           style=m.get_cell(W, 'AK119').get('s') if m.get_cell(W, 'AK119') is not None else None)
# 3) Change log
cl = wb[C]
last = max(r for r in range(1, cl.max_row + 1) if cl.cell(r, 2).value is not None)
n0 = cl.cell(last, 2).value if isinstance(cl.cell(last, 2).value, int) else 0
sty = {c: m.get_cell(C, f'{c}{last}').get('s') for c in 'BCDEFGHI'}
rows = [(W, 'AC185:AH185', "='[1]BESS Estimates'!G51:L51", "='[1]BESS Estimates'!H51:M51", 'BESS Database gained a FY27YTD column (G); links re-pointed to FY27E onward'),
        (U, 'L174:L183, row 184, row 261', 'KKNPP-3/4 CEA+36 months; PFBR not in list', 'KKNPP-3 FY29, KKNPP-4 FY30; PFBR 500MW FY28; KKNPP-5/6 FY32/33, GHAVP-1/2 FY33/34, MBRAPP-1/2 FY33/34',
         'User approved 22-Dec-26: nuclear dates from Nuclear_Database (re-applied to user file)')]
for i, (sh, cell, old, new, why) in enumerate(rows):
    r = last + 1 + i
    for c, v in (('B', n0 + 1 + i), ('C', sh), ('D', cell), ('E', old), ('F', new), ('G', why), ('H', 'User, 22-Dec-26'), ('I', '22-Dec-2026')):
        if isinstance(v, int): m.set_cell(C, f'{c}{r}', value=v, style=sty[c])
        else: m.set_cell(C, f'{c}{r}', string=v, style=sty[c])
m.save(OUT); print('saved', OUT, 'link idx', idx, 'changelog rows', last + 1, last + 2, 'n261', n261)
