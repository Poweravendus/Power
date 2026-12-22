"""Nelcast Ltd - single-case model v1 in the investor's JSW Energy house format.
Assumptions are our proposal (notes/assumptions_proposed.md), most likely and below guidance; to be discussed.
History: standalone audited statements, Annual Reports FY25 and FY26 (Rs. lakh / 10 = Rs. mn).
Volume: production tonnes (AR FY26 'Performance Statistics'). Year ends 31 March.
Run: python3 -I build_model_v1.py -> ../NELCAST_Model_v1.xlsx"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

BASE = '/home/user/Power/research/Nelcast'
OUT = f'{BASE}/NELCAST_Model_v1.xlsx'
A = 'Arial'
GREY = PatternFill('solid', fgColor='F2F2F2'); BAND = PatternFill('solid', fgColor='366092')
LBLUE = PatternFill('solid', fgColor='DCE6F1'); YEL = PatternFill('solid', fgColor='FFFF00')
THIN = Side(style='thin', color='000000'); HAIR = Side(style='hair', color='A6A6A6')
NUM0 = '#,##0_);(#,##0);"-"_)'; NUM1 = '#,##0.0_);(#,##0.0);"-"_)'; NUM2 = '#,##0.00_);(#,##0.00);"-"_)'
PCT = '0.0%;(0.0%);"-"'

YEARS = ['FY24', 'FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
COLS = ['D', 'E', 'F', 'G', 'H', 'I', 'J']
HIST, EST = COLS[:3], COLS[3:]
prev = lambda c: COLS[COLS.index(c) - 1]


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
    w = {'A': 2.5, 'B': 46, 'C': 11, 'K': 2}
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
    for cc in range(2, 11):
        ws.cell(r, cc).border = Border(bottom=THIN)


def put(ws, r, label, unit='', vals=None, fmt=NUM0, kind='normal', note=None, note_col=12):
    lab = ws.cell(r, 2, ('   ' + label) if kind in ('ratio', 'sub') else label)
    lab.font = {'bold': BOLD, 'ratio': RED_I, 'check': RED_B}.get(kind, BLACK)
    ws.cell(r, 3, unit).font = BLACK
    for c, val in (vals or {}).items():
        x = ws[f'{c}{r}']; x.value = val; x.number_format = fmt
        x.font = {'ratio': RED_I, 'bold': BOLD, 'check': RED_B}.get(kind, BLACK)
    if note:
        ws.cell(r, note_col, note).font = NOTE


# ---------------- history (Rs. mn) ----------------
H = {
    'rev': [12669.425, 12516.826, 13284.023], 'mat': [5593.701, 5497.114, 5808.427], 'emp': [742.233, 804.595, 897.708],
    'pow': [1333.337, 1311.033, 1392.944], 'fet': [2184.855, 2101.493, 2154.556], 'frt': [742.966, 763.154, 787.830],
    'oth': [1149.678, 1154.283, 1137.601], 'oi': [142.735, 171.032, 139.697], 'dep': [241.372, 247.796, 269.979],
    'fin': [315.834, 353.033, 325.298], 'exc': [177.979, 37.636, 0.0], 'tax': [142.051, 120.084, 165.048],
    'tonnes': [85366, 83637, 91304], 'exp': [4453.0, 4452.0, 3849.137],
    'sc': [174.002, 174.002, 174.002], 'oe': [5017.906, 5354.940, 5792.408], 'ltb': [979.511, 686.463, 369.151],
    'stb': [2309.722, 2258.000, 2202.779], 'dtl': [460.159, 485.944, 510.436], 'pay': [2171.210, 2484.185, 2660.903],
    'ocl': [176.565, 173.231, 250.214], 'nfa': [4630.86, 4746.19, 4634.39], 'inv_nc': [513.199, 619.759, 623.791],
    'onca': [75.295, 4.717, 22.023], 'inv': [1896.951, 1801.607, 1908.951], 'recv': [3008.918, 3399.087, 3561.339],
    'cash': [849.40, 782.686, 847.894], 'oca': [314.452, 262.721, 361.506],
    'cfo': [204.491, 1048.324, 915.839], 'intpaid': [315.834, 353.033, 325.298], 'capex': [635.632, 386.964, 160.579],
    'div': [34.801, 34.801, 43.501],
}
hv = lambda k: dict(zip(HIST, H[k]))

# =====================================================================================
# 1. ASSUMPTIONS
# =====================================================================================
a = sheet('Assumptions', widths={'L': 95})
a['B1'] = 'Nelcast - Assumptions (single case; proposed 22-Dec-2026, to be discussed with the investor)'; a['B1'].font = f(bold=True, size=11)
a['B2'] = 'Blue = input. Black = formula / reported history. Rs. mn unless stated. Year ends 31 March. Rs. per kg x tonnes / 1000 = Rs. mn.'; a['B2'].font = NOTE
R = {}; row = [4]


def arow(key, label, unit, hv_=None, ev=None, fmt=NUM0, kind='normal', note=None, inputs=True):
    r = row[0]; vals = {}
    vals.update(hv_ or {}); vals.update(ev or {})
    put(a, r, label, unit, vals, fmt, kind, note)
    if inputs and ev:
        for c, val in ev.items():
            if not (isinstance(val, str) and val.startswith('=')):
                a[f'{c}{r}'].font = BLUE
    R[key] = r; row[0] += 1
    return r


def gap(title=None):
    row[0] += 1
    if title:
        header(a, row[0], title); row[0] += 1


header(a, row[0], 'Volume and realisation'); row[0] += 1
arow('cap', 'Installed capacity (3 plants)', 'tonnes', {c: 160000 for c in HIST}, {c: 160000 for c in EST}, NUM0,
     note='Gudur 60,000 + Ponneri 40,000 + Pedapariya 60,000 t a year; +50,000 t possible "with minimal investment" (PPT Q2FY27 p.12, 18).')
arow('ton', 'Volume (tonnes produced and sold)', 'tonnes', hv('tonnes'), {'G': 98000, 'H': 106000, 'I': 115000, 'J': 123000}, NUM0, 'bold',
     note='History: production (AR FY26 p.22). FY27E 98,000 (H1 ~47,900; guidance "surpass about 1 lakh"). Then +8% / +8.5% / +7%: guidance 130,000 t in 2-3 years and >20% growth after FY27 (Q1FY27 call); we stay below it.')
arow('util', 'Utilisation', '%', {c: f'={c}{R["ton"]}/{c}{R["cap"]}' for c in HIST}, {c: f'={c}{R["ton"]}/{c}{R["cap"]}' for c in EST}, PCT, 'ratio', inputs=False)
arow('real', 'Realisation per kg', 'Rs./kg', {c: f'=Financials!{c}6*1000/{c}{R["ton"]}' for c in HIST}, {'G': 156}, NUM1,
     note='FY24-26: Rs.148 / 150 / 145. Q1FY27 Rs.152, Q2FY27 about Rs.160 (exports, pass-through). FY27E Rs.156 (H1 about Rs.156; guidance "around Rs.150" was given before the Q2 export jump).')
arow('real_g', 'Realisation growth', '%', None, {'H': 0.03, 'I': 0.02, 'J': 0.02}, PCT, 'ratio',
     note='FY28E +3%: larger castings and machining from H2FY28; then +2% (mix and pass-through; raw material is passed on with a lag).')
for c in EST[1:]:
    a[f'{c}{R["real"]}'] = f'={prev(c)}{R["real"]}*(1+{c}{R["real_g"]})'; a[f'{c}{R["real"]}'].number_format = NUM1
arow('rev', 'Revenue from operations', 'Rs. mn', None, {c: f'={c}{R["ton"]}*{c}{R["real"]}/1000' for c in EST}, NUM0, 'bold', inputs=False)
for c in HIST:
    a[f'{c}{R["rev"]}'] = f'=Financials!{c}6'; a[f'{c}{R["rev"]}'].number_format = NUM0; a[f'{c}{R["rev"]}'].font = GRN
arow('rev_g', 'growth', '%', None, {c: f'={c}{R["rev"]}/{prev(c)}{R["rev"]}-1' for c in COLS[1:]}, PCT, 'ratio', inputs=False)
arow('exp', 'of which exports', 'Rs. mn', hv('exp'), None, NUM0,
     note='FY24-26 Rs.445 / 445 / 385 crore (PPT; AR FY26 note 38: outside India Rs.384.9 crore). H1FY27 Rs.254.1 crore (+31%); Q2FY27 Rs.140.9 crore (+78%).')
arow('exp_g', 'export growth', '%', {c: f'={c}{R["exp"]}/{prev(c)}{R["exp"]}-1' for c in HIST[1:]}, {'G': 0.36, 'H': 0.12, 'I': 0.12, 'J': 0.10}, PCT, 'ratio',
     note='FY27E +36% (H1 254 + H2 about 270 crore = about 524). Then 12/12/10%: about +Rs.200 crore (+38%) over three years vs guidance "at least 50% in 2-3 years from about Rs.500 crore" (Q2FY27 call). Mostly North American trucks and US agri; Europe "not a very large percentage" yet (Q1FY27 call p.3).')
for c in EST:
    a[f'{c}{R["exp"]}'] = f'={prev(c)}{R["exp"]}*(1+{c}{R["exp_g"]})'; a[f'{c}{R["exp"]}'].number_format = NUM0
arow('exp_sh', 'exports, % of revenue', '%', None, {c: f'={c}{R["exp"]}/{c}{R["rev"]}' for c in COLS}, PCT, 'ratio', inputs=False)
arow('dom', 'of which domestic (tractors, M&HCV, others)', 'Rs. mn', None, {c: f'={c}{R["rev"]}-{c}{R["exp"]}' for c in COLS}, NUM0, inputs=False)
arow('dom_g', 'domestic growth', '%', None, {c: f'={c}{R["dom"]}/{prev(c)}{R["dom"]}-1' for c in COLS[1:]}, PCT, 'ratio', inputs=False,
     note='Check of reasonableness: tractors about flat to +5-6%, M&HCV +5-8% (company, ICRA/CRISIL), plus new cast axles and large tractor parts (Rs.200-250 crore run-rate guided by end-FY27).')

gap('Costs')
arow('mat', 'Raw materials (pig iron, steel scrap, alloys), % of revenue', '%', {c: f'=Financials!{c}9/Financials!{c}6' for c in HIST},
     {'G': 0.443, 'H': 0.443, 'I': 0.443, 'J': 0.443}, PCT,
     note='FY24-26 44.2% / 43.9% / 43.7%. Passed on with a lag of about one quarter (Q1FY27 lag cost about Rs.4/kg). WPI inflation 11.9% in Nov-2026, so we hold 44.3%.')
arow('emp_g', 'Employee cost growth', '%', {c: f'=Financials!{c}10/Financials!{prev(c)}10-1' for c in HIST[1:]}, {'G': 0.09, 'H': 0.09, 'I': 0.08, 'J': 0.08}, PCT,
     note='FY25 +8%, FY26 +12%. H1FY27 Rs.46.8 crore. Labour shortages in Apr-May 2026 (Q1FY27 call).')
arow('pow', 'Power and fuel', 'Rs./kg', {c: f'=Financials!{c}12*1000/{c}{R["ton"]}' for c in HIST}, {'G': 16.3}, NUM2,
     note='FY24-26 Rs.15.6 / 15.7 / 15.3 per kg. 65-70% renewable already. +3% a year after FY27E.')
arow('fet', 'Fettling, machining and other manufacturing', 'Rs./kg', {c: f'=Financials!{c}13*1000/{c}{R["ton"]}' for c in HIST}, {'G': 27.0}, NUM2,
     note='FY24-26 Rs.25.6 / 25.1 / 23.6 per kg (outsourced fettling and machining). Higher for new large parts and outsourced machining; +3% a year after.')
arow('cost_g', 'Growth in per-kg costs (power, fettling)', '%', None, {'H': 0.03, 'I': 0.03, 'J': 0.03}, PCT)
for c in EST[1:]:
    for k in ('pow', 'fet'):
        a[f'{c}{R[k]}'] = f'={prev(c)}{R[k]}*(1+{c}{R["cost_g"]})'; a[f'{c}{R[k]}'].number_format = NUM2
arow('frt', 'Freight and forwarding, % of revenue', '%', {c: f'=Financials!{c}14/Financials!{c}6' for c in HIST}, {c: 0.060 for c in EST}, PCT,
     note='FY24-26 5.9% / 6.1% / 5.9%; exports carry sea freight (higher freight hurt Q1FY27).')
arow('oth', 'Other costs (stores, repairs, selling, admin)', 'Rs. mn', hv('oth'), {'G': 1270}, NUM0,
     note='Mostly fixed: Rs.115 / 115 / 114 crore FY24-26. FY27E Rs.127 crore; +6% a year after.')
arow('oth_g', 'Other costs growth', '%', None, {'H': 0.06, 'I': 0.06, 'J': 0.06}, PCT)
for c in EST[1:]:
    a[f'{c}{R["oth"]}'] = f'={prev(c)}{R["oth"]}*(1+{c}{R["oth_g"]})'; a[f'{c}{R["oth"]}'].number_format = NUM0
arow('ebkg', 'Result: EBITDA per kg (excl. other income)', 'Rs./kg', None, {c: f'=Financials!{c}17*1000/{c}{R["ton"]}' for c in COLS}, NUM1, 'bold', inputs=False,
     note='Company quotes EBITDA incl. other income: FY25 Rs.12.6, FY26 Rs.13.6, Q2FY27 Rs.14.3 per kg. Guidance Rs.15 (FY27) and "prospect of Rs.18 in three years" (Q2FY27 call).')
arow('ebkg_c', 'memo: EBITDA per kg incl. other income (company basis)', 'Rs./kg', None, {c: f'=(Financials!{c}17+Financials!{c}20)*1000/{c}{R["ton"]}' for c in COLS}, NUM1, 'ratio', inputs=False)

gap('Other income, depreciation, interest, tax')
arow('oi', 'Other income, % of revenue', '%', {c: f'=Financials!{c}20/Financials!{c}6' for c in HIST}, {c: 0.009 for c in EST}, PCT,
     note='Interest, export incentives, forex. FY24-26 1.1% / 1.4% / 1.1%.')
arow('dep', 'Depreciation, % of opening net block + half the year\'s capex', '%', None, {c: 0.058 for c in EST}, PCT,
     note='FY25 5.1%, FY26 5.6%; machining assets depreciate faster.')
arow('ir', 'Interest rate on average debt', '%', None, {c: 0.115 for c in EST}, PCT, note='FY26 about 11.8% (includes bill discounting charges).')
arow('tax', 'Tax rate', '%', {c: f'=Financials!{c}28/Financials!{c}27' for c in HIST}, {c: 0.252 for c in EST}, PCT, note='Section 115BAA; FY26 25.4%.')

gap('Working capital (days of revenue)')
arow('inv_d', 'Inventory', 'days', {c: f'=Financials!{c}49/Financials!{c}6*365' for c in HIST}, {c: 53 for c in EST}, NUM0, note='FY24-26: 55 / 53 / 52 days.')
arow('rec_d', 'Trade receivables', 'days', {c: f'=Financials!{c}50/Financials!{c}6*365' for c in HIST}, {'G': 97, 'H': 95, 'I': 93, 'J': 92}, NUM0,
     note='FY24-26: 87 / 99 / 98 days. Exports run longer; the company is negotiating fewer credit days on new contracts (Q1FY27 call).')
arow('pay_d', 'Trade payables', 'days', {c: f'=Financials!{c}38/Financials!{c}6*365' for c in HIST}, {c: 72 for c in EST}, NUM0,
     note='FY24-26: 63 / 72 / 73 days of revenue (includes fettling and job-work vendors).')
arow('oca_d', 'Other current assets', 'days', {c: f'=Financials!{c}51/Financials!{c}6*365' for c in HIST}, {c: 9 for c in EST}, NUM0)
arow('ocl_d', 'Other current liabilities and provisions', 'days', {c: f'=Financials!{c}39/Financials!{c}6*365' for c in HIST}, {c: 6 for c in EST}, NUM0)

gap('Capex, debt, dividends, shares')
arow('capex', 'Capex', 'Rs. mn', {c: f'=-Financials!{c}62' for c in HIST}, {'G': 650, 'H': 800, 'I': 400, 'J': 450}, NUM0,
     note='FY27E: Rs.35 crore maintenance (Q1FY27 call) + Rs.30 crore of the Rs.75 crore machining project; FY28E Rs.45 crore machining + Rs.35 crore (machining ramped by H2FY28, Q2FY27 call).')
arow('debt', 'Total borrowings (term loans + working-capital lines), year end', 'Rs. mn', {c: f'=Financials!{c}36+Financials!{c}37' for c in HIST},
     {'G': 2450, 'H': 2500, 'I': 2300, 'J': 2000}, NUM0,
     note='Rs.257 crore at Mar-26 (term loans about Rs.187 crore at Jun-26, to fall about Rs.30 crore by Mar-27). Machining capex partly debt-funded in FY28. A revolver adds debt only if cash falls below the minimum.')
arow('mincash', 'Minimum cash', 'Rs. mn', None, {c: 500 for c in EST}, NUM0)
arow('dps', 'Dividend paid in the year, per share', 'Rs.', None, {'G': 0.70}, NUM2,
     note='FY27E: Rs.0.70 (35% on Rs.2) for FY26, paid in FY27. Then payout below x previous year EPS.')
arow('payout', 'Dividend payout (paid next year), % of PAT', '%', None, {'H': 0.15, 'I': 0.15, 'J': 0.15}, PCT, note='FY24-26 paid 6-12% of PAT.')
for c in EST[1:]:
    a[f'{c}{R["dps"]}'] = f'={c}{R["payout"]}*Financials!{prev(c)}83'; a[f'{c}{R["dps"]}'].number_format = NUM2; a[f'{c}{R["dps"]}'].font = BLACK
arow('shares', 'Shares outstanding (Rs.2 each)', 'mn', {c: 87.001 for c in HIST}, {c: 87.001 for c in EST}, NUM2, note='8,70,01,000 shares; no change.')
a.freeze_panes = 'D4'

# =====================================================================================
# 2. FINANCIALS
# =====================================================================================
fs = sheet('Financials', widths={'L': 60})
fs['B1'] = 'Nelcast - Financials, standalone (Rs. mn). FY24-FY26 audited (Annual Reports FY25, FY26); FY27E-FY30E linked to Assumptions.'; fs['B1'].font = f(bold=True, size=11)
fs['B2'] = 'Year ends 31 March. The subsidiary (NC Energy, captive power) is a Rs.38.6 crore investment; consolidated and standalone numbers are nearly the same.'; fs['B2'].font = NOTE
AS = lambda k, c: f'Assumptions!{c}{R[k]}'


def fr(r, label, unit, vals, fmt=NUM0, kind='normal', note=None):
    put(fs, r, label, unit, vals, fmt, kind, note)


header(fs, 4, 'P&L, Rs. mn')
fr(6, 'Revenue from operations', '', {**hv('rev'), **{c: f'={AS("rev", c)}' for c in EST}}, kind='bold')
fr(7, 'growth, yoy', '', {c: f'={c}6/{prev(c)}6-1' for c in COLS[1:]}, PCT, 'ratio')
fr(9, 'Raw materials (incl. change in stock)', '', {**hv('mat'), **{c: f'={c}6*{AS("mat", c)}' for c in EST}})
fr(10, 'Employee cost', '', {**hv('emp'), **{c: f'={prev(c)}10*(1+{AS("emp_g", c)})' for c in EST}})
fr(11, 'Other expenses', '', {c: f'=SUM({c}12:{c}15)' for c in COLS})
fr(12, 'Power and fuel', '', {**hv('pow'), **{c: f'={AS("pow", c)}*{AS("ton", c)}/1000' for c in EST}}, kind='sub')
fr(13, 'Fettling, machining, other manufacturing', '', {**hv('fet'), **{c: f'={AS("fet", c)}*{AS("ton", c)}/1000' for c in EST}}, kind='sub')
fr(14, 'Freight and forwarding', '', {**hv('frt'), **{c: f'={c}6*{AS("frt", c)}' for c in EST}}, kind='sub')
fr(15, 'Stores, repairs, selling and admin', '', {**hv('oth'), **{c: f'={AS("oth", c)}' for c in EST}}, kind='sub')
fr(16, 'Total expenses', '', {c: f'={c}9+{c}10+{c}11' for c in COLS}, kind='bold')
fr(17, 'EBITDA (excl. other income)', '', {c: f'={c}6-{c}16' for c in COLS}, kind='bold')
fr(18, 'margin %', '', {c: f'={c}17/{c}6' for c in COLS}, PCT, 'ratio')
fr(19, 'growth, yoy', '', {c: f'={c}17/{prev(c)}17-1' for c in COLS[1:]}, PCT, 'ratio')
fr(20, 'Other income', '', {**hv('oi'), **{c: f'={c}6*{AS("oi", c)}' for c in EST}})
fr(21, 'Depreciation & amortisation', '', {**hv('dep'), **{c: f'={AS("dep", c)}*({prev(c)}44+{AS("capex", c)}/2)' for c in EST}})
fr(23, 'EBIT', '', {c: f'={c}17+{c}20-{c}21' for c in COLS}, kind='bold')
fr(24, 'margin %', '', {c: f'={c}23/{c}6' for c in COLS}, PCT, 'ratio')
fr(25, 'Finance costs', '', {**hv('fin'), **{c: f'={AS("ir", c)}*AVERAGE({prev(c)}43-{prev(c)}90,{AS("debt", c)})' for c in EST}})
fr(26, 'Exceptional items (profit on sale of surplus land)', '', {**hv('exc'), **{c: 0 for c in EST}})
fr(27, 'PBT', '', {c: f'={c}23-{c}25+{c}26' for c in COLS}, kind='bold')
fr(28, 'Tax', '', {**hv('tax'), **{c: f'={c}27*{AS("tax", c)}' for c in EST}})
fr(29, 'effective tax rate %', '', {c: f'={c}28/{c}27' for c in COLS}, PCT, 'ratio')
fr(30, 'PAT', '', {c: f'={c}27-{c}28' for c in COLS}, kind='bold')
fr(31, 'margin %', '', {c: f'={c}30/{c}6' for c in COLS}, PCT, 'ratio')
fr(32, 'growth, yoy', '', {c: f'={c}30/{prev(c)}30-1' for c in COLS[1:]}, PCT, 'ratio')

header(fs, 34, 'Balance Sheet, Rs. mn')
fr(35, 'Net worth', '', {**{c: H['sc'][i] + H['oe'][i] for i, c in enumerate(HIST)}, **{c: f'={prev(c)}35+{c}30-{AS("dps", c)}*{AS("shares", c)}' for c in EST}}, kind='bold',
   note='Share capital Rs.17.4 crore (Rs.2 shares) plus other equity.')
fr(36, 'Long-term borrowings', '', {**hv('ltb'), **{c: f'={AS("debt", c)}*0.15' for c in EST}},
   note='Forecast: 15% of total borrowings (term-loan share).')
fr(37, 'Short-term borrowings (cash credit, current maturities; incl. revolver)', '', {**hv('stb'), **{c: f'={AS("debt", c)}*0.85+{c}90' for c in EST}})
fr(38, 'Trade payables', '', {**hv('pay'), **{c: f'={c}6*{AS("pay_d", c)}/365' for c in EST}})
fr(39, 'Other current liabilities and provisions', '', {**hv('ocl'), **{c: f'={c}6*{AS("ocl_d", c)}/365' for c in EST}})
fr(40, 'Deferred tax liability', '', {**hv('dtl'), **{c: f'={prev(c)}40' for c in EST}})
fr(41, 'Total liabilities and equity', '', {c: f'=SUM({c}35:{c}40)' for c in COLS}, kind='bold')
fr(43, 'memo: total debt', '', {c: f'={c}36+{c}37' for c in COLS})
fr(44, 'Net fixed assets (PPE, CWIP, intangibles)', '', {**hv('nfa'), **{c: f'={prev(c)}44+{AS("capex", c)}-{c}21' for c in EST}})
fr(45, 'Investments (incl. NC Energy subsidiary)', '', {**hv('inv_nc'), **{c: f'={prev(c)}45' for c in EST}})
fr(46, 'Other non-current assets', '', {**hv('onca'), **{c: f'={prev(c)}46' for c in EST}})
fr(49, 'Inventories', '', {**hv('inv'), **{c: f'={c}6*{AS("inv_d", c)}/365' for c in EST}})
fr(50, 'Trade receivables', '', {**hv('recv'), **{c: f'={c}6*{AS("rec_d", c)}/365' for c in EST}})
fr(51, 'Other current assets', '', {**hv('oca'), **{c: f'={c}6*{AS("oca_d", c)}/365' for c in EST}})
fr(52, 'Cash and bank', '', {**hv('cash'), **{c: f'={c}89+{c}90' for c in EST}})
fr(53, 'Total assets', '', {c: f'={c}44+{c}45+{c}46+SUM({c}49:{c}52)' for c in COLS}, kind='bold')
fr(54, 'CHECK: assets - liabilities (must be 0)', '', {c: f'=ROUND({c}53-{c}41,3)' for c in COLS}, NUM2, 'check')

header(fs, 56, 'Cash Flow, Rs. mn')
fr(57, 'PAT', '', {c: f'={c}30' for c in EST})
fr(58, 'Depreciation', '', {c: f'={c}21' for c in EST})
fr(59, 'Change in working capital', '', {c: f'=-(({c}49+{c}50+{c}51)-({prev(c)}49+{prev(c)}50+{prev(c)}51))+(({c}38+{c}39)-({prev(c)}38+{prev(c)}39))' for c in EST})
fr(60, 'Cash from operations (after interest)', '', {**{c: H['cfo'][i] - H['intpaid'][i] for i, c in enumerate(HIST)}, **{c: f'=SUM({c}57:{c}59)' for c in EST}}, kind='bold',
   note='History: reported CFO less interest paid (the company shows interest under financing), so it compares with the forecast.')
fr(62, 'Capex', '', {**{c: -H['capex'][i] for i, c in enumerate(HIST)}, **{c: f'=-{AS("capex", c)}' for c in EST}})
fr(63, 'Free cash flow', '', {c: f'={c}60+{c}62' for c in COLS}, kind='bold')
fr(64, 'Dividends paid', '', {**{c: -H['div'][i] for i, c in enumerate(HIST)}, **{c: f'=-{AS("dps", c)}*{AS("shares", c)}' for c in EST}})
fr(65, 'Change in base borrowings', '', {c: f'={AS("debt", c)}-({prev(c)}43-{prev(c)}90)' for c in EST})
fr(66, 'Change in revolver', '', {c: f'={c}90-{prev(c)}90' for c in EST})
fr(67, 'Net change in cash', '', {c: f'={c}63+{c}64+{c}65+{c}66' for c in EST}, kind='bold')
fr(68, 'CHECK: opening cash + net change - closing cash (must be 0)', '', {c: f'=ROUND({prev(c)}52+{c}67-{c}52,3)' for c in EST}, NUM2, 'check')
fs['B88'] = 'Cash and revolver mechanics'; fs['B88'].font = BOLD
fr(89, 'Cash before revolver', '', {c: f'={prev(c)}52+{c}63+{c}64+{c}65-{prev(c)}90' for c in EST})
fr(90, 'Revolver drawn (year end)', '', {**{c: 0 for c in HIST}, **{c: f'=MAX(0,{AS("mincash", c)}-{c}89)' for c in EST}})

header(fs, 70, 'Ratios')
fr(71, 'Inventory days', 'days', {c: f'={c}49/{c}6*365' for c in COLS})
fr(72, 'Receivable days', 'days', {c: f'={c}50/{c}6*365' for c in COLS})
fr(73, 'Payable days', 'days', {c: f'={c}38/{c}6*365' for c in COLS})
fr(74, 'Net working capital, % of revenue', '%', {c: f'=({c}49+{c}50+{c}51-{c}38-{c}39)/{c}6' for c in COLS}, PCT)
fr(75, 'Net debt', 'Rs. mn', {c: f'={c}43-{c}52' for c in COLS})
fr(76, 'Net debt / EBITDA', 'x', {c: f'={c}75/{c}17' for c in COLS}, NUM2)
fr(77, 'CFO / PAT', 'x', {c: f'={c}60/{c}30' for c in COLS}, NUM2)
fr(78, 'DuPont: net margin', '%', {c: f'={c}30/{c}6' for c in COLS}, PCT, 'ratio')
fr(79, 'DuPont: asset turnover', 'x', {c: f'={c}6/AVERAGE({prev(c)}53,{c}53)' for c in COLS[1:]}, NUM2)
fr(80, 'DuPont: equity multiplier', 'x', {c: f'=AVERAGE({prev(c)}53,{c}53)/AVERAGE({prev(c)}35,{c}35)' for c in COLS[1:]}, NUM2)
fr(81, 'ROE', '%', {c: f'={c}78*{c}79*{c}80' for c in COLS[1:]}, PCT, 'bold')
fr(82, 'RoCE, pre-tax (EBIT / average equity + debt)', '%', {c: f'={c}23/AVERAGE({prev(c)}35+{prev(c)}43,{c}35+{c}43)' for c in COLS[1:]}, PCT)
fr(83, 'EPS', 'Rs.', {c: f'={c}30/{AS("shares", c)}' for c in COLS}, NUM2, 'bold')
fr(84, 'EPS growth', '%', {c: f'={c}83/{prev(c)}83-1' for c in COLS[1:]}, PCT, 'ratio')
fr(85, 'BVPS', 'Rs.', {c: f'={c}35/{AS("shares", c)}' for c in COLS}, NUM1)
fr(86, 'EBITDA per kg (excl. other income)', 'Rs./kg', {c: f'={c}17*1000/{AS("ton", c)}' for c in COLS}, NUM1)
fs.freeze_panes = 'D5'

# =====================================================================================
# 3. QTRLY
# =====================================================================================
q = wb.create_sheet('Qtrly'); q.sheet_view.showGridLines = False
for r in range(1, 40):
    for c in range(1, 15):
        q.cell(r, c).fill = GREY; q.cell(r, c).font = BLACK
q.column_dimensions['A'].width = 2.5; q.column_dimensions['B'].width = 40
QC = ['C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L']
QY = ['Q1FY26A', 'Q2FY26A', 'Q3FY26A', 'Q4FY26A', 'Q1FY27A', 'Q2FY27A', 'H1FY27A', 'H2FY27E', 'FY26A', 'FY27E']
for c in QC:
    q.column_dimensions[c].width = 10
q.column_dimensions['M'].width = 60
q['B1'] = 'Nelcast - quarterly P&L, Rs. mn (standalone)'; q['B1'].font = f(bold=True, size=11)
q['B2'] = 'Quarters: StockScans standalone results (Rs. crore, rounded) x 10. H2FY27E = FY27E (Financials) less H1FY27A. Tonnes: company figures, or EBITDA / EBITDA per kg where not given.'; q['B2'].font = NOTE
for y, c in zip(QY, QC):
    x = q[f'{c}4']; x.value = y; x.font = BOLD; x.alignment = Alignment(horizontal='right')
for cc in range(2, 13):
    q.cell(4, cc).border = Border(bottom=THIN)
QD = {  # Rs. crore: Q1FY26, Q2FY26, Q3FY26, Q4FY26, Q1FY27, Q2FY27
    'rev': [332, 299, 330, 368, 341.06, 405.99], 'exp': [304, 282, 296, 336, 325.26, 373.19],
    'oi': [4.14, 4.27, 2.57, 2.99, 4.34, 3.61], 'fin': [9.32, 8.43, 7.91, 6.87, 6.57, 7.45], 'dep': [6.45, 6.57, 6.60, 7.38, 6.84, 6.97],
    'tax': [4.10, 1.60, 5.45, 5.36, 1.55, 5.78], 'ton': [22073, 20777, 22602, 25852, 22442, 25455], 'exp_r': [115.4, 79.0, None, None, 113.2, 140.9]}
lines = [(6, 'rev', 'Revenue from operations', 'bold'), (7, 'g', 'growth, yoy', 'ratio'), (8, 'exp', 'Operating expenses', 'n'),
         (9, 'ebitda', 'EBITDA (excl. other income)', 'bold'), (10, 'em', 'margin %', 'ratio'), (11, 'oi', 'Other income', 'n'),
         (12, 'fin', 'Finance costs', 'n'), (13, 'dep', 'Depreciation', 'n'), (14, 'pbt', 'PBT', 'bold'), (15, 'tax', 'Tax', 'n'),
         (16, 'pat', 'PAT', 'bold'), (18, 'ton', 'Tonnes sold', 'n'), (19, 'real', 'Realisation, Rs./kg', 'n'), (20, 'ekg', 'EBITDA per kg (excl. other income)', 'n'),
         (21, 'ekgc', 'EBITDA per kg incl. other income (company basis)', 'n'), (22, 'exp_r', 'Exports', 'n')]
FMAP = {'rev': 6, 'oi': 20, 'fin': 25, 'dep': 21, 'tax': 28}
for r, k, lab, kind in lines:
    q.cell(r, 2, ('   ' + lab) if kind == 'ratio' else lab).font = {'bold': BOLD, 'ratio': RED_I}.get(kind, BLACK)
    for i, (c, y) in enumerate(zip(QC, QY)):
        val = None; fm = PCT if kind == 'ratio' else (NUM1 if k in ('real', 'ekg', 'ekgc') else NUM0)
        if k in QD and i < 6:
            src = QD[k][i]
            val = None if src is None else (src if k == 'ton' else src * 10)
        elif k in QD and y == 'H1FY27A':
            val = f'=G{r}+H{r}' if k != 'exp_r' else 2541
        elif k in QD and y == 'FY26A':
            val = {'rev': '=Financials!F6', 'exp': '=Financials!F16', 'oi': '=Financials!F20', 'fin': '=Financials!F25', 'dep': '=Financials!F21',
                   'tax': '=Financials!F28', 'ton': f'=Assumptions!F{R["ton"]}', 'exp_r': f'=Assumptions!F{R["exp"]}'}[k]
        elif k in QD and y == 'FY27E':
            val = {'rev': '=Financials!G6', 'exp': '=Financials!G16', 'oi': '=Financials!G20', 'fin': '=Financials!G25', 'dep': '=Financials!G21',
                   'tax': '=Financials!G28', 'ton': f'=Assumptions!G{R["ton"]}', 'exp_r': f'=Assumptions!G{R["exp"]}'}[k]
        elif k in QD and y == 'H2FY27E':
            val = f'=L{r}-I{r}'
        elif k == 'ebitda':
            val = f'={c}6-{c}8'
        elif k == 'em':
            val = f'={c}9/{c}6'
        elif k == 'pbt':
            val = f'={c}9+{c}11-{c}12-{c}13'
        elif k == 'pat':
            val = f'={c}14-{c}15'
        elif k == 'real':
            val = f'={c}6*1000/{c}18'
        elif k == 'ekg':
            val = f'={c}9*1000/{c}18'
        elif k == 'ekgc':
            val = f'=({c}9+{c}11)*1000/{c}18'
        elif k == 'g':
            val = {'G': '=G6/C6-1', 'H': '=H6/D6-1', 'L': '=L6/K6-1'}.get(c)
        if val is not None:
            x = q[f'{c}{r}']; x.value = val; x.number_format = fm
            x.font = RED_I if kind == 'ratio' else (BOLD if kind == 'bold' else (GRN if isinstance(val, str) and ('Financials' in val or 'Assumptions' in val) else BLACK))
q['B24'] = 'memo: sum of FY26 quarters less audited FY26 revenue (rounding only)'; q['B24'].font = NOTE
q['K24'] = '=C6+D6+E6+F6-K6'; q['K24'].number_format = NUM1; q['K24'].font = NOTE
q['B25'] = 'H2FY27E vs H2FY26A revenue growth'; q['B25'].font = RED_I
q['J25'] = '=J6/(E6+F6)-1'; q['J25'].number_format = PCT; q['J25'].font = RED_I
q['B26'] = 'Q3FY26/Q4FY26 tonnes derived from EBITDA / EBITDA per kg (Q4FY26 PPT: Rs.13.5/kg); Q3FY26 as FY26 less the other quarters. Q2FY27 tonnes = Rs.36.4 crore / Rs.14.3 per kg (PPT Q2FY27).'
q['B26'].font = NOTE

# =====================================================================================
# 4. VALUATION
# =====================================================================================
v = wb.create_sheet('Valuation'); v.sheet_view.showGridLines = False
for r in range(1, 70):
    for c in range(1, 12):
        v.cell(r, c).font = BLACK
v.column_dimensions['A'].width = 6; v.column_dimensions['B'].width = 42; v.column_dimensions['C'].width = 18
for c in 'DEFGHIJ':
    v.column_dimensions[c].width = 10
v.column_dimensions['K'].width = 70
VC = ['D', 'E', 'F', 'G', 'H', 'I', 'J']; FC = dict(zip(VC, COLS))
CMP = 221.67
v['B2'] = 'CMP'; v['B2'].font = f(color='366092'); v['B2'].fill = LBLUE
v['C2'] = CMP; v['C2'].font = BLUE; v['C2'].number_format = NUM2; v['C2'].fill = LBLUE
v['D2'] = '<<NSE close 22-Dec-2026 (Screener). Replace with Bloomberg.>>'; v['D2'].font = f(color='FF0000')
v['B3'] = 'No of Shares (mn)'; v['B3'].font = BOLD; v['B3'].fill = LBLUE
v['C3'] = f'=Assumptions!F{R["shares"]}'; v['C3'].number_format = NUM2; v['C3'].fill = LBLUE
v['B4'] = 'Market Cap (Rs. mn)'; v['B4'].font = BOLD; v['B4'].fill = LBLUE
v['C4'] = '=C2*C3'; v['C4'].number_format = NUM0; v['C4'].fill = LBLUE
v.cell(6, 2, 'Nelcast - Valuation Matrix').font = WHITE_B
for cc in range(2, 11):
    v.cell(6, cc).fill = BAND
for y, c in zip(YEARS, VC):
    x = v[f'{c}7']; x.value = y; x.font = f(color='366092'); x.alignment = Alignment(horizontal='right')
for cc in range(2, 11):
    v.cell(7, cc).border = Border(bottom=THIN)


def vrow(r, mult, label, unit, fm, tpl, mult_fmt='0'):
    if mult is not None:
        x = v.cell(r, 1, mult); x.font = BLUE; x.number_format = mult_fmt
    v.cell(r, 2, label).font = BOLD if label.startswith('-Target') else BLACK
    v.cell(r, 3, unit).font = BLACK
    for c in VC:
        fc = FC[c]; pfc = COLS[COLS.index(fc) - 1] if fc != 'D' else 'D'
        x = v[f'{c}{r}']; x.value = tpl.format(c=c, fc=fc, pfc=pfc, r=r); x.number_format = fm
    for cc in range(2, 11):
        v.cell(r, cc).border = Border(bottom=HAIR)


v['B8'] = 'P/E methodology'; v['B8'].font = BOLD
vrow(9, None, 'EPS', 'Rs./ share', NUM2, '=Financials!{fc}83')
vrow(10, None, 'At CMP of Rs.221.67/share', 'implied P/E', NUM1, '=$C$2/{c}9')
for r, m in ((11, 27), (12, 36), (13, 45)):
    vrow(r, m, f'-Target Price @{m}x P/E', 'Rs./ share', NUM0, '=$A{r}*{c}9')
v['B15'] = 'EV/EBITDA methodology'; v['B15'].font = BOLD
vrow(16, None, 'EBITDA (excl. other income)', 'Rs. mn', NUM0, '=Financials!{fc}17')
vrow(17, None, 'At CMP of Rs.221.67/share', 'implied EV/ EBITDA', NUM1, '=($C$4+Financials!{fc}75)/{c}16')
for r, m in ((18, 15), (19, 20), (20, 25)):
    vrow(r, m, f'-Target Price @{m}x EV/ EBITDA', 'Rs./ share', NUM0, '=($A{r}*{c}16-Financials!{pfc}75)/$C$3')
v['B21'] = 'EV/EBITDA targets deduct net debt at the previous year end (FY24 uses FY24).'; v['B21'].font = NOTE
v['B23'] = 'P/BV methodology'; v['B23'].font = BOLD
vrow(24, None, 'BVPS', 'Rs./share', NUM1, '=Financials!{fc}85')
vrow(25, None, 'At CMP of Rs.221.67/share', 'implied P/BV', NUM1, '=$C$2/{c}24')
for r, m in ((26, 3.5), (27, 5.0), (28, 6.5)):
    vrow(r, m, f'-Target Price @{m}x P/BV', 'Rs./ share', NUM0, '=$A{r}*{c}24', mult_fmt='0.0')
for cell in ('I12', 'I19', 'I27'):
    v[cell].fill = YEL
v.cell(31, 2, 'Target price').font = WHITE_B
for cc in range(2, 11):
    v.cell(31, cc).fill = BAND
items = [('Valuation basis', 'P/E on FY29E EPS', None), ('Target P/E (x)', 36, '0.0'), ('FY29E EPS (Rs.)', '=I9', NUM2),
         ('Target price (Rs.)', '=C33*C34', NUM0), ('CMP (Rs.)', '=C2', NUM2), ('Upside / (downside)', '=C35/C36-1', PCT),
         ('Rating', '=IF(C37>0.15,"BUY",IF(C37>=-0.05,"HOLD","SELL"))', None),
         ('Cross-check: EV/EBITDA @20x FY29E', '=I19', NUM0), ('Cross-check: P/BV @5x FY29E', '=I27', NUM0),
         ("Cross-check: Nelcast's own 3-year median P/E (24.6x) on FY29E", '=24.6*I9', NUM0)]
for i, (lab, val, fm) in enumerate(items):
    rr = 32 + i
    v.cell(rr, 2, lab).font = BOLD if i in (3, 5, 6) else BLACK
    x = v.cell(rr, 3, val); x.font = BLUE if i == 1 else (BOLD if i in (3, 5, 6) else BLACK)
    if fm:
        x.number_format = fm
    for cc in range(2, 4):
        v.cell(rr, cc).border = Border(bottom=HAIR)
v['D38'] = 'BUY above +15%, HOLD -5% to +15%, SELL below -5%'; v['D38'].font = NOTE
v['K33'] = ('Plain average trailing P/E of listed casting and forging peers (StockScans, 22-Dec-2026): Kirloskar Ferrous 16.7x, Steelcast 39.4x, '
            'Alicon Castalloy 40.6x, Happy Forgings 46.9x = 35.9x; no discount. The investor sets the final multiple.'); v['K33'].font = NOTE
v.cell(44, 2, 'Peers (StockScans, 22-Dec-2026; check on Bloomberg)').font = WHITE_B
for cc in range(2, 11):
    v.cell(44, cc).fill = BAND
for j, t in enumerate(['Company', 'P/E (x)', 'EV/EBITDA (x)', 'P/BV (x)', 'Why a peer']):
    x = v.cell(45, 2 + j, t); x.font = BOLD; x.border = Border(bottom=THIN)
peers = [('Kirloskar Ferrous', 16.7, 8.7, 1.5, 'Grey/ductile iron castings for autos and tractors, plus pig iron'),
         ('Steelcast', 39.4, 28.9, 8.3, 'Steel castings, exports to US/European equipment makers'),
         ('Alicon Castalloy', 40.6, 9.9, 2.6, 'Auto castings (aluminium), Indian and European customers'),
         ('Happy Forgings', 46.9, 32.8, 7.2, 'Forgings for tractors, CVs and off-highway; same customers')]
for i, pr in enumerate(peers):
    for j, val in enumerate(pr):
        x = v.cell(46 + i, 2 + j, val); x.font = BLUE if j in (1, 2, 3) else BLACK; x.number_format = ['@', '0.0', '0.0', '0.0', '@'][j]
v['B50'] = 'Average'; v['B50'].font = BOLD
for col in 'CDE':
    v[f'{col}50'] = f'=AVERAGE({col}46:{col}49)'; v[f'{col}50'].number_format = '0.0'; v[f'{col}50'].font = BOLD
v['B51'] = 'Nelcast at CMP (FY26A EPS / EBITDA / book)'; v['B51'].font = BOLD
for col, val in (('C', '=C2/F9'), ('D', '=F17'), ('E', '=C2/F24')):
    v[f'{col}51'] = val; v[f'{col}51'].number_format = '0.0'; v[f'{col}51'].font = BOLD
v['B52'] = 'Excluded: AIA Engineering (mill liners), Bharat Forge (defence, large), Electrosteel Castings (pipes), PTC Industries (aerospace).'; v['B52'].font = NOTE

# =====================================================================================
# 5. FINSUMM
# =====================================================================================
s = wb.create_sheet('FinSumm', 0); s.sheet_view.showGridLines = False
s.column_dimensions['A'].width = 2.5; s.column_dimensions['B'].width = 42
for c in COLS:
    s.column_dimensions[c].width = 10
s['B1'] = 'Nelcast Ltd (NSE: NELCAST) - Abridged financial statements (Rs. mn; years to March)'; s['B1'].font = f(bold=True, size=11)
s['B2'] = '="CMP Rs."&TEXT(Valuation!C2,"0.00")&" | Target Rs."&TEXT(Valuation!C35,"0")&" | Upside "&TEXT(Valuation!C37,"0%")&" | Rating "&Valuation!C38'
s['B2'].font = BOLD


def band(rr, title):
    s.cell(rr, 2, title).font = WHITE_B
    for cc in range(2, 11):
        s.cell(rr, cc).fill = BAND
    for y, c in zip(YEARS, COLS):
        x = s[f'{c}{rr}']; x.value = y; x.font = WHITE_B; x.alignment = Alignment(horizontal='right')


lines = [('P&L, Rs. mn', None), ('Revenue', 6), ('EBITDA', 17), ('Other income', 20), ('Depreciation', 21), ('Finance costs', 25), ('PBT', 27), ('PAT', 30), ('EPS (Rs.)', 83),
         ('Balance sheet, Rs. mn', None), ('Net worth', 35), ('Total debt', 43), ('Cash', 52), ('Net debt', 75), ('Net fixed assets', 44), ('NWC, % of revenue', 74),
         ('Cash flow, Rs. mn', None), ('Cash from operations', 60), ('Capex', 62), ('Free cash flow', 63),
         ('Key drivers', None), ('Tonnes', 'A:ton'), ('Utilisation', 'A:util'), ('Realisation (Rs./kg)', 'A:real'), ('Exports (Rs. mn)', 'A:exp'), ('EBITDA per kg (Rs.)', 86),
         ('Growth and margins', None), ('Revenue growth', 7), ('EBITDA margin', 18), ('PAT margin', 31),
         ('Returns', None), ('ROE', 81), ('RoCE (pre-tax)', 82), ('Net debt / EBITDA', 76)]
PCTL = {'Revenue growth', 'EBITDA margin', 'PAT margin', 'ROE', 'RoCE (pre-tax)', 'NWC, % of revenue', 'Utilisation'}
rr = 4
for lab, src in lines:
    if src is None:
        band(rr, lab); rr += 1; continue
    s.cell(rr, 2, lab).font = BLACK
    for c in COLS:
        if isinstance(src, int) and src in (7, 81, 82) and c == 'D':
            continue
        val = f'=Assumptions!{c}{R[src[2:]]}' if isinstance(src, str) else f'=Financials!{c}{src}'
        x = s[f'{c}{rr}']; x.value = val
        x.number_format = PCT if lab in PCTL else (NUM2 if 'EPS' in lab or 'Net debt /' in lab else (NUM1 if 'Rs./kg' in lab or 'per kg' in lab else NUM0))
        x.font = RED_I if lab in ('Revenue growth', 'EBITDA margin', 'PAT margin') else BLACK
    for cc in range(2, 11):
        s.cell(rr, cc).border = Border(bottom=HAIR)
    rr += 1
s.freeze_panes = 'D4'
wb.move_sheet('Assumptions', offset=-(wb.sheetnames.index('Assumptions') - 1))
wb.save(OUT)
print('saved', OUT, wb.sheetnames)
print(R)
