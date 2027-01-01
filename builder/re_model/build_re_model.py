"""India RE Model (solar + wind additions), award-based. Builds /home/user/Power/final/India_RE_Model.xlsx.
Logic (user's original database 'Renewables' design, restated): utility additions = awards (solar + complex x oversizing for
solar; wind + complex x wind share for wind), less the share of awards without signed buyer agreements assumed lost, built over
years t+2, t+3, t+4 after award. C&I, rooftop, KUSUM and C&I wind are separate inputs. 'Feed' sheet = rows read by the
demand-supply model ('Under Construction Power Plants' rows 224-229, 263; columns G-N = FY27-FY34)."""
import json, datetime as dt, openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
OUT = '/home/user/Power/final/India_RE_Model.xlsx'
YRS = list(range(19, 35))                      # FY19..FY34 in columns D..S
C = {y: L(4 + i) for i, y in enumerate(YRS)}   # year -> column letter
NAVY = '1F3864'; BLUE = '0000FF'
F = lambda **k: Font(name='Arial', size=9, **k)
thin = Side(style='thin', color='BFBFBF')
wb = openpyxl.Workbook()

def sheet(name, title, source, yrs=YRS, col=C):
    ws = wb.create_sheet(name); ws.sheet_view.showGridLines = False
    ws.column_dimensions['A'].width = 2; ws.column_dimensions['B'].width = 46; ws.column_dimensions['C'].width = 10
    for y in yrs: ws.column_dimensions[col[y]].width = 9
    ws['B1'] = title; ws['B1'].font = Font(name='Arial', size=11, bold=True, color=NAVY)
    ws['B2'] = source; ws['B2'].font = F(italic=True, color='595959')
    ws['B4'] = 'MW'; ws['C4'] = 'Unit'
    for y in yrs:
        c = ws[f'{col[y]}4']; c.value = f'FY{y}' + ('E' if y >= 27 else ''); c.alignment = Alignment(horizontal='right')
    for c in ws[4]:
        if c.column >= 2 and (c.value is not None): c.font = F(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor=NAVY)
    ws.freeze_panes = 'D5'
    for r in range(1, 120): ws.row_dimensions[r].height = 12
    return ws

def put(ws, r, label, vals=None, fmt='#,##0', inp=False, bold=False, unit='MW', col=C):
    ws.cell(r, 2, label).font = F(bold=bold); ws.cell(r, 3, unit).font = F(color='595959')
    if vals:
        for y, v in vals.items():
            if v is None: continue
            c = ws[f'{col[y]}{r}']; c.value = v; c.number_format = fmt
            c.font = F(color=BLUE if inp and not (isinstance(v, str) and v.startswith('=')) else '000000', bold=bold)
    return r

def sec(ws, r, text):
    c = ws.cell(r, 2, text); c.font = F(bold=True, color=NAVY)
    for j in range(2, 4 + len(YRS)): ws.cell(r, j).border = Border(bottom=thin)

# ---------------- Notes ----------------
N = wb.active; N.title = 'Notes'; N.sheet_view.showGridLines = False; N.column_dimensions['A'].width = 2; N.column_dimensions['B'].width = 120
notes = ['India RE Model – solar and wind capacity additions (FY19–FY34E)', '',
 'What it does: utility-scale additions are driven by awards. Each year\'s awards are built in equal parts 2, 3 and 4 years after award.',
 'Solar-equivalent awards = solar awards + complex awards (hybrid, FDRE, RTC, RE+storage) x oversizing factor (1.5).',
 'Wind-equivalent awards = wind awards + complex awards x wind share (0.3).',
 'Awards without a signed buyer agreement: MNRE told Parliament that 33,146 MW awarded since Apr-23 had no signed Power Sale Agreement as on 30-Nov-26.',
 'An input share of this is assumed never built; it is taken out of FY24–FY26 awards pro rata (same % for every type).',
 'C&I ground-mounted, rooftop (residential and C&I), KUSUM and C&I wind are separate inputs – they do not depend on central/state awards.',
 'Feed sheet: the demand-supply model reads rows 6–10 (solar) and 13 (wind), columns G–N (FY27E–FY34E).',
 'CEA_Check sheet: CEA under-construction list (Sep-26) by anticipated year, as a cross-check only.', '',
 'Colour code: blue = input or reported number; black = formula.',
 'Sources: Renewable_All_Bids_Master.xlsx (awards by FY of LoA); CEA / MNRE installed capacity; CEA RPM Division under-construction RE report (Sep-26); MNRE reply in Parliament (Power Sale Agreements pending, 30-Nov-26).']
for i, t in enumerate(notes, 1):
    c = N.cell(i, 2, t); c.font = Font(name='Arial', size=11 if i == 1 else 9, bold=(i == 1), color=NAVY if i == 1 else '000000')

# ---------------- Inputs ----------------
I = sheet('Inputs', 'Inputs – awards, assumptions and actuals', 'Source: Renewable_All_Bids_Master.xlsx (won bids, FY of LoA; FY27 = 8MFY27 annualised); CEA/MNRE (actual additions); Avendus Spark Research (assumptions)')
aw = {'solar': {19: 14.6, 20: 20.1, 21: 9.9, 22: 9.6, 23: 4.9, 24: 30.9, 25: 9.9, 26: 0.7},
      'wind': {19: 5.6, 20: 1.7, 21: 2.2, 22: 1.6, 23: 2.5, 24: 1.3, 25: 3.8, 26: 2.6},
      'cx': {19: 0.8, 20: 0.6, 21: 1.8, 22: 3.1, 23: 3.2, 24: 14.6, 25: 26.5, 26: 10.8}}
ytd = {'solar': 2.9, 'wind': 2.1, 'cx': 9.7}
sec(I, 5, 'Awards (central and state agencies)')
rows = {}
for k, (lab, r) in {'solar': ('Solar awards', 6), 'wind': ('Wind awards', 7), 'cx': ('Complex awards (hybrid, FDRE, RTC, RE+storage)', 8)}.items():
    v = {y: aw[k][y] * 1000 for y in aw[k]}
    v[27] = f'=ROUND({ytd[k]*1000}*12/8,0)'
    for y in range(28, 35): v[y] = f'={C[y-1]}{r}'                  # held at FY27E run-rate (input: overwrite to change)
    put(I, r, lab, v, inp=True); rows[k] = r
I['B9'] = 'FY27E = 8MFY27 awards x 12/8 (solar 2.9GW, wind 2.1GW, complex 9.7GW in Apr–Nov 26); FY28E onwards = previous year (overwrite to change)'; I['B9'].font = F(italic=True, color='595959')
sec(I, 11, 'Conversion')
put(I, 12, 'Solar oversizing factor on complex awards', {y: 1.5 for y in YRS}, fmt='0.0"x"', inp=True, unit='x')
put(I, 13, 'Wind share of complex awards', {y: 0.3 for y in YRS}, fmt='0.0"x"', inp=True, unit='x')
sec(I, 15, 'Awards without a signed buyer agreement')
put(I, 16, 'Capacity awarded since Apr-23 without signed PSA (30-Nov-26)', {26: 33146}, inp=True)
put(I, 17, 'Share assumed never built', {26: 0.65}, fmt='0%', inp=True, unit='%')
put(I, 18, 'Capacity assumed lost', {26: '=K16*K17'})
put(I, 19, 'Total awards FY24–FY26 (solar + wind + complex)', {26: '=SUM(I6:K8)'})
put(I, 20, 'Haircut applied to FY24–FY26 awards', {26: '=K18/K19'}, fmt='0.0%', unit='%')
put(I, 21, 'Haircut by award year', {y: ('=$K$20' if y in (24, 25, 26) else 0) for y in YRS}, fmt='0.0%', unit='%')
sec(I, 23, 'Build timing (share of an award year built in each later year)')
put(I, 24, 'Built 2 years after award', {26: 1/3}, fmt='0%', inp=True, unit='%')
put(I, 25, 'Built 3 years after award', {26: 1/3}, fmt='0%', inp=True, unit='%')
put(I, 26, 'Built 4 years after award', {26: '=1-K24-K25'}, fmt='0%', unit='%')
sec(I, 28, 'Solar additions outside central/state awards (inputs)')
put(I, 29, 'C&I ground-mounted (open access / captive)', {24: 6000, 25: 7200, 26: 7200, **{y: 8000 for y in range(27, 35)}}, inp=True)
put(I, 30, 'Rooftop – residential (PM Surya Ghar)', {27: 7000, **{y: 6500 for y in range(28, 35)}}, inp=True)
put(I, 31, 'Rooftop – C&I', {27: 3000, **{y: 3000 for y in range(28, 35)}}, inp=True)
put(I, 32, 'Rooftop – total (actual)', {24: 3000, 25: 5200, 26: 8700}, inp=True)
put(I, 33, 'KUSUM A/B/C and off-grid', {24: 700, 25: 1800, 26: 1100, **{y: 3000 for y in range(27, 35)}}, inp=True)
put(I, 34, 'C&I wind', {y: 2000 for y in range(27, 35)}, inp=True)
sec(I, 36, 'Actuals (CEA / MNRE)')
put(I, 37, 'Utility ground-mounted solar added', {24: 5400, 25: 9700, 26: 27600}, inp=True)
put(I, 38, 'Total solar added', {24: 15033, 25: 23826, 26: 44620}, inp=True)
put(I, 39, 'Total wind added', {24: 3253, 25: 4151, 26: 6057}, inp=True)
put(I, 40, 'Solar installed, year end', {26: 150260}, inp=True)
put(I, 41, 'Wind installed, year end', {26: 56095}, inp=True)

# ---------------- Solar ----------------
S = sheet('Solar', 'Solar additions – award-based', "Source: Inputs sheet; Avendus Spark Research")
sec(S, 5, 'Awards (solar-equivalent)')
put(S, 6, 'Solar awards', {y: f'=Inputs!{C[y]}6' for y in YRS})
put(S, 7, 'Complex awards x oversizing', {y: f'=Inputs!{C[y]}8*Inputs!{C[y]}12' for y in YRS})
put(S, 8, 'Solar-equivalent awards', {y: f'={C[y]}6+{C[y]}7' for y in YRS}, bold=True)
put(S, 9, 'Less: awards without buyer assumed lost', {y: f'=-{C[y]}8*Inputs!{C[y]}21' for y in YRS})
put(S, 10, 'Effective awards', {y: f'={C[y]}8+{C[y]}9' for y in YRS}, bold=True)
sec(S, 12, 'Build schedule (utility ground-mounted)')
def lag(y, k): return f'{C[y-k]}10' if (y - k) in C else '0'
put(S, 13, 'From awards 2 years earlier', {y: f'=Inputs!$K$24*{lag(y,2)}' for y in YRS if y >= 21})
put(S, 14, 'From awards 3 years earlier', {y: f'=Inputs!$K$25*{lag(y,3)}' for y in YRS if y >= 22})
put(S, 15, 'From awards 4 years earlier', {y: f'=Inputs!$K$26*{lag(y,4)}' for y in YRS if y >= 23})
put(S, 16, 'Utility ground-mounted – model', {y: f'=SUM({C[y]}13:{C[y]}15)' for y in YRS if y >= 23}, bold=True)
put(S, 17, 'Utility ground-mounted – actual', {y: f'=Inputs!{C[y]}37' for y in (24, 25, 26)})
sec(S, 19, 'Solar additions')
put(S, 20, 'Utility ground-mounted', {**{y: f'={C[y]}17' for y in (24, 25, 26)}, **{y: f'={C[y]}16' for y in range(27, 35)}})
put(S, 21, 'C&I ground-mounted', {y: f'=Inputs!{C[y]}29' for y in range(24, 35)})
put(S, 22, 'Rooftop – residential', {y: f'=Inputs!{C[y]}30' for y in range(27, 35)})
put(S, 23, 'Rooftop – C&I', {y: f'=Inputs!{C[y]}31' for y in range(27, 35)})
put(S, 24, 'Rooftop – total', {**{y: f'=Inputs!{C[y]}32' for y in (24, 25, 26)}, **{y: f'={C[y]}22+{C[y]}23' for y in range(27, 35)}})
put(S, 25, 'KUSUM A/B/C and off-grid', {y: f'=Inputs!{C[y]}33' for y in range(24, 35)})
put(S, 26, 'Total solar additions', {y: f'={C[y]}20+{C[y]}21+{C[y]}24+{C[y]}25' for y in range(24, 35)}, bold=True)
put(S, 27, 'Check vs actual total (FY24–FY26)', {y: f'={C[y]}26-Inputs!{C[y]}38' for y in (24, 25, 26)})
put(S, 29, 'Solar installed, year end', {26: '=Inputs!K40', **{y: f'={C[y-1]}29+{C[y]}26' for y in range(27, 35)}}, bold=True)
put(S, 30, 'YoY additions growth', {y: f'={C[y]}26/{C[y-1]}26-1' for y in range(25, 35)}, fmt='0%', unit='%')

# ---------------- Wind ----------------
W = sheet('Wind', 'Wind additions – award-based', "Source: Inputs sheet; Avendus Spark Research")
sec(W, 5, 'Awards (wind-equivalent)')
put(W, 6, 'Wind awards', {y: f'=Inputs!{C[y]}7' for y in YRS})
put(W, 7, 'Complex awards x wind share', {y: f'=Inputs!{C[y]}8*Inputs!{C[y]}13' for y in YRS})
put(W, 8, 'Wind-equivalent awards', {y: f'={C[y]}6+{C[y]}7' for y in YRS}, bold=True)
put(W, 9, 'Less: awards without buyer assumed lost', {y: f'=-{C[y]}8*Inputs!{C[y]}21' for y in YRS})
put(W, 10, 'Effective awards', {y: f'={C[y]}8+{C[y]}9' for y in YRS}, bold=True)
sec(W, 12, 'Build schedule (utility wind)')
put(W, 13, 'From awards 2 years earlier', {y: f'=Inputs!$K$24*{lag(y,2)}' for y in YRS if y >= 21})
put(W, 14, 'From awards 3 years earlier', {y: f'=Inputs!$K$25*{lag(y,3)}' for y in YRS if y >= 22})
put(W, 15, 'From awards 4 years earlier', {y: f'=Inputs!$K$26*{lag(y,4)}' for y in YRS if y >= 23})
put(W, 16, 'Utility wind – model', {y: f'=SUM({C[y]}13:{C[y]}15)' for y in YRS if y >= 23}, bold=True)
sec(W, 18, 'Wind additions')
put(W, 19, 'Utility wind', {y: f'={C[y]}16' for y in range(27, 35)})
put(W, 20, 'C&I wind', {y: f'=Inputs!{C[y]}34' for y in range(27, 35)})
put(W, 21, 'Total wind additions', {**{y: f'=Inputs!{C[y]}39' for y in (24, 25, 26)}, **{y: f'={C[y]}19+{C[y]}20' for y in range(27, 35)}}, bold=True)
put(W, 22, 'Model utility wind vs actual total (FY24–FY26)', {y: f'={C[y]}16-Inputs!{C[y]}39' for y in (24, 25, 26)})
put(W, 24, 'Wind installed, year end', {26: '=Inputs!K41', **{y: f'={C[y-1]}24+{C[y]}21' for y in range(27, 35)}}, bold=True)

# ---------------- CEA cross-check ----------------
ppt = openpyxl.load_workbook('/home/user/Power/final/Power_Data_PPT.xlsx', data_only=True)
u = ppt['RE_CEA_UC']
X = sheet('CEA_Check', 'Cross-check: CEA under-construction RE list by anticipated year',
          'Source: CEA RPM Division, Quarterly Report on Under-construction RE Projects, Sep-2026 (as on 30-Sep-26); list in sheet CEA_UC_List')
def fyof(d):
    if isinstance(d, dt.datetime): return (d.year + 1) % 100 if d.month >= 4 else d.year % 100
    return None
agg = {}
for r in range(6, u.max_row + 1):
    t, mw, d = u.cell(r, 7).value, u.cell(r, 10).value, u.cell(r, 12).value
    if t and isinstance(mw, (int, float)):
        y = fyof(d); agg[(t, y)] = agg.get((t, y), 0) + mw
sec(X, 5, 'CEA list (MW under construction, by anticipated commissioning year)')
for i, t in enumerate(('Solar', 'Wind', 'Hybrid')):
    put(X, 6 + i, t, {y: round(agg.get((t, y), 0)) for y in range(27, 35)}, inp=True)
put(X, 9, 'No anticipated date (Solar / Wind / Hybrid)', {27: round(agg.get(('Solar', None), 0)), 28: round(agg.get(('Wind', None), 0)), 29: round(agg.get(('Hybrid', None), 0))}, inp=True)
put(X, 11, 'CEA solar-equivalent due (solar + hybrid x oversizing)', {y: f'={C[y]}6+{C[y]}8*Inputs!{C[y]}12' for y in range(27, 35)}, bold=True)
put(X, 12, 'Model utility solar', {y: f'=Solar!{C[y]}20' for y in range(27, 35)})
put(X, 13, 'Model as % of CEA due', {y: f'=IFERROR({C[y]}12/{C[y]}11,0)' for y in range(27, 35)}, fmt='0%', unit='%')
put(X, 15, 'CEA wind-equivalent due (wind + hybrid x wind share)', {y: f'={C[y]}7+{C[y]}8*Inputs!{C[y]}13' for y in range(27, 35)}, bold=True)
put(X, 16, 'Model utility wind', {y: f'=Wind!{C[y]}19' for y in range(27, 35)})
put(X, 17, 'Model as % of CEA due', {y: f'=IFERROR({C[y]}16/{C[y]}15,0)' for y in range(27, 35)}, fmt='0%', unit='%')
X['B19'] = 'CEA lists only utility projects with agreements under construction; it omits C&I, rooftop and KUSUM, and projects awarded after Sep-26. FY29+ therefore look thin by construction.'; X['B19'].font = F(italic=True, color='595959')
L_ = wb.create_sheet('CEA_UC_List'); L_.sheet_view.showGridLines = False; L_.column_dimensions['A'].width = 2
for r in range(1, u.max_row + 1):
    for c in range(2, u.max_column + 1):
        v = u.cell(r, c).value
        if v is not None:
            cc = L_.cell(r, c, v); cc.font = F(bold=(r in (1, 5)), color=('FFFFFF' if r == 5 else ('0000FF' if r > 5 else '000000')))
            if r == 5: cc.fill = PatternFill('solid', fgColor=NAVY)
            if isinstance(v, dt.datetime): cc.number_format = 'dd-mmm-yy'
for c, w in zip('BCDEFGHIJKLM', (5, 30, 30, 26, 16, 9, 11, 13, 14, 12, 12, 8)): L_.column_dimensions[c].width = w

# ---------------- Feed ----------------
FC = {y: L(7 + i) for i, y in enumerate(range(27, 35))}          # G..N = FY27..FY34 (demand-supply model columns)
FD = sheet('Feed', 'Feed to India_Power_Demand_Supply_Model.xlsx – Under Construction Power Plants rows 224–229 and 263',
           'Source: Solar and Wind sheets', yrs=list(range(27, 35)), col=FC)
for r, (lab, src) in enumerate([('Utility ground-mounted solar', 'Solar!{c}20'), ('C&I ground-mounted solar', 'Solar!{c}21'),
                                ('Rooftop – residential', 'Solar!{c}22'), ('Rooftop – C&I', 'Solar!{c}23'), ('KUSUM A/B/C and off-grid', 'Solar!{c}25')], 6):
    put(FD, r, lab, {y: '=' + src.format(c=C[y]) for y in range(27, 35)}, col=FC)
put(FD, 11, 'Total solar additions', {y: f'=SUM({FC[y]}6:{FC[y]}10)' for y in range(27, 35)}, bold=True, col=FC)
put(FD, 13, 'Total wind additions', {y: f'=Wind!{C[y]}21' for y in range(27, 35)}, bold=True, col=FC)
put(FD, 15, 'Check: total solar vs Solar sheet (should be 0)', {y: f'={FC[y]}11-Solar!{C[y]}26' for y in range(27, 35)}, col=FC)
for ws in wb.worksheets:
    for row in ws.iter_rows():
        for c in row:
            if c.font is None or c.font.name != 'Arial': c.font = F()
wb.properties.creator = 'Dheeraj Kripalani'; wb.properties.lastModifiedBy = 'Dheeraj Kripalani'
from openpyxl.workbook.properties import CalcProperties
wb.calculation = CalcProperties(fullCalcOnLoad=True)
wb.save(OUT); print('saved', OUT)
