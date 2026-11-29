"""29-Nov-2026 model restructure (investor's request; _briefs/MODEL_RESTRUCTURE_BRIEF.md), step A-B.

Adds three scenario tabs (Drivers_Bear / Drivers_Base / Drivers_Bull) after the engine sheet 'Drivers',
moves every input there, and rewires the engine:
  - each bear / base / bull sub-row on Drivers becomes a green link to the matching cell on its tab;
  - each common input on Drivers becomes a green link to Drivers_Base;
  - the sub-rows are grouped (outline level 1) and hidden; LIVE rows keep their CHOOSE formulas.
Historical columns FY24A / FY25A / FY26A / 1HFY27A show the same driver (green links to P&L, Segments,
Half-yearly; blue inputs with a source where no sheet holds the number).
The 'What this scenario produces' block is written empty here and filled by qual_restructure_paste.py.

Usage: python3 qual_restructure.py <model.xlsx>      (edits the file in place)
"""
import sys, math
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BLUE, GREEN, BLACK, GREY = 'FF0000FF', 'FF008000', 'FF000000', 'FF808080'
HDR = PatternFill('solid', fgColor='FFD9D9D9')
SEC = PatternFill('solid', fgColor='FFF2F2F2')
YEARS_T = ['G', 'H', 'I', 'J']           # tab forecast columns FY27E..FY30E
YEARS_E = ['C', 'D', 'E', 'F']           # engine forecast columns FY27E..FY30E
PL_H = ['C', 'D', 'E']                   # P&L columns FY24..FY26
PL_P = ['B', 'C', 'D']                   # P&L previous-year columns
SG_H = ['B', 'C', 'D']                   # Segments columns FY24..FY26
TABS = {1: 'Drivers_Bear', 2: 'Drivers_Base', 3: 'Drivers_Bull'}

F_PCT, F_PCT0, F_RS, F_LAKH, F_CR, F_DAYS, F_X = '0.0%', '0%', '#,##0;(#,##0);-', '0.00', '#,##0.00;(#,##0.00);-', '0', '0.000'

# ---------------------------------------------------------------------------------------------
# Driver rows, in the engine's order.  kind: 'scen' (rows = bear, base, bull sub-rows),
# 'common' (row = engine input row), 'calc' (formula on the tab), 'memo' (history; forecast from formula or snapshot).
# hist: list of 4 items for FY24A, FY25A, FY26A, 1HFY27A: '=formula' (green link / black calc), a number (blue input),
# or None (n.a.).  {T} in a formula is replaced by the tab row of another key (see ref()).
# ---------------------------------------------------------------------------------------------
def H3(f):  # P&L-based history formula for FY24..FY26; f(col, prevcol, segcol)
    return [f(PL_H[i], PL_P[i], SG_H[i]) for i in range(3)]

SPEC = [
 ('sec', 'A. Capacity and volume (lakh pieces a year)'),
 dict(key='cap_ex', kind='common', row=7, label='Existing Tiruppur plant: installed capacity', unit='lakh pcs', fmt=F_LAKH,
      hist=H3(lambda c, p, s: f'=Segments!{s}29/100000') + ["=Segments!D29/100000"],
      note1h='1HFY27: same plant, annual capacity.'),
 dict(key='util_ex', kind='scen', rows=(8, 9, 10), live=11, label='Existing plant utilisation', unit='%', fmt=F_PCT0,
      hist=H3(lambda c, p, s: f'=Segments!{s}31') + [0.80],
      note1h='1HFY27 ~80%: management (call p.5), not a disclosed figure.'),
 dict(key='pcs_ex', kind='calc', label='Existing plant pieces (capacity x utilisation)', unit='lakh pcs', fmt=F_LAKH,
      hist=H3(lambda c, p, s: f'=Segments!{s}30/100000') + ['={cap_ex}*{util_ex}/2'],
      calc='={cap_ex}*{util_ex}', basis='History: actual production (RHP p.112). 1HFY27 is an estimate: 4.5 lakh x ~80% / 2 (half-year production is not disclosed).'),
 dict(key='cap_new', kind='common', row=13, label='New Avinashi unit: capacity per full year', unit='lakh pcs', fmt=F_LAKH, hist=[None] * 4),
 dict(key='mon_new', kind='scen', rows=(14, 15, 16), live=17, label='New unit: months in commercial operation', unit='months', fmt=F_DAYS, hist=[None] * 4),
 dict(key='util_new', kind='scen', rows=(18, 19, 20), live=21, label='New unit utilisation (% of full-year capacity)', unit='%', fmt=F_PCT0, hist=[None] * 4),
 dict(key='pcs_new', kind='calc', label='New unit pieces', unit='lakh pcs', fmt=F_LAKH, hist=[None] * 4, calc='={cap_new}*{util_new}',
      basis='Full-year capacity x utilisation (utilisation already reflects the part-year in FY28).'),
 dict(key='pcs_tot', kind='calc', label='Total pieces produced and sold', unit='lakh pcs', fmt=F_LAKH,
      hist=['={pcs_ex}'] * 4, calc='={pcs_ex}+{pcs_new}', basis='Production = sales assumed.'),
 ('sec', 'B. Realisation and revenue'),
 dict(key='price_ex', kind='scen', rows=(26, 27, 28), live=29, label='Existing plant realisation per piece (garment sales / pieces)', unit='Rs.', fmt=F_RS,
      hist=H3(lambda c, p, s: f'=Segments!{s}32') + ["='Half-yearly'!F3/(1+{oor@E})*10000000/({pcs_ex}*100000)"],
      note1h='1HFY27 ~Rs.1,710 is an estimate on sales (Rs.31.0 cr / ~1.8 lakh pcs); ~Rs.2,050 if the ~Rs.6 cr held for Swiss inspection is added (call p.5).'),
 dict(key='woven', kind='common', row=31, label='Woven share of garment sales', unit='%', fmt=F_PCT,
      hist=H3(lambda c, p, s: f'=Segments!{s}19') + [None]),
 dict(key='oor', kind='common', row=34, label='Other operating revenue (duty drawback, ROSCTL)', unit='% of garment sales', fmt=F_PCT,
      hist=H3(lambda c, p, s: f'=Segments!{s}9/Segments!{s}8') + [None]),
 dict(key='guid', kind='common', row=37, cols=['G'], label='memo: management FY27 revenue guidance', unit='Rs cr', fmt=F_CR,
      hist=[None, None, "='P&L'!E3", None], basis_extra='History column FY26A shows actual FY26 revenue for comparison.'),
 dict(key='dom', kind='scen', rows=(40, 41, 42), live=43, label='Domestic (India) share of garment sales', unit='%', fmt=F_PCT,
      hist=H3(lambda c, p, s: f'=Segments!{s}7/Segments!{s}8') + [None]),
 dict(key='swiss', kind='memo', label='memo: Switzerland share of garment sales (not a model driver)', unit='%', fmt=F_PCT,
      hist=H3(lambda c, p, s: f'=Segments!{s}11') + [None],
      basis='[A] RHP p.103. Not forecast separately: the model splits exports vs India only. Meeting Nov-2026: Swiss institutions ~Rs.40-60 cr a year (~Rs.50 cr typical) vs Rs.61.5 cr in FY26.'),
 ('sec', 'C. Operating costs'),
 dict(key='mat', kind='scen', rows=(46, 47, 48), live=49, label='Material cost, existing plant (raw material + change in stock)', unit='% of revenue', fmt=F_PCT,
      hist=H3(lambda c, p, s: f"=('P&L'!{c}6+'P&L'!{c}7)/'P&L'!{c}3") + ["=('Half-yearly'!F5+'Half-yearly'!F6)/'Half-yearly'!F3"]),
 dict(key='emp', kind='scen', rows=(51, 52, 53), live=54, label='Employee cost per piece, existing plant', unit='Rs.', fmt=F_RS,
      hist=H3(lambda c, p, s: f'=Segments!{s}36') + ["='Half-yearly'!F7*10000000/({pcs_ex}*100000)"],
      note1h='1HFY27 on the ~1.8 lakh piece estimate.'),
 dict(key='ox_fix', kind='common', row=56, label='Other expenses, fixed part (existing unit and head office)', unit='Rs cr', fmt=F_CR,
      hist=H3(lambda c, p, s: f"='P&L'!{c}12-{{ox_var@G}}*'P&L'!{c}3") + ["='Half-yearly'!F8-{ox_var@G}*'Half-yearly'!F3"],
      note1h='History = total other expenses less the 3% variable part; 1HFY27 is a half-year amount.'),
 dict(key='ox_var', kind='common', row=57, label='Other expenses, variable part', unit='% of revenue', fmt=F_PCT, hist=[None] * 4),
 dict(key='ox_tot', kind='memo', label='memo: other expenses, total', unit='% of revenue', fmt=F_PCT,
      hist=H3(lambda c, p, s: f"='P&L'!{c}12/'P&L'!{c}3") + ["='Half-yearly'!F8/'Half-yearly'!F3"], snap='ox_pct',
      basis='Result, not an input: FY27E-FY30E from the snapshot below (includes new-unit fixed overheads).'),
 dict(key='oh_new', kind='scen', rows=(58, 59, 60), live=61, label='New unit fixed overheads per full year (staff hired ahead, power, maintenance, insurance)', unit='Rs cr', fmt=F_CR, hist=[None] * 4),
 dict(key='ebm', kind='memo', label='memo: EBITDA margin (result)', unit='%', fmt=F_PCT,
      hist=H3(lambda c, p, s: f"='P&L'!{c}17") + ["='Half-yearly'!F14"], snap='ebm',
      basis='[A] 13.2% FY24, 15.3% FY25, 21.9% FY26, 17.0% 1HFY27. [M] FY27 margin "same as FY26" (call p.6). FY27E-FY30E from the snapshot below.'),
 ('sec', 'D. Other income'),
 dict(key='fx', kind='scen', rows=(68, 69, 70), live=71, label='Foreign-exchange gain', unit='% of export sales', fmt=F_PCT,
      hist=H3(lambda c, p, s: f"='P&L'!{c}19/(Segments!{s}8-Segments!{s}7)") + [None],
      note1h='1HFY27: FX gain not split out in the half-year filing.'),
 dict(key='yld', kind='common', row=74, label='Yield on cash', unit='%', fmt=F_PCT, hist=[None] * 4),
 dict(key='ipo_frac', kind='common', row=75, label='IPO cash: fraction of the year earning interest', unit='x', fmt=F_LAKH, hist=[None] * 4),
 ('sec', 'E. Capex and depreciation'),
 dict(key='capex_new', kind='scen', rows=(80, 81, 82), live=83, label='New unit capex', unit='Rs cr', fmt=F_CR, hist=[None] * 4),
 dict(key='capex_m', kind='common', row=84, label='Maintenance capex', unit='Rs cr', fmt=F_CR,
      hist=H3(lambda c, p, s: f"=-'P&L'!{c}85") + [None],
      note1h='History = total capex (no new-unit spend before FY27). 1HFY27 total capex in the next row.'),
 dict(key='capex_t', kind='calc', label='Total capex', unit='Rs cr', fmt=F_CR,
      hist=H3(lambda c, p, s: f"=-'P&L'!{c}85") + ["=-'Half-yearly'!B41"], calc='={capex_new}+{capex_m}',
      basis='[A] Cash flow capex (RHP; 1HFY27 results p.5, Rs.2.43 cr for the half).'),
 dict(key='dep_rate', kind='common', row=87, label='New unit depreciation rate', unit='%', fmt=F_PCT, hist=[None] * 4),
 dict(key='dep_ex', kind='common', row=88, label='Depreciation, existing assets', unit='Rs cr', fmt=F_CR,
      hist=H3(lambda c, p, s: f"='P&L'!{c}20") + ["='Half-yearly'!F12"], note1h='1HFY27 is a half-year amount.'),
 dict(key='dep_rev', kind='common', row=91, label='Depreciation on revalued assets charged to revaluation reserve', unit='Rs cr', fmt=F_CR,
      hist=[None, "='P&L'!C41-'P&L'!D41", "='P&L'!D41-'P&L'!E41", 0.32], note1h='1HFY27 Rs.0.32 cr (PPT slide 6), half-year.'),
 ('sec', 'F. Financing, tax and shares'),
 dict(key='int', kind='common', row=94, label='Interest rate on opening debt', unit='%', fmt=F_PCT,
      hist=H3(lambda c, p, s: f"='P&L'!{c}22/('P&L'!{p}45+'P&L'!{p}50)") + [None]),
 dict(key='ltd', kind='common', row=95, label='Long-term borrowings, year end', unit='Rs cr', fmt=F_CR,
      hist=H3(lambda c, p, s: f"='P&L'!{c}45") + [4.02], note1h='30-Sep-2026: Rs.4.02 cr (results p.4).'),
 dict(key='std', kind='common', row=96, label='Short-term borrowings (packing credit), base', unit='Rs cr', fmt=F_CR,
      hist=H3(lambda c, p, s: f"='P&L'!{c}50") + [12.78], note1h='30-Sep-2026: Rs.12.78 cr (results p.4).'),
 dict(key='mincash', kind='common', row=97, label='Minimum cash balance', unit='Rs cr', fmt=F_CR,
      hist=H3(lambda c, p, s: f"='P&L'!{c}67") + ["='Half-yearly'!D28"],
      note1h='History = actual cash at the period end (30-Sep-2026 includes unspent IPO money).'),
 dict(key='tax', kind='common', row=98, label='Tax rate', unit='%', fmt=F_PCT,
      hist=H3(lambda c, p, s: f"='P&L'!{c}26") + ["='Half-yearly'!F17/'Half-yearly'!F16"]),
 dict(key='ipo_g', kind='common', row=99, cols=['G'], label='IPO gross proceeds', unit='Rs cr', fmt=F_CR, hist=[None, None, None, "='Half-yearly'!B44"]),
 dict(key='ipo_e', kind='common', row=100, cols=['G'], label='IPO expenses (charged to securities premium)', unit='Rs cr', fmt=F_CR, hist=[None, None, None, "=-'Half-yearly'!B45"]),
 dict(key='ipo_sh', kind='common', row=102, cols=['G'], label='New shares issued', unit='crore', fmt=F_X, hist=[None] * 4),
 dict(key='fv', kind='common', row=103, cols=['G'], label='Face value', unit='Rs.', fmt=F_LAKH, hist=[None] * 4),
 dict(key='shares', kind='link', row=104, label='memo: shares outstanding, year end (engine formula)', unit='crore', fmt=F_X,
      hist=H3(lambda c, p, s: f"='P&L'!{c}32") + [None], basis='[A] 1,34,52,000 post-IPO; 99,00,000 before. Calculated on Drivers row 104 (same in every scenario).'),
 dict(key='dps', kind='common', row=105, label='Dividend per share', unit='Rs.', fmt=F_LAKH, hist=H3(lambda c, p, s: f"='P&L'!{c}34") + [None]),
 dict(key='ploan', kind='common', row=106, label='Loan to promoter Vipul Badani, year end', unit='Rs cr', fmt=F_CR,
      hist=H3(lambda c, p, s: f"='P&L'!{c}61") + ["='Half-yearly'!D29"]),
 ('sec', 'G. Working capital'),
 dict(key='inv', kind='scen', rows=(109, 110, 111), live=112, label='Inventory', unit='days of revenue', fmt=F_DAYS,
      hist=H3(lambda c, p, s: f"='P&L'!{c}104") + ["='Half-yearly'!D26/('Half-yearly'!F3*2)*365"],
      note1h='1HFY27: 30-Sep-2026 balance on annualised half-year revenue.'),
 dict(key='rec', kind='scen', rows=(113, 114, 115), live=116, label='Trade receivables', unit='days of revenue', fmt=F_DAYS,
      hist=H3(lambda c, p, s: f"='P&L'!{c}106") + ["='Half-yearly'!D27/('Half-yearly'!F3*2)*365"],
      note1h='1HFY27: 30-Sep-2026 balance on annualised half-year revenue.'),
 dict(key='stla', kind='common', row=117, label='Short-term loans and advances (GST, export incentives, supplier advances)', unit='days of revenue', fmt=F_DAYS,
      hist=H3(lambda c, p, s: f"='P&L'!{c}68/'P&L'!{c}3*365") + ["='Half-yearly'!D30/('Half-yearly'!F3*2)*365"]),
 dict(key='pay', kind='common', row=118, label='Trade payables', unit='days of material cost', fmt=F_DAYS,
      hist=H3(lambda c, p, s: f"='P&L'!{c}107") + [None], note1h='1HFY27: payables not given in the half-year summary on file.'),
 dict(key='ocl', kind='common', row=119, label='Other current liabilities', unit='days of revenue', fmt=F_DAYS,
      hist=H3(lambda c, p, s: f"='P&L'!{c}52/'P&L'!{c}3*365") + [None]),
 ('sec', 'I. New unit economics (private-label performance wear; added 24-Nov-2026)'),
 dict(key='price_new', kind='scen', rows=(163, 164, 165), live=162, label='New unit price per piece', unit='Rs.', fmt=F_RS, hist=[None] * 4,
      basis_extra='No history: the unit is not built. Peer reference (investor table, FY26 price per piece): Pearl Global Rs.643, Gokaldas India Rs.765, Banswara Rs.831, i.e. Rs.640-830; Qualiance Swiss mix Rs.1,936.'),
 dict(key='mat_new', kind='scen', rows=(167, 168, 169), live=166, label='New unit material cost', unit='% of new-unit revenue', fmt=F_PCT, hist=[None] * 4),
 dict(key='lab_new', kind='scen', rows=(171, 172, 173), live=170, label='New unit labour cost', unit='% of new-unit revenue', fmt=F_PCT, hist=[None] * 4),
 dict(key='mach', kind='common', row=175, label='New unit sewing machines', unit='no.', fmt=F_RS, hist=[None] * 4),
]

SNAP = [  # key, label, unit, fmt, history formula on P&L column c (prev p), 1H formula
 ('rev', 'Revenue from operations', 'Rs cr', F_CR, lambda c, p: f"='P&L'!{c}3", "='Half-yearly'!F3"),
 ('g', 'Revenue growth', '%', F_PCT, lambda c, p: f"='P&L'!{c}4", "='Half-yearly'!G3"),
 ('ebitda', 'EBITDA (excl. other income)', 'Rs cr', F_CR, lambda c, p: f"='P&L'!{c}15", "='Half-yearly'!F11"),
 ('ebm', 'EBITDA margin', '%', F_PCT, lambda c, p: f"='P&L'!{c}17", "='Half-yearly'!F14"),
 ('ox_pct', 'Other expenses, % of revenue', '%', F_PCT, lambda c, p: f"='P&L'!{c}12/'P&L'!{c}3", "='Half-yearly'!F8/'Half-yearly'!F3"),
 ('pat', 'PAT', 'Rs cr', F_CR, lambda c, p: f"='P&L'!{c}27", "='Half-yearly'!F18"),
 ('eps', 'EPS (year-end shares)', 'Rs.', F_CR, lambda c, p: f"='P&L'!{c}33", None),
 ('bvps', 'Book value per share (incl. revaluation reserve)', 'Rs.', F_CR, lambda c, p: f"='P&L'!{c}40/'P&L'!{c}32", None),
 ('roe', 'ROE (average equity incl. revaluation)', '%', F_PCT, lambda c, p: f"='P&L'!{c}111", None),
 ('cfo', 'Cash from operations', 'Rs cr', F_CR, lambda c, p: f"='P&L'!{c}83", "='Half-yearly'!B40"),
 ('nd', 'Net debt, year end (negative = net cash)', 'Rs cr', F_CR, lambda c, p: f"='P&L'!{c}115", "='Half-yearly'!D32-'Half-yearly'!D28"),
]

TEXT = {
 1: ("Qualiance International - Drivers, BEAR scenario",
     "Swiss orders shrink and the FY26 mix partly reverses: the existing plant runs at 75% in FY27 and 70% after, at Rs.1,850-1,900 a piece. "
     "The new unit starts late (3 months in FY28) and fills slowly (3% / 15% / 25%) at peer prices of Rs.800 a piece, with 56% material and 25% labour. "
     "No FX gain and slow working capital (140 inventory days, 80 receivable days). It shows the value if the Swiss wave ends and the new plant finds few customers."),
 2: ("Qualiance International - Drivers, BASE scenario (most likely)",
     "Existing plant at 82% in FY27 and 85% after, at the Swiss-mix price of Rs.1,975 a piece (FY26 Rs.1,936). "
     "The new unit starts in July 2027 (9 months in FY28) and fills 22% / 45% / 65% as private-label performance wear at Rs.1,100 a piece (peers Rs.640-830), 54% material and 22% labour. "
     "Below management guidance every year: the new unit has no signed volumes, the plant date has already slipped and the top 10 customers are 99.7% of sales. "
     "Inputs common to all scenarios are set on this tab only."),
 3: ("Qualiance International - Drivers, BULL scenario (management's plan)",
     "Management's plan: the new unit sells at Rs.1,960 a piece (the Rs.180 cr peak at 80-85% use) and fills 30% / 60% / 85%; the existing plant runs at 88% from FY28 with price up about 3% a year. "
     "Material falls to 45-46% and FX gains run at 2.5% of exports; working capital tightens to 90 inventory days and 60 receivable days. "
     "It shows what the price pays for if every part of the plan is delivered."),
}


def build(path):
    wb = openpyxl.load_workbook(path)
    d = wb['Drivers']
    for t in TABS.values():
        if t in wb.sheetnames:
            raise SystemExit(f'{t} already exists: run on the pre-restructure file')

    # tab row of every key
    rowmap, r = {}, 9
    for it in SPEC:
        if isinstance(it, tuple):
            if r > 9: r += 1                      # blank row before each section after the first
            rowmap[('sec', it[1])] = r; r += 1; continue
        rowmap[it['key']] = r; r += 1
    snap_start = r + 2
    snaprow = {k: snap_start + 2 + i for i, (k, *_ ) in enumerate(SNAP)}
    tgt_row = snaprow['nd'] + 1

    def fill(f, col):
        """replace {key} by key's cell in this column, {key@G} by a fixed column."""
        import re
        def rep(m):
            k = m.group(1); c = m.group(2) or col
            return f'{c}{rowmap[k]}'
        return re.sub(r'\{([a-z_0-9]+)(?:@([A-Z]))?\}', rep, f)

    thin = Side(style='thin', color='FFBFBFBF')
    for s, tname in TABS.items():
        ws = wb.create_sheet(tname, index=wb.sheetnames.index('Drivers') + s)
        ws.sheet_properties.tabColor = {1: 'FFC00000', 2: 'FF1F4E79', 3: 'FF00B050'}[s]
        title, desc = TEXT[s]
        ws['A1'] = title; ws['A1'].font = Font(name='Arial', size=12, bold=True)
        ws['A2'] = desc; ws['A2'].font = Font(name='Arial', size=10); ws['A2'].alignment = Alignment(wrap_text=True, vertical='top')
        ws.merge_cells('A2:K2'); ws.row_dimensions[2].height = 54
        ws['A3'] = f"Change inputs here. The engine sheet 'Drivers' picks this tab when the selector = {s}."
        ws['A3'].font = Font(name='Arial', size=10, bold=True, color='FFC00000')
        ws['A4'] = ("Blue = input; green = link (to Drivers_Base for inputs common to all scenarios, or to P&L / Segments / Half-yearly for history); "
                    "black = formula on this tab; 'n.a.' = no actual. Rs. crore unless stated. FY = year to 31 March; 1HFY27A = Apr-Sep 2026 (audited half-year). "
                    "Tags: [A] audited / offer document, [M] management, [E] analyst estimate.")
        ws['A4'].font = Font(name='Arial', size=8, color='FF595959'); ws['A4'].alignment = Alignment(wrap_text=True, vertical='top')
        ws.merge_cells('A4:K4'); ws.row_dimensions[4].height = 24
        ws['A5'] = '=IF(Drivers!$C$3=%d,"This scenario is LIVE in the model now (Drivers!C3 = %d).","Not live now: Drivers!C3 = "&Drivers!$C$3&" ("&Drivers!$D$3&").")' % (s, s)
        ws['A5'].font = Font(name='Arial', size=9, italic=True)
        hdr = ['Driver', 'Unit', 'FY24A', 'FY25A', 'FY26A', '1HFY27A', 'FY27E', 'FY28E', 'FY29E', 'FY30E', 'Basis / source']
        for i, h in enumerate(hdr):
            c = ws.cell(7, i + 1, h); c.font = Font(name='Arial', size=10, bold=True); c.fill = HDR
            c.alignment = Alignment(horizontal='left' if i in (0, 1, 10) else 'right')
        for col in 'CDEF':
            ws[f'{col}8'] = 'actual'
        for col in 'GHIJ':
            ws[f'{col}8'] = 'estimate'
        for col in 'CDEFGHIJ':
            ws[f'{col}8'].font = Font(name='Arial', size=8, italic=True, color='FF595959'); ws[f'{col}8'].alignment = Alignment(horizontal='right')

        for it in SPEC:
            if isinstance(it, tuple):
                rr = rowmap[('sec', it[1])]
                c = ws.cell(rr, 1, it[1]); c.font = Font(name='Arial', size=10, bold=True)
                for k in range(1, 12): ws.cell(rr, k).fill = SEC
                continue
            rr = rowmap[it['key']]; kind = it['kind']
            ws.cell(rr, 1, it['label']).font = Font(name='Arial', size=10, bold=(kind in ('scen',)), italic=(kind in ('memo', 'link')))
            ws.cell(rr, 2, it['unit']).font = Font(name='Arial', size=9)
            # history
            for i, col in enumerate('CDEF'):
                h = it['hist'][i]
                c = ws[f'{col}{rr}']
                if h is None:
                    c.value = 'n.a.'; c.font = Font(name='Arial', size=9, color=GREY); c.alignment = Alignment(horizontal='right')
                elif isinstance(h, str):
                    f = fill(h, col)
                    c.value = f; c.number_format = it['fmt']
                    # green = link to history on P&L / Segments / Half-yearly; black = uses cells on this tab
                    c.font = Font(name='Arial', size=10, color=(BLACK if '{' in h else GREEN))
                else:
                    c.value = h; c.number_format = it['fmt']; c.font = Font(name='Arial', size=10, color=BLUE)
            # forecast
            cols = it.get('cols', YEARS_T)
            for j, col in enumerate(YEARS_T):
                c = ws[f'{col}{rr}']; ecol = YEARS_E[j]
                if col not in cols:
                    continue
                if kind == 'scen':
                    v = d[f'{ecol}{it["rows"][s - 1]}'].value
                    assert not (isinstance(v, str) and v.startswith('=')), (it['key'], v)
                    c.value = v; c.font = Font(name='Arial', size=10, color=BLUE)
                elif kind == 'common':
                    v = d[f'{ecol}{it["row"]}'].value
                    assert not (isinstance(v, str) and v.startswith('=')), (it['key'], v)
                    if s == 2:
                        c.value = v; c.font = Font(name='Arial', size=10, color=BLUE)
                    else:
                        c.value = f"=Drivers_Base!{col}{rr}"; c.font = Font(name='Arial', size=10, color=GREEN)
                elif kind == 'calc':
                    c.value = fill(it['calc'], col); c.font = Font(name='Arial', size=10, color=BLACK)
                elif kind == 'link':
                    c.value = f"=Drivers!{ecol}{it['row']}"; c.font = Font(name='Arial', size=10, color=GREEN)
                elif kind == 'memo':
                    if it.get('snap'):
                        c.value = f"={col}{snaprow[it['snap']]}"; c.font = Font(name='Arial', size=10, color=BLACK)
                c.number_format = it['fmt']
            # basis
            if 'basis' in it:
                b = it['basis']
            else:
                src = it['rows'][0] if kind == 'scen' else it.get('row')
                b = d.cell(src, 7).value or ''
                if kind == 'scen' and it.get('live') and d.cell(it['live'], 7).value and it['live'] > src:
                    b = (b + ' ' + d.cell(it['live'], 7).value).strip()
                if kind == 'scen' and it.get('live') and it['live'] < src:
                    b = d.cell(it['live'], 7).value or b
            if it.get('basis_extra'): b = (b + ' ' + it['basis_extra']).strip()
            if it.get('note1h'): b = (b + ' ' + it['note1h']).strip()
            if kind == 'common' and s != 2: b = 'Common to all scenarios: set on Drivers_Base. ' + b
            c = ws.cell(rr, 11, b); c.font = Font(name='Arial', size=8, color='FF595959'); c.alignment = Alignment(wrap_text=True, vertical='top')
            lines = max(1, math.ceil(len(b) / 150))
            ws.row_dimensions[rr].height = max(13, 11 * lines)

        # snapshot block
        r0 = snap_start
        ws.cell(r0, 1, 'What this scenario produces (snapshot, run dd-mmm-yyyy: pasted by qual_restructure_paste.py)').font = Font(name='Arial', size=10, bold=True)
        for k in range(1, 12): ws.cell(r0, k).fill = HDR
        hdr2 = ['Rs. crore unless stated', '', 'FY24A', 'FY25A', 'FY26A', '1HFY27A', 'FY27E', 'FY28E', 'FY29E', 'FY30E', 'Note']
        for i, h in enumerate(hdr2):
            c = ws.cell(r0 + 1, i + 1, h); c.font = Font(name='Arial', size=9, bold=True)
            c.alignment = Alignment(horizontal='left' if i in (0, 1, 10) else 'right')
        for k, lab, unit, fmt, hf, h1 in SNAP:
            rr = snaprow[k]
            ws.cell(rr, 1, lab).font = Font(name='Arial', size=10); ws.cell(rr, 2, unit).font = Font(name='Arial', size=9)
            for i, col in enumerate('CDE'):
                c = ws[f'{col}{rr}']; c.value = hf(PL_H[i], PL_P[i]); c.font = Font(name='Arial', size=10, color=GREEN); c.number_format = fmt
            c = ws[f'F{rr}']
            if h1: c.value = h1; c.font = Font(name='Arial', size=10, color=GREEN); c.number_format = fmt
            else: c.value = 'n.a.'; c.font = Font(name='Arial', size=9, color=GREY); c.alignment = Alignment(horizontal='right')
            for col in YEARS_T:
                ws[f'{col}{rr}'].number_format = fmt; ws[f'{col}{rr}'].font = Font(name='Arial', size=10, color=BLUE)
        ws.cell(snaprow['g'], 11, '1HFY27A: vs 1HFY26 (audited).').font = Font(name='Arial', size=8, color='FF595959')
        ws.cell(snaprow['nd'], 11, '1HFY27A: 30-Sep-2026 borrowings less cash (IPO money not yet spent).').font = Font(name='Arial', size=8, color='FF595959')
        ws.cell(snaprow['eps'], 11, 'FY24A-FY26A on 99 lakh pre-IPO shares; FY27E on 1.345 crore year-end shares.').font = Font(name='Arial', size=8, color='FF595959')
        # target rows (formulas; multiple from Valuation_Matrix, filled in by the valuation step)
        ws.cell(tgt_row, 1, 'FY29E target at the peer-average P/E (Rs.)').font = Font(name='Arial', size=10, bold=True)
        ws.cell(tgt_row + 1, 1, 'Upside vs CMP').font = Font(name='Arial', size=10, bold=True)
        for col in 'CDEFGHIJK':
            ws.column_dimensions[col].width = 10
        ws.column_dimensions['A'].width = 60; ws.column_dimensions['B'].width = 17; ws.column_dimensions['K'].width = 110
        ws.freeze_panes = 'C9'
        ws.sheet_view.showGridLines = False
        for row in ws.iter_rows(min_row=9, max_row=tgt_row + 1, min_col=1, max_col=10):
            for c in row:
                c.border = Border(bottom=thin)

    # ---------------- engine rewiring ----------------
    green = lambda: Font(name=d['C8'].font.name, size=d['C8'].font.sz, color=GREEN)
    for it in SPEC:
        if isinstance(it, tuple): continue
        rr = rowmap[it['key']]; cols = it.get('cols', YEARS_T)
        if it['kind'] == 'scen':
            for s, er in zip((1, 2, 3), it['rows']):
                for j, col in enumerate(YEARS_T):
                    ec = d[f'{YEARS_E[j]}{er}']
                    ec.value = f"={TABS[s]}!{col}{rr}"; ec.font = Font(name='Arial', size=ec.font.sz or 10, color=GREEN)
                d.row_dimensions[er].outlineLevel = 1; d.row_dimensions[er].hidden = True
            live = it['live']
            rng = f"G{min(it['rows'][0], live)}:G{max(it['rows'][-1], live)}"
            if rng in [str(m) for m in d.merged_cells.ranges]:
                d.unmerge_cells(rng)          # merged basis text would sit in a hidden row
            if not d.cell(live, 7).value:
                d.cell(live, 7).value = d.cell(it['rows'][0], 7).value
                d.cell(live, 7).font = Font(name='Arial', size=8, color='FF595959'); d.cell(live, 7).alignment = Alignment(wrap_text=True)
        elif it['kind'] == 'common':
            for j, col in enumerate(YEARS_T):
                if col not in cols: continue
                ec = d[f'{YEARS_E[j]}{it["row"]}']
                ec.value = f"=Drivers_Base!{col}{rr}"; ec.font = Font(name='Arial', size=ec.font.sz or 10, color=GREEN)
    d.sheet_properties.outlinePr.summaryBelow = False
    d['A4'] = "Inputs live on Drivers_Bear / Drivers_Base / Drivers_Bull. This sheet only calculates. Scenario selector: Drivers!C3 (1 bear, 2 base, 3 bull)."
    d['A4'].font = Font(name='Arial', size=10, bold=True, color='FFC00000')
    wb.save(path)
    return rowmap, snaprow, tgt_row


if __name__ == '__main__':
    rm, sr, tr = build(sys.argv[1])
    import json
    json.dump({'rowmap': {k if isinstance(k, str) else k[1]: v for k, v in rm.items()}, 'snaprow': sr, 'tgt_row': tr},
              open(__import__('os').path.join(__import__('os').path.dirname(__file__), 'qual_restructure_rowmap.json'), 'w'), indent=1)
    print('rows', sr, tr)
