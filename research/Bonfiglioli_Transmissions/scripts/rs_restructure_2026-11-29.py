"""Restructure 29-Nov-2026 (brief sections A and B), applied to the SAVED model in place (a rebuild with
bft_build_model.py would undo the 28-Nov final-check fixes).

A. Adds Drivers_Bear / Drivers_Base / Drivers_Bull / Drivers_Floor right after the engine sheet 'Drivers'.
   Each tab: title, what the scenario assumes, history FY23A-FY25A + H1FY26A + 9MFY26A of the SAME driver
   (green links / formulas to P&L, Segments, Quarterly, Group_vs_ThirdParty), forecast FY26E-FY30E inputs
   (blue; common inputs blue on Drivers_Base only, green links elsewhere), a scenario-own build-up of revenue,
   margin and utilisation, a check against the engine, and an empty 'What this scenario produces' block
   (filled by rs_run_2026-11-29.py).
B. Rewires the engine 'Drivers' (name unchanged): bear/base/bull rows -> green links to the tabs, grouped and
   hidden; common inputs -> green links to Drivers_Base; LIVE rows keep CHOOSE and get a 4th option (floor,
   selector = 4) pointing at Drivers_Floor. The floor was a memo built by overriding the base rows (old brun.py);
   it is now a selectable 4th scenario with the same inputs.
Usage: python3 rs_restructure_2026-11-29.py <model.xlsx>
"""
import openpyxl, sys, re
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

FN = sys.argv[1]
wb = openpyxl.load_workbook(FN)
d = wb['Drivers']

BLUE, GREEN, BLACK, RED, WHITE = '0000FF', '008000', '000000', 'FF0000', 'FFFFFF'
GREY = PatternFill('solid', fgColor='D9D9D9')
YELLOW = PatternFill('solid', fgColor='FFFF00')
NAVY = PatternFill('solid', fgColor='1F3864')
def F(color=BLACK, b=False, i=False, sz=9): return Font(name='Arial', size=sz, bold=b, italic=i, color=color)

ENG = 'CDEFG'                 # engine FY26E..FY30E
TAB = 'HIJKL'                 # tab FY26E..FY30E
HIST = 'CDEFG'                # tab FY23A, FY24A, FY25A, H1FY26A, 9MFY26A
E2T = dict(zip(ENG, TAB))
SCEN = {  # tab name, selector value, index of the engine sub-row (0 bear, 1 base, 2 bull), description
    'Drivers_Bear': (1, 0, 'Bear case', [
        'Wind slump and an off-highway downcycle at the same time: US tariffs and GE cuts take wind down 15% in Q4FY26 and 10% in FY27E before a slow recovery; OHM grows only 3-7% a year; I&A 5-7%.',
        'Materials go back to 64.6% of core sales (FY23-FY24 level), so the EBITDA margin falls to about 16% (FY24 was 15.9%).',
        'The heavy-duty plant is late and small (Rs.15 cr FY29E, Rs.35 cr FY30E). This case sits below the floor by design.']),
    'Drivers_Base': (2, 1, 'Base case (most likely)', [
        'Each vertical grows at its Frost & Sullivan market rate plus the share gain it has shown, less a haircut: the company grew under 10% a year in FY23-FY25 and wind depends on GE.',
        'I&A 8.5% a year, OHM 14% fading to 11%, wind 8-9%; the new heavy-duty plant adds Rs.10 / 45 / 90 cr in FY28E-FY30E.',
        'Materials about 62.2% of core sales gives an EBITDA margin of about 18.0-18.2%, below the 18.5% guidance and the 19.7% of 9MFY26. Revenue lands 42-52% of the way from the floor to guidance.']),
    'Drivers_Bull': (3, 2, 'Bull case (management guidance in full)', [
        "Management's guidance delivered in full: revenue +20% in FY26 and +15% a year in FY27-FY28 (Call p.16: \"next two years 15% CAGR\"), extended at 15% to FY30E.",
        'EBITDA margin about 18.5% (guidance for the period as a whole); the heavy-duty plant adds Rs.20 / 70 / 130 cr in FY28E-FY30E.',
        'Needs about 107% of FY25 machine hours by FY28 without new capacity, so the Talegaon expansion is not optional.']),
    'Drivers_Floor': (4, None, 'Floor (memo): only what is visible now', [
        '9MFY26 actual plus Q4 flat on last year, then 7% a year for every vertical (F&S market growth less a point, no share gain) and no heavy-duty plant revenue.',
        'Materials 61.4% of core sales in FY26E and 63.1% after, so the EBITDA margin is about 17.5%.',
        'A memo case, not a forecast: it shows what the price would be worth if nothing beyond today\'s run-rate is delivered.']),
}
FLOOR_INPUTS = {'ia_g': [0.0, .07, .07, .07, .07], 'ohm_g': [0.0, .07, .07, .07, .07], 'wind_g': [0.0, .07, .07, .07, .07],
                'hd_rev': [0, 0, 0, 0, 0], 'mat': [0.614, .631, .631, .631, .631]}

# ---------------------------------------------------------------- row specification
# kind: 'sec' section header; 'scen' scenario input (engine rows bear/base/bull); 'common' common input (engine row);
#       'hist' history-only memo; 'calc' scenario-own formula in the forecast; 'link' forecast linked to the engine
# hist: 5 entries for FY23A, FY24A, FY25A, H1FY26A, 9MFY26A: '=formula' (green if it is a pure link, black otherwise),
#       a number (blue input with source) or None
P = "'P&L'"; Q = 'Quarterly'; S = 'Segments'; G = 'Group_vs_ThirdParty'
def y3(fmt):  # FY23-FY25 from P&L/Segments columns B,C,D
    return [fmt.format(c=c) for c in 'BCD']
SPEC = [
    ('sec', 'A. Revenue by end market (engine section A)'),
    ('scen', 'ia_g', 'I&A (existing products) growth (FY26E = Q4 YoY on Q4FY25)', '%', [None, f'={S}!C12', f'={S}!D12', f'={S}!F12', f'={Q}!J21/{Q}!I21-1'], (10, 11, 12), '0.0%', None),
    ('calc', 'ia_rev', 'I&A (existing products) revenue, this scenario', 'Rs cr', y3(f'={S}!{{c}}5') + [f'={S}!F5', f'={Q}!J21'], 'rev:21:ia_g', '#,##0.0',
     'History: Segments (Pros p.207; PPT slide 8 for 9M). Forecast: FY26E = 9MFY26 actual + Q4FY25 x (1 + Q4 growth), then prior year x (1 + growth): the engine formula (Drivers row 14).'),
    ('scen', 'ohm_g', 'Off-Highway Mobility growth (FY26E = Q4 YoY on Q4FY25)', '%', [None, f'={S}!C13', f'={S}!D13', f'={S}!F13', f'={Q}!J22/{Q}!I22-1'], (17, 18, 19), '0.0%', None),
    ('calc', 'ohm_rev', 'Off-Highway Mobility revenue, this scenario', 'Rs cr', y3(f'={S}!{{c}}6') + [f'={S}!F6', f'={Q}!J22'], 'rev:22:ohm_g', '#,##0.0', 'As above (engine Drivers row 21).'),
    ('scen', 'wind_g', 'Wind growth (FY26E = Q4 YoY on Q4FY25)', '%', [None, f'={S}!C14', f'={S}!D14', f'={S}!F14', f'={Q}!J23/{Q}!I23-1'], (24, 25, 26), '0.0%', None),
    ('calc', 'wind_rev', 'Wind revenue, this scenario', 'Rs cr', y3(f'={S}!{{c}}7') + [f'={S}!F7', f'={Q}!J23'], 'rev:23:wind_g', '#,##0.0', 'As above (engine Drivers row 28).'),
    ('sec', 'B. New heavy-duty gearbox plant, Talegaon (engine section B)'),
    ('scen', 'hd_rev', 'New heavy-duty plant revenue', 'Rs cr', [None] * 5, (30, 31, 32), '#,##0.0', None),
    ('hist', 'hd_exist', 'memo: heavy-duty gearboxes sold today from existing plants (inside I&A)', 'Rs cr', y3(f'={S}!{{c}}21') + [f'={S}!F21', None], '#,##0.0',
     'Pros p.222. H1FY26 is six months. The new plant adds to this.'),
    ('common', 'hd_mat', 'Heavy-duty plant: materials % of its revenue', '%', [None] * 5, 34, '0.0%', None),
    ('common', 'hd_fix', 'Heavy-duty plant: fixed cost (staff, overheads) per year once open', 'Rs cr', [None] * 5, 35, '#,##0.0', None),
    ('common', 'hd_var', 'Heavy-duty plant: variable other costs % of its revenue', '%', [None] * 5, 36, '0.0%', None),
    ('sec', 'C. Totals (engine section C)'),
    ('common', 'oth_pct', 'Others (scrap, incentives, components) as % of vertical revenue (FY27E on)', '%',
     [f'={S}!{c}8/({S}!{c}5+{S}!{c}6+{S}!{c}7)' for c in 'BCD'] + [f'={S}!F8/({S}!F5+{S}!F6+{S}!F7)', f'={Q}!J24/({Q}!J21+{Q}!J22+{Q}!J23)'], 39, '0.0%', None),
    ('calc', 'oth_rev', 'Others revenue, this scenario', 'Rs cr', y3(f'={S}!{{c}}8') + [f'={S}!F8', f'={Q}!J24'], 'oth', '#,##0.0',
     'FY26E = 9MFY26 actual + Q4FY25 level (engine Drivers row 38); then % of vertical revenue.'),
    ('calc', 'rev', 'Revenue from operations, this scenario', 'Rs cr', y3(f"={P}!{{c}}3") + [f'={Q}!H3', f'={Q}!J3'], 'sumrev', '#,##0.0',
     'Sum of the rows above (engine Drivers row 40). H1 and 9M are six and nine months, not annualised.'),
    ('calc', 'rev_g', '  growth (H1 and 9M: YoY)', '%', [None, f"={P}!C4", f"={P}!D4", f'={Q}!H19', f'={Q}!J19'], 'growth:rev', '0.0%', None),
    ('common', 'guide_g', 'Management guidance: revenue growth', '%', [None] * 5, 42, '0.0%', None),
    ('hist', 'grp', 'memo: sales to Bonfiglioli group companies', 'Rs cr', [f'={G}!{c}6' for c in 'BCD'] + [f'={G}!F6', None], '#,##0.0',
     'Pros p.208, p.228 (inter-company channel). Not a separate engine driver: the engine forecasts by vertical (group buys mainly wind and OHM drives).'),
    ('hist', 'grp_pct', 'memo: group share of revenue', '%', [f'={G}!{c}8' for c in 'BCD'] + [f'={G}!F8', 0.21], '0.0%',
     '9MFY26: "exports to group entities around 21%" of revenue (Call p.10, 13-Nov-2026).'),
    ('hist', 'third', 'memo: third-party revenue', 'Rs cr', [f'={G}!{c}7' for c in 'BCD'] + [f'={G}!F7', None], '#,##0.0', 'Revenue less inter-company sales.'),
    ('sec', 'D. Costs (engine section D; core business, heavy-duty plant costs from section B)'),
    ('scen', 'mat', 'Materials cost % of core revenue', '%', [f"={P}!{c}8" for c in 'BCD'] + [f'={Q}!H6/{Q}!H3', f'={Q}!J6/{Q}!J3'], (49, 50, 51), '0.0%', None),
    ('common', 'emp', 'Employee cost % of core revenue', '%', [f"={P}!{c}9/{P}!{c}3" for c in 'BCD'] + [f'={Q}!H7/{Q}!H3', f'={Q}!J7/{Q}!J3'], 53, '0.0%', None),
    ('common', 'lic', 'Licensed-product sales as % of revenue (royalty base)', '%', [f'={G}!{c}51' for c in 'BCD'] + [f'={G}!F51', None], 54, '0.0%', None),
    ('common', 'roy', 'Royalty rate on licensed-product sales', '%', [None] * 5, 55, '0.0%', None),
    ('common', 'fees', 'Professional fees (group service fees + others) % of revenue', '%', [f"={P}!{c}11/{P}!{c}3" for c in 'BCD'] + [f'={Q}!H29/{Q}!H3', None], 56, '0.0%', None),
    ('calc', 'royfees', 'memo: royalty + professional fees % of revenue', '%', [f"={P}!{c}86" for c in 'BCD'] + [f'=({Q}!H28+{Q}!H29)/{Q}!H3', None], 'royfees', '0.0%',
     'P&L row 86. Forecast = royalty base x 6% + fees (common to all scenarios). Call p.14: effective royalty 4.4-4.5% of sales.'),
    ('common', 'oth_rest', 'Other expenses (rest) % of core revenue', '%', [f"={P}!{c}12/{P}!{c}3" for c in 'BCD'] + [f'=({Q}!H8-{Q}!H28-{Q}!H29)/{Q}!H3', None], 57, '0.0%', None),
    ('calc', 'oth_tot', 'memo: total other expenses % of revenue (royalty + fees + rest)', '%', [f"={P}!{c}13/{P}!{c}3" for c in 'BCD'] + [f'={Q}!H8/{Q}!H3', f'={Q}!J8/{Q}!J3'], 'othtot', '0.0%',
     'P&L rows 10-13; 9MFY26 from results p.1 (no split of royalty and fees in 9M).'),
    ('calc', 'ebm', 'EBITDA margin, this scenario', '%', [f"={P}!{c}15" for c in 'BCD'] + [f'={Q}!H10', f'={Q}!J10'], 'ebm', '0.0%',
     'Revenue less materials (core x row above + plant x its materials %), employees (core x % + plant fixed cost) and other expenses: the engine P&L rows 7-15.'),
    ('common', 'guide_m', 'Management guidance: EBITDA margin', '%', [None] * 5, 59, '0.0%', None),
    ('sec', 'E. Depreciation and capex, other income, financing and tax, working capital (engine section E)'),
    ('common', 'dep_rate', 'Depreciation % of opening net fixed assets (H1, 9M annualised)', '%',
     [None, f"={P}!C16/{P}!B37", f"={P}!D16/{P}!C37", f"={Q}!H11*2/{P}!D37", f"={Q}!J11*4/3/{P}!D37"], 62, '0.0%', None),
    ('link', 'dep', 'memo: depreciation (same in every scenario)', 'Rs cr', y3(f"={P}!{{c}}16") + [f'={Q}!H11', f'={Q}!J11'], f"={P}!{{c}}16", '#,##0.0',
     'Forecast linked to the engine (P&L row 16): capex and the rate are common to all scenarios.'),
    ('common', 'capex', 'Capex', 'Rs cr', [f"=-{P}!{c}61" for c in 'BCD'] + [None, None], 63, '#,##0.0', None),
    ('calc', 'capex_pct', 'memo: capex % of revenue', '%', [f"={P}!{c}87" for c in 'BCD'] + [None, None], 'capexpct', '0.0%',
     'P&L row 87. 9MFY26: Rs.70-80 cr spent by September (Call p.8); no half-year cash flow in the model.'),
    ('common', 'oi_y', 'Other income: yield on opening cash and bank (H1, 9M annualised)', '%',
     [None, f"={P}!C18/{P}!B41", f"={P}!D18/{P}!C41", f"={Q}!H12*2/{P}!D41", f"={Q}!J12*4/3/{P}!D41"], 64, '0.0%', None),
    ('common', 'int', 'Interest rate on opening borrowings', '%', [None] * 5, 65, '0.0%', None),
    ('common', 'fin_oth', 'Other borrowing costs (early-payment discounts) % of revenue; history = all finance costs', '%',
     [f"={P}!{c}19/{P}!{c}3" for c in 'BCD'] + [f'={Q}!H13/{Q}!H3', f'={Q}!J13/{Q}!J3'], 66, '0.00%', None),
    ('common', 'tax', 'Tax rate', '%', [f"={P}!{c}22" for c in 'BCD'] + [f'={Q}!H15/{Q}!H14', f'={Q}!J15/{Q}!J14'], 67, '0.0%', None),
    ('common', 'payout', 'Dividend payout (dividends paid / PAT)', '%', [f"={P}!{c}30" for c in 'BCD'] + [None, None], 68, '0.0%', None),
    ('common', 'div26', 'FY26E dividends paid (actual, pre-IPO interim); history = dividends paid', 'Rs cr', [f"={P}!{c}29" for c in 'BCD'] + [f'={G}!F42', None], 69, '#,##0.0', None),
    ('common', 'rec', 'Receivable days (on revenue)', 'days', [f"={P}!{c}74" for c in 'BCD'] + [85, None], 70, '0', None),
    ('hist', 'grp_rec', 'memo: group receivable days (group receivables / group sales)', 'days', [f'={G}!{c}53' for c in 'BCD'] + [f'={G}!F53', None], '0',
     'Group_vs_ThirdParty rows 52-53 (Pros p.330). Not a separate engine driver: the engine uses total receivable days.'),
    ('hist', 'tp_rec', 'memo: third-party receivable days', 'days', [f'={G}!{c}54' for c in 'BCD'] + [None, None], '0', 'Group_vs_ThirdParty row 54.'),
    ('common', 'inv', 'Inventory days (on materials cost)', 'days', [f"={P}!{c}75" for c in 'BCD'] + [99, None], 71, '0', None),
    ('common', 'pay', 'Payable days (on materials cost)', 'days', [f"={P}!{c}76" for c in 'BCD'] + [90, None], 72, '0', None),
    ('common', 'oca', 'Other current assets % of revenue', '%', [f"={P}!{c}42/{P}!{c}3" for c in 'BCD'] + [None, None], 73, '0.0%', None),
    ('common', 'oli', 'Other liabilities and provisions % of revenue', '%', [f"={P}!{c}50/{P}!{c}3" for c in 'BCD'] + [None, None], 74, '0.0%', None),
    ('common', 'shares', 'Shares outstanding', 'crore', [f"={P}!{c}27" for c in 'BCD'] + [None, None], 75, '0.0000', None),
    ('sec', 'F. Capacity, realisation per hour and people (engine section F)'),
    ('calc', 'rph', 'Revenue per utilised machine hour (Rs.; realisation per hour)', 'Rs', [f"={P}!{c}3*1e7/{S}!{c}65" for c in 'BCD'] + [f'={S}!F10*1e7/{S}!F65', None], 'rph', '#,##0',
     'History: revenue / utilised hours (Pros p.233). Forecast: FY25 x (1 + uplift) per year, the engine Drivers row 80 basis.'),
    ('common', 'uplift', 'Price and mix uplift per hour, a year (history = change in revenue per hour)', '%', [None, '=D{rph}/C{rph}-1', '=E{rph}/D{rph}-1', None, None], 78, '0.0%', None),
    ('common', 'avail_g', 'Available machine hours growth (H1: YoY)', '%', [None, f'={S}!C64/{S}!B64-1', f'={S}!D64/{S}!C64-1', f'={S}!F64/{S}!E64-1', None], 79, '0.0%', None),
    ('calc', 'avail', 'Machine hours available (H1 = six months)', 'hours', [f'={S}!{c}64' for c in 'BCD'] + [f'={S}!F64', None], 'avail', '#,##0',
     'Segments row 64 (Pros p.233). Forecast as the engine (Drivers row 81).'),
    ('calc', 'util', 'Capacity utilisation (hours needed / available), this scenario', '%', [f'={S}!{c}66' for c in 'BCD'] + [f'={S}!F66', None], 'util', '0.0%',
     'Company: 64.2% FY23, 73.7% FY25, 75.0% H1FY26 (Pros p.216). Above ~85% is tight.'),
    ('hist', 'rev_emp', 'memo: revenue per on-roll employee (H1 annualised)', 'Rs cr', [f"={P}!{c}3/{S}!{c}69" for c in 'BCD'] + [f'={Q}!H3*2/{S}!F69', None], '0.00',
     'Employees on roll: Pros p.239 (752 / 601 / 604; 627 Jun-26).'),
    ('hist', 'rev_head', 'memo: revenue per head incl. contract staff (H1 annualised)', 'Rs cr', [None, f"={P}!C3/{S}!C70", f"={P}!D3/{S}!D70", f'={Q}!H3*2/{S}!F70', None], '0.00',
     'Headcount incl. contract: Pros p.373 (968, 987), p.370 (1,032 Jun-26).'),
]

# ---------------------------------------------------------------- read engine values before rewiring
eng_val = {}
for r in range(1, d.max_row + 1):
    for c in ENG:
        v = d[f'{c}{r}'].value
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            eng_val[(c, r)] = v
eng_src = {r: d[f'H{r}'].value for r in range(1, d.max_row + 1)}


def build_tab(name):
    sel, sub, title, desc = SCEN[name]
    ws = wb.create_sheet(name)
    ws.sheet_view.showGridLines = False
    widths = {'A': 62, 'B': 6.5, 'M': 110}
    for i in range(1, 14):
        ws.column_dimensions[get_column_letter(i)].width = widths.get(get_column_letter(i), 9.5)
    ws['A1'] = f'Bonfiglioli Transmissions - Drivers: {title}'; ws['A1'].font = F(WHITE, b=True, sz=11)
    for i in range(1, 14): ws.cell(row=1, column=i).fill = NAVY
    ws['A2'] = ' '.join(desc); ws['A2'].font = F(); ws['A2'].alignment = Alignment(wrap_text=True, vertical='top')
    ws.merge_cells('A2:M2'); ws.row_dimensions[2].height = 38
    ws['A3'] = f"Change inputs here. The engine sheet 'Drivers' picks this tab when the selector = {sel} (Drivers!C3; 1 bear, 2 base, 3 bull, 4 floor memo)."
    ws['A3'].font = F(RED, b=True)
    if name != 'Drivers_Base':
        ws['A3'].value += ' Inputs common to all scenarios are changed on Drivers_Base only (green links here).'
    ws['A4'] = ('Company year labels: December year end, FY25A = Jan-Dec 2025, FY26E = Jan-Dec 2026 (9 months actual + Q4 estimate). '
                'H1FY26A = Jan-Jun 2026 and 9MFY26A = Jan-Sep 2026, not annualised unless the row says so. Blue = input, green = link, black = formula, yellow = scenario input.')
    ws['A4'].font = F(i=True)
    hdr = ['Driver', 'Unit', 'FY23A', 'FY24A', 'FY25A', 'H1FY26A', '9MFY26A', 'FY26E', 'FY27E', 'FY28E', 'FY29E', 'FY30E', 'Basis / source']
    for i, h in enumerate(hdr, 1):
        c = ws.cell(row=6, column=i, value=h); c.font = F(b=True); c.fill = GREY
        if 3 <= i <= 12: c.alignment = Alignment(horizontal='right')
    ws.freeze_panes = 'C7'
    # assign rows
    rows, secrows, r = {}, {}, 7
    for s in SPEC:
        if s[0] == 'sec':
            if r > 7: r += 1
            secrows[s[1]] = r
        else:
            rows[s[1]] = r
        r += 1
    # write
    for s in SPEC:
        if s[0] == 'sec':
            ws.cell(row=secrows[s[1]], column=1, value=s[1]).font = F(b=True); continue
        kind, key, label, unit, hist = s[:5]
        rr = rows[key]
        ws.cell(row=rr, column=1, value=label).font = F(b=(kind in ('scen',)))
        ws.cell(row=rr, column=2, value=unit).font = F()
        fmt = s[5] if kind == 'hist' else s[6]
        # history
        for col, h in zip(HIST, hist):
            if h is None: continue
            cell = ws[f'{col}{rr}']
            if isinstance(h, str):
                h = h.format(**rows) if '{' in h else h
                cell.value = h
                pure = re.fullmatch(r"=('?[\w&]+'?)!\$?[A-Z]+\$?\d+", h) is not None
                cell.font = F(GREEN if pure else BLACK)
            else:
                cell.value = h; cell.font = F(BLUE)
            cell.number_format = fmt
        # forecast
        src = None
        if kind == 'scen':
            erows = s[5]
            if name == 'Drivers_Floor':
                vals = FLOOR_INPUTS[key]
            else:
                vals = [eng_val.get((c, erows[sub])) for c in ENG]
            for col, v in zip(TAB, vals):
                if v is None: continue
                cell = ws[f'{col}{rr}']; cell.value = v; cell.font = F(BLUE); cell.fill = YELLOW; cell.number_format = fmt
            src = eng_src.get(erows[0])
            if name == 'Drivers_Floor':
                src = {'ia_g': 'Floor: Q4FY26 flat on Q4FY25, then 7% a year (F&S market growth less a point, no share gain). Was brun.py override; now its own tab.',
                       'ohm_g': 'Floor: as I&A.', 'wind_g': 'Floor: as I&A.', 'hd_rev': 'Floor: nothing from the new plant (no customer named, construction from Q2 2027).',
                       'mat': 'Floor: 61.4% in FY26E (9M actual 61.1%), 63.1% after (FY24-FY25 average 62.9% plus a little) = ~17.5% EBITDA margin.'}[key]
        elif kind == 'common':
            er = s[5]
            for ec in ENG:
                if (ec, er) not in eng_val: continue
                cell = ws[f'{E2T[ec]}{rr}']; cell.number_format = fmt
                if name == 'Drivers_Base':
                    cell.value = eng_val[(ec, er)]; cell.font = F(BLUE)
                else:
                    cell.value = f'=Drivers_Base!{E2T[ec]}{rr}'; cell.font = F(GREEN)
            src = eng_src.get(er)
        elif kind == 'link':
            for ec, tc, pc in zip(ENG, TAB, 'EFGHI'):
                cell = ws[f'{tc}{rr}']; cell.value = s[5].format(c=pc); cell.font = F(GREEN); cell.number_format = fmt
            src = s[7]
        elif kind == 'calc':
            how = s[5]
            for i, tc in enumerate(TAB):
                prev = TAB[i - 1] if i else None
                R = {k: f'{tc}{v}' for k, v in rows.items()}
                if how.startswith('rev:'):
                    _, qrow, gk = how.split(':')
                    f = f'=Quarterly!J{qrow}+Quarterly!C{qrow}*(1+{R[gk]})' if i == 0 else f'={prev}{rr}*(1+{R[gk]})'
                elif how == 'oth':
                    f = '=Quarterly!J24+Quarterly!C24' if i == 0 else f"=({R['ia_rev']}+{R['ohm_rev']}+{R['wind_rev']}+{R['hd_rev']})*{R['oth_pct']}"
                elif how == 'sumrev':
                    f = f"={R['ia_rev']}+{R['ohm_rev']}+{R['wind_rev']}+{R['hd_rev']}+{R['oth_rev']}"
                elif how == 'growth:rev':
                    f = f"={R['rev']}/'P&L'!D3-1" if i == 0 else f"={R['rev']}/{prev}{rows['rev']}-1"
                elif how == 'royfees':
                    f = f"={R['lic']}*{R['roy']}+{R['fees']}"
                elif how == 'othtot':
                    f = f"=({R['rev']}*({R['lic']}*{R['roy']}+{R['fees']})+({R['rev']}-{R['hd_rev']})*{R['oth_rest']}+{R['hd_rev']}*{R['hd_var']})/{R['rev']}"
                elif how == 'ebm':
                    core = f"({R['rev']}-{R['hd_rev']})"
                    f = (f"=1-({core}*{R['mat']}+{R['hd_rev']}*{R['hd_mat']}+{core}*{R['emp']}+{R['hd_fix']})/{R['rev']}-{R['oth_tot']}")
                elif how == 'capexpct':
                    f = f"={R['capex']}/{R['rev']}"
                elif how == 'rph':
                    f = f"=$E${rr}*(1+{R['uplift']})^{i + 1}"
                elif how == 'avail':
                    f = f"=E{rr}*(1+{R['avail_g']})" if i == 0 else f"={prev}{rr}*(1+{R['avail_g']})"
                elif how == 'util':
                    f = f"=({R['ia_rev']}+{R['ohm_rev']}+{R['wind_rev']})*1e7/{R['rph']}/{R['avail']}"
                cell = ws[f'{tc}{rr}']; cell.value = f; cell.font = F(); cell.number_format = fmt
            src = s[7]
        else:  # hist
            src = s[6]
        if src:
            ws[f'M{rr}'] = src; ws[f'M{rr}'].font = F()
    # check row
    r = max(rows.values()) + 2
    ws.cell(row=r, column=1, value=f'CHECK: this tab vs engine when the selector = {sel} (revenue + EBITDA margin + utilisation; should be 0)').font = F(RED)
    for ec, tc, pc in zip(ENG, TAB, 'EFGHI'):
        c = ws[f'{tc}{r}']
        c.value = (f"=IF(Drivers!$C$3={sel},ABS({tc}{rows['rev']}-'P&L'!{pc}3)+ABS({tc}{rows['ebm']}-'P&L'!{pc}15)"
                   f"+ABS({tc}{rows['util']}-Drivers!{ec}82),0)")
        c.font = F(RED); c.number_format = '0.000000'
    ws[f'M{r}'] = 'Proves the tab rebuilds the engine result for its own scenario. Other scenarios show 0.'; ws[f'M{r}'].font = F()
    chk_row = r
    # output block (filled by the runner)
    r += 2
    ws.cell(row=r, column=1, value='What this scenario produces (snapshot, run dd-mmm-yyyy; values pasted from the model with this scenario selected)').font = F(b=True)
    for i, c in enumerate(range(1, 14)): ws.cell(row=r, column=c).fill = GREY
    out_hdr = r
    r += 1
    for i, h in enumerate(hdr[:12], 1):
        c = ws.cell(row=r, column=i, value=h if i > 2 else ('' if i == 2 else 'Rs. crore unless stated'))
        c.font = F(b=True)
        if i >= 3: c.alignment = Alignment(horizontal='right')
    out_rows = {}
    for lab, unit, key in [('Revenue', 'Rs cr', 'rev'), ('  growth', '%', 'growth'), ('EBITDA (excl. other income)', 'Rs cr', 'ebitda'),
                           ('  EBITDA margin', '%', 'ebm'), ('PAT (continuing)', 'Rs cr', 'patc'), ('EPS (Rs.)', 'Rs', 'eps'),
                           ('BVPS (Rs.)', 'Rs', 'bvps'), ('ROE', '%', 'roe'), ('Cash from operations', 'Rs cr', 'cfo'),
                           ('Net debt (negative = net cash)', 'Rs cr', 'netdebt')]:
        r += 1; out_rows[key] = r
        ws.cell(row=r, column=1, value=lab).font = F(); ws.cell(row=r, column=2, value=unit).font = F()
    r += 2; out_rows['tp'] = r
    ws.cell(row=r, column=1, value='Target price: FY28E EPS (year to Dec-2028 = our FY29E equivalent) x peer-average P/E').font = F(b=True)
    r += 1; out_rows['up'] = r
    ws.cell(row=r, column=1, value='  upside / (downside) vs CMP').font = F()
    return ws, rows, chk_row, out_hdr, out_rows


tabs = {}
for name in ['Drivers_Bear', 'Drivers_Base', 'Drivers_Bull', 'Drivers_Floor']:
    tabs[name] = build_tab(name)
# order: right after the engine
order = [ws.title for ws in wb.worksheets]
new = ['P&L', 'Drivers', 'Drivers_Bear', 'Drivers_Base', 'Drivers_Bull', 'Drivers_Floor'] + [t for t in order if t not in ('P&L', 'Drivers', 'Drivers_Bear', 'Drivers_Base', 'Drivers_Bull', 'Drivers_Floor')]
wb._sheets = [wb[t] for t in new]

# ---------------------------------------------------------------- B. rewire the engine
rows_base = tabs['Drivers_Base'][1]
rows_floor = tabs['Drivers_Floor'][1]
linked = set()
for s in SPEC:
    if s[0] == 'scen':
        key, erows = s[1], s[5]
        for tabname, er in zip(['Drivers_Bear', 'Drivers_Base', 'Drivers_Bull'], erows):
            tr = tabs[tabname][1][key]
            for ec in ENG:
                if (ec, er) in eng_val:
                    c = d[f'{ec}{er}']; c.value = f'={tabname}!{E2T[ec]}{tr}'; c.font = F(GREEN); c.fill = PatternFill(fill_type=None)
                    linked.add((ec, er))
            d.row_dimensions[er].outlineLevel = 1; d.row_dimensions[er].hidden = True
        live = erows[2] + 1
        for ec in ENG:
            f = d[f'{ec}{live}'].value
            assert f == f'=CHOOSE($C$3,{ec}{erows[0]},{ec}{erows[1]},{ec}{erows[2]})', (live, f)
            d[f'{ec}{live}'] = f'=CHOOSE($C$3,{ec}{erows[0]},{ec}{erows[1]},{ec}{erows[2]},Drivers_Floor!{E2T[ec]}{rows_floor[key]})'
        if not d[f'H{live}'].value:
            d[f'H{live}'] = f'Inputs: Drivers_Bear / Drivers_Base / Drivers_Bull / Drivers_Floor row {rows_base[key]}. ' + (eng_src.get(erows[0]) or '')
            d[f'H{live}'].font = F()
    elif s[0] == 'common':
        key, er = s[1], s[5]
        for ec in ENG:
            if (ec, er) in eng_val:
                c = d[f'{ec}{er}']; c.value = f'=Drivers_Base!{E2T[ec]}{rows_base[key]}'; c.font = F(GREEN)
                linked.add((ec, er))
left = sorted(k for k in eng_val if k not in linked and k != ('C', 3))
assert not left, f'engine constants not moved to a tab: {left}'
d['A3'] = 'SCENARIO SELECTOR: 1 = bear, 2 = base, 3 = bull, 4 = floor (memo)'
d['D3'] = '=CHOOSE($C$3,"Bear","Base","Bull","Floor (memo)")'
d['A4'] = ("Inputs live on Drivers_Bear / Drivers_Base / Drivers_Bull (and Drivers_Floor for the floor memo). This sheet only calculates. "
           "Scenario selector: Drivers!C3.")
d['A4'].font = F(RED, b=True)
d.sheet_properties.outlinePr.summaryBelow = True
wb.save(FN)
print('tabs', list(tabs), 'engine cells linked', len(linked))
for name, (ws, rows, chk, oh, orows) in tabs.items():
    print(name, 'rows', ws.max_row, 'check row', chk, 'output rows', orows)
