"""Qualiance International - simple single-case model (v3), house format of the investor's JSW Energy model.
Assumptions agreed in discussion (notes/assumptions_agreed.md). Units Rs. mn unless stated.
Run: python3 build_v3_model.py  -> ../QUALIANCE_Model_v3.xlsx"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L

OUT = '/home/user/Power/research/Qualiance_International/QUALIANCE_Model_v3.xlsx'
A = 'Arial'
GREY = PatternFill('solid', fgColor='F2F2F2')
BAND = PatternFill('solid', fgColor='366092')
LBLUE = PatternFill('solid', fgColor='DCE6F1')
YEL = PatternFill('solid', fgColor='FFFF00')
THIN = Side(style='thin', color='000000')
HAIR = Side(style='hair', color='A6A6A6')
NUM0 = '#,##0_);(#,##0);"-"_)'
NUM1 = '#,##0.0_);(#,##0.0);"-"_)'
NUM2 = '#,##0.00_);(#,##0.00);"-"_)'
PCT = '0.0%;(0.0%);"-"'

YEARS = ['FY23', 'FY24', 'FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
COLS = ['D', 'E', 'F', 'G', 'H', 'I', 'J', 'K']
HIST = COLS[:4]
EST = COLS[4:]
YC = dict(zip(YEARS, COLS))


def f(bold=False, italic=False, color='000000', size=9):
    return Font(name=A, size=size, bold=bold, italic=italic, color=color)


BLACK = f(); BOLD = f(bold=True); BLUE = f(color='0000FF'); RED_I = f(italic=True, color='FF0000')
RED_B = f(bold=True, color='FF0000'); GRN = f(color='008000'); NOTE = f(italic=True, color='595959', size=8)
WHITE_B = f(bold=True, color='FFFFFF')

wb = openpyxl.Workbook()
wb.remove(wb.active)


def sheet(name, ncols=12, nrows=120, widths=None):
    ws = wb.create_sheet(name)
    ws.sheet_view.showGridLines = False
    for r in range(1, nrows + 1):
        for c in range(1, ncols + 1):
            ws.cell(r, c).fill = GREY
            ws.cell(r, c).font = BLACK
    w = {'A': 2.5, 'B': 44, 'C': 9}
    w.update({c: 10 for c in COLS})
    if widths:
        w.update(widths)
    for k, v in w.items():
        ws.column_dimensions[k].width = v
    return ws


def header(ws, r, title, unit_label=''):
    ws.cell(r, 2, title).font = BOLD
    ws.cell(r, 3, unit_label).font = BOLD
    for y, c in zip(YEARS, COLS):
        x = ws[f'{c}{r}']; x.value = y; x.font = BOLD; x.alignment = Alignment(horizontal='right')
    for cc in range(2, 12):
        ws.cell(r, cc).border = Border(bottom=THIN)


def put(ws, r, label, unit='', vals=None, fmt=NUM0, kind='normal', note=None):
    """vals: dict col->value/formula. kind: normal|bold|ratio|input|check|sub"""
    lab = ws.cell(r, 2, ('   ' + label) if kind in ('ratio', 'sub') else label)
    lab.font = {'bold': BOLD, 'ratio': RED_I, 'check': RED_B}.get(kind, BLACK)
    ws.cell(r, 3, unit).font = BLACK
    for c, v in (vals or {}).items():
        x = ws[f'{c}{r}']; x.value = v; x.number_format = fmt
        if kind == 'ratio':
            x.font = RED_I
        elif kind == 'bold':
            x.font = BOLD
        elif kind == 'check':
            x.font = RED_B
        else:
            x.font = BLACK
    if note:
        ws.cell(r, 12, note).font = NOTE


def inp(ws, r, cols):
    for c in cols:
        ws[f'{c}{r}'].font = BLUE


def link_font(ws, r, cols):
    for c in cols:
        ws[f'{c}{r}'].font = GRN


# =====================================================================================
# 1. ASSUMPTIONS
# =====================================================================================
a = sheet('Assumptions', ncols=12, nrows=95, widths={'L': 70})
a['B1'] = 'Qualiance International - Assumptions (single case, agreed with the investor, 29-Nov-2026)'; a['B1'].font = f(bold=True, size=11)
a['B2'] = 'Blue = input (change here). Black = formula / reported history. Units: Rs. mn unless stated. Year ends 31 March.'; a['B2'].font = NOTE
header(a, 4, 'Existing Tiruppur plant', '')
R = {}
row = 5


def arow(key, label, unit, hist=None, est=None, fmt=NUM0, kind='normal', note=None, est_input=False):
    global row
    vals = {}
    if hist:
        vals.update(hist)
    if est:
        vals.update(est)
    put(a, row, label, unit, vals, fmt, kind, note)
    if est_input and est:
        inp(a, row, [c for c in est])
    R[key] = row
    row += 1
    return row - 1


ep = lambda tpl: {c: tpl.format(c=c, p=COLS[COLS.index(c) - 1]) for c in EST}
# --- existing plant
arow('cap1', 'Installed capacity', 'lakh pcs', {'E': 3.8, 'F': 4.5, 'G': 4.5}, {c: 4.5 for c in EST}, NUM1, est_input=True,
     note='Chartered engineer certificate (RHP p.112). No expansion planned at this plant.')
arow('pcs1_hist', 'Pieces produced (reported)', 'lakh pcs', {'E': 2.97548, 'F': 3.51698, 'G': 3.94044}, None, NUM2, note='RHP p.112.')
arow('util1', 'Utilisation', '%', {c: f'={c}{R["pcs1_hist"]}/{c}{R["cap1"]}' for c in ['E', 'F', 'G']}, {c: 0.85 for c in EST}, PCT, est_input=True,
     note='Agreed: 85% in every year (FY26 88%; ~80% in 1HFY27; 80-85% is effectively full on one shift).')
arow('pcs1', 'Pieces made and sold', 'lakh pcs', {c: f'={c}{R["pcs1_hist"]}' for c in ['E', 'F', 'G']}, ep('={c}' + str(R['cap1']) + '*{c}' + str(R['util1'])), NUM2)
arow('px1', 'Price per piece', 'Rs.', {c: f'={c}{R["pcs1"]+3}*10/{c}{R["pcs1"]}' for c in ['E', 'F', 'G']}, None, NUM0)
arow('px1g', 'Price growth', '%', None, {'H': None, 'I': 0.025, 'J': 0.025, 'K': 0.025}, PCT, est_input=True,
     note='Agreed: FY27 Rs.1,800 (FY26 Rs.1,936 was a Swiss-heavy high point incl. a one-off Rs.13.8 cr customs order); then +2.5% a year (cost-plus).')
# fill FY27 price input and later growth formulas
a[f'H{R["px1"]}'] = 1800; a[f'H{R["px1"]}'].font = BLUE; a[f'H{R["px1"]}'].number_format = NUM0
for c in ['I', 'J', 'K']:
    p = COLS[COLS.index(c) - 1]
    a[f'{c}{R["px1"]}'] = f'={p}{R["px1"]}*(1+{c}{R["px1g"]})'; a[f'{c}{R["px1"]}'].number_format = NUM0
a[f'H{R["px1g"]}'] = None
arow('gs1', 'Garment sales, existing plant', 'Rs. mn', {'E': 369.112, 'F': 528.181, 'G': 762.922},
     ep('={c}' + str(R['pcs1']) + '*{c}' + str(R['px1']) + '/10'), NUM0, kind='bold', note='History: sale of garments (RHP p.103). Pieces (lakh) x Rs. per piece / 10 = Rs. mn.')
row += 1
header(a, row, 'New Avinashi factory', ''); row += 1
arow('cap2', 'Full-year capacity', 'lakh pcs', None, {'H': 0, 'I': 10.8, 'J': 10.8, 'K': 10.8}, NUM1, est_input=True,
     note='10.8 lakh pieces on 600 sewing machines (RHP objects p.71-72; PPT 1HFY27).')
arow('mon2', 'Months in commercial operation', 'months', None, {'H': 0, 'I': 9, 'J': 12, 'K': 12}, NUM0, est_input=True,
     note='Agreed: commercial output from July 2027 (RHP said March 2027).')
arow('fill2', 'Fill, % of full-year capacity', '%', None, {'H': 0, 'I': 0.30, 'J': 0.50, 'K': 0.80}, PCT, est_input=True,
     note='Agreed: 30% / 50% / 80% (management 30-35% / 60% / 90%). FY28 30% of full-year = ~40% over the 9 operating months.')
arow('pcs2', 'Pieces made and sold', 'lakh pcs', None, ep('={c}' + str(R['cap2']) + '*{c}' + str(R['fill2'])), NUM2)
arow('px2', 'Price per piece', 'Rs.', None, None, NUM0)
arow('px2g', 'Price growth', '%', None, {'J': 0.025, 'K': 0.025}, PCT, est_input=True,
     note='Agreed: Rs.1,600 in FY28 (between peers Rs.640-830 and management-implied Rs.1,960), then +2.5% a year.')
a[f'I{R["px2"]}'] = 1600; a[f'I{R["px2"]}'].font = BLUE; a[f'I{R["px2"]}'].number_format = NUM0
for c in ['J', 'K']:
    p = COLS[COLS.index(c) - 1]
    a[f'{c}{R["px2"]}'] = f'={p}{R["px2"]}*(1+{c}{R["px2g"]})'; a[f'{c}{R["px2"]}'].number_format = NUM0
a[f'H{R["px2"]}'] = 0; a[f'H{R["px2"]}'].number_format = NUM0
arow('gs2', 'Garment sales, new factory', 'Rs. mn', None, ep('={c}' + str(R['pcs2']) + '*{c}' + str(R['px2']) + '/10'), NUM0, kind='bold')
arow('rpm2', 'memo: revenue per machine (600 machines)', 'Rs. lakh', None, ep('=IFERROR({c}' + str(R['gs2']) + '*10/600,0)'), NUM1,
     note='Peers: S P Apparels Rs.17.3 lakh, Young Brand Rs.23.2 lakh, Maral Rs.9.8 lakh; Qualiance old plant ~Rs.31.8 lakh (240 machines, analyst count).')
row += 1
header(a, row, 'Revenue', ''); row += 1
arow('gs', 'Total garment sales', 'Rs. mn', {c: f'={c}{R["gs1"]}' for c in ['E', 'F', 'G']}, ep('={c}' + str(R['gs1']) + '+{c}' + str(R['gs2'])), NUM0, kind='bold')
arow('inc', 'Export incentives (drawback, RoSCTL), % of garment sales', '%', {'E': '=3.183/369.112', 'F': '=2.543/528.181', 'G': '=5.989/762.922'},
     {c: 0.008 for c in EST}, PCT, est_input=True, note='RHP Annex P p.185. FY26 0.8%.')
arow('rev', 'Revenue from operations', 'Rs. mn', {c: f'={c}{R["gs"]}*(1+{c}{R["inc"]})' for c in ['E', 'F', 'G']},
     ep('={c}' + str(R['gs']) + '*(1+{c}' + str(R['inc']) + ')'), NUM0, kind='bold')
arow('exp_sh', 'Export share of garment sales', '%', {'E': '=1-45.13/369.112', 'F': '=1-32.354/528.181', 'G': '=1-9.024/762.922'},
     {'H': 0.92, 'I': 0.88, 'J': 0.88, 'K': 0.88}, PCT, est_input=True,
     note='Not discussed: India share rises with domestic brand work (Agilitas). Only drives the currency gain.')
row += 1
header(a, row, 'Costs', ''); row += 1
arow('mat1', 'Materials, existing plant, % of its revenue', '%', {'E': "=Financials!E9/Financials!E6", 'F': "=Financials!F9/Financials!F6", 'G': "=Financials!G9/Financials!G6"},
     {c: 0.46 for c in EST}, PCT, est_input=True, note='Agreed 46% (FY26 43.3%; 1HFY27 49% unexplained). History = whole company.')
arow('mat2', 'Materials, new factory, % of its revenue', '%', None, {c: 0.50 for c in EST}, PCT, est_input=True,
     note='Agreed 50%: brand work carries less certification value; inputs shift to the Far East.')
arow('lab1', 'Labour per piece, existing plant', 'Rs.', {c: f"=Financials!{c}10*10/{c}{R['pcs1']}" for c in ['E', 'F', 'G']}, None, NUM0)
arow('lab1g', 'Labour per piece growth', '%', None, {'I': 0.04, 'J': 0.04, 'K': 0.04}, PCT, est_input=True,
     note='Agreed: Rs.420 in FY27, +4% a year (wages rise faster than prices).')
a[f'H{R["lab1"]}'] = 420; a[f'H{R["lab1"]}'].font = BLUE; a[f'H{R["lab1"]}'].number_format = NUM0
for c in ['I', 'J', 'K']:
    p = COLS[COLS.index(c) - 1]
    a[f'{c}{R["lab1"]}'] = f'={p}{R["lab1"]}*(1+{c}{R["lab1g"]})'; a[f'{c}{R["lab1"]}'].number_format = NUM0
arow('lab2', 'Labour, new factory, % of its revenue', '%', None, {c: 0.24 for c in EST}, PCT, est_input=True,
     note='Agreed 24% (new tailors less efficient at first).')
arow('ofx1', 'Other expenses, fixed (existing plant and head office)', 'Rs. mn', None, {'H': 70}, NUM0, est_input=True,
     note='Agreed: Rs.70 mn in FY27 (calibrated: FY26 Rs.94.5 mn = 70 fixed + 3% of revenue), +5% a year.')
arow('ofx1g', 'Fixed other expenses growth', '%', None, {'I': 0.05, 'J': 0.05, 'K': 0.05}, PCT, est_input=True)
for c in ['I', 'J', 'K']:
    p = COLS[COLS.index(c) - 1]
    a[f'{c}{R["ofx1"]}'] = f'={p}{R["ofx1"]}*(1+{c}{R["ofx1g"]})'; a[f'{c}{R["ofx1"]}'].number_format = NUM0
arow('ovar', 'Other expenses, variable, % of revenue', '%', None, {c: 0.03 for c in EST}, PCT, est_input=True, note='Freight, testing, job work, power at the margin.')
arow('ofx2', 'New factory fixed overheads, per full year', 'Rs. mn', None, {'H': 0, 'I': 50, 'J': 50, 'K': 50}, NUM0, est_input=True,
     note='Agreed Rs.50 mn a year (power, maintenance, insurance, staff hired ahead); charged for months in operation.')
row += 1
header(a, row, 'Other income, depreciation, interest, tax', ''); row += 1
arow('fx', 'Currency gain, % of export sales', '%', {'E': '=8.612/(369.112*E' + str(R['exp_sh']) + ')', 'F': '=19.116/(528.181*F' + str(R['exp_sh']) + ')', 'G': '=32.262/(762.922*G' + str(R['exp_sh']) + ')'},
     {c: 0.01 for c in EST}, PCT, est_input=True, note='Agreed 1% (FY24-26 2.7% / 3.9% / 4.3%; the company does not hedge).')
arow('yld', 'Interest on cash, % of opening cash', '%', None, {c: 0.065 for c in EST}, PCT, est_input=True, note='Agreed 6.5% (fixed deposits).')
arow('ipo_int', 'IPO cash earning interest in FY27 (fraction of a year)', 'x', None, {'H': 0.4, 'I': 0, 'J': 0, 'K': 0}, NUM2, est_input=True,
     note='Rs.392 mn net received mid-Sep-2026; mostly spent on the plant by about Mar-2027. 0.4 calibrated so 2HFY27 other income is not below zero-ish (1HFY27 actual Rs.13.0 mn).')
arow('dep1', 'Depreciation, existing assets', 'Rs. mn', None, {'H': 11.5, 'I': 12.5, 'J': 13.5, 'K': 14.5}, NUM1, est_input=True,
     note='Agreed ~Rs.12-15 mn (FY24-26: Rs.8.7 / 10.2 / 11.2 mn).')
arow('dep2r', 'Depreciation rate, new factory', '%', None, {c: 0.066 for c in EST}, PCT, est_input=True,
     note='Building ~Rs.261 mn at ~3.3% + machinery ~Rs.131 mn at ~13% = ~6.6%; charged for months in operation.')
arow('rev_dep', 'Depreciation on revalued assets charged to reserves', 'Rs. mn', None, {c: 6.5 for c in EST}, NUM1, est_input=True,
     note='Revaluation reserve falls ~Rs.6.5-7.7 mn a year (RHP p.170); reduces net block and reserves, not P&L.')
arow('ir', 'Interest rate on average debt', '%', None, {c: 0.10 for c in EST}, PCT, est_input=True, note='Agreed ~10% (packing credit and term loans).')
arow('tax', 'Tax rate', '%', None, {c: 0.2517 for c in EST}, PCT, est_input=True, note='Section 115BAA (RHP p.192).')
row += 1
header(a, row, 'Working capital', ''); row += 1
arow('inv_d', 'Inventory', 'days of revenue', {c: f'=Financials!{c}46/Financials!{c}6*365' for c in ['E', 'F', 'G']}, {'H': 110, 'I': 100, 'J': 90, 'K': 85}, NUM0, est_input=True,
     note='Agreed 110 / 100 / 90 / 85 (Sep-26 ~111; management target 81-85 by Mar-27; brand work runs on ~90-day seasons).')
arow('rec_d', 'Trade receivables', 'days of revenue', {c: f'=Financials!{c}47/Financials!{c}6*365' for c in ['E', 'F', 'G']}, {'H': 65, 'I': 60, 'J': 55, 'K': 55}, NUM0, est_input=True,
     note='Agreed 65 / 60 / 55 / 55 (FY26 76; Sep-26 ~66).')
arow('pay_d', 'Trade payables', 'days of materials', {c: f'=Financials!{c}39/Financials!{c}9*365' for c in ['E', 'F', 'G']}, {c: 10 for c in EST}, NUM0, est_input=True,
     note='Agreed 10 (suppliers paid in cash; 8-9 days per management).')
arow('lna_d', 'Short-term loans and advances', 'days of revenue', {c: f'=Financials!{c}49/Financials!{c}6*365' for c in ['E', 'F', 'G']}, {c: 26 for c in EST}, NUM0, est_input=True,
     note='GST, export incentives receivable, supplier advances (FY26 26 days).')
arow('ocl_d', 'Other current liabilities and provisions', 'days of revenue', {c: f'=Financials!{c}40/Financials!{c}6*365' for c in ['E', 'F', 'G']}, {c: 15 for c in EST}, NUM0, est_input=True,
     note='FY24-26: 14 / 15 / 19 days (FY26 includes a tax provision).')
row += 1
header(a, row, 'Capex, funding and shares', ''); row += 1
arow('capex2', 'Capex, new factory', 'Rs. mn', None, {'H': 320, 'I': 71, 'J': 0, 'K': 0}, NUM0, est_input=True,
     note='Agreed: project cost Rs.391.4 mn (civil Rs.260.9 mn, machinery Rs.130.5 mn; RHP p.72): ~Rs.320 mn FY27 (incl. Rs.24 mn spent in 1H) and ~Rs.71 mn FY28.')
arow('capex1', 'Capex, maintenance', 'Rs. mn', None, {'H': 15, 'I': 15, 'J': 20, 'K': 20}, NUM0, est_input=True, note='FY24-26: Rs.5.5 / 23.1 / 14.9 mn.')
arow('ipo', 'IPO gross proceeds', 'Rs. mn', None, {'H': 451.1, 'I': 0, 'J': 0, 'K': 0}, NUM1, est_input=True, note='35,52,000 shares at Rs.127 (Prospectus p.69), Sep-2026.')
arow('ipo_exp', 'IPO expenses (charged to securities premium)', 'Rs. mn', None, {'H': 59.05, 'I': 0, 'J': 0, 'K': 0}, NUM1, est_input=True, note='Actual Rs.59.05 mn (1HFY27 cash flow).')
arow('sh_new', 'New shares issued', 'mn', None, {'H': 3.552, 'I': 0, 'J': 0, 'K': 0}, NUM2, est_input=True)
arow('ltd', 'Long-term borrowings, year end', 'Rs. mn', None, {'H': 40, 'I': 30, 'J': 20, 'K': 10}, NUM0, est_input=True,
     note='Rs.40.2 mn at Sep-26; amortises ~Rs.10 mn a year.')
arow('std', 'Short-term borrowings (packing credit), base', 'Rs. mn', None, {c: 128 for c in EST}, NUM0, est_input=True,
     note='Rs.127.8 mn at Sep-26, held flat; a revolver adds debt only if cash would fall below the minimum.')
arow('mincash', 'Minimum cash balance', 'Rs. mn', None, {c: 30 for c in EST}, NUM0, est_input=True)
arow('dps', 'Dividend per share', 'Rs.', None, {c: 0 for c in EST}, NUM1, est_input=True, note='None paid FY24-26; capex years.')
a.freeze_panes = 'D5'

# =====================================================================================
# 2. FINANCIALS (P&L, balance sheet, cash flow, ratios) - fixed row map
# =====================================================================================
fs = sheet('Financials', ncols=12, nrows=135, widths={'L': 46})
fs['B1'] = 'Qualiance International - Financials (Rs. mn). FY23-FY26 restated (RHP); FY27E-FY30E linked to Assumptions.'; fs['B1'].font = f(bold=True, size=11)
fs['B2'] = 'History is the restated financial statements (RHP); FY26 audited PAT was Rs.106.7 mn vs restated Rs.118.7 mn (prior-period reallocation).'; fs['B2'].font = NOTE
header(fs, 4, 'P&L, Rs. mn', '')
AS = lambda k, c: f"Assumptions!{c}{R[k]}"
H = {  # history in Rs. mn (restated, RHP): FY23..FY26, full precision from the v2 model
    'rev': [354.531, 372.294, 530.724, 768.911], 'mat': [177.969, 157.705, 214.512, 332.855], 'emp': [85.7, 104.056, 138.002, 172.918],
    'oth': [60.583, 61.278, 96.775, 94.463], 'oi': [7.084, 9.081, 19.84, 40.628], 'fx': [None, 8.612, 19.116, 32.262], 'dep': [9.562, 8.691, 10.151, 11.232],
    'int': [14.556, 15.642, 28.22, 37.486], 'exc': [0, 0, 0, 0], 'tax': [-2.54, 5.61, 13.92, 41.896], 'sh': [1.5, 9.9, 9.9, 9.9],
    'sc': [15.0, 99.0, 99.0, 99.0], 'res': [31.731, 104.096, 145.35, 247.505], 'ltb': [129.976, 46.282, 102.918, 49.057], 'stb': [146.045, 145.39, 194.183, 235.906],
    'ltp': [4.863, 6.633, 8.031, 10.845], 'tp': [24.144, 15.849, 4.658, 8.396], 'ocl': [14.436, 14.177, 21.161, 39.183],
    'nb': [139.061, 179.527, 183.741, 180.29], 'dta': [27.773, 22.163, 13.673, 5.902], 'ltla': [0, 0, 22.109, 37.552], 'onca': [1.392, 1.565, 0.499, 0.564],
    'inv': [129.514, 148.724, 295.359, 241.356], 'recv': [41.786, 36.344, 20.678, 159.921], 'cash': [9.423, 16.638, 6.519, 7.807], 'stla': [16.342, 25.98, 32.259, 55.663], 'oca': [0.903, 0.485, 0.463, 0.836],
    'cfo': [11.159, 28.472, -44.508, 78.431], 'capex': [-1.081, -5.455, -23.142, -14.938], 'cfi': [-1.624, -4.368, -43.845, -26.123], 'cff': [-2.914, -15.963, 77.111, -49.897],
}


def hv(key):
    return {c: v for c, v in zip(HIST, H[key]) if v is not None}


F = {}
def frow(r, key, label, unit, vals, fmt=NUM0, kind='normal', note=None):
    put(fs, r, label, unit, vals, fmt, kind, note); F[key] = r


# P&L rows
frow(6, 'rev', 'Revenue from operations', '', {**hv('rev'), **{c: f'={AS("rev", c)}' for c in EST}}, kind='bold')
link_font(fs, 6, EST)
frow(7, 'rev_g', 'growth, yoy', '', {c: f'={c}6/{COLS[COLS.index(c)-1]}6-1' for c in COLS[1:]}, PCT, 'ratio')
frow(9, 'mat', 'Materials (incl. change in stock)', '', {**hv('mat'), **{c: f'=({AS("gs1", c)}*(1+{AS("inc", c)}))*{AS("mat1", c)}+({AS("gs2", c)}*(1+{AS("inc", c)}))*{AS("mat2", c)}' for c in EST}})
frow(10, 'emp', 'Employee cost', '', {**hv('emp'), **{c: f'={AS("pcs1", c)}*{AS("lab1", c)}/10+{AS("gs2", c)}*(1+{AS("inc", c)})*{AS("lab2", c)}' for c in EST}})
frow(11, 'oth', 'Other expenses', '', {**hv('oth'), **{c: f'={AS("ofx1", c)}+{AS("ovar", c)}*{c}6+{AS("ofx2", c)}*{AS("mon2", c)}/12' for c in EST}})
frow(12, 'opex', 'Total expenses', '', {c: f'=SUM({c}9:{c}11)' for c in COLS}, kind='bold')
frow(14, 'ebitda', 'EBITDA', '', {c: f'={c}6-{c}12' for c in COLS}, kind='bold')
frow(15, 'em', 'margin %', '', {c: f'={c}14/{c}6' for c in COLS}, PCT, 'ratio')
frow(16, 'eg', 'growth, yoy', '', {c: f'={c}14/{COLS[COLS.index(c)-1]}14-1' for c in COLS[1:]}, PCT, 'ratio')
frow(18, 'oi', 'Other income', '', {**hv('oi'), **{c: f'={c}19+{AS("yld", c)}*({COLS[COLS.index(c)-1]}48+{AS("ipo", c)}*{AS("ipo_int", c)})' for c in EST}})
frow(19, 'fx', 'of which currency gain', '', {**hv('fx'), **{c: f'={AS("gs", c)}*{AS("exp_sh", c)}*{AS("fx", c)}' for c in EST}}, kind='sub')
frow(20, 'dep', 'Depreciation & amortisation', '', {**hv('dep'), **{c: f'={AS("dep1", c)}+SUM(Assumptions!$H${R["capex2"]}:{c}${R["capex2"]})*{AS("dep2r", c)}*{AS("mon2", c)}/12' for c in EST}})
frow(22, 'ebit', 'EBIT', '', {c: f'={c}14+{c}18-{c}20' for c in COLS}, kind='bold')
frow(23, 'ebm', 'margin %', '', {c: f'={c}22/{c}6' for c in COLS}, PCT, 'ratio')
frow(25, 'int', 'Interest expense', '', {**hv('int'), **{c: f'={AS("ir", c)}*AVERAGE({COLS[COLS.index(c)-1]}37,{AS("ltd", c)}+{AS("std", c)})' for c in EST}})
frow(26, 'exc', 'Exceptional items', '', {**hv('exc'), **{c: 0 for c in EST}})
frow(27, 'pbt', 'PBT', '', {c: f'={c}22-{c}25+{c}26' for c in COLS}, kind='bold')
frow(28, 'tax', 'Tax', '', {**hv('tax'), **{c: f'={c}27*{AS("tax", c)}' for c in EST}})
frow(29, 'tr', 'effective tax rate %', '', {c: f'={c}28/{c}27' for c in COLS}, PCT, 'ratio')
frow(31, 'pat', 'PAT', '', {c: f'={c}27-{c}28' for c in COLS}, kind='bold')
frow(32, 'pm', 'margin %', '', {c: f'={c}31/{c}6' for c in COLS}, PCT, 'ratio')
frow(33, 'pg', 'growth, yoy', '', {c: f'={c}31/{COLS[COLS.index(c)-1]}31-1' for c in COLS[1:]}, PCT, 'ratio')
# shares / per share (rows 120+ later); balance sheet
header(fs, 35, 'Balance Sheet, Rs. mn', '')
frow(36, 'sc', 'Share capital', '', {**hv('sc'), **{c: f'={COLS[COLS.index(c)-1]}36+{AS("sh_new", c)}*10' for c in EST}})
frow(37, 'debt', 'Total debt', '', {c: f'={c}43+{c}44' for c in COLS}, kind='bold')
fs['B37'].value = 'Total debt (memo; rows 43-44)'
frow(38, 'res', 'Reserves & surplus (incl. revaluation reserve)', '', {**hv('res'), **{c: f'={COLS[COLS.index(c)-1]}38+{c}31-{AS("dps", c)}*{c}121+{AS("ipo", c)}-{AS("sh_new", c)}*10-{AS("ipo_exp", c)}-{AS("rev_dep", c)}' for c in EST}})
frow(39, 'tp', 'Trade payables', '', {**hv('tp'), **{c: f'={c}9*{AS("pay_d", c)}/365' for c in EST}})
frow(40, 'ocl', 'Other current liabilities & provisions', '', {**hv('ocl'), **{c: f'={c}6*{AS("ocl_d", c)}/365' for c in EST}})
frow(41, 'ltp', 'Long-term provisions', '', {**hv('ltp'), **{c: f'={COLS[COLS.index(c)-1]}41' for c in EST}})
frow(42, 'nw', 'Net worth', '', {c: f'={c}36+{c}38' for c in COLS}, kind='bold')
frow(43, 'ltb', 'Long-term borrowings', '', {**hv('ltb'), **{c: f'={AS("ltd", c)}' for c in EST}})
frow(44, 'stb', 'Short-term borrowings (incl. revolver)', '', {**hv('stb'), **{c: f'={AS("std", c)}+{c}99' for c in EST}})
frow(45, 'tl', 'Total liabilities and equity', '', {c: f'={c}42+{c}43+{c}44+{c}39+{c}40+{c}41' for c in COLS}, kind='bold')
frow(46, 'inv', 'Inventories', '', {**hv('inv'), **{c: f'={c}6*{AS("inv_d", c)}/365' for c in EST}})
frow(47, 'recv', 'Trade receivables', '', {**hv('recv'), **{c: f'={c}6*{AS("rec_d", c)}/365' for c in EST}})
frow(48, 'cash', 'Cash and bank', '', {**hv('cash'), **{c: f'={c}97' for c in EST}})
frow(49, 'stla', 'Short-term loans & advances', '', {**hv('stla'), **{c: f'={c}6*{AS("lna_d", c)}/365' for c in EST}})
frow(50, 'oca', 'Other current assets', '', {**hv('oca'), **{c: f'={COLS[COLS.index(c)-1]}50' for c in EST}})
frow(51, 'nb', 'Net block (PPE incl. revaluation, CWIP)', '', {**hv('nb'), **{c: f'={COLS[COLS.index(c)-1]}51+{AS("capex2", c)}+{AS("capex1", c)}-{c}20-{AS("rev_dep", c)}' for c in EST}})
frow(52, 'dta', 'Deferred tax assets', '', {**hv('dta'), **{c: f'={COLS[COLS.index(c)-1]}52' for c in EST}})
frow(53, 'ltla', 'Long-term loans & advances (loan to promoter)', '', {**hv('ltla'), **{c: 0 for c in EST}}, note='Rs.37.6 mn promoter loan repaid in 1HFY27.')
frow(54, 'onca', 'Other non-current assets', '', {**hv('onca'), **{c: f'={COLS[COLS.index(c)-1]}54' for c in EST}})
frow(55, 'ta', 'Total assets', '', {c: f'=SUM({c}46:{c}54)' for c in COLS}, kind='bold')
frow(56, 'bschk', 'CHECK: assets - liabilities (must be 0)', '', {c: f'=ROUND({c}55-{c}45,3)' for c in COLS}, NUM2, 'check')
# cash flow
header(fs, 58, 'Cash Flow, Rs. mn', '')
frow(59, 'cf_pbt', 'PBT', '', {c: f'={c}27' for c in EST})
frow(60, 'cf_dep', 'Depreciation', '', {c: f'={c}20' for c in EST})
frow(61, 'cf_int', 'Interest expense (financing)', '', {c: f'={c}25' for c in EST})
frow(62, 'cf_wc', 'Change in working capital', '', {c: f'=-(({c}46+{c}47+{c}49+{c}50)-({COLS[COLS.index(c)-1]}46+{COLS[COLS.index(c)-1]}47+{COLS[COLS.index(c)-1]}49+{COLS[COLS.index(c)-1]}50))+(({c}39+{c}40+{c}41)-({COLS[COLS.index(c)-1]}39+{COLS[COLS.index(c)-1]}40+{COLS[COLS.index(c)-1]}41))' for c in EST})
frow(63, 'cf_tax', 'Tax paid', '', {c: f'=-{c}28' for c in EST})
frow(64, 'cfo', 'Cash from operations', '', {**hv('cfo'), **{c: f'=SUM({c}59:{c}63)' for c in EST}}, kind='bold')
frow(66, 'cf_capex', 'Capex', '', {**hv('capex'), **{c: f'=-({AS("capex2", c)}+{AS("capex1", c)})' for c in EST}})
frow(67, 'cf_loan', 'Promoter loan repaid / other investing', '', {c: f'={COLS[COLS.index(c)-1]}53-{c}53+({COLS[COLS.index(c)-1]}54-{c}54)+({COLS[COLS.index(c)-1]}52-{c}52)' for c in EST})
frow(68, 'cfi', 'Cash from investing', '', {**hv('cfi'), **{c: f'={c}66+{c}67' for c in EST}}, kind='bold')
frow(70, 'cf_eq', 'Equity raised (net of IPO expenses)', '', {c: f'={AS("ipo", c)}-{AS("ipo_exp", c)}' for c in EST})
frow(71, 'cf_debt', 'Change in base debt', '', {c: f'=({AS("ltd", c)}+{AS("std", c)})-({COLS[COLS.index(c)-1]}43+{COLS[COLS.index(c)-1]}44-{COLS[COLS.index(c)-1]}99)' for c in EST})
frow(72, 'cf_intp', 'Interest paid', '', {c: f'=-{c}25' for c in EST})
frow(73, 'cf_div', 'Dividends paid', '', {c: f'=-{AS("dps", c)}*{c}121' for c in EST})
frow(74, 'cf_rev', 'Change in revolver', '', {c: f'={c}99-{COLS[COLS.index(c)-1]}99' for c in EST})
frow(75, 'cff', 'Cash from financing', '', {**hv('cff'), **{c: f'=SUM({c}70:{c}74)' for c in EST}}, kind='bold')
frow(77, 'ncf', 'Net change in cash', '', {c: f'={c}64+{c}68+{c}75' for c in EST}, kind='bold')
frow(78, 'fcf', 'Free cash flow (CFO + capex)', '', {c: f'={c}64+{c}66' for c in COLS}, kind='bold')
fs['B79'] = 'History: cash flow lines are as reported (restated); FY27E-FY30E built from the balance sheet.'; fs['B79'].font = NOTE
# cash plug / revolver block (rows 95-99)
fs['B95'] = 'Cash and revolver mechanics'; fs['B95'].font = BOLD
frow(96, 'pre', 'Cash before revolver', '', {c: f'={COLS[COLS.index(c)-1]}48+{c}64+{c}68+{c}70+{c}71+{c}72+{c}73-{COLS[COLS.index(c)-1]}99' for c in EST})
frow(97, 'cash_end', 'Closing cash', '', {c: f'={c}96+{c}99' for c in EST}, kind='bold')
frow(98, 'cfchk', 'CHECK: opening cash + net change - closing cash (must be 0)', '', {c: f'=ROUND({COLS[COLS.index(c)-1]}48+{c}77-{c}97,3)' for c in EST}, NUM2, 'check')
frow(99, 'revolver', 'Revolver drawn (year end)', '', {**{c: 0 for c in HIST}, **{c: f'=MAX(0,{AS("mincash", c)}-{c}96)' for c in EST}})
# ratios
header(fs, 102, 'Ratios', '')
frow(103, 'inv_days', 'Inventory days (of revenue)', 'days', {c: f'={c}46/{c}6*365' for c in COLS}, NUM0)
frow(104, 'rec_days', 'Receivable days (of revenue)', 'days', {c: f'={c}47/{c}6*365' for c in COLS}, NUM0)
frow(105, 'pay_days', 'Payable days (of materials)', 'days', {c: f'={c}39/{c}9*365' for c in COLS}, NUM0)
frow(106, 'nwc_days', 'Net working capital days (of revenue)', 'days', {c: f'=({c}46+{c}47+{c}49+{c}50-{c}39-{c}40)/{c}6*365' for c in COLS}, NUM0)
frow(108, 'nd', 'Net debt (negative = net cash)', 'Rs. mn', {c: f'={c}43+{c}44-{c}48' for c in COLS})
frow(109, 'nde', 'Net debt / equity', 'x', {c: f'={c}108/{c}42' for c in COLS}, NUM2)
frow(110, 'ndebitda', 'Net debt / EBITDA', 'x', {c: f'={c}108/{c}14' for c in COLS}, NUM2)
frow(111, 'cfopat', 'CFO / PAT', 'x', {c: f'={c}64/{c}31' for c in COLS}, NUM2)
frow(113, 'npm', 'DuPont: net margin', '%', {c: f'={c}31/{c}6' for c in COLS}, PCT, 'ratio')
frow(114, 'at', 'DuPont: asset turnover (revenue / average assets)', 'x', {c: f'={c}6/AVERAGE({COLS[COLS.index(c)-1]}55,{c}55)' for c in COLS[1:]}, NUM2)
frow(115, 'em2', 'DuPont: equity multiplier (average assets / average equity)', 'x', {c: f'=AVERAGE({COLS[COLS.index(c)-1]}55,{c}55)/AVERAGE({COLS[COLS.index(c)-1]}42,{c}42)' for c in COLS[1:]}, NUM2)
frow(116, 'roe', 'ROE (on average equity)', '%', {c: f'={c}113*{c}114*{c}115' for c in COLS[1:]}, PCT, 'bold')
frow(117, 'roce', 'RoCE, pre-tax (EBIT / average equity + debt)', '%', {c: f'={c}22/AVERAGE({COLS[COLS.index(c)-1]}42+{COLS[COLS.index(c)-1]}43+{COLS[COLS.index(c)-1]}44,{c}42+{c}43+{c}44)' for c in COLS[1:]}, PCT)
header(fs, 119, 'Per share', '')
frow(121, 'shares', 'Shares outstanding (year end)', 'mn', {**{c: v for c, v in zip(HIST, H['sh'])}, **{c: f'={COLS[COLS.index(c)-1]}121+{AS("sh_new", c)}' for c in EST}}, NUM2)
frow(122, 'eps', 'EPS', 'Rs.', {c: f'={c}31/{c}121' for c in COLS}, NUM1, 'bold')
frow(123, 'bvps', 'BVPS', 'Rs.', {c: f'={c}42/{c}121' for c in COLS}, NUM1)
frow(124, 'dps', 'DPS', 'Rs.', {**{c: 0 for c in HIST}, **{c: f'={AS("dps", c)}' for c in EST}}, NUM1)
frow(125, 'eps_post', 'memo: EPS on post-IPO share count (13.452 mn)', 'Rs.', {c: f'={c}31/13.452' for c in COLS}, NUM1)
fs['B126'] = 'Pre-IPO EPS uses year-end shares (FY23 1.5 mn; FY24-26 9.9 mn), so FY23-FY26 EPS is not comparable with FY27E onwards; use row 125.'; fs['B126'].font = NOTE
fs.freeze_panes = 'D5'

# =====================================================================================
# 3. QTRLY (half-yearly: SME reporting)
# =====================================================================================
q = wb.create_sheet('Qtrly')
q.sheet_view.showGridLines = False
QC = ['C', 'D', 'E', 'F', 'G', 'H']
QY = ['1HFY26A', '2HFY26A', '1HFY27A', '2HFY27E', 'FY26A', 'FY27E']
for r in range(1, 40):
    for c in range(1, 10):
        q.cell(r, c).fill = GREY; q.cell(r, c).font = BLACK
q.column_dimensions['A'].width = 2.5; q.column_dimensions['B'].width = 42
for c in QC: q.column_dimensions[c].width = 11
q['B1'] = 'Qualiance International - half-yearly P&L, Rs. mn (NSE SME: results are half-yearly only)'; q['B1'].font = f(bold=True, size=11)
q['B2'] = 'Audited / limited-review figures (1HFY27 filing, 30-Oct-2026). 2HFY27E = FY27E (Financials) minus 1HFY27A. FY26 here is audited (Financials uses restated).'; q['B2'].font = NOTE
for y, c in zip(QY, QC):
    x = q[f'{c}4']; x.value = y; x.font = BOLD; x.alignment = Alignment(horizontal='right')
q['B4'] = 'Half-year P&L, Rs. mn'; q['B4'].font = BOLD
for cc in range(2, 9):
    q.cell(4, cc).border = Border(bottom=THIN)
HYD = {  # 1HFY26 audited, 2HFY26 audited, 1HFY27 (Rs. crore x 10)
    'rev': [384.624, 384.287, 309.745], 'mat': [173.486, 159.370, 151.857], 'emp': [87.657, 85.26, 60.967], 'oth': [48.387, 46.121, 44.284],
    'oi': [18.776, 21.407, 13.034], 'dep': [5.402, 5.772, 5.249], 'int': [16.36, 21.02, 9.993], 'exc': [-14.811, 0, 0], 'tax': [4.845, 33.911, 13.042]}
qrows = [(6, 'rev', 'Revenue from operations', 'bold'), (7, 'rev_g', 'growth, yoy', 'ratio'), (9, 'mat', 'Materials (incl. change in stock)', 'normal'),
         (10, 'emp', 'Employee cost', 'normal'), (11, 'oth', 'Other expenses', 'normal'), (13, 'ebitda', 'EBITDA', 'bold'), (14, 'em', 'margin %', 'ratio'),
         (16, 'oi', 'Other income', 'normal'), (17, 'dep', 'Depreciation', 'normal'), (18, 'int', 'Interest', 'normal'), (19, 'exc', 'Exceptional / prior-period', 'normal'),
         (20, 'pbt', 'PBT', 'bold'), (21, 'tax', 'Tax', 'normal'), (22, 'tr', 'tax rate %', 'ratio'), (24, 'pat', 'PAT', 'bold'), (25, 'pm', 'margin %', 'ratio'), (26, 'pg', 'PAT growth, yoy', 'ratio')]
fsmap = {'rev': 6, 'mat': 9, 'emp': 10, 'oth': 11, 'oi': 18, 'dep': 20, 'int': 25, 'exc': 26, 'tax': 28}
for r, k, lab, kind in qrows:
    q.cell(r, 2, ('   ' + lab) if kind == 'ratio' else lab).font = {'bold': BOLD, 'ratio': RED_I}.get(kind, BLACK)
    for i, c in enumerate(QC):
        fm = PCT if kind == 'ratio' else NUM0
        v = None
        if k in HYD:
            if i < 3:
                v = HYD[k][i]
            elif i == 3:
                v = f'=Financials!H{fsmap[k]}-E{r}'
            elif i == 4:
                v = f'=C{r}+D{r}'
            else:
                v = f'=Financials!H{fsmap[k]}'
        elif k == 'ebitda':
            v = f'={c}6-{c}9-{c}10-{c}11'
        elif k == 'pbt':
            v = f'={c}13+{c}16-{c}17-{c}18+{c}19'
        elif k == 'pat':
            v = f'={c}20-{c}21'
        elif k == 'em':
            v = f'={c}13/{c}6'
        elif k == 'tr':
            v = f'={c}21/{c}20'
        elif k == 'pm':
            v = f'={c}24/{c}6'
        elif k == 'rev_g':
            v = {2: '=E6/C6-1', 3: '=F6/D6-1', 5: '=H6/G6-1'}.get(i)
        elif k == 'pg':
            v = {2: '=E24/C24-1', 3: '=F24/D24-1', 5: '=H24/G24-1'}.get(i)
        if v is not None:
            x = q[f'{c}{r}']; x.value = v; x.number_format = fm
            x.font = RED_I if kind == 'ratio' else (BOLD if kind == 'bold' else (GRN if isinstance(v, str) and v.startswith('=Financials') else BLACK))
q['B28'] = 'CHECK: FY26A PAT vs audited Rs.106.69 mn (must be ~0)'; q['B28'].font = RED_B
q['G28'] = '=ROUND(G24-106.69,1)'; q['G28'].font = RED_B
q['B29'] = 'Exceptional: 1HFY26 audited carries a Rs.14.8 mn prior-period charge that the restatement moves to earlier years.'; q['B29'].font = NOTE

# =====================================================================================
# 4. VALUATION (matrix in the investor's layout)
# =====================================================================================
v = wb.create_sheet('Valuation')
v.sheet_view.showGridLines = False
v.column_dimensions['A'].width = 6; v.column_dimensions['B'].width = 36; v.column_dimensions['C'].width = 18
for c in 'DEFGHIJ': v.column_dimensions[c].width = 10
v.column_dimensions['K'].width = 50
VC = ['D', 'E', 'F', 'G', 'H', 'I', 'J']
VY = ['FY24', 'FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
FC = dict(zip(VC, ['E', 'F', 'G', 'H', 'I', 'J', 'K']))  # valuation col -> Financials col
v['B2'] = 'CMP'; v['B2'].font = f(color='366092'); v['B2'].fill = LBLUE
v['C2'] = 137.10; v['C2'].font = BLUE; v['C2'].number_format = NUM2; v['C2'].fill = LBLUE
v['D2'] = '<<Please check: NSE close 8-Nov-2026; Screener close 27-Nov-2026 Rs.126.00>>'; v['D2'].font = f(color='FF0000')
v['B3'] = 'No of Shares (mn)'; v['B3'].font = BOLD; v['B3'].fill = LBLUE
v['C3'] = '=Financials!H121'; v['C3'].number_format = NUM2; v['C3'].fill = LBLUE
v['B4'] = 'Market Cap (Rs. mn)'; v['B4'].font = BOLD; v['B4'].fill = LBLUE
v['C4'] = '=C2*C3'; v['C4'].number_format = NUM0; v['C4'].fill = LBLUE
r = 6
v.cell(r, 2, 'Qualiance International - Valuation Matrix').font = WHITE_B
for cc in range(2, 11): v.cell(r, cc).fill = BAND
r = 7
for y, c in zip(VY, VC):
    x = v[f'{c}{r}']; x.value = y; x.font = f(color='366092'); x.alignment = Alignment(horizontal='right')
for cc in range(2, 11): v.cell(r, cc).border = Border(bottom=THIN)


def vrow(r, mult, label, unit, fm, f_template, bold=False, mult_fmt=None):
    if mult is not None:
        x = v.cell(r, 1, mult); x.font = BLUE; x.number_format = mult_fmt or '0'
    v.cell(r, 2, label).font = BOLD if bold or label.startswith('-Target') else BLACK
    v.cell(r, 3, unit).font = BLACK
    for c in VC:
        x = v[f'{c}{r}']; x.value = f_template.format(c=c, fc=FC[c], r=r); x.number_format = fm
    for cc in range(2, 11): v.cell(r, cc).border = Border(bottom=HAIR)


v['B8'] = 'P/E methodology'; v['B8'].font = BOLD
vrow(9, None, 'EPS (on post-IPO shares)', 'Rs./ share', NUM1, '=Financials!{fc}125')
vrow(10, None, 'At CMP of Rs.137.10/share', 'implied P/E', NUM1, '=$C$2/{c}9')
vrow(11, 15, '-Target Price @15x P/E', 'Rs./ share', NUM0, '=$A{r}*{c}9')
vrow(12, 20, '-Target Price @20x P/E', 'Rs./ share', NUM0, '=$A{r}*{c}9')
vrow(13, 25, '-Target Price @25x P/E', 'Rs./ share', NUM0, '=$A{r}*{c}9')
v['B15'] = 'EV/EBITDA methodology'; v['B15'].font = BOLD
vrow(16, None, 'EBITDA', 'Rs. mn', NUM0, '=Financials!{fc}14')
vrow(17, None, 'At CMP of Rs.137.10/share', 'implied EV/ EBITDA', NUM1, '=($C$4+Financials!{fc}108)/{c}16')
for rr_, m_ in ((18, 10), (19, 12), (20, 14)):
    v.cell(rr_, 1, m_).font = BLUE
    v.cell(rr_, 2, f'-Target Price @{m_}x EV/ EBITDA').font = BOLD
    v.cell(rr_, 3, 'Rs./ share').font = BLACK
    for c in VC:
        pfc = COLS[COLS.index(FC[c]) - 1]
        x = v[f'{c}{rr_}']; x.value = f'=($A{rr_}*{c}16-Financials!{pfc}108)/13.452'; x.number_format = NUM0
    for cc in range(2, 11): v.cell(rr_, cc).border = Border(bottom=HAIR)
v['B21'] = 'EV/EBITDA targets deduct net debt at the previous year end and divide by post-IPO shares (13.452 mn).'; v['B21'].font = NOTE
v['B23'] = 'P/BV methodology'; v['B23'].font = BOLD
vrow(24, None, 'BVPS (on post-IPO shares)', 'Rs./share', NUM1, '=Financials!{fc}42/13.452')
vrow(25, None, 'At CMP of Rs.137.10/share', 'implied P/BV', NUM1, '=$C$2/{c}24')
vrow(26, 1.5, '-Target Price @1.5x P/BV', 'Rs./ share', NUM0, '=$A{r}*{c}24', mult_fmt='0.0')
vrow(27, 2.0, '-Target Price @2.0x P/BV', 'Rs./ share', NUM0, '=$A{r}*{c}24', mult_fmt='0.0')
vrow(28, 2.5, '-Target Price @2.5x P/BV', 'Rs./ share', NUM0, '=$A{r}*{c}24', mult_fmt='0.0')
for cell in ('I12', 'I19', 'I27'):
    v[cell].fill = YEL
# target summary
r = 31
v.cell(r, 2, 'Target price').font = WHITE_B
for cc in range(2, 11): v.cell(r, cc).fill = BAND
items = [('Valuation basis', 'P/E on FY29E EPS', None), ('Target P/E (x)', 20, '0.0'), ('FY29E EPS (Rs.)', '=I9', NUM1), ('Target price (Rs.)', '=C33*C34', NUM0),
         ('CMP (Rs.)', '=C2', NUM2), ('Upside / (downside)', '=C35/C36-1', PCT),
         ('Rating', '=IF(C37>0.15,"BUY",IF(C37>=-0.05,"HOLD","SELL"))', None),
         ('Cross-check: EV/EBITDA @12x FY29E', '=I19', NUM0), ('Cross-check: P/BV @2.0x FY29E', '=I27', NUM0)]
for i, (lab, val, fm) in enumerate(items):
    rr = 32 + i
    v.cell(rr, 2, lab).font = BOLD if i in (3, 5, 6) else BLACK
    x = v.cell(rr, 3, val); x.font = BLUE if i == 1 else (BOLD if i in (3, 5, 6) else BLACK)
    if fm: x.number_format = fm
    for cc in range(2, 4): v.cell(rr, cc).border = Border(bottom=HAIR)
v['K33'] = 'Investor choice 29-Nov-2026: 20x FY29E (peer trailing P/E: Gokaldas 42.7x, S P Apparels 21.6x, KPR 40.0x, Pearl 36.3x; Screener 27-Nov-2026).'
v['K33'].font = NOTE
# peers table
r = 43
v.cell(r, 2, 'Peers: multiples and DuPont (Screener, consolidated; prices 27-Nov-2026; FY26 DuPont on average balances)').font = WHITE_B
for cc in range(2, 11): v.cell(r, cc).fill = BAND
ph = ['Company', 'P/E (x)', 'EV/EBITDA (x)', 'P/BV (x)', 'Net margin', 'Asset turnover', 'Equity mult.', 'ROE FY26']
for j, t in enumerate(ph):
    x = v.cell(44, 2 + j, t); x.font = BOLD; x.border = Border(bottom=THIN); x.alignment = Alignment(horizontal='right' if j else 'left', wrap_text=True)
v.row_dimensions[44].height = 26
v['D38'] = 'BUY above +15%, HOLD -5% to +15%, SELL below -5%'; v['D38'].font = NOTE
peers = [('Gokaldas Exports', 42.7, 16.7, 2.54, 0.025, 1.01, 1.86, 0.047), ('S P Apparels', 21.6, 12.1, 2.29, 0.064, 1.04, 1.69, 0.112),
         ('KPR Mill', 40.0, 26.6, 6.7, 0.130, 1.04, 1.20, 0.162), ('Pearl Global', 36.3, 24.2, 8.0, 0.054, 1.72, 2.23, 0.206)]
for i, pr in enumerate(peers):
    rr = 45 + i
    for j, val in enumerate(pr):
        x = v.cell(rr, 2 + j, val); x.font = BLUE if j else BLACK
        x.number_format = ['@', '0.0', '0.0', '0.00', PCT, '0.00', '0.00', PCT][j]
rr = 49
v.cell(rr, 2, 'Qualiance (FY26, pre-IPO)').font = BOLD
for j, (val, fm) in enumerate([('=C2/Financials!G125', '0.0'), (None, None), ('=C2/(Financials!G42/13.452)', '0.00'), ('=Financials!G113', PCT),
                               ('=Financials!G114', '0.00'), ('=Financials!G115', '0.00'), ('=Financials!G116', PCT)]):
    if val:
        x = v.cell(rr, 3 + j, val); x.number_format = fm; x.font = BOLD
v['B50'] = 'EV/EBITDA for peers derived from Screener figures; check all peer multiples on Bloomberg. Qualiance P/E and P/BV at CMP on FY26 post-IPO shares.'
v['B50'].font = NOTE

# =====================================================================================
# 5. FINSUMM (abridged financial statements)
# =====================================================================================
s = wb.create_sheet('FinSumm', 0)
s.sheet_view.showGridLines = False
s.column_dimensions['A'].width = 2.5; s.column_dimensions['B'].width = 40
for c in COLS: s.column_dimensions[c].width = 10
for rr in range(1, 60):
    for cc in range(1, 12):
        s.cell(rr, cc).font = BLACK
s['B1'] = 'Qualiance International Ltd (NSE SME: QUALIANCE) - Abridged financial statements'; s['B1'].font = f(bold=True, size=11)
s['B2'] = '=TEXT(Valuation!C2,"0.00")&" CMP | Target Rs."&TEXT(Valuation!C35,"0")&" | Upside "&TEXT(Valuation!C37,"0%")&" | Rating "&Valuation!C38'
s['B2'].font = BOLD


def band(rr, title):
    s.cell(rr, 2, title).font = WHITE_B
    for cc in range(2, 12): s.cell(rr, cc).fill = BAND
    for y, c in zip(YEARS, COLS):
        x = s[f'{c}{rr}']; x.value = y; x.font = WHITE_B; x.alignment = Alignment(horizontal='right')


lines = [('P&L, Rs. mn', None), ('Revenue', 6), ('EBITDA', 14), ('Depreciation', 20), ('Other income', 18), ('Interest expense', 25), ('PBT', 27), ('Tax', 28), ('PAT', 31), ('EPS (post-IPO shares, Rs.)', 125),
         ('Balance sheet, Rs. mn', None), ('Net worth', 42), ('Total debt', 37), ('Cash', 48), ('Net debt', 108), ('Net block', 51), ('Net working capital (days)', 106), ('Total assets', 55),
         ('Cash flow, Rs. mn', None), ('Cash from operations', 64), ('Capex', 66), ('Free cash flow', 78), ('Equity raised', 70),
         ('Key variables', None), ('Pieces, existing plant (lakh)', 'A:pcs1'), ('Pieces, new factory (lakh)', 'A:pcs2'), ('Price per piece, existing (Rs.)', 'A:px1'), ('Price per piece, new (Rs.)', 'A:px2'),
         ('Growth and margins', None), ('Revenue growth', 7), ('EBITDA margin', 15), ('PAT margin', 32), ('Returns', None), ('ROE', 116), ('RoCE (pre-tax)', 117), ('CFO / PAT', 111)]
rr = 4
for lab, src in lines:
    if src is None:
        band(rr, lab); rr += 1; continue
    s.cell(rr, 2, lab).font = BLACK
    for c in COLS:
        if isinstance(src, str) and src.startswith('A:'):
            if c in HIST[:1]:
                continue
            val = f'=Assumptions!{c}{R[src[2:]]}'
        else:
            val = f'=Financials!{c}{src}'
        x = s[f'{c}{rr}']; x.value = val
        x.number_format = PCT if lab in ('Revenue growth', 'EBITDA margin', 'PAT margin', 'ROE', 'RoCE (pre-tax)') else (NUM2 if 'lakh' in lab or 'CFO' in lab else (NUM1 if 'EPS' in lab else NUM0))
        x.font = RED_I if x.number_format == PCT and lab in ('Revenue growth', 'EBITDA margin', 'PAT margin') else BLACK
    for cc in range(2, 12): s.cell(rr, cc).border = Border(bottom=HAIR)
    rr += 1
s.freeze_panes = 'D4'

# ---- reorder the balance sheet into house order (equity, debt, other liabilities; then assets) ----
import re, copy
MAP = {36: 36, 37: 41, 38: 37, 39: 43, 40: 44, 41: 42, 42: 38, 43: 39, 44: 40, 45: 45,
       46: 50, 47: 51, 48: 52, 49: 53, 50: 54, 51: 46, 52: 47, 53: 48, 54: 49, 55: 55}
LOCAL = re.compile(r'(?<![!A-Za-z$])(\$?)([A-L])(\$?)(\d+)(?![\d(])')
FREF = re.compile(r'Financials!(\$?)([A-L])(\$?)(\d+)')
def _m(mo):
    n = int(mo.group(4)); n2 = MAP.get(n, n)
    return f'{mo.group(1)}{mo.group(2)}{mo.group(3)}{n2}'
def _mf(mo):
    n = int(mo.group(4)); n2 = MAP.get(n, n)
    return f'Financials!{mo.group(1)}{mo.group(2)}{mo.group(3)}{n2}'
for ws in wb.worksheets:
    for row_ in ws.iter_rows():
        for cell in row_:
            val = cell.value
            if not (isinstance(val, str) and val.startswith('=')):
                continue
            if ws.title == 'Financials':
                val = re.sub(r'([A-L])46:([A-L])54', r'\1@@A:\2@@B', val)
                parts = re.split(r'([A-Za-z_]+!\$?[A-L]\$?\d+(?::\$?[A-L]\$?\d+)?)', val)
                out = []
                for part in parts:
                    if re.match(r'[A-Za-z_]+!', part):
                        out.append(part)
                    else:
                        out.append(LOCAL.sub(_m, part))
                val = ''.join(out).replace('@@A', '46').replace('@@B', '54')
            else:
                val = FREF.sub(_mf, val)
            cell.value = val
fsw = wb['Financials']
snap = {}
for old in MAP:
    snap[old] = [(copy.copy(fsw.cell(old, c).value), copy.copy(fsw.cell(old, c)._style)) for c in range(1, 13)]
for old, new in MAP.items():
    for c in range(1, 13):
        val, st = snap[old][c - 1]
        cell = fsw.cell(new, c); cell.value = val; cell._style = st
fsw['B41'] = 'Total debt'
wb.move_sheet('Assumptions', offset=-(wb.sheetnames.index('Assumptions') - 1))
wb.save(OUT)
print('saved', OUT, wb.sheetnames, 'Assumptions rows', R)
