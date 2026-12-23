"""Ratnaveer Precision Engineering Ltd - single-case model v1 in the investor's JSW Energy house format.
Assumptions are our proposal (notes/assumptions_proposed.md), most likely and below guidance; to be discussed.
History: consolidated audited statements, Annual Report FY26 (FY25, FY26) and Annual Report FY25 (FY24 restated comparatives).
Volumes: tonnes produced per product line (Letter of Offer for the rights issue, 26-Aug-2026, p.30-31).
Two businesses: stainless steel (SS) products, and the new copper clad laminate (CCL) plant (first line due Feb-2027).
Year ends 31 March. Rs. mn.
Run: python3 -I build_model_v3.py -> ../RATNAVEER_Model_v3.xlsx (then python3 -I add_sotp.py ../RATNAVEER_Model_v3.xlsx)
v2 (22-Dec-2026): CCL price, utilisation and margin moved about halfway to management (the four separate haircuts compounded); line delays kept.
v3 (23-Dec-2026): CCL utilisation, price path and margin set from the CCL industry note (research/_themes/themes/CCL_copper_clad_laminates/); CMP Rs.330.60."""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

BASE = '/home/user/Power/research/Ratnaveer_Precision'
OUT = f'{BASE}/RATNAVEER_Model_v3.xlsx'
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
    w = {'A': 2.5, 'B': 50, 'C': 9, 'K': 2}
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
    'rev': [5953.79, 8918.78, 10687.36],
    'mat': [5122.06, 7545.29, 8925.57],          # cost of materials consumed + change in inventories
    'emp': [68.14, 102.74, 132.39], 'oth': [263.76, 406.84, 507.32],
    'oi': [70.21, 40.32, 96.74], 'dep': [58.24, 170.92, 254.14], 'fin': [120.87, 126.78, 204.89],
    'tax': [80.43, 138.38, 116.74],
    'nw': [2521.14, 3709.21, 6692.41], 'ltb': [339.39, 337.84, 485.68], 'stb': [1733.01, 1613.33, 2864.08],
    'pay': [439.55, 1206.74, 2223.76], 'ocl': [70.72, 462.73, 151.27], 'dtl': [57.07, 132.77, 198.91],
    'nfa': [1190.45, 2400.72, 3247.96], 'onca': [57.92, 106.19, 135.21], 'inv': [2449.29, 2928.46, 2894.44],
    'recv': [447.65, 656.18, 1746.48], 'oca': [420.15, 712.47, 1900.03], 'cash': [595.42, 658.60, 2691.99],
    'cfo': [123.50, 949.28, -481.60], 'intpaid': [120.87, 126.77, 204.89], 'capex': [658.80, 1380.81, 1069.61],
    'eq': [1150.22, 719.64, 2351.18],
    'cap': [30000, 41000, 51174], 't_fin': [20379, 28955, 35142], 't_wash': [1629, 4972, 6847],
    't_tube': [1019, 1246, 2095], 't_fast': [0, 0, 1487],
    'r_fin': [3988.0, 5970.5, 5649.2], 'rd': [197.01, 395.54, 568.17], 'rd_cum': [375.39, 770.93, 1339.10],
    'rd_dep': [12.67, 54.45, 100.25], 'wsh': [40.80, 50.29, 57.90], 'ysh': [48.69, 53.24, 67.99],
}
hv = lambda k: dict(zip(HIST, H[k]))

# =====================================================================================
# 1. ASSUMPTIONS
# =====================================================================================
a = sheet('Assumptions', widths={'L': 110})
a['B1'] = 'Ratnaveer Precision Engineering - Assumptions (single case; proposed 22-Dec-2026, to be discussed with the investor)'; a['B1'].font = f(bold=True, size=11)
a['B2'] = 'Blue = input. Black = formula / reported history. Green = link. Rs. mn unless stated. Year ends 31 March. Tonnes x Rs./kg / 1000 = Rs. mn; lakh sheets x Rs./sheet / 10 = Rs. mn.'; a['B2'].font = NOTE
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


header(a, row[0], 'Stainless steel (SS) business: volume and realisation'); row[0] += 1
arow('cap', 'SS installed capacity (all product lines)', 'tonnes', hv('cap'), {'G': 60000, 'H': 73000, 'I': 73000, 'J': 73000}, NUM0,
     note='FY24-26 30,000 / 41,000 / 51,174 t (Letter of Offer (LOF) Aug-2026 p.30-31). Phase II capex (Rs.58-67 crore) adds about 21,736 t (Infomerics Apr-2026 p.5). AR26 p.10-11 gives different per-line figures (finishing 36,000 t, tubes 6,000 t): disclosures conflict.')
arow('t_fin', 'Finishing sheets (polished SS sheets)', 'tonnes', hv('t_fin'), {'G': 37000, 'H': 37500, 'I': 37500, 'J': 37500}, NUM0, 'sub',
     note='Produced: 20,379 / 28,955 / 35,142 t vs 38,000 t capacity in FY26 (92%). No new finishing capacity announced, so flat near the ceiling.')
arow('t_wash', 'Washers, sheet-metal parts, solar hooks', 'tonnes', hv('t_wash'), {'G': 8800, 'H': 10000, 'I': 11500, 'J': 12500}, NUM0, 'sub',
     note='1,629 / 4,972 / 6,847 t (capacity 7,712 t in FY26). Phase II adds sheet-metal and clip capacity.')
arow('t_tube', 'Tubes and pipes', 'tonnes', hv('t_tube'), {'G': 2800, 'H': 4000, 'I': 5000, 'J': 5500}, NUM0, 'sub',
     note='1,019 / 1,246 / 2,095 t (capacity 2,420 t). Phase II expands tubes; Venus/Ratnamani are the scale players.')
arow('t_fast', 'Fasteners (nuts and bolts, started FY26)', 'tonnes', hv('t_fast'), {'G': 3400, 'H': 6500, 'I': 9000, 'J': 11500}, NUM0, 'sub',
     note='1,487 t in the first year (49% of 3,042 t capacity). Ramp-up with Phase II.')
arow('ton', 'Total SS tonnes', 'tonnes', {c: f'=SUM({c}{R["t_fin"]}:{c}{R["t_fast"]})' for c in HIST}, {c: f'=SUM({c}{R["t_fin"]}:{c}{R["t_fast"]})' for c in EST}, NUM0, 'bold', inputs=False,
     note='FY27E +14% (company does not give H1 tonnes). FY28E-FY30E +12% / +9% / +6%.')
arow('ton_g', 'growth', '%', None, {c: f'={c}{R["ton"]}/{prev(c)}{R["ton"]}-1' for c in COLS[1:]}, PCT, 'ratio', inputs=False)
arow('util', 'Utilisation', '%', {c: f'={c}{R["ton"]}/{c}{R["cap"]}' for c in HIST}, {c: f'={c}{R["ton"]}/{c}{R["cap"]}' for c in EST}, PCT, 'ratio', inputs=False)
arow('real', 'SS realisation incl. scrap sales (revenue per kg)', 'Rs./kg', {c: f'=Financials!{c}8*1000/{c}{R["ton"]}' for c in HIST}, {'G': 255}, NUM1,
     note='FY24-26 Rs.259 / 254 / 235 per kg. FY26 fell as finishing-sheet realisation dropped to Rs.161 from Rs.206 (memo below). FY27E Rs.255: mix shifts to washers, tubes and fasteners (Rs.330-410/kg) plus about 2.5% price.')
arow('real_g', 'Realisation growth', '%', {c: f'={c}{R["real"]}/{prev(c)}{R["real"]}-1' for c in HIST[1:]}, {'H': 0.04, 'I': 0.03, 'J': 0.03}, PCT, 'ratio',
     note='Mix (value-added share rises from 23% to 44% of tonnes by FY30E) and SS price pass-through. Nickel and chrome drive SS prices; the company buys back-to-back for about 75% of orders (Infomerics p.4).')
for c in EST[1:]:
    a[f'{c}{R["real"]}'] = f'={prev(c)}{R["real"]}*(1+{c}{R["real_g"]})'; a[f'{c}{R["real"]}'].number_format = NUM1
arow('rev_ss', 'SS revenue', 'Rs. mn', {c: f'=Financials!{c}8' for c in HIST}, {c: f'={c}{R["ton"]}*{c}{R["real"]}/1000' for c in EST}, NUM0, 'bold', inputs=False,
     note='FY27E Rs.1,326 crore: H1FY27 actual Rs.702 crore + H2 Rs.624 crore (+20% on H2FY26; Q2FY27 alone was Rs.387 crore). Guidance Rs.1,364 / 1,781 / 1,909 crore FY27-29 (press release 26-Nov-2026 p.4).')
for c in HIST:
    a[f'{c}{R["rev_ss"]}'].font = GRN
arow('rev_ss_g', 'growth', '%', None, {c: f'={c}{R["rev_ss"]}/{prev(c)}{R["rev_ss"]}-1' for c in COLS[1:]}, PCT, 'ratio', inputs=False)
arow('g_ss', 'memo: management SS revenue guidance', 'Rs. mn', None, {'G': 13644.7, 'H': 17806.0, 'I': 19090.9}, NUM0, inputs=False,
     note='Press release 26-Nov-2026 (revised), p.4 table 1. Nov-2025 call had guided Rs.1,500 crore for FY27 (Q2FY26 call p.6): already cut.')
arow('m_fin', 'memo: finishing-sheet realisation', 'Rs./kg', {c: f'={v}*1000/{c}{R["t_fin"]}' for c, v in zip(HIST, H['r_fin'])}, None, NUM1, inputs=False,
     note='Finishing-line revenue Rs.399 / 597 / 565 crore (LOF p.27-28) over tonnes. The 22% fall in FY26 is unexplained; question for management.')

gap('Copper clad laminate (CCL) business: lines x sheets x utilisation x price')
arow('lines', 'Effective production lines in the year (line-years)', 'lines', {c: 0 for c in HIST}, {'G': 0.1, 'H': 1.42, 'I': 3.92, 'J': 5.0}, NUM2,
     note='Guided: line 1 Feb-27, lines 2-3 Sep-27 / Dec-27, lines 4-5 Mar-28 / Jun-28 (PR 26-Nov-2026 p.2); the 3-Nov call gave Jun-27 / Sep-27 / Jan-28 / Apr-28 (Q2FY27 call p.4-5). We assume line 1 in Mar-27, lines 2-5 about three months late (Dec-27, Mar-28, Sep-28, Dec-28). Line 1 already slipped from Nov-26 (PPT Q1FY27 p.8) to Feb-27.')
arow('cap_line', 'Capacity per line', 'lakh sheets', None, {c: 15.84 for c in EST}, NUM2, note='15.84 lakh sheets a year per line; five lines = 79.2 lakh sheets (PR 26-Nov-2026 p.2).')
arow('ccl_cap', 'Effective CCL capacity in the year', 'lakh sheets', None, {c: f'={c}{R["lines"]}*{c}{R["cap_line"]}' for c in EST}, NUM1, inputs=False)
arow('ccl_util', 'Utilisation of effective capacity', '%', None, {'G': 0.40, 'H': 0.55, 'I': 0.60, 'J': 0.70}, PCT,
     note='v3: 55% / 60% / 70% in FY28E-FY30E (v2: 65% / 80% / 85%). CCL industry note: 80% in FY29E would be about 50 lakh sheets, roughly all of India\'s 2025 imports (UN Comtrade HS 741021: 19,723 t, est. 43-66 lakh sheets), in the plant\'s second year, while Wipro is producing and Kaynes and others are coming; management claims orders for nearly 50% of capacity (PR 21-Nov-2026). Management: 30% in month 1, 60% in month 2, 85% by month 3 (Q2FY27 call p.4) and 100% of all five lines in FY29 (implied by Rs.2,005 crore). New-entrant laminates need 6-18 months of customer qualification; vendor support is committed for 18-24 months (PPT Q2FY27 p.7).')
arow('ccl_sheets', 'CCL sheets sold', 'lakh sheets', None, {c: f'={c}{R["ccl_cap"]}*{c}{R["ccl_util"]}' for c in EST}, NUM1, inputs=False)
arow('ccl_price', 'CCL price per sheet', 'Rs./sheet', None, {'G': 2000, 'H': 2750, 'I': 2000, 'J': 1900}, NUM0,
     note='Implied by company figures: Rs.947/sheet in the original plan (Rs.750 crore on 79.2 lakh sheets, PPT Q1FY27 p.7) and Rs.2,531/sheet in the 26-Nov plan (Rs.2,005 crore on 79.2 lakh). Kingboard raised laminate prices eight times in 2026 (Digitimes, Oct-2026); "300%" is an industry-body claim (IPCA via Free Press Journal, 4-Aug-2026) we could not verify. v3: FY28E Rs.2,750 (the 2026-27 peak; standard Chinese FR-4 went from about RMB 110 to RMB 370-390 a sheet by Oct-2026, CCL note), then Rs.2,000 in FY29E and Rs.1,900 in FY30E as UBS expects prices to fall from mid-2027 (opinion). v2: Rs.2,000 a sheet, about halfway between the old plan (Rs.947) and the new one (Rs.2,531), easing to Rs.1,900 in FY30E (v1: Rs.1,800 falling to Rs.1,400) as glass-cloth capacity and new Indian plants (Wipro, Kaynes) arrive.')
arow('rev_ccl', 'CCL revenue', 'Rs. mn', {c: 0 for c in HIST}, {c: f'={c}{R["ccl_sheets"]}*{c}{R["ccl_price"]}/10' for c in EST}, NUM0, 'bold', inputs=False)
arow('g_ccl', 'memo: management CCL revenue projection', 'Rs. mn', None, {'G': 495.0, 'H': 6534.0, 'I': 20047.5}, NUM0, inputs=False,
     note='PR 26-Nov-2026 p.4. Five days earlier the long-term target was Rs.750 crore revenue / Rs.150 crore EBITDA (PR 21-Nov-2026 p.3).')
arow('rev', 'Total revenue', 'Rs. mn', {c: f'=Financials!{c}6' for c in HIST}, {c: f'={c}{R["rev_ss"]}+{c}{R["rev_ccl"]}' for c in EST}, NUM0, 'bold', inputs=False)
for c in HIST:
    a[f'{c}{R["rev"]}'].font = GRN
arow('rev_g', 'growth', '%', None, {c: f'={c}{R["rev"]}/{prev(c)}{R["rev"]}-1' for c in COLS[1:]}, PCT, 'ratio', inputs=False)
arow('ccl_sh', 'CCL, % of revenue', '%', None, {c: f'={c}{R["rev_ccl"]}/{c}{R["rev"]}' for c in COLS}, PCT, 'ratio', inputs=False)

gap('Margins')
arow('m_ss', 'SS EBITDA margin (excl. other income)', '%', {c: f'=Financials!{c}14/Financials!{c}6' for c in HIST}, {'G': 0.100, 'H': 0.105, 'I': 0.108, 'J': 0.110}, PCT,
     note='FY24-26 8.4% / 9.7% / 10.5%; H1FY27 9.8%, Q2FY27 9.4%. Guidance 12.25% / 12.93% / 13.42% incl. other income (PR 26-Nov-2026 p.4); the Nov-2025 call promised 13.5% in FY27 (Q2FY26 call p.11). Reported margins are helped by capitalising R&D raw material (5% of revenue; memo on Financials).')
arow('ss_kg', 'memo: SS EBITDA per kg', 'Rs./kg', None, {c: f'={c}{R["ebitda_ss"] if False else 0}' for c in []}, NUM1, inputs=False)
arow('m_ccl', 'CCL EBITDA margin', '%', None, {'G': 0.0, 'H': 0.15, 'I': 0.16, 'J': 0.16}, PCT,
     note='v3: 15% / 16% / 16% (v2: 15% / 20% / 20%). CCL note: makers without their own glass cloth and copper foil earn 10-17% EBITDA; Kingboard\'s trough was 14.6%. v2 note: 20% equals management\'s own earlier guidance. Guided 25.9% (PR 26-Nov-2026 p.4), earlier 20% (PPT Q1FY27 p.7). Copper foil, glass cloth and epoxy are most of the cost and are also rising. A new entrant prices at or just below Chinese imports (management: "0.5% to 1% lower", Q2FY27 call p.10). FY27E is start-up (break-even).')
arow('ebitda_ss', 'SS EBITDA', 'Rs. mn', {c: f'=Financials!{c}14' for c in HIST}, {c: f'={c}{R["rev_ss"]}*{c}{R["m_ss"]}' for c in EST}, NUM0, inputs=False)
arow('ebitda_ccl', 'CCL EBITDA', 'Rs. mn', {c: 0 for c in HIST}, {c: f'={c}{R["rev_ccl"]}*{c}{R["m_ccl"]}' for c in EST}, NUM0, inputs=False)
arow('ebitda', 'Total EBITDA (excl. other income)', 'Rs. mn', {c: f'={c}{R["ebitda_ss"]}+{c}{R["ebitda_ccl"]}' for c in HIST}, {c: f'={c}{R["ebitda_ss"]}+{c}{R["ebitda_ccl"]}' for c in EST}, NUM0, 'bold', inputs=False)
arow('ebitda_m', 'margin', '%', None, {c: f'={c}{R["ebitda"]}/{c}{R["rev"]}' for c in COLS}, PCT, 'ratio', inputs=False)
arow('g_ebitda', 'memo: management consolidated EBITDA projection (incl. other income)', 'Rs. mn', None, {'G': 1799.6, 'H': 3994.9, 'I': 7753.1}, NUM0, inputs=False,
     note='PR 26-Nov-2026 p.4: Rs.180 / 399 / 775 crore.')
# fix the SS EBITDA per kg memo row (needs ebitda_ss row defined above)
for c in COLS:
    a[f'{c}{R["ss_kg"]}'] = f'={c}{R["ebitda_ss"]}*1000/{c}{R["ton"]}'; a[f'{c}{R["ss_kg"]}'].number_format = NUM1; a[f'{c}{R["ss_kg"]}'].font = BLACK
a.cell(R['ss_kg'], 12, 'FY24-26 Rs.21.7 / 24.6 / 24.6 per kg.').font = NOTE
arow('rd_pct', 'R&D capitalised (self-generated, 99% raw material), % of SS revenue', '%', {c: f'=Financials!{c}81/Financials!{c}8' for c in HIST}, {c: 0.05 for c in EST}, PCT,
     note='Rs.19.7 / 39.6 / 56.8 crore capitalised in FY24-26, of which raw material Rs.18.7 / 39.1 / 56.4 crore (AR26 note 61 p.207; AR25 note 61A p.151; AR24 p.111). We assume the practice continues at 5% of SS revenue: it is cash spent, shown as capex, not cost.')

gap('Other income, depreciation, interest, tax')
arow('oi', 'Other income', 'Rs. mn', hv('oi'), {'G': 170, 'H': 120, 'I': 100, 'J': 100}, NUM0,
     note='H1FY27 Rs.94 mn (interest Rs.59 mn on rights money, gain on sale of machinery Rs.36 mn). Falls as cash goes into CCL.')
for c in HIST:
    a[f'{c}{R["oi"]}'] = f'=Financials!{c}17'; a[f'{c}{R["oi"]}'].font = GRN
arow('dep', 'Depreciation, % of opening net block (incl. CWIP) + half the year\'s capex', '%', None, {'G': 0.070, 'H': 0.08, 'I': 0.08, 'J': 0.08}, PCT,
     note='FY25 9.1%, FY26 8.5%. FY27E lower as CCL CWIP is capitalised only near year-end (H1FY27 depreciation Rs.142 mn).')
arow('ir', 'Interest rate on average borrowings', '%', None, {c: 0.08 for c in EST}, PCT, note='FY26 7.7% on average debt (incl. bill discounting and bank charges).')
arow('tax', 'Tax rate', '%', {c: f'=Financials!{c}23/Financials!{c}22' for c in HIST}, {'G': 0.16, 'H': 0.18, 'I': 0.20, 'J': 0.22}, PCT,
     note='FY24-26 20.6% / 22.8% / 15.4%; guidance 13-15% (Q4FY26 call p.22). FY26 reconciliation has an unexplained "Others" credit of Rs.13.9 crore (AR26 note 18.2 p.188) and the Q2FY27 review report carries an emphasis of matter on tax (p.3). We drift towards the 25.17% statutory rate.')

gap('Working capital (days of total revenue)')
arow('inv_d', 'Inventory', 'days', {c: f'=Financials!{c}41/Financials!{c}6*365' for c in HIST}, {c: 95 for c in EST}, NUM0, note='FY24-26 150 / 120 / 99 days; Sep-26 about 91 days (H1 annualised). WIP is 71% of inventory (AR26 note 9).')
arow('rec_d', 'Trade receivables', 'days', {c: f'=Financials!{c}42/Financials!{c}6*365' for c in HIST}, {'G': 60, 'H': 62, 'I': 62, 'J': 62}, NUM0,
     note='27 / 27 / 60 days; Sep-26 about 57 days. Credit extended for new products (Q4FY26 call p.14-15, 22); PCB makers also take credit.')
arow('pay_d', 'Trade payables', 'days', {c: f'=Financials!{c}33/Financials!{c}6*365' for c in HIST}, {c: 65 for c in EST}, NUM0,
     note='27 / 49 / 76 days; Sep-26 about 64 days. LOF plans 43 days in FY27-28 (p.65); we take 65.')
arow('oca_d', 'Other current assets (mainly advances to suppliers)', 'days', {c: f'=Financials!{c}43/Financials!{c}6*365' for c in HIST}, {'G': 45, 'H': 40, 'I': 40, 'J': 40}, NUM0,
     note='26 / 29 / 65 days. Advances to suppliers Rs.169.5 crore at Mar-26 vs Rs.52.7 crore (AR26 note 14 p.183); Sep-26 about 44 days.')
arow('ocl_d', 'Other current liabilities and provisions', 'days', {c: f'=Financials!{c}34/Financials!{c}6*365' for c in HIST}, {c: 5 for c in EST}, NUM0)

gap('Capex, funding, shares')
arow('capex_ss', 'SS capex (Phase II, maintenance, solar for SS)', 'Rs. mn', None, {'G': 500, 'H': 400, 'I': 350, 'J': 350}, NUM0,
     note='Phase II Rs.58 crore in FY27 (Q2FY27 call p.4; Bajaj term loan for Rs.67 crore Phase II, AR26 note 17.2).')
arow('capex_rd', 'R&D capitalised (from the % above)', 'Rs. mn', None, {c: f'={c}{R["rd_pct"]}*{c}{R["rev_ss"]}' for c in EST}, NUM0, inputs=False)
arow('capex_ccl', 'CCL and captive solar capex', 'Rs. mn', None, {'G': 1700, 'H': 1500, 'I': 900, 'J': 200}, NUM0,
     note='Rs.338 crore for five lines plus Rs.86 crore solar (Q2FY27 call p.2; Q4FY26 call p.9 said Rs.351 crore + Rs.46 crore solar); Gujarat in-principle approval is for a Rs.472.34 crore project (PPT Q1FY27 p.3). H1FY27: CWIP +Rs.66 crore, capital advances +Rs.46 crore.')
arow('subsidy', 'Capital subsidy received (ECMS / Gujarat), reduces capex', 'Rs. mn', None, {'G': 0, 'H': 0, 'I': 500, 'J': 500}, NUM0,
     note='Management says "50% cash subsidy" (Q2FY27 call p.11) and Rs.35 crore back on the first Rs.70 crore (Q4FY26 call p.20). We assume about 25% of CCL capex, received in FY29-FY30; not verified with the scheme terms.')
arow('capex', 'Total capex, net of subsidy', 'Rs. mn', {c: f'=-Financials!{c}53' for c in HIST}, {c: f'={c}{R["capex_ss"]}+{c}{R["capex_rd"]}+{c}{R["capex_ccl"]}-{c}{R["subsidy"]}' for c in EST}, NUM0, 'bold', inputs=False)
arow('debt', 'Total borrowings (base, year end)', 'Rs. mn', {c: f'=Financials!{c}31+Financials!{c}32' for c in HIST}, {'G': 3000, 'H': 3800, 'I': 3800, 'J': 3300}, NUM0,
     note='Rs.335 crore at Mar-26, Rs.264 crore at Sep-26 (rights money repaid cash credit, monitoring agency Q2FY27 p.6-7). "All five lines covered through term loans" (Q2FY27 call p.11). A revolver adds debt only if cash would fall below the minimum.')
arow('lt_sh', 'Term-loan share of borrowings', '%', {c: f'=Financials!{c}31/(Financials!{c}31+Financials!{c}32)' for c in HIST}, {'G': 0.30, 'H': 0.45, 'I': 0.45, 'J': 0.45}, PCT,
     note='14.5% at Mar-26, 28% at Sep-26; rises with CCL term loans.')
arow('mincash', 'Minimum cash (incl. FD margin money for LCs)', 'Rs. mn', None, {c: 1500 for c in EST}, NUM0, note='Rs.178 crore of FDs were lien-marked against LCs and guarantees at Mar-26 (AR26 note 12).')
arow('eq', 'Equity raised (rights, warrants)', 'Rs. mn', {c: f'=Financials!{c}55' for c in HIST}, {'G': 3707.3, 'H': 453.3, 'I': 0, 'J': 0}, NUM0,
     note='FY27E: rights issue Rs.330 crore at Rs.264 + warrant conversion (H1FY27 cash flow, Rs.370.7 crore). FY28E: 38.01 lakh warrants at Rs.159, 75% balance due (LOF p.59).')
arow('dps', 'Dividend per share', 'Rs.', None, {c: 0 for c in EST}, NUM2, note='No dividend paid since listing (Screener).')
arow('shares', 'Shares outstanding, year end', 'mn', hv('ysh'), {'G': 83.926, 'H': 87.728, 'I': 87.728, 'J': 87.728}, NUM2,
     note='48.69 mn after IPO (Sep-23); 83.93 mn after the rights issue (Sep-26); +3.80 mn on warrant conversion (FY28E).')
arow('wshares', 'Weighted average shares (for EPS)', 'mn', hv('wsh'), {'G': 77.8, 'H': 86.4, 'I': 87.728, 'J': 87.728}, NUM2,
     note='History as reported (AR EPS note). FY27E weights the May-26 warrant conversion and Sep-26 rights issue.')
a.freeze_panes = 'D4'

# =====================================================================================
# 2. FINANCIALS
# =====================================================================================
fs = sheet('Financials', widths={'L': 70})
fs['B1'] = 'Ratnaveer Precision Engineering - Financials, consolidated (Rs. mn). FY24-FY26 audited; FY27E-FY30E linked to Assumptions.'; fs['B1'].font = f(bold=True, size=11)
fs['B2'] = 'Year ends 31 March. FY24 from AR25 comparatives (standalone = consolidated; intangible R&D merged into PPE). UAE subsidiary was dormant and closed Dec-2026.'; fs['B2'].font = NOTE
AS = lambda k, c: f'Assumptions!{c}{R[k]}'


def fr(r, label, unit, vals, fmt=NUM0, kind='normal', note=None):
    put(fs, r, label, unit, vals, fmt, kind, note)


header(fs, 4, 'P&L, Rs. mn')
fr(6, 'Revenue from operations', '', {**hv('rev'), **{c: f'={AS("rev", c)}' for c in EST}}, kind='bold')
fr(7, 'growth, yoy', '', {c: f'={c}6/{prev(c)}6-1' for c in COLS[1:]}, PCT, 'ratio')
fr(8, 'of which stainless steel products', '', {**hv('rev'), **{c: f'={AS("rev_ss", c)}' for c in EST}}, kind='sub')
fr(9, 'of which copper clad laminates', '', {**{c: 0 for c in HIST}, **{c: f'={AS("rev_ccl", c)}' for c in EST}}, kind='sub')
fr(10, 'Raw materials (incl. change in stock)', '', hv('mat'), note='History only: forecasts are built on segment margins.')
fr(11, 'Employee cost', '', hv('emp'))
fr(12, 'Other expenses (power, labour charges, stores, selling)', '', hv('oth'))
fr(13, 'Total operating costs', '', {**{c: f'=SUM({c}10:{c}12)' for c in HIST}, **{c: f'={c}6-{c}14' for c in EST}})
fr(14, 'EBITDA (excl. other income)', '', {**{c: f'={c}6-{c}13' for c in HIST}, **{c: f'={AS("ebitda", c)}' for c in EST}}, kind='bold')
fr(15, 'margin %', '', {c: f'={c}14/{c}6' for c in COLS}, PCT, 'ratio')
fr(16, 'growth, yoy', '', {c: f'={c}14/{prev(c)}14-1' for c in COLS[1:]}, PCT, 'ratio')
fr(17, 'Other income', '', {**hv('oi'), **{c: f'={AS("oi", c)}' for c in EST}})
fr(18, 'Depreciation & amortisation', '', {**hv('dep'), **{c: f'={AS("dep", c)}*({prev(c)}39+{AS("capex", c)}/2)' for c in EST}})
fr(19, 'EBIT', '', {c: f'={c}14+{c}17-{c}18' for c in COLS}, kind='bold')
fr(20, 'margin %', '', {c: f'={c}19/{c}6' for c in COLS}, PCT, 'ratio')
fr(21, 'Finance costs', '', {**hv('fin'), **{c: f'={AS("ir", c)}*AVERAGE({prev(c)}38-{prev(c)}93,{AS("debt", c)})+{AS("ir", c)}*{prev(c)}93' for c in EST}},
   note='v2: includes interest on the opening revolver balance (v1 charged none).')
fr(22, 'PBT', '', {c: f'={c}19-{c}21' for c in COLS}, kind='bold')
fr(23, 'Tax', '', {**hv('tax'), **{c: f'={c}22*{AS("tax", c)}' for c in EST}})
fr(24, 'effective tax rate %', '', {c: f'={c}23/{c}22' for c in COLS}, PCT, 'ratio')
fr(25, 'PAT', '', {c: f'={c}22-{c}23' for c in COLS}, kind='bold')
fr(26, 'margin %', '', {c: f'={c}25/{c}6' for c in COLS}, PCT, 'ratio')
fr(27, 'growth, yoy', '', {c: f'={c}25/{prev(c)}25-1' for c in COLS[1:]}, PCT, 'ratio')

header(fs, 29, 'Balance Sheet, Rs. mn')
fr(30, 'Net worth (incl. share warrant money)', '', {**hv('nw'), **{c: f'={prev(c)}30+{c}25+{AS("eq", c)}-{AS("dps", c)}*{AS("shares", c)}' for c in EST}}, kind='bold')
fr(31, 'Long-term borrowings', '', {**hv('ltb'), **{c: f'={AS("debt", c)}*{AS("lt_sh", c)}' for c in EST}})
fr(32, 'Short-term borrowings (cash credit, LC payables; incl. revolver)', '', {**hv('stb'), **{c: f'={AS("debt", c)}*(1-{AS("lt_sh", c)})+{c}93' for c in EST}})
fr(33, 'Trade payables', '', {**hv('pay'), **{c: f'={c}6*{AS("pay_d", c)}/365' for c in EST}})
fr(34, 'Other current liabilities and provisions', '', {**hv('ocl'), **{c: f'={c}6*{AS("ocl_d", c)}/365' for c in EST}},
   note='FY25 includes Rs.31 crore owed for capital goods (AR26 note 21), which flattered FY25 CFO.')
fr(35, 'Deferred tax liability', '', {**hv('dtl'), **{c: f'={prev(c)}35' for c in EST}})
fr(36, 'Total liabilities and equity', '', {c: f'=SUM({c}30:{c}35)' for c in COLS}, kind='bold')
fr(38, 'memo: total debt', '', {c: f'={c}31+{c}32' for c in COLS})
fr(39, 'Net fixed assets (PPE, CWIP, intangibles)', '', {**hv('nfa'), **{c: f'={prev(c)}39+{AS("capex", c)}-{c}18' for c in EST}})
fr(40, 'Other non-current assets (deposits, capital advances)', '', {**hv('onca'), **{c: f'={prev(c)}40' for c in EST}})
fr(41, 'Inventories', '', {**hv('inv'), **{c: f'={c}6*{AS("inv_d", c)}/365' for c in EST}})
fr(42, 'Trade receivables', '', {**hv('recv'), **{c: f'={c}6*{AS("rec_d", c)}/365' for c in EST}})
fr(43, 'Other current assets (advances to suppliers, export incentives)', '', {**hv('oca'), **{c: f'={c}6*{AS("oca_d", c)}/365' for c in EST}})
fr(44, 'Cash and bank (incl. FDs held as LC margin)', '', {**hv('cash'), **{c: f'={c}92+{c}93' for c in EST}})
fr(45, 'Total assets', '', {c: f'=SUM({c}39:{c}44)' for c in COLS}, kind='bold')
fr(46, 'CHECK: assets - liabilities (must be 0)', '', {c: f'=ROUND({c}45-{c}36,3)' for c in COLS}, NUM2, 'check')

header(fs, 48, 'Cash Flow, Rs. mn')
fr(49, 'PAT', '', {c: f'={c}25' for c in EST})
fr(50, 'Depreciation', '', {c: f'={c}18' for c in EST})
fr(51, 'Change in working capital', '', {c: f'=-(({c}41+{c}42+{c}43)-({prev(c)}41+{prev(c)}42+{prev(c)}43))+(({c}33+{c}34)-({prev(c)}33+{prev(c)}34))' for c in EST})
fr(52, 'Cash from operations (after interest)', '', {**{c: H['cfo'][i] - H['intpaid'][i] for i, c in enumerate(HIST)}, **{c: f'=SUM({c}49:{c}51)' for c in EST}}, kind='bold',
   note='History: reported CFO less interest paid (the company shows interest under financing).')
fr(53, 'Capex (net of asset sales and subsidy)', '', {**{c: -H['capex'][i] for i, c in enumerate(HIST)}, **{c: f'=-{AS("capex", c)}' for c in EST}},
   note='Includes R&D capitalised (raw material) of Rs.19.7 / 39.6 / 56.8 crore in FY24-26.')
fr(54, 'Free cash flow', '', {c: f'={c}52+{c}53' for c in COLS}, kind='bold')
fr(55, 'Equity raised (IPO, preferential, QIP, warrants, rights)', '', {**hv('eq'), **{c: f'={AS("eq", c)}' for c in EST}})
fr(56, 'Dividends paid', '', {c: f'=-{AS("dps", c)}*{AS("shares", c)}' for c in EST})
fr(57, 'Change in base borrowings', '', {c: f'={AS("debt", c)}-({prev(c)}38-{prev(c)}93)' for c in EST})
fr(58, 'Change in revolver', '', {c: f'={c}93-{prev(c)}93' for c in EST})
fr(59, 'Net change in cash', '', {c: f'={c}54+{c}55+{c}56+{c}57+{c}58' for c in EST}, kind='bold')
fr(60, 'CHECK: opening cash + net change - closing cash (must be 0)', '', {c: f'=ROUND({prev(c)}44+{c}59-{c}44,3)' for c in EST}, NUM2, 'check')

header(fs, 62, 'Ratios')
fr(63, 'Inventory days', 'days', {c: f'={c}41/{c}6*365' for c in COLS})
fr(64, 'Receivable days', 'days', {c: f'={c}42/{c}6*365' for c in COLS})
fr(65, 'Payable days', 'days', {c: f'={c}33/{c}6*365' for c in COLS})
fr(66, 'Net working capital, % of revenue', '%', {c: f'=({c}41+{c}42+{c}43-{c}33-{c}34)/{c}6' for c in COLS}, PCT)
fr(67, 'Net debt / (net cash)', 'Rs. mn', {c: f'={c}38-{c}44' for c in COLS})
fr(68, 'Net debt / EBITDA', 'x', {c: f'={c}67/{c}14' for c in COLS}, NUM2)
fr(69, 'CFO (after interest) / PAT', 'x', {c: f'={c}52/{c}25' for c in COLS}, NUM2)
fr(70, 'DuPont: net margin', '%', {c: f'={c}25/{c}6' for c in COLS}, PCT, 'ratio')
fr(71, 'DuPont: asset turnover', 'x', {c: f'={c}6/AVERAGE({prev(c)}45,{c}45)' for c in COLS[1:]}, NUM2)
fr(72, 'DuPont: equity multiplier', 'x', {c: f'=AVERAGE({prev(c)}45,{c}45)/AVERAGE({prev(c)}30,{c}30)' for c in COLS[1:]}, NUM2)
fr(73, 'ROE', '%', {c: f'={c}70*{c}71*{c}72' for c in COLS[1:]}, PCT, 'bold')
fr(74, 'RoCE, pre-tax (EBIT / average equity + debt)', '%', {c: f'={c}19/AVERAGE({prev(c)}30+{prev(c)}38,{c}30+{c}38)' for c in COLS[1:]}, PCT)
fr(75, 'EPS (weighted shares)', 'Rs.', {c: f'={c}25/{AS("wshares", c)}' for c in COLS}, NUM2, 'bold')
fr(76, 'EPS growth', '%', {c: f'={c}75/{prev(c)}75-1' for c in COLS[1:]}, PCT, 'ratio')
fr(77, 'BVPS (year-end shares)', 'Rs.', {c: f'={c}30/{AS("shares", c)}' for c in COLS}, NUM1)
fr(78, 'Equity raised to date / cumulative PAT (from FY24)', 'x', {c: f'=SUM($D55:{c}55)/SUM($D25:{c}25)' for c in COLS}, NUM2)

header(fs, 80, 'R&D capitalisation memo (what earnings look like if it were expensed)')
fr(81, 'R&D capitalised (self-generated; mostly raw material)', 'Rs. mn', {**hv('rd'), **{c: f'={AS("capex_rd", c)}' for c in EST}},
   note='AR24 p.111 (intangible R&D +197.0), AR25 note 61A p.151, AR26 note 61 p.207. FY25 also capitalised Rs.83.1 crore of self-made dies and tools.')
fr(82, 'Cumulative gross R&D asset', 'Rs. mn', {**hv('rd_cum'), **{c: f'={prev(c)}82+{c}81' for c in EST}}, note='Rs.17.8 crore at Mar-23 (AR24 p.111).')
fr(83, 'Estimated depreciation on the R&D asset', 'Rs. mn', {**hv('rd_dep'), **{c: f'={AS("dep", c)}*({prev(c)}82+{c}81/2)' for c in EST}},
   note='FY24 actual amortisation Rs.12.7 mn (AR24 p.111). FY25-26 estimated at 9.5% (FY26 plant and machinery rate).')
fr(84, 'Profit boost before tax (capitalised less its depreciation)', 'Rs. mn', {c: f'={c}81-{c}83' for c in COLS}, kind='bold')
fr(85, 'boost, % of reported PBT', '%', {c: f'={c}84/{c}22' for c in COLS}, PCT, 'ratio')
fr(86, 'Adjusted EBITDA (R&D expensed)', 'Rs. mn', {c: f'={c}14-{c}81' for c in COLS})
fr(87, 'adjusted EBITDA margin', '%', {c: f'={c}86/{c}6' for c in COLS}, PCT, 'ratio')
fr(88, 'Adjusted PAT (boost removed at 25.17% tax)', 'Rs. mn', {c: f'={c}25-{c}84*(1-0.2517)' for c in COLS}, kind='bold')
fr(89, 'Adjusted EPS', 'Rs.', {c: f'={c}88/{AS("wshares", c)}' for c in COLS}, NUM2, 'bold')
fs['B91'] = 'Cash and revolver mechanics'; fs['B91'].font = BOLD
fr(92, 'Cash before revolver', '', {c: f'={prev(c)}44+{c}54+{c}55+{c}56+{c}57-{prev(c)}93' for c in EST})
fr(93, 'Revolver drawn (year end)', '', {**{c: 0 for c in HIST}, **{c: f'=MAX(0,{AS("mincash", c)}-{c}92)' for c in EST}})
fs.freeze_panes = 'D5'

# =====================================================================================
# 3. QTRLY
# =====================================================================================
q = wb.create_sheet('Qtrly'); q.sheet_view.showGridLines = False
for r in range(1, 40):
    for c in range(1, 15):
        q.cell(r, c).fill = GREY; q.cell(r, c).font = BLACK
q.column_dimensions['A'].width = 2.5; q.column_dimensions['B'].width = 42
QC = ['C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L']
QY = ['Q1FY26A', 'Q2FY26A', 'Q3FY26A', 'Q4FY26A', 'Q1FY27A', 'Q2FY27A', 'H1FY27A', 'H2FY27E', 'FY26A', 'FY27E']
for c in QC:
    q.column_dimensions[c].width = 10
q.column_dimensions['M'].width = 60
q['B1'] = 'Ratnaveer - quarterly P&L, Rs. mn (consolidated)'; q['B1'].font = f(bold=True, size=11)
q['B2'] = 'Quarters: company results and investor presentations (Q1FY27 PPT p.9 for Q4FY26; Q2FY27 results p.10). Q3FY26 = audited FY26 less the other three quarters. H2FY27E = FY27E (Financials) less H1FY27A.'; q['B2'].font = NOTE
for y, c in zip(QY, QC):
    x = q[f'{c}4']; x.value = y; x.font = BOLD; x.alignment = Alignment(horizontal='right')
for cc in range(2, 13):
    q.cell(4, cc).border = Border(bottom=THIN)
QD = {  # Rs. mn: Q1FY26, Q2FY26, Q3FY26 (derived), Q4FY26, Q1FY27, Q2FY27
    'rev': [2646.23, 2858.68, 2692.85, 2489.60, 3146.35, 3872.37],
    'exp': [2375.98, 2575.64, 2407.30, 2206.36, 2824.51, 3507.05],
    'oi': [2.83, 20.42, 0.18, 73.31, 37.91, 56.04], 'fin': [34.11, 38.77, 51.62, 80.39, 67.22, 77.86],
    'dep': [59.47, 63.71, 62.25, 68.71, 73.77, 68.11], 'tax': [30.04, 46.65, 2.93, 37.12, 36.39, 34.68]}
lines = [(6, 'rev', 'Revenue from operations', 'bold'), (7, 'g', 'growth, yoy', 'ratio'), (8, 'exp', 'Operating expenses', 'n'),
         (9, 'ebitda', 'EBITDA (excl. other income)', 'bold'), (10, 'em', 'margin %', 'ratio'), (11, 'oi', 'Other income', 'n'),
         (12, 'fin', 'Finance costs', 'n'), (13, 'dep', 'Depreciation', 'n'), (14, 'pbt', 'PBT', 'bold'), (15, 'tax', 'Tax', 'n'),
         (16, 'pat', 'PAT', 'bold'), (17, 'pm', 'PAT margin %', 'ratio'), (18, 'ebc', 'EBITDA incl. other income (company basis)', 'n'), (19, 'ebcm', 'margin % (company basis)', 'ratio')]
FMAP = {'rev': 6, 'exp': 13, 'oi': 17, 'fin': 21, 'dep': 18, 'tax': 23}
for r, k, lab, kind in lines:
    q.cell(r, 2, ('   ' + lab) if kind == 'ratio' else lab).font = {'bold': BOLD, 'ratio': RED_I}.get(kind, BLACK)
    for i, (c, y) in enumerate(zip(QC, QY)):
        val = None; fm = PCT if kind == 'ratio' else NUM0
        if k in QD and i < 6:
            val = QD[k][i]
        elif k in QD and y == 'H1FY27A':
            val = f'=G{r}+H{r}'
        elif k in QD and y == 'FY26A':
            val = f'=Financials!F{FMAP[k]}'
        elif k in QD and y == 'FY27E':
            val = f'=Financials!G{FMAP[k]}'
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
        elif k == 'pm':
            val = f'={c}16/{c}6'
        elif k == 'ebc':
            val = f'={c}9+{c}11'
        elif k == 'ebcm':
            val = f'={c}18/{c}6'
        elif k == 'g':
            val = {'G': '=G6/C6-1', 'H': '=H6/D6-1', 'J': '=J6/(E6+F6)-1', 'L': '=L6/K6-1'}.get(c)
        if val is not None:
            x = q[f'{c}{r}']; x.value = val; x.number_format = fm
            x.font = RED_I if kind == 'ratio' else (BOLD if kind == 'bold' else (GRN if isinstance(val, str) and 'Financials' in val else BLACK))
q['B21'] = 'CHECK: sum of FY26 quarters less audited FY26 revenue (must be 0)'; q['B21'].font = RED_B
q['K21'] = '=ROUND(C6+D6+E6+F6-K6,3)'; q['K21'].number_format = NUM2; q['K21'].font = RED_B
q['B22'] = 'CHECK: sum of FY26 quarters less audited FY26 PAT (must be 0)'; q['B22'].font = RED_B
q['K22'] = '=ROUND(C16+D16+E16+F16-K16,3)'; q['K22'].number_format = NUM2; q['K22'].font = RED_B
q['B23'] = 'CHECK: H1FY27A + H2FY27E less FY27E revenue (must be 0)'; q['B23'].font = RED_B
q['L23'] = '=ROUND(I6+J6-L6,3)'; q['L23'].number_format = NUM2; q['L23'].font = RED_B
q['B25'] = 'H2FY27E vs H2FY26A revenue growth is in row 7, column J. Q2FY27 employee cost fell to Rs.18.7 mn from Rs.35.0 mn: management says some staff cost is capitalised into the CCL project or shown as job work (Q2FY27 call p.6).'
q['B25'].font = NOTE

# =====================================================================================
# 4. VALUATION
# =====================================================================================
v = wb.create_sheet('Valuation'); v.sheet_view.showGridLines = False
for r in range(1, 70):
    for c in range(1, 12):
        v.cell(r, c).font = BLACK
v.column_dimensions['A'].width = 6; v.column_dimensions['B'].width = 46; v.column_dimensions['C'].width = 18
for c in 'DEFGHIJ':
    v.column_dimensions[c].width = 10
v.column_dimensions['K'].width = 80
VC = ['D', 'E', 'F', 'G', 'H', 'I', 'J']; FC = dict(zip(VC, COLS))
CMP = 330.60
v['B2'] = 'CMP'; v['B2'].font = f(color='366092'); v['B2'].fill = LBLUE
v['C2'] = CMP; v['C2'].font = BLUE; v['C2'].number_format = NUM2; v['C2'].fill = LBLUE
v['D2'] = '<<BSE 23-Dec-2026, second 20% lower circuit (Business Standard); 22-Dec close Rs.411.65, 21-Dec Rs.514.55. Replace with Bloomberg close.>>'; v['D2'].font = f(color='FF0000')
v['B3'] = 'No of Shares, diluted for 3.80 mn warrants (mn)'; v['B3'].font = BOLD; v['B3'].fill = LBLUE
v['C3'] = f'=Assumptions!H{R["shares"]}'; v['C3'].number_format = NUM2; v['C3'].fill = LBLUE
v['B4'] = 'Market Cap, diluted (Rs. mn)'; v['B4'].font = BOLD; v['B4'].fill = LBLUE
v['C4'] = '=C2*C3'; v['C4'].number_format = NUM0; v['C4'].fill = LBLUE
v['B5'] = 'Market Cap on 83.93 mn shares in issue (Rs. mn)'; v['B5'].font = BOLD; v['B5'].fill = LBLUE
v['C5'] = f'=C2*Assumptions!G{R["shares"]}'; v['C5'].number_format = NUM0; v['C5'].fill = LBLUE
v.cell(6, 2, 'Ratnaveer - Valuation Matrix').font = WHITE_B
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
vrow(9, None, 'EPS', 'Rs./ share', NUM2, '=Financials!{fc}75')
vrow(10, None, f'At CMP of Rs.{CMP:.2f}/share', 'implied P/E', NUM1, '=$C$2/{c}9')
for r, m in ((11, 20), (12, 27), (13, 34)):
    vrow(r, m, f'-Target Price @{m}x P/E', 'Rs./ share', NUM0, '=$A{r}*{c}9')
v['B15'] = 'EV/EBITDA methodology'; v['B15'].font = BOLD
vrow(16, None, 'EBITDA (excl. other income)', 'Rs. mn', NUM0, '=Financials!{fc}14')
vrow(17, None, f'At CMP of Rs.{CMP:.2f}/share', 'implied EV/ EBITDA', NUM1, '=($C$4+Financials!{fc}67)/{c}16')
for r, m in ((18, 12), (19, 16), (20, 20)):
    vrow(r, m, f'-Target Price @{m}x EV/ EBITDA', 'Rs./ share', NUM0, '=($A{r}*{c}16-Financials!{pfc}67)/$C$3')
v['B21'] = 'EV/EBITDA targets deduct net debt (add net cash) at the previous year end (FY24 uses FY24).'; v['B21'].font = NOTE
v['B23'] = 'P/BV methodology'; v['B23'].font = BOLD
vrow(24, None, 'BVPS', 'Rs./share', NUM1, '=Financials!{fc}77')
vrow(25, None, f'At CMP of Rs.{CMP:.2f}/share', 'implied P/BV', NUM1, '=$C$2/{c}24')
for r, m in ((26, 2.1), (27, 2.8), (28, 3.5)):
    vrow(r, m, f'-Target Price @{m}x P/BV', 'Rs./ share', NUM0, '=$A{r}*{c}24', mult_fmt='0.0')
for cell in ('I12', 'I19', 'I27'):
    v[cell].fill = YEL
v.cell(31, 2, 'Target price').font = WHITE_B
for cc in range(2, 11):
    v.cell(31, cc).fill = BAND
items = [('Valuation basis', 'P/E on FY29E EPS', None), ('Target P/E (x)', 27, '0.0'), ('FY29E EPS (Rs.)', '=I9', NUM2),
         ('Target price (Rs.)', '=C33*C34', NUM0), ('CMP (Rs.)', '=C2', NUM2), ('Upside / (downside)', '=C35/C36-1', PCT),
         ('Rating', '=IF(C37>0.15,"BUY",IF(C37>=-0.05,"HOLD","SELL"))', None),
         ('Cross-check: EV/EBITDA @16x FY29E', '=I19', NUM0), ('Cross-check: P/BV @2.8x FY29E', '=I27', NUM0),
         ("Cross-check: Ratnaveer's own 3-year median P/E (19.3x) on FY29E", '=19.3*I9', NUM0),
         ('Cross-check: 27x FY29E EPS with R&D expensed', '=C33*Financials!I89', NUM0),
         ('memo: upside vs prior close Rs.514.55 (21-Dec)', '=C35/514.55-1', PCT),
         ('memo: FY29E EPS the CMP needs at 27x', '=C2/C33', NUM2)]
for i, (lab, val, fm) in enumerate(items):
    rr = 32 + i
    v.cell(rr, 2, lab).font = BOLD if i in (3, 5, 6) else BLACK
    x = v.cell(rr, 3, val); x.font = BLUE if i == 1 else (BOLD if i in (3, 5, 6) else BLACK)
    if fm:
        x.number_format = fm
    for cc in range(2, 4):
        v.cell(rr, cc).border = Border(bottom=HAIR)
v['D38'] = 'BUY above +15%, HOLD -5% to +15%, SELL below -5%'; v['D38'].font = NOTE
v['K33'] = ('Plain average trailing P/E of listed stainless-steel tube, pipe and long-product peers (StockScans, 22-Dec-2026): Venus Pipes 34.9x, Ratnamani 37.9x, '
            'Suraj 31.2x, Scoda Tubes 16.9x, Rajputana Stainless 18.0x, Goodluck India 23.7x = 27.1x; no discount. No listed Indian CCL maker exists. The investor sets the final multiple.'); v['K33'].font = NOTE
v['K41'] = 'Screener weekly P/E since listing: median 19.3x over the last three years (range 14x-57x).'; v['K41'].font = NOTE
v.cell(48, 2, 'Peers (StockScans, 22-Dec-2026; trailing; check on Bloomberg)').font = WHITE_B
for cc in range(2, 11):
    v.cell(48, cc).fill = BAND
for j, t in enumerate(['Company', 'P/E (x)', 'EV/EBITDA (x)', 'P/BV (x)', 'OPM', 'ROE', 'Why a peer']):
    x = v.cell(49, 2 + j, t); x.font = BOLD; x.border = Border(bottom=THIN)
peers = [('Venus Pipes & Tubes', 34.93, 20.81, 3.68, 0.157, 0.144, 'SS seamless and welded pipes, Gujarat'),
         ('Ratnamani Metals & Tubes', 37.85, 22.26, 3.55, 0.159, 0.116, 'SS and nickel-alloy tubes, the sector leader'),
         ('Suraj Ltd', 31.16, 19.84, 2.31, 0.105, 0.074, 'SS pipes and tubes, Gujarat'),
         ('Scoda Tubes', 16.90, 9.22, 1.17, 0.130, 0.070, 'SS seamless and welded tubes, Gujarat; listed 2025'),
         ('Rajputana Stainless', 17.95, 12.16, 3.32, 0.093, 0.172, 'Scrap-based SS melting and rolling (like Units IV-V)'),
         ('Goodluck India', 23.68, 13.12, 2.93, 0.097, 0.125, 'Engineering steel tubes, sheets and forgings')]
for i, pr in enumerate(peers):
    for j, val in enumerate(pr):
        x = v.cell(50 + i, 2 + j, val); x.font = BLUE if j in (1, 2, 3, 4, 5) else BLACK
        x.number_format = ['@', '0.0', '0.0', '0.0', '0.0%', '0.0%', '@'][j]
v['B56'] = 'Average'; v['B56'].font = BOLD
for col, fm in (('C', '0.0'), ('D', '0.0'), ('E', '0.0'), ('F', '0.0%'), ('G', '0.0%')):
    v[f'{col}56'] = f'=AVERAGE({col}50:{col}55)'; v[f'{col}56'].number_format = fm; v[f'{col}56'].font = BOLD
v['B57'] = 'Ratnaveer at CMP (FY26A EPS / EBITDA / book; diluted shares)'; v['B57'].font = BOLD
for col, val, fm in (('C', '=C2/F9', '0.0'), ('D', '=F17', '0.0'), ('E', '=C2/F24', '0.0'), ('F', '=Financials!F15', '0.0%'), ('G', '=Financials!F73', '0.0%')):
    v[f'{col}57'] = val; v[f'{col}57'].number_format = fm; v[f'{col}57'].font = BOLD
v['B58'] = 'Excluded: Jindal Stainless (steel maker), Welspun Specialty (loss-hit, 192x), Remi Edelstahl (61x on depressed profit), Prakash Steelage and Shah Metacorp (tiny, distressed), Sterling Tools (auto fasteners, EV losses distort P/E), Hariom Pipe (mild steel).'
v['B58'].font = NOTE
v['B59'] = 'CMP and multiples must be checked on Bloomberg before the note goes out.'; v['B59'].font = NOTE

# =====================================================================================
# 5. FINSUMM
# =====================================================================================
s = wb.create_sheet('FinSumm', 0); s.sheet_view.showGridLines = False
s.column_dimensions['A'].width = 2.5; s.column_dimensions['B'].width = 44
for c in COLS:
    s.column_dimensions[c].width = 10
s['B1'] = 'Ratnaveer Precision Engineering Ltd (NSE: RATNAVEER) - Abridged financial statements (Rs. mn; years to March)'; s['B1'].font = f(bold=True, size=11)
s['B2'] = '="CMP Rs."&TEXT(Valuation!C2,"0.00")&" | Target Rs."&TEXT(Valuation!C35,"0")&" | Upside "&TEXT(Valuation!C37,"0%")&" | Rating "&Valuation!C38'
s['B2'].font = BOLD


def band(rr, title):
    s.cell(rr, 2, title).font = WHITE_B
    for cc in range(2, 11):
        s.cell(rr, cc).fill = BAND
    for y, c in zip(YEARS, COLS):
        x = s[f'{c}{rr}']; x.value = y; x.font = WHITE_B; x.alignment = Alignment(horizontal='right')


lines = [('P&L, Rs. mn', None), ('Revenue', 6), ('  SS products', 8), ('  Copper clad laminates', 9), ('EBITDA', 14), ('Other income', 17), ('Depreciation', 18),
         ('Finance costs', 21), ('PBT', 22), ('PAT', 25), ('EPS (Rs.)', 75), ('Adjusted EPS, R&D expensed (Rs.)', 89),
         ('Balance sheet, Rs. mn', None), ('Net worth', 30), ('Total debt', 38), ('Cash and bank', 44), ('Net debt / (net cash)', 67), ('Net fixed assets', 39), ('NWC, % of revenue', 66),
         ('Cash flow, Rs. mn', None), ('Cash from operations (after interest)', 52), ('Capex', 53), ('Free cash flow', 54), ('Equity raised', 55),
         ('Key drivers', None), ('SS tonnes', 'A:ton'), ('SS utilisation', 'A:util'), ('SS realisation (Rs./kg)', 'A:real'), ('SS EBITDA per kg (Rs.)', 'A:ss_kg'),
         ('CCL sheets sold (lakh)', 'A:ccl_sheets'), ('CCL price (Rs./sheet)', 'A:ccl_price'),
         ('Growth and margins', None), ('Revenue growth', 7), ('EBITDA margin', 15), ('PAT margin', 26), ('R&D boost, % of PBT', 85),
         ('Returns', None), ('ROE', 73), ('RoCE (pre-tax)', 74), ('Net debt / EBITDA', 68)]
PCTL = {'Revenue growth', 'EBITDA margin', 'PAT margin', 'ROE', 'RoCE (pre-tax)', 'NWC, % of revenue', 'SS utilisation', 'R&D boost, % of PBT'}
rr = 4
for lab, src in lines:
    if src is None:
        band(rr, lab); rr += 1; continue
    s.cell(rr, 2, lab).font = BLACK
    for c in COLS:
        if isinstance(src, int) and src in (7, 73, 74) and c == 'D':
            continue
        if isinstance(src, str) and src[2:] in ('ccl_sheets', 'ccl_price') and c in HIST:
            continue
        val = f'=Assumptions!{c}{R[src[2:]]}' if isinstance(src, str) else f'=Financials!{c}{src}'
        x = s[f'{c}{rr}']; x.value = val
        x.number_format = PCT if lab in PCTL else (NUM2 if 'EPS' in lab or 'Net debt /' in lab else (NUM1 if 'Rs./kg' in lab or 'per kg' in lab or 'lakh' in lab else NUM0))
        x.font = RED_I if lab in ('Revenue growth', 'EBITDA margin', 'PAT margin') else BLACK
    for cc in range(2, 11):
        s.cell(rr, cc).border = Border(bottom=HAIR)
    rr += 1
s.freeze_panes = 'D4'
wb.move_sheet('Assumptions', offset=-(wb.sheetnames.index('Assumptions') - 1))
wb.save(OUT)
print('saved', OUT, wb.sheetnames)
print(R)
