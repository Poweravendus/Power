"""Build JSW Infra port-wise project IRR workbook (inception to concession end).

Inputs:
  irr/model_extract.json  - values pulled from JSW_Infra_2.xlsx (5da63d4c)
  irr/costs.json          - researched original investment / acquisition cost per asset
Output:
  /home/user/Power/deck/backup/JSW_Infra_Port_IRR.xlsx
"""
import json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.chart import BarChart, Reference
from openpyxl.comments import Comment

D = json.load(open(sys.argv[1]))
C = json.load(open(sys.argv[2]))
OUT = sys.argv[3]

Y0, Y1 = 2005, 2059
YEARS = list(range(Y0, Y1 + 1))
FC = 4  # first year column (D)
col = lambda y: L(FC + y - Y0)

AR = 'Arial'
f_n = Font(name=AR, size=9)
f_b = Font(name=AR, size=9, bold=True)
f_h = Font(name=AR, size=9, bold=True, color='FFFFFF')
f_t = Font(name=AR, size=12, bold=True, color='1F3A68')
f_in = Font(name=AR, size=9, color='0000FF')          # hardcoded input / value
f_gr = Font(name=AR, size=9, color='008000')          # cross-sheet link
f_it = Font(name=AR, size=8, italic=True, color='595959')
NAVY = PatternFill('solid', fgColor='1F3A68')
LB = PatternFill('solid', fgColor='DCE6F1')
YEL = PatternFill('solid', fgColor='FFFF00')
thin = Side(style='thin', color='BFBFBF')
BOT = Border(bottom=thin)

wb = Workbook()

# ------------------------------------------------------------------ README
rd = wb.active; rd.title = 'README'
lines = [
    ('JSW Infrastructure – port-wise project IRR, inception to concession end', f_t),
    ('', f_n),
    ('What it is', f_b),
    ('Project IRR for each asset: unlevered (before financing), after tax, nominal Rs mn, annual (fiscal years ending March).', f_n),
    ('Cash flows = original investment (built cost or acquisition price) + actual historical operating cash flow less capex (subsidiary filings, FY14–FY26) + forecast FCFF to concession end (JSW_Infra_2.xlsx, rows 300–325 of each port sheet).', f_n),
    ('No terminal or hand-back value: assets revert to the grantor at concession end (owned ports such as Jaigarh/Dharamtar are cut at the model horizon, FY59).', f_n),
    ('', f_n),
    ('Sheets', f_b),
    ('Summary – IRR per asset, WACC spread, confidence and caveats; chart.', f_n),
    ('Costs_Inputs – researched original investment / acquisition price with document, page and URL.', f_n),
    ('CF – year-by-year cash-flow build per asset; IRR formula per asset.', f_n),
    ('Model_Map – where each model value comes from (sheet, row, column) to relink to the live model.', f_n),
    ('', f_n),
    ('Colour code', f_b),
    ('Blue = hardcoded input or value copied from the model / filings.  Black = formula.  Yellow fill = key assumption to review.', f_n),
    ('', f_n),
    ('Caveats', f_b),
    ('1. Forecast FCFF beyond FY32E follows the model: volumes grow at the historical CAGR up to capacity, realisation and costs inflate. Long concessions are sensitive to this.', f_n),
    ('2. Historical operating cash flow is after working capital and taxes paid but before interest (Ind AS cash flow); it includes small non-port items in some subsidiaries.', f_n),
    ('3. Where model history starts after inception, the pre-history investment comes from Costs_Inputs; pre-history operating cash flows are not available and are noted per asset.', f_n),
    ('4. WACC for comparison = 9.9%, implied by the model discount factors.', f_n),
]
for i, (t, f) in enumerate(lines, 1):
    c = rd.cell(i, 2, t); c.font = f
rd.column_dimensions['A'].width = 2; rd.column_dimensions['B'].width = 150

# ------------------------------------------------------------------ Costs_Inputs
ci = wb.create_sheet('Costs_Inputs')
hdr = ['Asset', 'Route', 'Investment / event', 'FY', 'Amount (Rs mn)', 'Original figure', 'Source document', 'Page', 'URL / file', 'Note']
ci.cell(1, 2, 'Original investment and acquisition prices (inputs)').font = f_t
for j, h in enumerate(hdr):
    c = ci.cell(3, 2 + j, h); c.font = f_h; c.fill = NAVY; c.alignment = Alignment(wrap_text=True, vertical='center')
r = 4
cost_cells = {}   # asset -> list of (FY, cell ref)
for a in C['assets']:
    for ev in a.get('events', []):
        vals = [a['name'], a['route'], ev['what'], ev['fy'], ev['amount'], ev.get('orig', ''), ev.get('doc', ''), ev.get('page', ''), ev.get('url', ''), ev.get('note', '')]
        for j, x in enumerate(vals):
            c = ci.cell(r, 2 + j, x); c.font = f_in if j in (3, 4) else f_n
            c.alignment = Alignment(wrap_text=j >= 5, vertical='top'); c.border = BOT
        ci.cell(r, 6).number_format = '#,##0;(#,##0);-'
        if ev.get('assumption'):
            ci.cell(r, 6).fill = YEL
        cost_cells.setdefault(a['name'], []).append((ev['fy'], f"Costs_Inputs!$F${r}"))
        r += 1
for j, w in enumerate([2, 22, 12, 34, 7, 13, 22, 40, 8, 40, 50]):
    ci.column_dimensions[L(1 + j)].width = w

# ------------------------------------------------------------------ CF
cf = wb.create_sheet('CF')
cf.cell(1, 2, 'Cash-flow build by asset (Rs mn, fiscal year ending March)').font = f_t
cf.cell(3, 2, 'Fiscal year').font = f_h
cf.cell(3, 3, '').fill = NAVY; cf.cell(3, 2).fill = NAVY
for y in YEARS:
    c = cf.cell(3, FC + y - Y0, f"FY{str(y)[2:]}"); c.font = f_h; c.fill = NAVY; c.alignment = Alignment(horizontal='center')
cf.column_dimensions['A'].width = 2; cf.column_dimensions['B'].width = 44; cf.column_dimensions['C'].width = 10
for y in YEARS:
    cf.column_dimensions[col(y)].width = 7.5
cf.freeze_panes = 'D4'

mm = wb.create_sheet('Model_Map')
mm.cell(1, 2, 'Source of every model value (JSW_Infra_2.xlsx, file 5da63d4c, 16-Dec-26)').font = f_t
for j, h in enumerate(['Asset', 'Line in CF sheet', 'Model sheet', 'Model row', 'Model columns (first–last)', 'Years']):
    c = mm.cell(3, 2 + j, h); c.font = f_h; c.fill = NAVY
mmr = 4
for j, w in enumerate([2, 22, 40, 18, 10, 22, 14]):
    mm.column_dimensions[L(1 + j)].width = w

irr_cell = {}; irr2_cell = {}; irr0_cell = {}; conc_end = {}
r = 5
NUM = '#,##0;(#,##0);-'
GAP = {}
for a in C['assets']:
    for ev in a.get('gap', []):
        pass
# gap inputs go to Costs_Inputs too
gr = ci.max_row + 2
ci.cell(gr, 2, 'Capex not captured in the model forecast (gap to company-stated cost)').font = f_b
gr += 1
for a in C['assets']:
    for ev in a.get('gap', []):
        vals = [a['name'], a['route'], ev['what'], ev['fy'], ev['amount'], ev.get('orig', ''), ev.get('doc', ''), ev.get('page', ''), ev.get('url', ''), ev.get('note', '')]
        for j, x in enumerate(vals):
            c = ci.cell(gr, 2 + j, x); c.font = f_in if j in (3, 4) else f_n
            c.alignment = Alignment(wrap_text=j >= 5, vertical='top'); c.border = BOT
        ci.cell(gr, 6).number_format = NUM; ci.cell(gr, 6).fill = YEL
        GAP.setdefault(a['name'], []).append((ev['fy'], f"Costs_Inputs!$F${gr}"))
        gr += 1
# FX inputs
gr += 1
ci.cell(gr, 2, 'FX for USD-denominated model history (Fujairah sheet), Rs/USD, fiscal-year average').font = f_b; gr += 1
FXC = {}
for a in C['assets']:
    for fy, fx in a.get('fx', {}).items():
        ci.cell(gr, 2, a['name']).font = f_n; ci.cell(gr, 4, f'FY{fy[2:]} average'); ci.cell(gr, 5, int(fy)).font = f_in
        c = ci.cell(gr, 6, fx); c.font = f_in; c.fill = YEL; c.number_format = '0.0'
        FXC[(a['name'], int(fy))] = f"Costs_Inputs!$F${gr}"; gr += 1

gr += 1
ci.cell(gr, 2, 'Licence renewal – base case (downside = no renewal)').font = f_b; gr += 1
REN = {}
for a in C['assets']:
    rn = a.get('renewal')
    if not rn: continue
    ci.cell(gr, 2, a['name']).font = f_n; ci.cell(gr, 4, 'Renewal period, years').font = f_n
    c = ci.cell(gr, 6, rn['years']); c.font = f_in; c.fill = YEL
    ci.cell(gr, 11, rn['why']).font = f_n; ci.cell(gr, 11).alignment = Alignment(wrap_text=True, vertical='top')
    yref = f"Costs_Inputs!$F${gr}"; gr += 1
    ci.cell(gr, 2, a['name']).font = f_n; ci.cell(gr, 4, 'FCFF growth after last licence year').font = f_n
    c = ci.cell(gr, 6, rn['g']); c.font = f_in; c.fill = YEL; c.number_format = '0.0%'
    REN[a['name']] = (yref, f"Costs_Inputs!$F${gr}"); gr += 1

for a in C['assets']:
    name = a['name']
    hf = a.get('hist_from')
    cf.cell(r, 2, name).font = f_b
    for cc in range(2, FC + len(YEARS)):
        cf.cell(r, cc).fill = LB
    r += 1
    rows = {}
    rows['inv'] = r
    cf.cell(r, 2, 'Original investment / acquisition / pre-history capex').font = f_n
    for fy, ref in cost_cells.get(name, []):
        c = cf.cell(r, FC + fy - Y0); prev = c.value
        c.value = (prev + f"-{ref}") if prev else f"=-{ref}"; c.font = f_gr; c.number_format = NUM
    r += 1
    lastc_all = []
    for key, lab, mk in [('cfo', 'Historical operating cash flow (model)', 'NET CASH USED IN OPERATING'),
                         ('capex', 'Historical capex incl. intangibles (model)', 'Purchase of property'),
                         ('sale', 'Sale of PP&E (model)', 'Sale of Property')]:
        rows[key] = r
        cf.cell(r, 2, lab).font = f_n
        if hf:
            for y in range(hf, 2027):
                tot = 0; parts = []
                for sh in a['sheets']:
                    h = D[sh]['hist'].get(str(y))
                    if h and h.get(mk): tot += h[mk]; parts.append(sh)
                if tot:
                    cc = FC + y - Y0
                    if (name, y) in FXC:
                        c = cf.cell(r, cc, f"={round(tot,1)}*{FXC[(name,y)]}")
                    else:
                        c = cf.cell(r, cc, round(tot, 1))
                    c.font = f_in; c.number_format = NUM
            for sh in a['sheets']:
                h = D[sh]['hist']; ys = [int(y) for y in h if int(y) >= hf and h[y].get(mk)]
                if ys and D[sh]['rows'].get(mk):
                    mm.cell(mmr, 2, name); mm.cell(mmr, 3, lab); mm.cell(mmr, 4, sh); mm.cell(mmr, 5, D[sh]['rows'][mk])
                    mm.cell(mmr, 6, f"{h[str(min(ys))]['col']}–{h[str(max(ys))]['col']}"); mm.cell(mmr, 7, f"FY{str(min(ys))[2:]}–FY{str(max(ys))[2:]}")
                    for c2 in range(2, 8): mm.cell(mmr, c2).font = f_n
                    mmr += 1
        r += 1
    rows['fcff'] = r
    cf.cell(r, 2, 'Forecast FCFF to concession end (model)').font = f_n
    for y in range(2027, Y1 + 1):
        tot = 0
        for sh in a['sheets']:
            x = D[sh]['fut'].get(str(y))
            if x: tot += x['fcff']
        if tot:
            c = cf.cell(r, FC + y - Y0, round(tot, 1)); c.font = f_in; c.number_format = NUM
    for sh in a['sheets']:
        fut = D[sh]['fut']; ys = sorted(int(y) for y in fut)
        lc = [int(y) for y, x in fut.items() if (x.get('share') or 0) > 0]
        if lc: lastc_all.append(max(lc))
        frow = 24 if sh in ('Slurry Pipeline', 'Oman') else 320
        mm.cell(mmr, 2, name); mm.cell(mmr, 3, 'Forecast FCFF'); mm.cell(mmr, 4, sh); mm.cell(mmr, 5, frow)
        mm.cell(mmr, 6, f"{fut[str(ys[0])]['col']}–{fut[str(min(ys[-1], Y1))]['col']}"); mm.cell(mmr, 7, f"FY{str(ys[0])[2:]}–FY{str(min(ys[-1], Y1))[2:]}")
        for c2 in range(2, 8): mm.cell(mmr, c2).font = f_n
        mmr += 1
    conc_end[name] = min(max(lastc_all), Y1) if lastc_all else a['conc_end_fy']
    r += 1
    rows['gap'] = r
    cf.cell(r, 2, 'Capex gap to company-stated cost (Costs_Inputs)').font = f_n
    for fy, ref in GAP.get(name, []):
        c = cf.cell(r, FC + fy - Y0); prev = c.value
        c.value = (prev + f"-{ref}") if prev else f"=-{ref}"; c.font = f_gr; c.number_format = NUM
    r += 1
    rows['ext'] = r
    cf.cell(r, 2, 'Licence renewal FCFF – base case (Costs_Inputs)').font = f_n
    if name in REN:
        yref, gref = REN[name]; ce = conc_end[name]; lastref = f"${col(ce)}${rows['fcff']}"
        for y in YEARS:
            if y > ce:
                n = y - ce
                c = cf.cell(r, FC + y - Y0, f"=IF({n}<={yref},{lastref}*(1+{gref})^{n},0)"); c.font = f_gr; c.number_format = NUM
    r += 1
    rows['net1'] = r
    cf.cell(r, 2, 'Net cash flow – model capex').font = f_b
    for y in YEARS:
        cl = col(y)
        c = cf.cell(r, FC + y - Y0, f"=SUM({cl}{rows['inv']}:{cl}{rows['fcff']})+{cl}{rows['ext']}"); c.font = f_b; c.number_format = NUM; c.border = Border(top=thin)
    r += 1
    rows['net2'] = r
    cf.cell(r, 2, 'Net cash flow – stated cost (incl. gap)').font = f_b
    for y in YEARS:
        cl = col(y)
        c = cf.cell(r, FC + y - Y0, f"={cl}{rows['net1']}+{cl}{rows['gap']}"); c.font = f_b; c.number_format = NUM
    r += 1
    rows['net0'] = r
    cf.cell(r, 2, 'Net cash flow – stated cost, no renewal (downside)').font = f_b
    for y in YEARS:
        cl = col(y)
        c = cf.cell(r, FC + y - Y0, f"={cl}{rows['net2']}-{cl}{rows['ext']}"); c.font = f_b; c.number_format = NUM
    r += 1
    first = a['irr_from_fy']; endc = col(Y1)
    for key, lab, store in [('net1', 'Project IRR – model capex', irr_cell), ('net2', 'Project IRR – stated cost', irr2_cell), ('net0', 'Project IRR – no renewal (downside)', irr0_cell)]:
        cf.cell(r, 2, lab).font = f_b
        c = cf.cell(r, 3, f"=IRR({col(first)}{rows[key]}:{endc}{rows[key]},0.1)"); c.font = f_b; c.number_format = '0.0%'; c.fill = LB
        store[name] = f"CF!$C${r}"
        r += 1
    cf.cell(r, 2, f"IRR range FY{str(first)[2:]}–FY{str(Y1)[2:]}; zeros after concession end (FY{str(conc_end[name])[2:]}) do not change the IRR").font = f_it
    r += 2

# ------------------------------------------------------------------ Summary
sm = wb.create_sheet('Summary', 1)
sm.cell(1, 2, 'JSW Infrastructure – project IRR by asset, inception to concession end (PNP and SWP: base case assumes 20-year licence renewal)').font = f_t
sm.cell(2, 2, 'Unlevered, post-tax, nominal. Model: JSW_Infra_2.xlsx (16-Dec-26). Costs: see Costs_Inputs.').font = f_it
hdr = ['Asset', 'Segment', 'Route', 'First cash flow FY', 'Concession end FY', 'Renewal, years (base case)', 'Original investment (Rs mn)', 'Investment basis',
       'IRR – model capex', 'IRR – stated cost', 'IRR – no renewal (downside)', 'WACC', 'Spread vs WACC (stated cost)', 'Confidence', 'Caveat']
for j, h in enumerate(hdr):
    c = sm.cell(4, 2 + j, h); c.font = f_h; c.fill = NAVY; c.alignment = Alignment(wrap_text=True, vertical='center', horizontal='center')
sm.cell(3, 12, 'WACC').font = f_b
sm.cell(3, 13, 0.099).font = f_in; sm.cell(3, 13).number_format = '0.0%'; sm.cell(3, 13).fill = YEL
sm.cell(3, 13).comment = Comment('Implied by model discount factors (Paradip Coal Q321/R321 = 1.099).', 'Avendus Spark')
r = 5
for a in C['assets']:
    name = a['name']
    refs = [ref for _, ref in cost_cells.get(name, [])]
    renv = (f"={REN[name][0]}" if name in REN else '–')
    vals = [name, a['segment'], a['route'], a['irr_from_fy'], conc_end[name], renv,
            ('=' + '+'.join(refs)) if refs else 'In model cash flows',
            a['basis'], f"={irr_cell[name]}", f"={irr2_cell[name]}", (f"={irr0_cell[name]}" if name in REN else '–'), '=$M$3', f"=K{r}-M{r}", a['confidence'], a['caveat']]
    for j, x in enumerate(vals):
        c = sm.cell(r, 2 + j, x)
        c.font = f_gr if j in (5, 6, 8, 9, 10) and isinstance(x, str) and x.startswith('=') else f_n
        c.alignment = Alignment(wrap_text=j in (0, 2, 7, 14), vertical='top', horizontal='center' if j in (5, 10) else None); c.border = BOT
    sm.cell(r, 8).number_format = NUM
    for cc in (10, 11, 12, 13, 14): sm.cell(r, cc).number_format = '0.0%'
    r += 1
last = r - 1
for j, w in enumerate([2, 24, 16, 16, 9, 10, 10, 13, 30, 10, 10, 10, 7, 10, 10, 60]):
    sm.column_dimensions[L(1 + j)].width = w
sm.freeze_panes = 'C5'
ch = BarChart(); ch.type = 'bar'; ch.style = 10
ch.title = 'Project IRR by asset (stated cost)'; ch.y_axis.title = None; ch.x_axis.title = None
ch.add_data(Reference(sm, min_col=11, min_row=4, max_row=last), titles_from_data=True)
ch.set_categories(Reference(sm, min_col=2, min_row=5, max_row=last))
ch.y_axis.numFmt = '0%'; ch.y_axis.majorGridlines = None
ch.legend = None; ch.roundedCorners = False
ch.x_axis.delete = False; ch.y_axis.delete = False
ch.title.overlay = False
ch.height = 12; ch.width = 22
from openpyxl.chart.label import DataLabelList
ch.dataLabels = DataLabelList(); ch.dataLabels.showVal = True; ch.dataLabels.showSerName = False; ch.dataLabels.showCatName = False; ch.dataLabels.showLegendKey = False; ch.dataLabels.showPercent = False; ch.dataLabels.numFmt = '0.0%'
sm.add_chart(ch, f"B{last + 3}")


# ------------------------------------------------------------------ house format (std-format)
from copy import copy
STD_NUM = '#,##0_);(#,##0)'
TEXT_COLS = {'README': {'B': 150}, 'Summary': {'B': 30, 'C': 18, 'D': 20, 'I': 45, 'P': 90}, 'Costs_Inputs': {'B': 30, 'D': 60, 'H': 40, 'J': 50, 'K': 60},
             'CF': {'B': 44}, 'Model_Map': {'B': 30, 'C': 40, 'D': 18, 'F': 16, 'G': 14}}
for ws in wb.worksheets:
    ws.sheet_view.showGridLines = False
    maxc = max(ws.max_column, 30)
    for c in range(1, maxc + 1):
        ws.column_dimensions[L(c)].width = 8
    ws.column_dimensions['A'].width = 2
    for k, w in TEXT_COLS.get(ws.title, {}).items():
        ws.column_dimensions[k].width = w
    for r in range(1, ws.max_row + 1):
        ws.row_dimensions[r].height = 12
        for c in range(1, ws.max_column + 1):
            cell = ws.cell(r, c)
            f = copy(cell.font); f.name = 'Arial'; f.size = 9; cell.font = f
            al = copy(cell.alignment); al.wrap_text = False; cell.alignment = al
            nf = cell.number_format
            if (ws.title == 'Summary' and r == 4) or (ws.title in ('Costs_Inputs', 'Model_Map') and r == 3):
                al = copy(cell.alignment); al.wrap_text = True; al.vertical = 'center'; cell.alignment = al
            if '%' in nf or nf in ('0.0',):
                continue
            if isinstance(cell.value, (int, float)) or (isinstance(cell.value, str) and cell.value.startswith('=')):
                if not (isinstance(cell.value, int) and 1990 < cell.value < 2100):   # keep FY years as plain
                    cell.number_format = STD_NUM
                else:
                    cell.number_format = '0'

wb['Summary'].row_dimensions[4].height = 36
wb['Costs_Inputs'].row_dimensions[3].height = 24
wb['Model_Map'].row_dimensions[3].height = 24
wb.save(OUT)
print('saved', OUT)
