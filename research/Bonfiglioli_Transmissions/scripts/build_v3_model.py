"""Bonfiglioli Transmissions - simple single-case model (v3), in the investor's JSW Energy house format.
Assumptions proposed by us while the investor was away (notes/assumptions_proposed.md); to be discussed.
History (Rs. crore) is read from BONFIG_Model_v2.xlsx (restated Prospectus figures, checked in the 28-Nov final check)
and converted to Rs. mn. Year ends 31 December: FY25 = Jan-Dec 2025.
Run: python3 -I build_v3_model.py  -> ../BONFIG_Model_v3.xlsx"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

BASE = '/home/user/Power/research/Bonfiglioli_Transmissions'
OUT = f'{BASE}/BONFIG_Model_v3.xlsx'
v2 = openpyxl.load_workbook(f'{BASE}/BONFIG_Model_v2.xlsx', data_only=True)
P2, S2, Q2 = v2['P&L'], v2['Segments'], v2['Quarterly']
hist = lambda ws, r: [ws.cell(r, c).value * 10 for c in (2, 3, 4)]  # FY23-FY25, crore -> mn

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
    w = {'A': 2.5, 'B': 46, 'C': 9, 'L': 2}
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


def put(ws, r, label, unit='', vals=None, fmt=NUM0, kind='normal', note=None, note_col=13):
    lab = ws.cell(r, 2, ('   ' + label) if kind in ('ratio', 'sub') else label)
    lab.font = {'bold': BOLD, 'ratio': RED_I, 'check': RED_B}.get(kind, BLACK)
    ws.cell(r, 3, unit).font = BLACK
    for c, val in (vals or {}).items():
        x = ws[f'{c}{r}']; x.value = val; x.number_format = fmt
        x.font = {'ratio': RED_I, 'bold': BOLD, 'check': RED_B}.get(kind, BLACK)
    if note:
        ws.cell(r, note_col, note).font = NOTE


# =====================================================================================
# 1. ASSUMPTIONS
# =====================================================================================
a = sheet('Assumptions', widths={'M': 90})
a['B1'] = 'Bonfiglioli Transmissions - Assumptions (single case; proposed 29-Nov-2026, to be discussed with the investor)'; a['B1'].font = f(bold=True, size=11)
a['B2'] = 'Blue = input (change here). Black = formula / reported history. Rs. mn unless stated. Year ends 31 December (FY25 = Jan-Dec 2025). FY26E = 9 months actual + Q4 estimate (see Qtrly).'; a['B2'].font = NOTE
R = {}; row = [4]


def arow(key, label, unit, hv=None, ev=None, fmt=NUM0, kind='normal', note=None, inputs=True):
    r = row[0]; vals = {}
    vals.update(hv or {}); vals.update(ev or {})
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


H3 = lambda vals: dict(zip(HIST, vals))
growth_f = lambda key: {c: f'={c}{R[key]}/{prev(c)}{R[key]}-1' for c in HIST[1:]}
header(a, row[0], 'Revenue by business'); row[0] += 1
# Industry & Automation
arow('ia', 'Industry & Automation (gear motors, gearboxes; dealers and OEMs)', 'Rs. mn', H3(hist(S2, 5)), None, NUM0, 'bold')
arow('ia_g', 'growth', '%', growth_f('ia'), {'G': 0.23, 'H': 0.12, 'I': 0.11, 'J': 0.10, 'K': 0.10}, PCT, 'ratio',
     note='9MFY26 +25.8% (Rs.753 vs 598 crore). FY26E +23% implies Q4 +15%. Then 12/11/10/10%: market 8.0% (F&S gear motors, Pros p.156) plus some share gain; below the 15% company guidance.')
# Off-highway
arow('ohm', 'Off-Highway Mobility (construction, agriculture drives)', 'Rs. mn', H3(hist(S2, 6)), None, NUM0, 'bold')
arow('ohm_g', 'growth', '%', growth_f('ohm'), {'G': 0.38, 'H': 0.15, 'I': 0.12, 'J': 0.10, 'K': 0.10}, PCT, 'ratio',
     note='9MFY26 +43% (new programmes incl. John Deere). FY26E +38% implies Q4 +25%. Then 15/12/10/10%: market 9.6% (Pros p.168) plus new programmes ramping in FY27.')
# Wind
arow('wind', 'Wind (yaw and pitch drives)', 'Rs. mn', H3(hist(S2, 7)), None, NUM0, 'bold')
arow('wind_g', 'growth', '%', growth_f('wind'), {'G': 0.025, 'H': 0.06, 'I': 0.08, 'J': 0.08, 'K': 0.08}, PCT, 'ratio',
     note='9MFY26 +2.8%: GE (largest customer FY25, 11.4% of revenue) -30%, other wind customers +22% (Call p.11). FY26E +2.5%. Then 6/8/8/8%: market 9.9% (Pros p.178) less GE and US-tariff risk.')
# Others
arow('oth_rev', 'Others (scrap, export incentives, components)', 'Rs. mn', H3(hist(S2, 8)), None, NUM0)
arow('oth_pct', 'Others, % of the three businesses', '%', {c: f'={c}{R["oth_rev"]}/({c}{R["ia"]}+{c}{R["ohm"]}+{c}{R["wind"]})' for c in HIST},
     {c: 0.023 for c in EST}, PCT, note='FY23-25: 2.1% / 3.1% / 2.4%; 9MFY26 1.9%.')
arow('hd', 'New heavy-duty gearbox plant (Talegaon)', 'Rs. mn', None, {'G': 0, 'H': 0, 'I': 100, 'J': 400, 'K': 800}, NUM0, 'bold',
     note='Build from Q2 2027 (~1 year), "meaningful after CY28" (Call p.8-9, 13-14). Rs.10 / 40 / 80 crore in FY28-FY30E: a new entrant in a market where Elecon, Premium, Flender and Shanthi hold 77% (Pros p.151-153).')
for c in EST:  # business revenues from growth
    for k, g in (('ia', 'ia_g'), ('ohm', 'ohm_g'), ('wind', 'wind_g')):
        a[f'{c}{R[k]}'] = f'={prev(c)}{R[k]}*(1+{c}{R[g]})'; a[f'{c}{R[k]}'].number_format = NUM0; a[f'{c}{R[k]}'].font = BOLD
    a[f'{c}{R["oth_rev"]}'] = f'=({c}{R["ia"]}+{c}{R["ohm"]}+{c}{R["wind"]})*{c}{R["oth_pct"]}'; a[f'{c}{R["oth_rev"]}'].number_format = NUM0
arow('rev', 'Revenue from operations', 'Rs. mn', None,
     {c: f'={c}{R["ia"]}+{c}{R["ohm"]}+{c}{R["wind"]}+{c}{R["oth_rev"]}+{c}{R["hd"]}' for c in COLS}, NUM0, 'bold', inputs=False)
arow('rev_g', 'growth', '%', None, {c: f'={c}{R["rev"]}/{prev(c)}{R["rev"]}-1' for c in COLS[1:]}, PCT, 'ratio', inputs=False,
     note='Guidance: FY26 ~+20%, then ~15% a year for two years (PR p.2; Call p.7, 16). FY23-25 actual: +9.9% / +8.6%.')
arow('rev_chk', 'CHECK: businesses vs reported revenue (history, must be 0)', 'Rs. mn', {c: f'=ROUND({c}{R["rev"]}-Financials!{c}6,1)' for c in HIST}, None, NUM1, 'check')

gap('Costs')
arow('mat', 'Materials, core business, % of its revenue', '%', {c: f'=Financials!{c}9/Financials!{c}6' for c in HIST},
     {'G': 0.613, 'H': 0.623, 'I': 0.623, 'J': 0.623, 'K': 0.623}, PCT,
     note='FY23-25 64.2% / 63.6% / 62.1%; 9MFY26 61.1% (price rises ahead of costs, weak rupee). FY26E 61.3%; 62.3% from FY27: management expects the 2026 benefit to "temper down" (Call p.11-12).')
arow('mat_hd', 'Materials, heavy-duty plant, % of its revenue', '%', None, {c: 0.66 for c in EST}, PCT,
     note='Large castings and bought-in bearings; peers at this size run ~65-68%.')
arow('emp', 'Employee cost, % of revenue', '%', {c: f'=Financials!{c}10/Financials!{c}6' for c in HIST}, {c: 0.051 for c in EST}, PCT,
     note='FY23-25 5.3% / 5.3% / 5.3%; 9MFY26 5.1%. Low because ~40% of the 1,032 people are contract staff (Pros p.239).')
arow('roy', 'Royalty to Bonfiglioli S.p.A., % of revenue', '%', {c: f'=Financials!{c}11/Financials!{c}6' for c in HIST}, {c: 0.0445 for c in EST}, PCT,
     note='6% of licensed-product sales, excluding sales to the licensor = ~4.45% of revenue; "no plan to change" (LicAgr cl.5; Call p.13). H1FY26 4.48%.')
arow('fee', 'Group service fees, % of revenue', '%', {c: f'=Financials!{c}12/Financials!{c}6' for c in HIST}, {'G': 0.025, 'H': 0.024, 'I': 0.024, 'J': 0.024, 'K': 0.024}, PCT,
     note='Cost-sharing charges from the parent (cost + 5%; Pros p.253). FY25 2.4%; H1FY26 2.5%.')
arow('ox', 'Other expenses, % of revenue', '%', {c: f'=Financials!{c}13/Financials!{c}6' for c in HIST}, {'G': 0.071, 'H': 0.073, 'I': 0.073, 'J': 0.073, 'K': 0.073}, PCT,
     note='Power, freight, stores, repairs, warranty. FY23-25 8.7% / 8.3% / 7.4%; 9MFY26 about 7.1%.')
arow('hd_fix', 'Heavy-duty plant fixed costs (staff, power, overheads)', 'Rs. mn', None, {'G': 0, 'H': 20, 'I': 60, 'J': 100, 'K': 120}, NUM0,
     note='Start-up costs before revenue: Rs.2 crore FY27E, Rs.6 / 10 / 12 crore FY28-30E.')

gap('Other income, depreciation, interest, tax')
arow('yld', 'Interest on cash, % of opening cash', '%', None, {c: 0.065 for c in EST}, PCT, note='Fixed deposits.')
arow('oi_oth', 'Other other income', 'Rs. mn', None, {'G': 30, 'H': 20, 'I': 20, 'J': 20, 'K': 20}, NUM0,
     note='9MFY26 other income Rs.10.5 crore. FY24-25 included one-off transfer-pricing refunds from the parent (Rs.14.1 / 8.0 crore, inside revenue).')
arow('dep', 'Depreciation, % of opening net block + half the year\'s capex', '%', None, {c: 0.145 for c in EST}, PCT,
     note='FY24 14.7%, FY25 15.3% of opening net block. 9MFY26 Rs.40.3 crore.')
arow('fin', 'Finance costs, % of revenue', '%', {c: f'=Financials!{c}26/Financials!{c}6' for c in HIST}, {c: 0.0035 for c in EST}, PCT,
     note='No borrowings; leases, bill discounting and interest on advances. 9MFY26 0.36%.')
arow('tax', 'Tax rate', '%', {c: f'=Financials!{c}28/Financials!{c}27' for c in HIST}, {c: 0.257 for c in EST}, PCT, note='9MFY26 25.7%; FY25 26.9%.')

gap('Working capital')
arow('inv_d', 'Inventory', 'days of revenue', {c: f'=Financials!{c}49/Financials!{c}6*365' for c in HIST}, {c: 60 for c in EST}, NUM0,
     note='FY23-25: 72 / 63 / 58 days.')
arow('rec_d', 'Trade receivables', 'days of revenue', {c: f'=Financials!{c}50/Financials!{c}6*365' for c in HIST}, {c: 90 for c in EST}, NUM0,
     note='FY23-25: 89 / 80 / 94 days. Group companies pay in ~150 days vs ~84 for third parties (Pros p.330).')
arow('pay_d', 'Trade payables', 'days of materials', {c: f'=Financials!{c}44/Financials!{c}9*365' for c in HIST}, {c: 95 for c in EST}, NUM0,
     note='FY23-25: 129 / 96 / 96 days.')
arow('oca_d', 'Other current assets', 'days of revenue', {c: f'=Financials!{c}51/Financials!{c}6*365' for c in HIST}, {c: 16 for c in EST}, NUM0)
arow('ocl_d', 'Other liabilities and provisions', 'days of revenue', {c: f'=Financials!{c}45/Financials!{c}6*365' for c in HIST}, {c: 20 for c in EST}, NUM0)

gap('Capex, dividends and shares')
arow('capex', 'Capex', 'Rs. mn', {c: f'=-Financials!{c}62' for c in HIST}, {'G': 1000, 'H': 1500, 'I': 1200, 'J': 1000, 'K': 1000}, NUM0,
     note='Guidance ~Rs.100 crore FY26, ~Rs.150 crore FY27 (heavy-duty plant; Call p.8-9). FY28E Rs.120 crore (plant completion; Mannur moves to Talegaon H2 2028). Then Rs.100 crore a year.')
arow('div_paid', 'Dividends paid', 'Rs. mn', {c: f'=-Financials!{c}64' for c in HIST}, {'G': 1099.78}, NUM0,
     note='FY26E = the Rs.110 crore interim paid to the parent in H1FY26, before the IPO (Pros p.280). From FY27E: payout below x previous year PAT.')
arow('payout', 'Dividend payout (paid next year), % of PAT', '%', None, {'H': 0.40, 'I': 0.40, 'J': 0.40, 'K': 0.40}, PCT, note='FY23-25 paid 44% / 24% / 48% of PAT.')
for c in EST[1:]:
    a[f'{c}{R["div_paid"]}'] = f'={c}{R["payout"]}*Financials!{prev(c)}31'; a[f'{c}{R["div_paid"]}'].number_format = NUM0; a[f'{c}{R["div_paid"]}'].font = BLACK
arow('sc', 'Share capital (Rs.10 shares)', 'Rs. mn', None, {c: 1879.96 for c in EST}, NUM1,
     note='1:2 bonus allotted 25-Jan-2026 (capitalised from reserves): 18,79,95,834 shares (Pros p.111, 287). No fresh issue in the IPO (offer for sale).')
arow('shares', 'Shares outstanding', 'mn', {c: 187.995834 for c in HIST}, {c: 187.995834 for c in EST}, NUM2, note='History adjusted for the bonus.')
a.freeze_panes = 'D4'

# =====================================================================================
# 2. FINANCIALS
# =====================================================================================
fs = sheet('Financials', widths={'M': 60})
fs['B1'] = 'Bonfiglioli Transmissions - Financials, standalone (Rs. mn). FY23-FY25 restated (Prospectus p.284-286); FY26E-FY30E linked to Assumptions.'; fs['B1'].font = f(bold=True, size=11)
fs['B2'] = 'Year ends 31 December. Continuing operations (an IT/R&D unit was sold to the group in 2024). No subsidiaries.'; fs['B2'].font = NOTE
AS = lambda k, c: f'Assumptions!{c}{R[k]}'
HV = {'rev': hist(P2, 3), 'mat': hist(P2, 7), 'emp': hist(P2, 9), 'roy': hist(P2, 10), 'fee': hist(P2, 11), 'ox': hist(P2, 12),
      'oi': hist(P2, 18), 'dep': hist(P2, 16), 'fin': hist(P2, 19), 'tax': hist(P2, 21), 'disc': hist(P2, 24),
      'sc': hist(P2, 44), 'oe': hist(P2, 45), 'bor': hist(P2, 47), 'lease': hist(P2, 48), 'pay': hist(P2, 49), 'ocl': hist(P2, 50),
      'nfa': hist(P2, 37), 'onca': hist(P2, 38), 'inv': hist(P2, 39), 'recv': hist(P2, 40), 'oca': hist(P2, 42), 'cash': hist(P2, 41),
      'cfo': hist(P2, 60), 'capex': hist(P2, 61), 'div': hist(P2, 64), 'bb': hist(P2, 65), 'nb': hist(P2, 66)}
hv = lambda k: dict(zip(HIST, HV[k]))


def fr(r, label, unit, vals, fmt=NUM0, kind='normal', note=None, links=()):
    put(fs, r, label, unit, vals, fmt, kind, note)
    for c in links:
        fs[f'{c}{r}'].font = GRN


header(fs, 4, 'P&L, Rs. mn')
fr(6, 'Revenue from operations', '', {**hv('rev'), **{c: f'={AS("rev", c)}' for c in EST}}, kind='bold')
fr(7, 'growth, yoy', '', {c: f'={c}6/{prev(c)}6-1' for c in COLS[1:]}, PCT, 'ratio')
fr(9, 'Materials (incl. change in stock)', '', {**hv('mat'), **{c: f'=({c}6-{AS("hd", c)})*{AS("mat", c)}+{AS("hd", c)}*{AS("mat_hd", c)}' for c in EST}})
fr(10, 'Employee cost', '', {**hv('emp'), **{c: f'={c}6*{AS("emp", c)}' for c in EST}})
fr(11, 'Royalty to the parent', '', {**hv('roy'), **{c: f'={c}6*{AS("roy", c)}' for c in EST}})
fr(12, 'Group service fees (professional fees)', '', {**hv('fee'), **{c: f'={c}6*{AS("fee", c)}' for c in EST}})
fr(13, 'Other expenses', '', {**hv('ox'), **{c: f'={c}6*{AS("ox", c)}+{AS("hd_fix", c)}' for c in EST}})
fr(14, 'Total expenses', '', {c: f'=SUM({c}9:{c}13)' for c in COLS}, kind='bold')
fr(16, 'EBITDA', '', {c: f'={c}6-{c}14' for c in COLS}, kind='bold')
fr(17, 'margin %', '', {c: f'={c}16/{c}6' for c in COLS}, PCT, 'ratio')
fr(18, 'growth, yoy', '', {c: f'={c}16/{prev(c)}16-1' for c in COLS[1:]}, PCT, 'ratio')
fr(20, 'Other income', '', {**hv('oi'), **{c: f'={AS("yld", c)}*{prev(c)}52+{AS("oi_oth", c)}' for c in EST}})
fr(21, 'Depreciation & amortisation', '', {**hv('dep'), **{c: f'={AS("dep", c)}*({prev(c)}47+{AS("capex", c)}/2)' for c in EST}})
fr(23, 'EBIT', '', {c: f'={c}16+{c}20-{c}21' for c in COLS}, kind='bold')
fr(24, 'margin %', '', {c: f'={c}23/{c}6' for c in COLS}, PCT, 'ratio')
fr(26, 'Finance costs', '', {**hv('fin'), **{c: f'={c}6*{AS("fin", c)}' for c in EST}})
fr(27, 'PBT', '', {c: f'={c}23-{c}26' for c in COLS}, kind='bold')
fr(28, 'Tax', '', {**hv('tax'), **{c: f'={c}27*{AS("tax", c)}' for c in EST}})
fr(29, 'effective tax rate %', '', {c: f'={c}28/{c}27' for c in COLS}, PCT, 'ratio')
fr(31, 'PAT, continuing operations', '', {c: f'={c}27-{c}28' for c in COLS}, kind='bold')
fr(32, 'margin %', '', {c: f'={c}31/{c}6' for c in COLS}, PCT, 'ratio')
fr(33, 'growth, yoy', '', {c: f'={c}31/{prev(c)}31-1' for c in COLS[1:]}, PCT, 'ratio')
fr(34, 'PAT from discontinued operations', '', {**hv('disc'), **{c: 0 for c in EST}}, note='IT/R&D unit transferred to the group in 2024 (Pros p.285).')

header(fs, 36, 'Balance Sheet, Rs. mn')
fr(37, 'Share capital', '', {**hv('sc'), **{c: f'={AS("sc", c)}' for c in EST}})
fr(38, 'Other equity', '', {**hv('oe'), **{c: f'={prev(c)}38+{c}31+{c}34-{AS("div_paid", c)}-({c}37-{prev(c)}37)' for c in EST}})
fr(39, 'Net worth', '', {c: f'={c}37+{c}38' for c in COLS}, kind='bold')
fr(40, 'Borrowings', '', {**hv('bor'), **{c: 0 for c in EST}})
fr(41, 'Lease liabilities', '', {**hv('lease'), **{c: f'={prev(c)}41' for c in EST}})
fr(42, 'Total debt (incl. leases)', '', {c: f'={c}40+{c}41' for c in COLS}, kind='bold')
fr(44, 'Trade payables', '', {**hv('pay'), **{c: f'={c}9*{AS("pay_d", c)}/365' for c in EST}})
fr(45, 'Other liabilities and provisions', '', {**hv('ocl'), **{c: f'={c}6*{AS("ocl_d", c)}/365' for c in EST}})
fr(46, 'Total liabilities and equity', '', {c: f'={c}39+{c}42+{c}44+{c}45' for c in COLS}, kind='bold')
fr(47, 'Net fixed assets (PPE, CWIP, intangibles, right-of-use)', '', {**hv('nfa'), **{c: f'={prev(c)}47+{AS("capex", c)}-{c}21' for c in EST}})
fr(48, 'Other non-current assets (loans to group, deposits, DTA)', '', {**hv('onca'), **{c: f'={prev(c)}48' for c in EST}})
fr(49, 'Inventories', '', {**hv('inv'), **{c: f'={c}6*{AS("inv_d", c)}/365' for c in EST}})
fr(50, 'Trade receivables', '', {**hv('recv'), **{c: f'={c}6*{AS("rec_d", c)}/365' for c in EST}})
fr(51, 'Other current assets', '', {**hv('oca'), **{c: f'={c}6*{AS("oca_d", c)}/365' for c in EST}})
fr(52, 'Cash and bank (incl. deposits)', '', {**hv('cash'), **{c: f'={prev(c)}52+{c}68' for c in EST}})
fr(53, 'Total assets', '', {c: f'=SUM({c}47:{c}52)' for c in COLS}, kind='bold')
fr(54, 'CHECK: assets - liabilities (must be 0)', '', {c: f'=ROUND({c}53-{c}46,3)' for c in COLS}, NUM2, 'check')

header(fs, 56, 'Cash Flow, Rs. mn')
fr(57, 'PAT (incl. discontinued)', '', {c: f'={c}31+{c}34' for c in EST})
fr(58, 'Depreciation', '', {c: f'={c}21' for c in EST})
fr(59, 'Change in working capital', '', {c: f'=-(({c}49+{c}50+{c}51)-({prev(c)}49+{prev(c)}50+{prev(c)}51))+(({c}44+{c}45)-({prev(c)}44+{prev(c)}45))' for c in EST})
fr(60, 'Cash from operations', '', {**hv('cfo'), **{c: f'=SUM({c}57:{c}59)' for c in EST}}, kind='bold')
fr(62, 'Capex', '', {**hv('capex'), **{c: f'=-{AS("capex", c)}' for c in EST}})
fr(63, 'Free cash flow (CFO - capex)', '', {c: f'={c}60+{c}62' for c in COLS}, kind='bold')
fr(64, 'Dividends paid', '', {**hv('div'), **{c: f'=-{AS("div_paid", c)}' for c in EST}})
fr(65, 'Share buyback', '', {**hv('bb'), **{c: 0 for c in EST}})
fr(66, 'Net borrowings', '', {**hv('nb'), **{c: 0 for c in EST}})
fr(67, 'Other (deposits, loans to group, interest; history balancing)', '', {c: f'=({c}52-{prev(c)}52)-({c}63+{c}64+{c}65+{c}66)' for c in HIST[1:]} | {c: 0 for c in EST})
fr(68, 'Net change in cash and bank', '', {c: f'={c}63+{c}64+{c}65+{c}66+{c}67' for c in COLS[1:]}, kind='bold')
fr(69, 'CHECK: opening cash + net change - closing cash (must be 0)', '', {c: f'=ROUND({prev(c)}52+{c}68-{c}52,3)' for c in COLS[1:]}, NUM2, 'check')

header(fs, 71, 'Ratios')
fr(72, 'Inventory days (of revenue)', 'days', {c: f'={c}49/{c}6*365' for c in COLS})
fr(73, 'Receivable days (of revenue)', 'days', {c: f'={c}50/{c}6*365' for c in COLS})
fr(74, 'Payable days (of materials)', 'days', {c: f'={c}44/{c}9*365' for c in COLS})
fr(75, 'Net working capital, % of revenue', '%', {c: f'=({c}49+{c}50+{c}51-{c}44-{c}45)/{c}6' for c in COLS}, PCT)
fr(77, 'Net debt (negative = net cash)', 'Rs. mn', {c: f'={c}42-{c}52' for c in COLS})
fr(78, 'CFO / PAT', 'x', {c: f'={c}60/({c}31+{c}34)' for c in COLS}, NUM2)
fr(79, 'Royalty + group fees, % of revenue', '%', {c: f'=({c}11+{c}12)/{c}6' for c in COLS}, PCT)
fr(80, 'Capex, % of revenue', '%', {c: f'=-{c}62/{c}6' for c in COLS}, PCT)
fr(82, 'DuPont: net margin', '%', {c: f'={c}31/{c}6' for c in COLS}, PCT, 'ratio')
fr(83, 'DuPont: asset turnover (revenue / average assets)', 'x', {c: f'={c}6/AVERAGE({prev(c)}53,{c}53)' for c in COLS[1:]}, NUM2)
fr(84, 'DuPont: equity multiplier (average assets / average equity)', 'x', {c: f'=AVERAGE({prev(c)}53,{c}53)/AVERAGE({prev(c)}39,{c}39)' for c in COLS[1:]}, NUM2)
fr(85, 'ROE (on average equity)', '%', {c: f'={c}82*{c}83*{c}84' for c in COLS[1:]}, PCT, 'bold')
fr(86, 'RoCE, pre-tax (EBIT / average equity + debt)', '%', {c: f'={c}23/AVERAGE({prev(c)}39+{prev(c)}42,{c}39+{c}42)' for c in COLS[1:]}, PCT)
header(fs, 88, 'Per share')
fr(89, 'Shares outstanding (bonus-adjusted)', 'mn', {c: f'={AS("shares", c)}' for c in COLS}, NUM2)
fr(90, 'EPS (continuing)', 'Rs.', {c: f'={c}31/{c}89' for c in COLS}, NUM1, 'bold')
fr(91, 'growth, yoy', '%', {c: f'={c}90/{prev(c)}90-1' for c in COLS[1:]}, PCT, 'ratio')
fr(92, 'BVPS', 'Rs.', {c: f'={c}39/{c}89' for c in COLS}, NUM1)
fr(93, 'Dividend paid per share', 'Rs.', {c: f'=-{c}64/{c}89' for c in COLS}, NUM1)
fs.freeze_panes = 'D5'

# =====================================================================================
# 3. QTRLY (quarters; Q4FY26E = FY26E less 9MFY26A)
# =====================================================================================
q = wb.create_sheet('Qtrly'); q.sheet_view.showGridLines = False
QC = ['C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L']
QY = ['Q3FY25A', 'Q4FY25A', 'Q1FY26A', 'Q2FY26A', 'Q3FY26A', 'Q4FY26E', '9MFY25A', '9MFY26A', 'FY25A', 'FY26E']
for r in range(1, 45):
    for c in range(1, 14):
        q.cell(r, c).fill = GREY; q.cell(r, c).font = BLACK
q.column_dimensions['A'].width = 2.5; q.column_dimensions['B'].width = 40
for c in QC:
    q.column_dimensions[c].width = 10
q.column_dimensions['M'].width = 60
q['B1'] = 'Bonfiglioli Transmissions - quarterly P&L, Rs. mn (year to December; Q3FY26 = Jul-Sep 2026)'; q['B1'].font = f(bold=True, size=11)
q['B2'] = 'Results filings (Q3FY26 results p.1; Q2FY26 not reviewed by auditors). Q4FY25 = FY25 less 9MFY25; Q1FY26 = H1FY26 less Q2FY26. Q4FY26E = FY26E (Financials) less 9MFY26A.'; q['B2'].font = NOTE
for y, c in zip(QY, QC):
    x = q[f'{c}4']; x.value = y; x.font = BOLD; x.alignment = Alignment(horizontal='right')
q['B4'] = 'Quarterly P&L, Rs. mn'; q['B4'].font = BOLD
for cc in range(2, 13):
    q.cell(4, cc).border = Border(bottom=THIN)
Q2COL = {'Q3FY25A': 2, 'Q4FY25A': 3, 'Q1FY26A': 4, 'Q2FY26A': 5, 'Q3FY26A': 6, '9MFY25A': 9, '9MFY26A': 10}
QROW = {'rev': 3, 'mat': 6, 'emp': 7, 'ox': 8, 'oi': 12, 'dep': 11, 'fin': 13, 'tax': 15, 'ia': 21, 'ohm': 22, 'wind': 23, 'oth': 24}
FSR = {'rev': 6, 'mat': 9, 'emp': 10, 'oi': 20, 'dep': 21, 'fin': 26, 'tax': 28}
qlines = [(6, 'rev', 'Revenue from operations', 'bold'), (7, 'g', 'growth, yoy', 'ratio'), (9, 'mat', 'Materials (incl. change in stock)', 'n'),
          (10, 'emp', 'Employee cost', 'n'), (11, 'ox', 'Other expenses (incl. royalty and group fees)', 'n'), (13, 'ebitda', 'EBITDA', 'bold'),
          (14, 'em', 'margin %', 'ratio'), (16, 'oi', 'Other income', 'n'), (17, 'dep', 'Depreciation', 'n'), (18, 'fin', 'Finance costs', 'n'),
          (19, 'pbt', 'PBT', 'bold'), (20, 'tax', 'Tax', 'n'), (22, 'pat', 'PAT', 'bold'), (23, 'pm', 'margin %', 'ratio'), (24, 'pg', 'PAT growth, yoy', 'ratio'),
          (27, 'ia', 'Industry & Automation', 'n'), (28, 'ohm', 'Off-Highway Mobility', 'n'), (29, 'wind', 'Wind', 'n'), (30, 'oth', 'Others (incl. heavy-duty from FY28)', 'n'),
          (31, 'segsum', 'Total (check vs revenue below)', 'bold'), (32, 'iag', 'growth yoy: Industry & Automation', 'ratio'),
          (33, 'ohmg', 'growth yoy: Off-Highway Mobility', 'ratio'), (34, 'windg', 'growth yoy: Wind', 'ratio')]
q['B26'] = 'Revenue by business, Rs. mn'; q['B26'].font = BOLD
for cc in range(2, 13):
    q.cell(26, cc).border = Border(bottom=THIN)
YOY = {'H': ('H', 'D'), 'G': ('G', 'C'), 'J': ('J', 'I'), 'L': ('L', 'K')}  # Q4FY26E vs Q4FY25, Q3 vs Q3, 9M vs 9M, FY vs FY
for r, k, lab, kind in qlines:
    q.cell(r, 2, ('   ' + lab) if kind == 'ratio' else lab).font = {'bold': BOLD, 'ratio': RED_I}.get(kind, BLACK)
    for c, y in zip(QC, QY):
        val = None; fm = PCT if kind == 'ratio' else NUM0
        if k in QROW:
            if y in Q2COL:
                src = Q2.cell(QROW[k], Q2COL[y]).value
                val = None if src is None else src * 10
            elif y == 'FY25A':
                if k in FSR:
                    val = f'=Financials!F{FSR[k]}'
                elif k == 'ox':
                    val = '=SUM(Financials!F11:F13)'
                else:
                    val = f'=Assumptions!F{R[k if k != "oth" else "oth_rev"]}'
            elif y == 'FY26E':
                if k in FSR:
                    val = f'=Financials!G{FSR[k]}'
                elif k == 'ox':
                    val = '=SUM(Financials!G11:G13)'
                elif k == 'oth':
                    val = f'=Assumptions!G{R["oth_rev"]}+Assumptions!G{R["hd"]}'
                else:
                    val = f'=Assumptions!G{R[k]}'
            elif y == 'Q4FY26E':
                val = f'=L{r}-J{r}'
        elif k == 'ebitda':
            val = f'={c}6-{c}9-{c}10-{c}11'
        elif k == 'pbt':
            val = f'={c}13+{c}16-{c}17-{c}18'
        elif k == 'pat':
            val = f'={c}19-{c}20'
        elif k == 'em':
            val = f'={c}13/{c}6'
        elif k == 'pm':
            val = f'={c}22/{c}6'
        elif k == 'segsum' and q[f'{c}27'].value is not None:
            val = f'=SUM({c}27:{c}30)'
        elif k in ('g', 'pg', 'iag', 'ohmg', 'windg') and c in YOY:
            base_r = {'g': 6, 'pg': 22, 'iag': 27, 'ohmg': 28, 'windg': 29}[k]
            n, d = YOY[c]
            if q[f'{d}{base_r}'].value is not None and q[f'{n}{base_r}'].value is not None:
                val = f'={n}{base_r}/{d}{base_r}-1'
        if val is not None:
            x = q[f'{c}{r}']; x.value = val; x.number_format = fm
            x.font = RED_I if kind == 'ratio' else (BOLD if kind == 'bold' else (GRN if isinstance(val, str) and val.startswith(('=Financials', '=Assumptions', '=SUM(Fin')) else BLACK))
q['B36'] = 'CHECK: Q4FY25A + 9MFY25A = FY25A revenue (must be 0)'; q['B36'].font = RED_B
q['K36'] = '=ROUND(D6+I6-K6,1)'; q['K36'].font = RED_B
q['B37'] = 'CHECK: Q1FY26A + Q2FY26A + Q3FY26A = 9MFY26A revenue (must be 0)'; q['B37'].font = RED_B
q['J37'] = '=ROUND(E6+F6+G6-J6,1)'; q['J37'].font = RED_B
q['B38'] = 'Q4FY25A businesses are derived from FY25 less 9MFY25 (investor presentation); Q1 and Q2FY26 business splits were not disclosed.'; q['B38'].font = NOTE

# =====================================================================================
# 4. VALUATION (JSW matrix; valuation year FY28E = Jan-Dec 2028)
# =====================================================================================
v = wb.create_sheet('Valuation'); v.sheet_view.showGridLines = False
for r in range(1, 70):
    for c in range(1, 12):
        v.cell(r, c).font = BLACK
v.column_dimensions['A'].width = 6; v.column_dimensions['B'].width = 40; v.column_dimensions['C'].width = 18
for c in 'DEFGHIJ':
    v.column_dimensions[c].width = 10
v.column_dimensions['K'].width = 60
VC = ['D', 'E', 'F', 'G', 'H', 'I', 'J']; VY = ['FY24', 'FY25', 'FY26E', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
FC = dict(zip(VC, COLS[1:]))
CMP = 803.25
v['B2'] = 'CMP'; v['B2'].font = f(color='366092'); v['B2'].fill = LBLUE
v['C2'] = CMP; v['C2'].font = BLUE; v['C2'].number_format = NUM2; v['C2'].fill = LBLUE
v['D2'] = '<<Please check: NSE close 26-Nov-2026; Screener close 27-Nov-2026 Rs.803.00. Replace with Bloomberg.>>'; v['D2'].font = f(color='FF0000')
v['B3'] = 'No of Shares (mn)'; v['B3'].font = BOLD; v['B3'].fill = LBLUE
v['C3'] = '=Financials!G89'; v['C3'].number_format = NUM2; v['C3'].fill = LBLUE
v['B4'] = 'Market Cap (Rs. mn)'; v['B4'].font = BOLD; v['B4'].fill = LBLUE
v['C4'] = '=C2*C3'; v['C4'].number_format = NUM0; v['C4'].fill = LBLUE
v.cell(6, 2, 'Bonfiglioli Transmissions - Valuation Matrix (years to December)').font = WHITE_B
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
vrow(9, None, 'EPS', 'Rs./ share', NUM1, '=Financials!{fc}90')
vrow(10, None, 'At CMP of Rs.803.25/share', 'implied P/E', NUM1, '=$C$2/{c}9')
for r, m in ((11, 35), (12, 47), (13, 59)):
    vrow(r, m, f'-Target Price @{m}x P/E', 'Rs./ share', NUM0, '=$A{r}*{c}9')
v['B15'] = 'EV/EBITDA methodology'; v['B15'].font = BOLD
vrow(16, None, 'EBITDA', 'Rs. mn', NUM0, '=Financials!{fc}16')
vrow(17, None, 'At CMP of Rs.803.25/share', 'implied EV/ EBITDA', NUM1, '=($C$4+Financials!{fc}77)/{c}16')
for r, m in ((18, 21), (19, 28), (20, 35)):
    vrow(r, m, f'-Target Price @{m}x EV/ EBITDA', 'Rs./ share', NUM0, '=($A{r}*{c}16-Financials!{pfc}77)/Financials!{fc}89')
v['B21'] = 'EV/EBITDA targets deduct net debt (here net cash, so it adds) at the previous year end.'; v['B21'].font = NOTE
v['B23'] = 'P/BV methodology'; v['B23'].font = BOLD
vrow(24, None, 'BVPS', 'Rs./share', NUM1, '=Financials!{fc}92')
vrow(25, None, 'At CMP of Rs.803.25/share', 'implied P/BV', NUM1, '=$C$2/{c}24')
for r, m in ((26, 5), (27, 7), (28, 9)):
    vrow(r, m, f'-Target Price @{m}x P/BV', 'Rs./ share', NUM0, '=$A{r}*{c}24')
for cell in ('H12', 'H19', 'H27'):
    v[cell].fill = YEL
v.cell(31, 2, 'Target price').font = WHITE_B
for cc in range(2, 11):
    v.cell(31, cc).fill = BAND
items = [('Valuation basis', 'P/E on FY28E EPS (Jan-Dec 2028)', None), ('Target P/E (x)', 47, '0.0'), ('FY28E EPS (Rs.)', '=H9', NUM1),
         ('Target price (Rs.)', '=C33*C34', NUM0), ('CMP (Rs.)', '=C2', NUM2), ('Upside / (downside)', '=C35/C36-1', PCT),
         ('Rating', '=IF(C37>0.15,"BUY",IF(C37>=-0.05,"HOLD","SELL"))', None),
         ('Cross-check: EV/EBITDA @28x FY28E', '=H19', NUM0), ('Cross-check: P/BV @7x FY28E', '=H27', NUM0)]
for i, (lab, val, fm) in enumerate(items):
    rr = 32 + i
    v.cell(rr, 2, lab).font = BOLD if i in (3, 5, 6) else BLACK
    x = v.cell(rr, 3, val); x.font = BLUE if i == 1 else (BOLD if i in (3, 5, 6) else BLACK)
    if fm:
        x.number_format = fm
    for cc in range(2, 4):
        v.cell(rr, cc).border = Border(bottom=HAIR)
v['D38'] = 'BUY above +15%, HOLD -5% to +15%, SELL below -5%'; v['D38'].font = NOTE
v['K33'] = ('Plain average of the Prospectus peers\' trailing P/E (Screener 27-Nov-2026): Elecon 31.8x, Shanthi Gears 60.8x, Schaeffler India 43.6x, '
            'Timken India 51.2x = 46.9x; no discount or premium. To be finalised by the investor and checked on Bloomberg.'); v['K33'].font = NOTE
v['K32'] = 'Year to Dec-2028 is the closest 12 months to FY29E (Apr-28 to Mar-29) of March-year companies; 9 of 12 months overlap.'; v['K32'].font = NOTE
v.cell(42, 2, 'Peers (Screener, consolidated, close 27-Nov-2026; to be checked on Bloomberg)').font = WHITE_B
for cc in range(2, 11):
    v.cell(42, cc).fill = BAND
ph = ['Company', 'P/E (x)', 'EV/EBITDA (x)', 'P/BV (x)', 'EBITDA margin', 'ROE']
for j, t in enumerate(ph):
    x = v.cell(43, 2 + j, t); x.font = BOLD; x.border = Border(bottom=THIN); x.alignment = Alignment(horizontal='right' if j else 'left', wrap_text=True)
peers = [('Elecon Engineering', 31.8, 16.5, 3.9, 0.221), ('Shanthi Gears', 60.8, 37.9, 8.3, 0.200),
         ('Schaeffler India', 43.6, 25.9, 9.3, 0.182), ('Timken India', 51.2, 31.4, 7.4, 0.182)]
for i, pr in enumerate(peers):
    for j, val in enumerate(pr):
        x = v.cell(44 + i, 2 + j, val); x.font = BLUE if j else BLACK; x.number_format = ['@', '0.0', '0.0', '0.0', PCT][j]
v['B48'] = 'Average'; v['B48'].font = BOLD
for j, col in enumerate('CDEF'):
    v[f'{col}48'] = f'=AVERAGE({col}44:{col}47)'; v[f'{col}48'].number_format = '0.0' if j < 3 else PCT; v[f'{col}48'].font = BOLD
v['B49'] = 'Bonfiglioli at CMP (FY25A EPS; FY25A EBITDA, net cash)'; v['B49'].font = BOLD
for col, val, fm in (('C', '=C2/E9', '0.0'), ('D', '=E17', '0.0'), ('E', '=C2/E24', '0.0'), ('F', '=Financials!F17', PCT), ('G', '=Financials!F85', PCT)):
    v[f'{col}49'] = val; v[f'{col}49'].number_format = fm; v[f'{col}49'].font = BOLD
v['B50'] = 'EBITDA margins: FY26 (Elecon, Shanthi) or CY25 (Schaeffler, Timken), Prospectus p.119. Shanthi EV/EBITDA computed from Screener figures.'; v['B50'].font = NOTE

# =====================================================================================
# 5. FINSUMM
# =====================================================================================
s = wb.create_sheet('FinSumm', 0); s.sheet_view.showGridLines = False
s.column_dimensions['A'].width = 2.5; s.column_dimensions['B'].width = 42
for c in COLS:
    s.column_dimensions[c].width = 10
s['B1'] = 'Bonfiglioli Transmissions Ltd (NSE: BONFIG) - Abridged financial statements (Rs. mn; years to December)'; s['B1'].font = f(bold=True, size=11)
s['B2'] = '="CMP Rs."&TEXT(Valuation!C2,"0.00")&" | Target Rs."&TEXT(Valuation!C35,"0")&" | Upside "&TEXT(Valuation!C37,"0%")&" | Rating "&Valuation!C38'
s['B2'].font = BOLD


def band(rr, title):
    s.cell(rr, 2, title).font = WHITE_B
    for cc in range(2, 12):
        s.cell(rr, cc).fill = BAND
    for y, c in zip(YEARS, COLS):
        x = s[f'{c}{rr}']; x.value = y; x.font = WHITE_B; x.alignment = Alignment(horizontal='right')


lines = [('P&L, Rs. mn', None), ('Revenue', 6), ('EBITDA', 16), ('Depreciation', 21), ('Other income', 20), ('Finance costs', 26), ('PBT', 27), ('Tax', 28),
         ('PAT', 31), ('EPS (Rs.)', 90),
         ('Balance sheet, Rs. mn', None), ('Net worth', 39), ('Total debt (incl. leases)', 42), ('Cash and bank', 52), ('Net debt', 77), ('Net fixed assets', 47),
         ('Net working capital, % of revenue', 75), ('Total assets', 53),
         ('Cash flow, Rs. mn', None), ('Cash from operations', 60), ('Capex', 62), ('Free cash flow', 63), ('Dividends paid', 64),
         ('Revenue by business, Rs. mn', None), ('Industry & Automation', 'A:ia'), ('Off-Highway Mobility', 'A:ohm'), ('Wind', 'A:wind'), ('Heavy-duty plant', 'A:hd'),
         ('Growth and margins', None), ('Revenue growth', 7), ('EBITDA margin', 17), ('PAT margin', 32), ('Royalty + group fees, % of revenue', 79),
         ('Returns', None), ('ROE', 85), ('RoCE (pre-tax)', 86), ('CFO / PAT', 78)]
PCTL = {'Revenue growth', 'EBITDA margin', 'PAT margin', 'ROE', 'RoCE (pre-tax)', 'Royalty + group fees, % of revenue', 'Net working capital, % of revenue'}
rr = 4
for lab, src in lines:
    if src is None:
        band(rr, lab); rr += 1; continue
    s.cell(rr, 2, lab).font = BLACK
    for c in COLS:
        val = f'=Assumptions!{c}{R[src[2:]]}' if isinstance(src, str) else f'=Financials!{c}{src}'
        if isinstance(src, int) and src in (7, 85, 86, 18) and c == 'D':
            continue
        x = s[f'{c}{rr}']; x.value = val
        x.number_format = PCT if lab in PCTL else (NUM2 if 'CFO' in lab else (NUM1 if 'EPS' in lab else NUM0))
        x.font = RED_I if lab in ('Revenue growth', 'EBITDA margin', 'PAT margin') else BLACK
    for cc in range(2, 12):
        s.cell(rr, cc).border = Border(bottom=HAIR)
    rr += 1
s.freeze_panes = 'D4'
wb.move_sheet('Assumptions', offset=-(wb.sheetnames.index('Assumptions') - 1))
wb.save(OUT)
print('saved', OUT, wb.sheetnames)
print({k: v_ for k, v_ in R.items()})
