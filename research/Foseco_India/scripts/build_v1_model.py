"""Foseco India - single-case model v1 in the investor's JSW house format.
Assumptions proposed by us (notes/assumptions_proposed.md), not yet agreed with the investor.
History (Rs. lakh in the filings, converted to Rs. mn here):
  FY23 = Annual Report 2024 comparatives (standalone; no subsidiary then); FY24 = AR2025 comparatives (restated groupings);
  FY25 = AR2025 consolidated (FCIL consolidated from 12-Nov-2025); quarters from the Q3FY26 results filing (6-Nov-2026).
Year ends 31 December (FY25 = Jan-Dec 2025).
Run: python3 -I build_v1_model.py -> ../FOSECO_Model_v1.xlsx"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

BASE = '/home/user/Power/research/Foseco_India'
OUT = f'{BASE}/FOSECO_Model_v1.xlsx'
A = 'Arial'
GREY = PatternFill('solid', fgColor='F2F2F2'); BAND = PatternFill('solid', fgColor='366092')
LBLUE = PatternFill('solid', fgColor='DCE6F1'); YEL = PatternFill('solid', fgColor='FFFF00')
THIN = Side(style='thin', color='000000'); HAIR = Side(style='hair', color='A6A6A6')
NUM0 = '#,##0_);(#,##0);"-"_)'; NUM1 = '#,##0.0_);(#,##0.0);"-"_)'; NUM2 = '#,##0.00_);(#,##0.00);"-"_)'
PCT = '0.0%;(0.0%);"-"'
YEARS = ['FY23', 'FY24', 'FY25', 'FY26E', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
COLS = ['D', 'E', 'F', 'G', 'H', 'I', 'J', 'K']
HIST, EST = COLS[:3], COLS[3:]
prev = lambda c: COLS[COLS.index(c) - 1]
L = lambda x: x / 10.0  # Rs. lakh -> Rs. mn


def f(bold=False, italic=False, color='000000', size=9):
    return Font(name=A, size=size, bold=bold, italic=italic, color=color)


BLACK = f(); BOLD = f(bold=True); BLUE = f(color='0000FF'); RED_I = f(italic=True, color='FF0000')
RED_B = f(bold=True, color='FF0000'); GRN = f(color='008000'); NOTE = f(italic=True, color='595959', size=8)
WHITE_B = f(bold=True, color='FFFFFF')
wb = openpyxl.Workbook(); wb.remove(wb.active)


def sheet(name, ncols=13, nrows=110, widths=None):
    ws = wb.create_sheet(name); ws.sheet_view.showGridLines = False
    for r in range(1, nrows + 1):
        for c in range(1, ncols + 1):
            ws.cell(r, c).fill = GREY; ws.cell(r, c).font = BLACK
    w = {'A': 2.5, 'B': 50, 'C': 9, 'L': 2}
    w.update({c: 10 for c in COLS})
    if widths:
        w.update(widths)
    for k, val in w.items():
        ws.column_dimensions[k].width = val
    return ws


def header(ws, r, title):
    ws.cell(r, 2, title).font = BOLD
    for y, c in zip(YEARS, COLS):
        x = ws[f'{c}{r}']; x.value = y; x.font = BOLD; x.alignment = Alignment(horizontal='right')
    for cc in range(2, 12):
        ws.cell(r, cc).border = Border(bottom=THIN)


def put(ws, r, label, unit='', vals=None, fmt=NUM0, kind='normal', note=None):
    lab = ws.cell(r, 2, ('   ' + label) if kind in ('ratio', 'sub') else label)
    lab.font = {'bold': BOLD, 'ratio': RED_I, 'check': RED_B}.get(kind, BLACK)
    ws.cell(r, 3, unit).font = BLACK
    for c, val in (vals or {}).items():
        x = ws[f'{c}{r}']; x.value = val; x.number_format = fmt
        x.font = {'ratio': RED_I, 'bold': BOLD, 'check': RED_B}.get(kind, BLACK)
    if note:
        ws.cell(r, 13, note).font = NOTE


# =====================================================================================
# 1. ASSUMPTIONS
# =====================================================================================
a = sheet('Assumptions', widths={'M': 95})
a['B1'] = 'Foseco India - Assumptions (single case; proposed 22-Dec-2026, to be discussed with the investor)'; a['B1'].font = f(bold=True, size=11)
a['B2'] = ('Blue = input. Black = formula / reported history. Rs. mn. Year ends 31 December (FY25 = Jan-Dec 2025). '
           'FY26E = 9 months actual + Q4 estimate (see Qtrly). FCIL = Foseco Crucible (India), ex-Morganite, 75% owned from 12-Nov-2025.'); a['B2'].font = NOTE
R = {}; row = [4]


def arow(key, label, unit, hv=None, ev=None, fmt=NUM0, kind='normal', note=None):
    r = row[0]; vals = {}
    vals.update(hv or {}); vals.update(ev or {})
    put(a, r, label, unit, vals, fmt, kind, note)
    for c, val in (ev or {}).items():
        if not (isinstance(val, str) and str(val).startswith('=')):
            a[f'{c}{r}'].font = BLUE
    R[key] = r; row[0] += 1
    return r


def gap(title=None):
    row[0] += 1
    if title:
        header(a, row[0], title); row[0] += 1


H3 = lambda vals: dict(zip(HIST, vals))
header(a, row[0], 'Revenue by business'); row[0] += 1
arow('fs', 'Foseco standalone (foundry consumables)', 'Rs. mn', H3([L(47740.90), L(52478.39), L(60401.65)]), None, NUM0, 'bold')
arow('fs_g', 'growth', '%', {c: f'={c}{R["fs"]}/{prev(c)}{R["fs"]}-1' for c in HIST[1:]},
     {'G': 0.193, 'H': 0.13, 'I': 0.12, 'J': 0.11, 'K': 0.11}, PCT, 'ratio',
     note='FY23-25: +17% / +9.9% / +15.1%; 9MFY26 +19.1% (Q3 +31.7%, helped by traded goods: purchases Rs.54.7 cr vs Rs.18.2 cr in 9MFY25). '
          'FY26E +19.3% implies Q4 +20%. Then 13/12/11/11%: castings volume ~6-8% plus price, mix and new products. No guidance published.')
arow('fc', 'FCIL crucibles (consolidated from 12-Nov-2025)', 'Rs. mn', H3([0, 0, L(3940.20)]), None, NUM0, 'bold',
     note='FY25 = 1.6 months only. FCIL full year to Mar-26: Rs.172 cr; 9MFY26 (Jan-Sep 2026) in consolidation Rs.141.8 cr.')
arow('fc_g', 'growth (FY26E: Rs. mn input)', '%', None, {'G': 1950, 'H': 0.10, 'I': 0.10, 'J': 0.09, 'K': 0.09}, PCT, 'ratio',
     note='FY26E Rs.195 cr = 9M Rs.141.8 cr + Q4 ~Rs.53 cr (Dec-25 quarter Rs.46 cr +15%). Then 10/10/9/9%: FCIL grew 1-9% a year in FY23-26 (Mar years); now sold through Foseco\'s channel.')
a[f'G{R["fc_g"]}'].number_format = NUM0
arow('mh', 'Mehsana crucible unit (from Vesuvius India; pending GIDC approval)', 'Rs. mn', None, {'G': 0, 'H': 100, 'I': 250, 'J': 275, 'K': 300}, NUM0, 'bold',
     note='Bought for Rs.43.25 cr (board approval 13-Aug-2026, Q3 note 5). Revenue not disclosed: our guess Rs.10 cr in FY27E (half year), Rs.25 cr in FY28E, then +10%.')
for c in EST:
    a[f'{c}{R["fs"]}'] = f'={prev(c)}{R["fs"]}*(1+{c}{R["fs_g"]})'; a[f'{c}{R["fs"]}'].number_format = NUM0; a[f'{c}{R["fs"]}'].font = BOLD
    a[f'{c}{R["fc"]}'] = f'=G{R["fc_g"]}' if c == 'G' else f'={prev(c)}{R["fc"]}*(1+{c}{R["fc_g"]})'
    a[f'{c}{R["fc"]}'].number_format = NUM0; a[f'{c}{R["fc"]}'].font = BOLD
arow('rev', 'Revenue from operations', 'Rs. mn', None, {c: f'={c}{R["fs"]}+{c}{R["fc"]}+{c}{R["mh"]}' for c in COLS}, NUM0, 'bold')
for c in COLS:
    a[f'{c}{R["rev"]}'].font = BOLD
arow('rev_g', 'growth', '%', None, {c: f'={c}{R["rev"]}/{prev(c)}{R["rev"]}-1' for c in COLS[1:]}, PCT, 'ratio')
for c in COLS[1:]:
    a[f'{c}{R["rev_g"]}'].font = RED_I
arow('rev_chk', 'CHECK: businesses vs reported revenue (history, must be 0)', 'Rs. mn', {c: f'=ROUND({c}{R["rev"]}-Financials!{c}6,1)' for c in HIST}, None, NUM1, 'check')

gap('EBITDA margin by business')
arow('fs_m', 'Foseco standalone EBITDA margin', '%', H3([6965.29 / 47740.90, 9026.33 / 52478.39, 10613.93 / 60401.65]),
     {'G': 0.176, 'H': 0.175, 'I': 0.175, 'J': 0.175, 'K': 0.175}, PCT,
     note='FY23-25: 14.6% / 17.2% / 17.6%; 9MFY26 17.7%. Held at 17.5%: more traded goods (lower margin) offset by operating leverage. '
          'Includes royalty (4.7%) and consultancy fees (2.0%) to the Vesuvius group: 6.7% of revenue.')
arow('fc_m', 'FCIL EBITDA margin', '%', {'F': 1778.86 / 3940.20}, {'G': 0.37, 'H': 0.32, 'I': 0.32, 'J': 0.32, 'K': 0.32}, PCT,
     note='In consolidation: 45% in FY25 (1.6 months), 38% in 9MFY26. FCIL\'s own OPM: 24% FY25 (Mar), 27% FY26 (Mar), 33% TTM. '
          'We take 37% for FY26E and 32% after: below today, as the step-up has not been explained (lower group charges? mix?).')
arow('mh_m', 'Mehsana unit EBITDA margin', '%', None, {c: 0.20 for c in EST}, PCT, note='Our guess; nothing disclosed.')
arow('fc_ebitda', 'memo: FCIL EBITDA', 'Rs. mn', {'F': L(1778.86)}, {c: f'={c}{R["fc"]}*{c}{R["fc_m"]}' for c in EST}, NUM0)

gap('Other income, depreciation, tax, minority interest')
arow('yld', 'Other income, % of opening cash and bank', '%', None, {'G': 0.079, 'H': 0.07, 'I': 0.07, 'J': 0.07, 'K': 0.07}, PCT,
     note='FY26E 7.9% calibrated to 9MFY26 other income Rs.19.6 cr (interest, exchange gains); 7.0% after.')
arow('dep_r', 'Depreciation on own assets, % of (opening block + half capex)', '%', None, {c: 0.09 for c in EST}, PCT,
     note='9MFY26 depreciation Rs.25.2 cr incl. FCIL and amortisation of acquired intangibles.')
arow('ppa', 'Amortisation of acquired intangibles (FCIL deal)', 'Rs. mn', None, {c: 115 for c in EST}, NUM0,
     note='Acquired intangibles Rs.155 cr at Dec-25 (customer relationships, brand). Our estimate ~Rs.11.5 cr a year; to be checked in the AR26 note.')
arow('fin', 'Finance costs', 'Rs. mn', None, {'G': 3, 'H': 3, 'I': 3, 'J': 3, 'K': 3}, NUM1, note='Leases only; no borrowings.')
arow('exc', 'Exceptional items (+ = gain)', 'Rs. mn', None, {'G': 21.64, 'H': 0, 'I': 0, 'J': 0, 'K': 0}, NUM1,
     note='9MFY26 consolidated: +Rs.2.2 cr (FCIL open-offer shares bought and resold). FY25: Rs.21.7 cr of deal costs.')
arow('tax', 'Tax rate', '%', None, {'G': 0.25, 'H': 0.26, 'I': 0.26, 'J': 0.26, 'K': 0.26}, PCT, note='9MFY26 25.0% (deferred-tax credit); FY25 29.1% (deal costs not deductible).')
arow('fc_dep', 'FCIL own depreciation (for minority share)', 'Rs. mn', None, {'G': 120, 'H': 130, 'I': 140, 'J': 150, 'K': 160}, NUM0, note='FCIL ~Rs.3 cr a quarter.')
arow('nci', 'Minority share of FCIL', '%', None, {c: 0.25 for c in EST}, PCT, note='Foseco owns 75% (the SEBI cap for a listed subsidiary); 25% public.')

gap('Working capital (days of revenue)')
arow('inv_d', 'Inventory', 'days', {'F': None}, {c: 28 for c in EST}, NUM0, note='FY24 26 days (standalone); Dec-25 25 days on pro-forma revenue incl. full-year FCIL.')
arow('rec_d', 'Trade receivables', 'days', None, {c: 80 for c in EST}, NUM0, note='FY24 85 days; Dec-25 72 days pro-forma.')
arow('oca_d', 'Other current assets', 'days', None, {c: 8 for c in EST}, NUM0)
arow('pay_d', 'Trade payables', 'days', None, {c: 78 for c in EST}, NUM0, note='FY24 85 days of revenue (about 160 days of materials); Dec-25 73 days pro-forma. Suppliers fund the business.')
arow('ocl_d', 'Other liabilities and provisions', 'days', None, {c: 16 for c in EST}, NUM0)

gap('Capex, acquisitions, dividends, shares')
arow('capex', 'Capex', 'Rs. mn', None, {'G': 350, 'H': 400, 'I': 400, 'J': 450, 'K': 450}, NUM0, note='FY24 Rs.15.5 cr, FY25 Rs.9.0 cr (standalone); FCIL adds Rs.10-30 cr a year.')
arow('acq', 'Acquisition: Mehsana unit', 'Rs. mn', None, {'G': 0, 'H': 432.5, 'I': 0, 'J': 0, 'K': 0}, NUM1, note='Rs.43.25 cr lump sum; assumed paid in FY27E.')
arow('div_paid', 'Dividends paid (to Foseco shareholders)', 'Rs. mn', None, {'G': 188.43}, NUM1,
     note='FY26E = Rs.25 a share final for FY25 (Rs.18.8 cr). From FY27E: payout below x previous year owners\' PAT.')
arow('payout', 'Dividend payout (paid next year), % of owners\' PAT', '%', None, {'H': 0.25, 'I': 0.25, 'J': 0.25, 'K': 0.25}, PCT, note='FY23-25: 22-26%.')
for c in EST[1:]:
    a[f'{c}{R["div_paid"]}'] = f'={c}{R["payout"]}*Financials!{prev(c)}33'; a[f'{c}{R["div_paid"]}'].number_format = NUM1; a[f'{c}{R["div_paid"]}'].font = BLACK
arow('shares', 'Shares outstanding (year end)', 'mn', H3([6.386459, 6.386459, 7.537259]), {c: 7.537259 for c in EST}, NUM2,
     note='11,50,800 shares issued in Nov-2025 to Morgan for 75% of FCIL (AR25 p.47).')
a.freeze_panes = 'D4'

# =====================================================================================
# 2. FINANCIALS
# =====================================================================================
fs = sheet('Financials', widths={'M': 60})
fs['B1'] = 'Foseco India - Financials, consolidated (Rs. mn). FY23-FY24 standalone (no subsidiary), FY25 consolidated (FCIL from 12-Nov-2025).'; fs['B1'].font = f(bold=True, size=11)
fs['B2'] = 'Year ends 31 December. Forecasts linked to Assumptions. EBITDA built by business; costs shown in detail for history only.'; fs['B2'].font = NOTE
AS = lambda k, c: f'Assumptions!{c}{R[k]}'
HV = {  # Rs. lakh FY23, FY24, FY25
    'rev': [47740.90, 52478.39, 64341.85], 'mat': [25917.07, 28945.93, 34244.04], 'emp': [5635.65, 4895.71, 5812.48],
    'oth': [9222.89, 9610.42, 11892.54], 'oi': [2148.05, 1823.31, 1682.60], 'dep': [779.17, 1000.87, 1332.12], 'fin': [7.31, 15.36, 16.21],
    'exc': [1188.50, 0, -2166.25], 'tax': [2217.05, 2530.67, 3073.99], 'nci': [0, 0, 258.08],
    'sc': [638.65, 638.65, 753.73], 'oe': [28022.62, 33700.99, 102871.69], 'ncib': [0, 0, 8363.76], 'lease': [114.76, 180.81, 277.76],
    'dtl': [0, 0, 5692.26], 'pay': [11344.46, 12273.08, 15559.96], 'ocl': [1830.39, 1652.01, 3301.95],
    'nfa': [4025.43, 4642.70, 22794.54], 'intg': [41.60, 37.37, 15512.52], 'gw': [0, 0, 39471.42], 'onca': [614.64, 629.71, 3999.20],
    'inv': [3291.56, 3739.76, 5350.15], 'recv': [10154.77, 12286.17, 15339.67], 'oca': [832.09, 1307.01, 1648.73], 'cash': [22990.79, 25802.82, 32704.88],
    'cfo': [5710.24, 4224.87, 9762.43], 'capex': [-1256.64, -1553.99, -896.57], 'div': [-2550.18, -1597.06, -1603.27]}
hv = lambda k: {c: L(v) for c, v in zip(HIST, HV[k])}


def fr(r, label, unit, vals, fmt=NUM0, kind='normal', note=None):
    put(fs, r, label, unit, vals, fmt, kind, note)


header(fs, 4, 'P&L, Rs. mn')
fr(6, 'Revenue from operations', '', {**hv('rev'), **{c: f'={AS("rev", c)}' for c in EST}}, kind='bold')
fr(7, 'growth, yoy', '', {c: f'={c}6/{prev(c)}6-1' for c in COLS[1:]}, PCT, 'ratio')
fr(8, 'Foseco standalone', '', {c: f'={AS("fs", c)}' for c in COLS}, kind='sub')
fr(9, 'FCIL crucibles', '', {c: f'={AS("fc", c)}' for c in COLS}, kind='sub')
fr(10, 'Mehsana unit', '', {c: f'={AS("mh", c)}' for c in COLS}, kind='sub')
fr(12, 'Materials (incl. traded goods and stock change)', '', hv('mat'))
fr(13, 'Employee cost', '', hv('emp'))
fr(14, 'Other expenses (incl. royalty and fees to the group)', '', hv('oth'))
fr(15, 'Total operating costs', '', {**{c: f'=SUM({c}12:{c}14)' for c in HIST}, **{c: f'={c}6-{c}17' for c in EST}}, kind='bold',
   note='Forecast = revenue less EBITDA built by business.')
fr(17, 'EBITDA', '', {**{c: f'={c}6-{c}15' for c in HIST},
                      **{c: f'={AS("fs", c)}*{AS("fs_m", c)}+{AS("fc", c)}*{AS("fc_m", c)}+{AS("mh", c)}*{AS("mh_m", c)}' for c in EST}}, kind='bold')
fr(18, 'margin %', '', {c: f'={c}17/{c}6' for c in COLS}, PCT, 'ratio')
fr(19, 'growth, yoy', '', {c: f'={c}17/{prev(c)}17-1' for c in COLS[1:]}, PCT, 'ratio')
fr(21, 'Other income', '', {**hv('oi'), **{c: f'={AS("yld", c)}*{prev(c)}59' for c in EST}})
fr(22, 'Depreciation & amortisation', '', {**hv('dep'), **{c: f'={AS("dep_r", c)}*({prev(c)}53+{AS("capex", c)}/2)+{AS("ppa", c)}' for c in EST}})
fr(23, 'EBIT', '', {c: f'={c}17+{c}21-{c}22' for c in COLS}, kind='bold')
fr(25, 'Finance costs', '', {**hv('fin'), **{c: f'={AS("fin", c)}' for c in EST}})
fr(26, 'Exceptional items', '', {**hv('exc'), **{c: f'={AS("exc", c)}' for c in EST}})
fr(27, 'PBT', '', {c: f'={c}23-{c}25+{c}26' for c in COLS}, kind='bold')
fr(28, 'Tax', '', {**hv('tax'), **{c: f'={c}27*{AS("tax", c)}' for c in EST}})
fr(29, 'effective tax rate %', '', {c: f'={c}28/{c}27' for c in COLS}, PCT, 'ratio')
fr(31, 'PAT (incl. minority)', '', {c: f'={c}27-{c}28' for c in COLS}, kind='bold')
fr(32, 'Minority interest (25% of FCIL)', '', {**hv('nci'), **{c: f'={AS("nci", c)}*({AS("fc_ebitda", c)}-{AS("fc_dep", c)})*(1-{AS("tax", c)})' for c in EST}})
fr(33, 'PAT to Foseco shareholders', '', {c: f'={c}31-{c}32' for c in COLS}, kind='bold')
fr(34, 'margin %', '', {c: f'={c}33/{c}6' for c in COLS}, PCT, 'ratio')
fr(35, 'growth, yoy', '', {c: f'={c}33/{prev(c)}33-1' for c in COLS[1:]}, PCT, 'ratio')
fr(36, 'memo: PAT to shareholders before exceptionals', '', {c: f'={c}33-{c}26*(1-{c}29)' for c in COLS})

header(fs, 38, 'Balance Sheet, Rs. mn')
fr(39, 'Share capital', '', {**hv('sc'), **{c: f'={AS("shares", c)}*10' for c in EST}})
fr(40, 'Other equity', '', {**hv('oe'), **{c: f'={prev(c)}40+{c}33-{AS("div_paid", c)}' for c in EST}})
fr(41, 'Net worth (Foseco shareholders)', '', {c: f'={c}39+{c}40' for c in COLS}, kind='bold')
fr(42, 'Minority interest (FCIL public)', '', {**hv('ncib'), **{c: f'={prev(c)}42+{c}32' for c in EST}})
fr(43, 'Lease liabilities (no borrowings)', '', {**hv('lease'), **{c: f'={prev(c)}43' for c in EST}})
fr(44, 'Deferred tax liabilities', '', {**hv('dtl'), **{c: f'={prev(c)}44' for c in EST}})
fr(45, 'Trade payables', '', {**hv('pay'), **{c: f'={c}6*{AS("pay_d", c)}/365' for c in EST}})
fr(46, 'Other liabilities and provisions', '', {**hv('ocl'), **{c: f'={c}6*{AS("ocl_d", c)}/365' for c in EST}})
fr(47, 'Total liabilities and equity', '', {c: f'=SUM({c}41:{c}46)' for c in COLS}, kind='bold')
fr(53, 'Own fixed assets (PPE, CWIP, right-of-use)', '', {**hv('nfa'), **{c: f'={prev(c)}53+{AS("capex", c)}+{AS("acq", c)}-({c}22-{AS("ppa", c)})' for c in EST}})
fr(54, 'Acquired intangibles', '', {**hv('intg'), **{c: f'={prev(c)}54-{AS("ppa", c)}' for c in EST}})
fr(55, 'Goodwill (FCIL)', '', {**hv('gw'), **{c: f'={prev(c)}55' for c in EST}})
fr(56, 'Other non-current assets', '', {**hv('onca'), **{c: f'={prev(c)}56' for c in EST}})
fr(57, 'Inventories', '', {**hv('inv'), **{c: f'={c}6*{AS("inv_d", c)}/365' for c in EST}})
fr(58, 'Trade receivables', '', {**hv('recv'), **{c: f'={c}6*{AS("rec_d", c)}/365' for c in EST}})
fr(59, 'Cash and bank balances (incl. deposits)', '', {**hv('cash'), **{c: f'={prev(c)}59+{c}75' for c in EST}})
fr(60, 'Other current assets', '', {**hv('oca'), **{c: f'={c}6*{AS("oca_d", c)}/365' for c in EST}})
fr(61, 'Total assets', '', {c: f'=SUM({c}53:{c}60)' for c in COLS}, kind='bold')
fr(62, 'CHECK: assets - liabilities (must be 0)', '', {c: f'=ROUND({c}61-{c}47,3)' for c in COLS}, NUM2, 'check')
fs['B49'] = 'Assets'; fs['B49'].font = BOLD

header(fs, 64, 'Cash Flow, Rs. mn')
fr(65, 'PAT (incl. minority)', '', {c: f'={c}31' for c in EST})
fr(66, 'Depreciation & amortisation', '', {c: f'={c}22' for c in EST})
fr(67, 'Change in working capital', '', {c: f'=-(({c}57+{c}58+{c}60)-({prev(c)}57+{prev(c)}58+{prev(c)}60))+(({c}45+{c}46)-({prev(c)}45+{prev(c)}46))' for c in EST})
fr(68, 'Cash from operations', '', {**hv('cfo'), **{c: f'=SUM({c}65:{c}67)' for c in EST}}, kind='bold')
fr(70, 'Capex', '', {**hv('capex'), **{c: f'=-{AS("capex", c)}' for c in EST}})
fr(71, 'Acquisitions', '', {c: f'=-{AS("acq", c)}' for c in EST})
fr(72, 'Free cash flow (CFO - capex)', '', {c: f'={c}68+{c}70' for c in COLS}, kind='bold')
fr(73, 'Dividends paid', '', {**hv('div'), **{c: f'=-{AS("div_paid", c)}' for c in EST}})
fr(74, 'Other (history: deposits, interest, deal flows; balancing)', '', {**{c: f'=({c}59-{prev(c)}59)-({c}72+{c}73)' for c in HIST[1:]}, **{c: 0 for c in EST}})
fr(75, 'Net change in cash and bank', '', {**{c: f'={c}72+{c}73+{c}74' for c in HIST[1:]}, **{c: f'={c}72+{c}71+{c}73+{c}74' for c in EST}}, kind='bold')
fr(76, 'CHECK: opening cash + net change - closing cash (must be 0)', '', {c: f'=ROUND({prev(c)}59+{c}75-{c}59,3)' for c in COLS[1:]}, NUM2, 'check')
fs['B77'] = 'FY25 cash and bank include Rs.218.1 cr placed in escrow for the FCIL open offer (Rs.15.4 cr used in Jan-2026; the rest released).'; fs['B77'].font = NOTE

header(fs, 79, 'Ratios')
fr(80, 'Inventory days (of revenue)', 'days', {c: f'={c}57/{c}6*365' for c in COLS})
fr(81, 'Receivable days (of revenue)', 'days', {c: f'={c}58/{c}6*365' for c in COLS})
fr(82, 'Payable days (of revenue)', 'days', {c: f'={c}45/{c}6*365' for c in COLS})
fr(83, 'Net debt (negative = net cash)', 'Rs. mn', {c: f'={c}43-{c}59' for c in COLS})
fr(84, 'CFO / PAT', 'x', {c: f'={c}68/{c}31' for c in COLS}, NUM2)
fr(86, 'DuPont: net margin (to shareholders)', '%', {c: f'={c}33/{c}6' for c in COLS}, PCT, 'ratio')
fr(87, 'DuPont: asset turnover (revenue / average assets)', 'x', {c: f'={c}6/AVERAGE({prev(c)}61,{c}61)' for c in COLS[1:]}, NUM2)
fr(88, 'DuPont: equity multiplier (average assets / average net worth)', 'x', {c: f'=AVERAGE({prev(c)}61,{c}61)/AVERAGE({prev(c)}41,{c}41)' for c in COLS[1:]}, NUM2)
fr(89, 'ROE (on average net worth)', '%', {c: f'={c}86*{c}87*{c}88' for c in COLS[1:]}, PCT, 'bold')
fr(90, 'ROE excluding goodwill and acquired intangibles', '%', {c: f'={c}33/AVERAGE({prev(c)}41-{prev(c)}54-{prev(c)}55,{c}41-{c}54-{c}55)' for c in COLS[1:]}, PCT)
fr(91, 'RoCE, pre-tax (EBIT / average capital employed incl. minority)', '%', {c: f'={c}23/AVERAGE({prev(c)}41+{prev(c)}42+{prev(c)}43,{c}41+{c}42+{c}43)' for c in COLS[1:]}, PCT)
header(fs, 93, 'Per share')
fr(94, 'Shares outstanding (year end)', 'mn', {c: f'={AS("shares", c)}' for c in COLS}, NUM2)
fr(95, 'EPS (to Foseco shareholders)', 'Rs.', {c: f'={c}33/{c}94' for c in COLS}, NUM1, 'bold')
fr(96, 'growth, yoy', '%', {c: f'={c}95/{prev(c)}95-1' for c in COLS[1:]}, PCT, 'ratio')
fr(97, 'EPS before exceptionals', 'Rs.', {c: f'={c}36/{c}94' for c in COLS}, NUM1)
fr(98, 'BVPS', 'Rs.', {c: f'={c}41/{c}94' for c in COLS}, NUM1)
fr(99, 'Dividend paid per share', 'Rs.', {c: f'=-{c}73/{c}94' for c in COLS}, NUM1)
fs['B100'] = 'FY25 EPS on year-end shares (Rs.95.9) differs from the reported weighted EPS (Rs.110.46) because 11.5 lakh shares were issued in November.'; fs['B100'].font = NOTE
fs.freeze_panes = 'D5'

# =====================================================================================
# 3. QTRLY (consolidated; Q4FY26E = FY26E less 9MFY26A)
# =====================================================================================
q = wb.create_sheet('Qtrly'); q.sheet_view.showGridLines = False
QC = ['C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L']
QY = ['Q3FY25A', 'Q4FY25A', 'Q1FY26A', 'Q2FY26A', 'Q3FY26A', 'Q4FY26E', '9MFY25A', '9MFY26A', 'FY25A', 'FY26E']
for r in range(1, 40):
    for c in range(1, 14):
        q.cell(r, c).fill = GREY; q.cell(r, c).font = BLACK
q.column_dimensions['A'].width = 2.5; q.column_dimensions['B'].width = 42
for c in QC:
    q.column_dimensions[c].width = 10
q['B1'] = 'Foseco India - quarterly P&L, consolidated, Rs. mn (year to December)'; q['B1'].font = f(bold=True, size=11)
q['B2'] = ('Q3FY26 results filing (6-Nov-2026). Q4FY25 = FY25 less 9MFY25; Q1FY26 = 9MFY26 less Q2 and Q3. '
           'Q4FY26E = FY26E (Financials) less 9MFY26A. FY25 quarters before November are standalone (no subsidiary).'); q['B2'].font = NOTE
for y, c in zip(QY, QC):
    x = q[f'{c}4']; x.value = y; x.font = BOLD; x.alignment = Alignment(horizontal='right')
q['B4'] = 'Quarterly P&L, Rs. mn'; q['B4'].font = BOLD
for cc in range(2, 13):
    q.cell(4, cc).border = Border(bottom=THIN)
QD = {  # Rs. lakh: Q3FY25, Q2FY26, Q3FY26, 9MFY25, 9MFY26
    'rev': [15071.57, 23140.65, 25209.58, 45648.25, 68538.21], 'mat': [8036.31, 11154.32, 12930.43, 24828.28, 34211.69],
    'emp': [1438.56, 2150.03, 2133.85, 4145.00, 6236.71], 'oth': [2842.35, 4518.74, 4553.40, 8475.75, 13047.10],
    'oi': [358.02, 514.93, 607.86, 1222.94, 1957.90], 'dep': [250.87, 813.09, 887.32, 727.93, 2515.52], 'fin': [3.38, 7.80, 5.41, 10.78, 23.82],
    'exc': [-479.85, 0, 0, -479.85, 216.37], 'tax': [729.76, 1371.56, 1288.22, 2234.86, 3670.16], 'nci': [0, 268.09, 302.55, 0, 791.82],
    'fs': [15071.57, 18228.00, 19855.09, 45648.25, 54353.35]}
POS = {'C': 0, 'F': 1, 'G': 2, 'I': 3, 'J': 4}
FSR = {'rev': 6, 'oi': 21, 'dep': 22, 'fin': 25, 'exc': 26, 'tax': 28, 'nci': 32}
ql = [(6, 'rev', 'Revenue from operations', 'bold'), (7, 'g', 'growth, yoy', 'ratio'), (8, 'fs', 'of which Foseco standalone', 'sub'),
      (9, 'fcx', 'of which FCIL and other (consolidated less standalone)', 'sub'),
      (11, 'mat', 'Materials (incl. traded goods)', 'n'), (12, 'emp', 'Employee cost', 'n'), (13, 'oth', 'Other expenses', 'n'),
      (15, 'ebitda', 'EBITDA', 'bold'), (16, 'em', 'margin %', 'ratio'), (18, 'oi', 'Other income', 'n'), (19, 'dep', 'Depreciation & amortisation', 'n'),
      (20, 'fin', 'Finance costs', 'n'), (21, 'exc', 'Exceptional items', 'n'), (22, 'pbt', 'PBT', 'bold'), (23, 'tax', 'Tax', 'n'),
      (24, 'pat', 'PAT (incl. minority)', 'bold'), (25, 'nci', 'Minority interest', 'n'), (26, 'own', 'PAT to Foseco shareholders', 'bold'),
      (27, 'pg', 'PAT to shareholders, growth yoy', 'ratio'), (28, 'sg', 'Foseco standalone revenue growth, yoy', 'ratio')]
YOY = {'G': 'C', 'H': 'D', 'J': 'I', 'L': 'K'}
for r, k, lab, kind in ql:
    q.cell(r, 2, ('   ' + lab) if kind in ('ratio', 'sub') else lab).font = {'bold': BOLD, 'ratio': RED_I}.get(kind, BLACK)
    for c, y in zip(QC, QY):
        val = None; fm = PCT if kind == 'ratio' else NUM0
        if k in QD:
            if c in POS:
                val = L(QD[k][POS[c]])
            elif c == 'D':  # Q4FY25 = FY25 - 9MFY25
                val = f'=K{r}-I{r}'
            elif c == 'E':  # Q1FY26 = 9M - Q2 - Q3
                val = f'=J{r}-F{r}-G{r}'
            elif c == 'K':  # FY25
                if k in FSR:
                    val = f'=Financials!F{FSR[k]}'
                elif k == 'mat':
                    val = '=Financials!F12'
                elif k == 'emp':
                    val = '=Financials!F13'
                elif k == 'oth':
                    val = '=Financials!F14'
                elif k == 'fs':
                    val = f'=Assumptions!F{R["fs"]}'
            elif c == 'L':  # FY26E
                if k in FSR:
                    val = f'=Financials!G{FSR[k]}'
                elif k == 'fs':
                    val = f'=Assumptions!G{R["fs"]}'
            elif c == 'H':
                if k in FSR or k == 'fs':
                    val = f'=L{r}-J{r}'
        elif k == 'fcx':
            val = f'={c}6-{c}8'
        elif k == 'ebitda':
            val = f'={c}6-{c}11-{c}12-{c}13' if c not in ('H', 'L') else (f'=Financials!G17' if c == 'L' else '=L15-J15')
        elif k == 'pbt':
            val = f'={c}15+{c}18-{c}19-{c}20+{c}21'
        elif k == 'pat':
            val = f'={c}22-{c}23'
        elif k == 'own':
            val = f'={c}24-{c}25'
        elif k == 'em':
            val = f'={c}15/{c}6'
        elif k == 'g' and c in YOY:
            val = f'={c}6/{YOY[c]}6-1'
        elif k == 'pg' and c in YOY:
            val = f'={c}26/{YOY[c]}26-1'
        elif k == 'sg' and c in YOY:
            val = f'={c}8/{YOY[c]}8-1'
        if val is not None:
            x = q[f'{c}{r}']; x.value = val; x.number_format = fm
            x.font = RED_I if kind == 'ratio' else (BOLD if kind == 'bold' else (GRN if isinstance(val, str) and val.startswith(('=Financials', '=Assumptions')) else BLACK))
q['B30'] = 'CHECK: FY26E PAT to shareholders, Qtrly vs Financials (must be 0)'; q['B30'].font = RED_B
q['L30'] = '=ROUND(L26-Financials!G33,1)'; q['L30'].font = RED_B
q['B31'] = 'CHECK: FY25 PAT, Qtrly vs Financials (must be 0)'; q['B31'].font = RED_B
q['K31'] = '=ROUND(K24-Financials!F31,1)'; q['K31'].font = RED_B
q['B32'] = 'Q4FY26E materials, employee and other expenses are not split (EBITDA is built by business).'; q['B32'].font = NOTE

# =====================================================================================
# 4. VALUATION (JSW matrix; FY28E = Jan-Dec 2028) + open offer
# =====================================================================================
v = wb.create_sheet('Valuation'); v.sheet_view.showGridLines = False
for r in range(1, 80):
    for c in range(1, 12):
        v.cell(r, c).font = BLACK
v.column_dimensions['A'].width = 6; v.column_dimensions['B'].width = 44; v.column_dimensions['C'].width = 18
for c in 'DEFGHIJ':
    v.column_dimensions[c].width = 10
v.column_dimensions['K'].width = 70
VC = ['D', 'E', 'F', 'G', 'H', 'I', 'J']; VY = ['FY24', 'FY25', 'FY26E', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
FC = dict(zip(VC, COLS[1:]))
CMP = 5970.50
v['B2'] = 'CMP'; v['B2'].font = f(color='366092'); v['B2'].fill = LBLUE
v['C2'] = CMP; v['C2'].font = BLUE; v['C2'].number_format = NUM2; v['C2'].fill = LBLUE
v['D2'] = '<<Please check: NSE close 22-Dec-2026 (Screener). Replace with Bloomberg.>>'; v['D2'].font = f(color='FF0000')
v['B3'] = 'No of Shares (mn)'; v['B3'].font = BOLD; v['B3'].fill = LBLUE
v['C3'] = '=Financials!G94'; v['C3'].number_format = NUM2; v['C3'].fill = LBLUE
v['B4'] = 'Market Cap (Rs. mn)'; v['B4'].font = BOLD; v['B4'].fill = LBLUE
v['C4'] = '=C2*C3'; v['C4'].number_format = NUM0; v['C4'].fill = LBLUE
v.cell(6, 2, 'Foseco India - Valuation Matrix (years to December)').font = WHITE_B
for cc in range(2, 11):
    v.cell(6, cc).fill = BAND
for y, c in zip(VY, VC):
    x = v[f'{c}7']; x.value = y; x.font = f(color='366092'); x.alignment = Alignment(horizontal='right')
for cc in range(2, 11):
    v.cell(7, cc).border = Border(bottom=THIN)


def vrow(r, mult, label, unit, fm, tpl, mult_fmt='0'):
    if mult is not None:
        x = v.cell(r, 1, mult); x.font = BLUE; x.number_format = mult_fmt
    v.cell(r, 2, label).font = BOLD if label.startswith('-Target') else BLACK
    v.cell(r, 3, unit).font = BLACK
    for c in VC:
        x = v[f'{c}{r}']; x.value = tpl.format(c=c, fc=FC[c], pfc=prev(FC[c]), r=r); x.number_format = fm
    for cc in range(2, 11):
        v.cell(r, cc).border = Border(bottom=HAIR)


v['B8'] = 'P/E methodology'; v['B8'].font = BOLD
vrow(9, None, 'EPS (to Foseco shareholders)', 'Rs./ share', NUM1, '=Financials!{fc}95')
vrow(10, None, 'At CMP of Rs.5,970.50/share', 'implied P/E', NUM1, '=$C$2/{c}9')
for r, m in ((11, 23), (12, 30), (13, 38)):
    vrow(r, m, f'-Target Price @{m}x P/E', 'Rs./ share', NUM0, '=$A{r}*{c}9')
v['B15'] = 'EV/EBITDA methodology'; v['B15'].font = BOLD
vrow(16, None, 'EBITDA attributable to Foseco (less 25% of FCIL EBITDA)', 'Rs. mn', NUM0, '=Financials!{fc}17-Assumptions!{fc}' + str(R['nci']) + '*Assumptions!{fc}' + str(R['fc_ebitda']))
vrow(17, None, 'At CMP of Rs.5,970.50/share', 'implied EV/ EBITDA', NUM1, '=($C$4+Financials!{fc}83)/{c}16')
for r, m in ((18, 16), (19, 21), (20, 26)):
    vrow(r, m, f'-Target Price @{m}x EV/ EBITDA', 'Rs./ share', NUM0, '=($A{r}*{c}16-Financials!{pfc}83)/Financials!{fc}94')
v['B21'] = 'EV/EBITDA targets use EBITDA after the minority share of FCIL and deduct net debt (here net cash, so it adds) at the previous year end.'; v['B21'].font = NOTE
v['B23'] = 'P/BV methodology'; v['B23'].font = BOLD
vrow(24, None, 'BVPS (incl. Rs.550 cr of goodwill and acquired intangibles)', 'Rs./share', NUM1, '=Financials!{fc}98')
vrow(25, None, 'At CMP of Rs.5,970.50/share', 'implied P/BV', NUM1, '=$C$2/{c}24')
for r, m in ((26, 3), (27, 4), (28, 5)):
    vrow(r, m, f'-Target Price @{m}x P/BV', 'Rs./ share', NUM0, '=$A{r}*{c}24')
for cell in ('H12', 'H19', 'H27'):
    v[cell].fill = YEL
v.cell(31, 2, 'Target price (fundamental value)').font = WHITE_B
for cc in range(2, 11):
    v.cell(31, cc).fill = BAND
items = [('Valuation basis', 'P/E on FY28E EPS (Jan-Dec 2028)', None), ('Target P/E (x)', 30, '0.0'), ('FY28E EPS (Rs.)', '=H9', NUM1),
         ('Target price (Rs.)', '=C33*C34', NUM0), ('CMP (Rs.)', '=C2', NUM2), ('Upside / (downside)', '=C35/C36-1', PCT),
         ('Rating', '=IF(C37>0.15,"BUY",IF(C37>=-0.05,"HOLD","SELL"))', None),
         ('Cross-check: EV/EBITDA @21x FY28E', '=H19', NUM0), ('Cross-check: P/BV @4x FY28E', '=H27', NUM0)]
for i, (lab, val, fm) in enumerate(items):
    rr = 32 + i
    v.cell(rr, 2, lab).font = BOLD if i in (3, 5, 6) else BLACK
    x = v.cell(rr, 3, val); x.font = BLUE if i == 1 else (BOLD if i in (3, 5, 6) else BLACK)
    if fm:
        x.number_format = fm
    for cc in range(2, 4):
        v.cell(rr, cc).border = Border(bottom=HAIR)
v['D38'] = 'BUY above +15%, HOLD -5% to +15%, SELL below -5%'; v['D38'].font = NOTE
v['K33'] = ('Plain average trailing P/E of listed industrial-consumables peers with normal earnings (StockScans, 22-Dec-2026): Vesuvius India 28.7x, '
            'Grindwell Norton 41.2x, IFGL Refractories 21.3x = 30.4x. Carborundum (132.9x, depressed earnings) and RHI Magnesita India (no P/E) left out. '
            'Foseco\'s own median since Oct-2025: 41.5x. The investor decides the multiple.'); v['K33'].font = NOTE
v['K32'] = 'Year to Dec-2028 is the closest 12 months to FY29E (Apr-28 to Mar-29) of March-year companies.'; v['K32'].font = NOTE

# ---- open offer block
v.cell(42, 2, 'Open offer by RHI Magnesita (indirect; public announcement 1-Dec-2026)').font = WHITE_B
for cc in range(2, 11):
    v.cell(42, cc).fill = BAND
oo = [('Base offer price (Rs.)', 6584.60, NUM2, 'PA para 1.2; cash.'),
      ('Enhancement, % a year (from 30-Nov-2026 to the detailed public statement)', 0.10, PCT, 'Regulation 8(12); simple interest assumed.'),
      ('Months from 30-Nov-2026 to the detailed public statement', 12, '0', 'Input: depends on completion of RHI\'s purchase of Vesuvius plc (antitrust and shareholder approvals). No timetable published.'),
      ('Offer price at that date (Rs.)', '=C43*(1+C44*C45/12)', NUM0, None),
      ('Offer size, % of shares', 0.26, PCT, '19,59,688 shares; up to Rs.1,290 cr.'),
      ('Public shareholding, %', 0.3646, PCT, 'Sep-2026 shareholding (promoters 63.54%).'),
      ('Maximum acceptance ratio if every public holder tenders', '=C47/C48', PCT, None),
      ('Value per share tendered: accepted part at offer, rest at our target (Rs.)', '=C49*C46+(1-C49)*C35', NUM0, 'Ignores time value and the chance the deal fails.'),
      ('Return vs CMP if the deal completes', '=C50/C2-1', PCT, None),
      ('Offer price vs CMP', '=C46/C2-1', PCT, None)]
for i, (lab, val, fm, nt) in enumerate(oo):
    rr = 43 + i
    v.cell(rr, 2, lab).font = BOLD if i in (3, 7, 8) else BLACK
    x = v.cell(rr, 3, val); x.number_format = fm
    x.font = BLUE if not (isinstance(val, str) and val.startswith('=')) else (BOLD if i in (3, 7, 8) else BLACK)
    if nt:
        v.cell(rr, 11, nt).font = NOTE
    for cc in range(2, 4):
        v.cell(rr, cc).border = Border(bottom=HAIR)
# peers
v.cell(55, 2, 'Peers (StockScans, 22-Dec-2026; to be checked on Bloomberg)').font = WHITE_B
for cc in range(2, 11):
    v.cell(55, cc).fill = BAND
for j, t in enumerate(['Company', 'P/E (x)', 'EV/EBITDA (x)', 'P/BV (x)']):
    x = v.cell(56, 2 + j, t); x.font = BOLD; x.border = Border(bottom=THIN); x.alignment = Alignment(horizontal='right' if j else 'left')
peers = [('Vesuvius India', 28.7, 19.1, 4.1), ('Grindwell Norton', 41.2, 30.1, 7.3), ('IFGL Refractories', 21.3, 8.9, 0.9),
         ('Carborundum Universal (memo; not in P/E average)', 132.9, 33.2, 5.0), ('RHI Magnesita India (memo; no P/E)', None, 14.8, 2.0)]
for i, pr in enumerate(peers):
    for j, val in enumerate(pr):
        if val is None:
            continue
        x = v.cell(57 + i, 2 + j, val); x.font = BLUE if j else BLACK; x.number_format = ['@', '0.0', '0.0', '0.0'][j]
v['B62'] = 'P/E average (first three)'; v['B62'].font = BOLD
v['C62'] = '=AVERAGE(C57:C59)'; v['C62'].number_format = '0.0'; v['C62'].font = BOLD
v['B63'] = 'EV/EBITDA and P/BV average (all five)'; v['B63'].font = BOLD
v['D63'] = '=AVERAGE(D57:D61)'; v['D63'].number_format = '0.0'; v['D63'].font = BOLD
v['E63'] = '=AVERAGE(E57:E61)'; v['E63'].number_format = '0.0'; v['E63'].font = BOLD
v['B64'] = 'Foseco at CMP (trailing, StockScans)'; v['B64'].font = BOLD
for col, val in (('C', 38.9), ('D', 21.7), ('E', 4.3)):
    v[f'{col}64'] = val; v[f'{col}64'].number_format = '0.0'; v[f'{col}64'].font = BLUE

# =====================================================================================
# 5. FINSUMM
# =====================================================================================
s = wb.create_sheet('FinSumm', 0); s.sheet_view.showGridLines = False
s.column_dimensions['A'].width = 2.5; s.column_dimensions['B'].width = 44
for c in COLS:
    s.column_dimensions[c].width = 10
s['B1'] = 'Foseco India Ltd (NSE: FOSECOIND) - Abridged financial statements (Rs. mn; years to December)'; s['B1'].font = f(bold=True, size=11)
s['B2'] = ('="CMP Rs."&TEXT(Valuation!C2,"0.00")&" | Target Rs."&TEXT(Valuation!C35,"0")&" | Upside "&TEXT(Valuation!C37,"0%")&" | Rating "&Valuation!C38'
           '&" | Open offer Rs."&TEXT(Valuation!C46,"0")')
s['B2'].font = BOLD


def band(rr, title):
    s.cell(rr, 2, title).font = WHITE_B
    for cc in range(2, 12):
        s.cell(rr, cc).fill = BAND
    for y, c in zip(YEARS, COLS):
        x = s[f'{c}{rr}']; x.value = y; x.font = WHITE_B; x.alignment = Alignment(horizontal='right')


lines = [('P&L, Rs. mn', None), ('Revenue', 6), ('EBITDA', 17), ('Depreciation & amortisation', 22), ('Other income', 21), ('PBT', 27), ('Tax', 28),
         ('PAT (incl. minority)', 31), ('Minority interest', 32), ('PAT to Foseco shareholders', 33), ('EPS (Rs.)', 95),
         ('Balance sheet, Rs. mn', None), ('Net worth', 41), ('Minority interest', 42), ('Cash and bank', 59), ('Net debt', 83), ('Goodwill', 55), ('Total assets', 61),
         ('Cash flow, Rs. mn', None), ('Cash from operations', 68), ('Capex', 70), ('Free cash flow', 72), ('Dividends paid', 73),
         ('Revenue by business, Rs. mn', None), ('Foseco standalone', 'A:fs'), ('FCIL crucibles', 'A:fc'), ('Mehsana unit', 'A:mh'),
         ('Growth and margins', None), ('Revenue growth', 7), ('EBITDA margin', 18), ('Standalone EBITDA margin', 'A:fs_m'), ('FCIL EBITDA margin', 'A:fc_m'),
         ('Returns', None), ('ROE', 89), ('ROE excl. goodwill and acquired intangibles', 90), ('CFO / PAT', 84)]
PCTL = {'Revenue growth', 'EBITDA margin', 'ROE', 'ROE excl. goodwill and acquired intangibles', 'Standalone EBITDA margin', 'FCIL EBITDA margin'}
rr = 4
for lab, src in lines:
    if src is None:
        band(rr, lab); rr += 1; continue
    s.cell(rr, 2, lab).font = BLACK
    for c in COLS:
        if isinstance(src, int) and src in (7, 89, 90) and c == 'D':
            continue
        if isinstance(src, str) and src in ('A:fc_m',) and c in ('D', 'E'):
            continue
        val = f'=Assumptions!{c}{R[src[2:]]}' if isinstance(src, str) else f'=Financials!{c}{src}'
        x = s[f'{c}{rr}']; x.value = val
        x.number_format = PCT if lab in PCTL else (NUM2 if 'CFO' in lab else (NUM1 if 'EPS' in lab else NUM0))
        x.font = RED_I if lab in ('Revenue growth', 'EBITDA margin') else BLACK
    for cc in range(2, 12):
        s.cell(rr, cc).border = Border(bottom=HAIR)
    rr += 1
s.freeze_panes = 'D4'
wb.move_sheet('Assumptions', offset=-(wb.sheetnames.index('Assumptions') - 1))
wb.save(OUT)
print('saved', OUT, wb.sheetnames)
print(R)
