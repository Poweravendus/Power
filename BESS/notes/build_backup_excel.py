"""Backup workbook for the India BESS expert-call questionnaire.
Sheets: Installed (Exhibit 1 + project list), Awards FY24-FY27 (the ~131 GWh), Standalone BESS bids (Exhibit 4 and bidder-level).
Usage: python3 -I build_backup_excel.py <India_BESS_Database_Model.xlsx> <Renewable_All_Bids_Master.xlsx> <out.xlsx>
"""
import sys, re, datetime as dt
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter as L

db_path, master_path, out = sys.argv[1:4]
F = 'Arial'
def font(**k): return Font(name=F, size=9, **k)
HDR_FILL = PatternFill('solid', fgColor='DDEBF7')
BLUE = '0000FF'
THIN = Side(style='thin', color='000000')
NUM0, NUM2, DATE = '#,##0_);(#,##0);"–"_)', '0.00_);(0.00);"–"_)', 'mmm-yy'

dbf = openpyxl.load_workbook(db_path)                       # formulas, fonts, comments
dbv = openpyxl.load_workbook(db_path, data_only=True)       # values
mrows = {i + 1: r for i, r in enumerate(openpyxl.load_workbook(master_path, read_only=True, data_only=True)['ALL Schemes-Final'].iter_rows(values_only=True))}
MH = mrows[2]; MI = {k: i for i, k in enumerate(MH) if k}

wb = openpyxl.Workbook()

def setup(ws, widths):
    ws.sheet_view.showGridlines = False
    ws.column_dimensions['A'].width = 2
    for i, w in enumerate(widths, start=2): ws.column_dimensions[L(i)].width = w
def title(ws, r, text, sub=None):
    ws.cell(r, 2, text).font = font(bold=True)
    if sub: ws.cell(r + 1, 2, sub).font = font(italic=True, color='595959')
def header(ws, r, cols):
    for j, h in enumerate(cols, start=2):
        c = ws.cell(r, j, h); c.font = font(bold=True); c.fill = HDR_FILL
        c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        c.border = Border(top=THIN, bottom=THIN)
    ws.row_dimensions[r].height = 24
def put(ws, r, j, v, fmt=None, blue=False, bold=False, wrap=False):
    c = ws.cell(r, j, v); c.font = font(color=BLUE if blue else None, bold=bold)
    if fmt: c.number_format = fmt
    if wrap: c.alignment = Alignment(wrap_text=True, vertical='top')
    return c
def finish(ws, last_row):
    for r in range(1, last_row + 1):
        if ws.row_dimensions[r].height is None: ws.row_dimensions[r].height = 12

# ------------------------------------------------------------------ 1. Installed
ws = wb.active; ws.title = 'Installed (Ex.1)'
setup(ws, [22, 26, 40, 14, 20, 14, 10, 10, 60])
title(ws, 1, 'India BESS installed capacity by developer, as of 8-Dec-26 (MWh)',
      'Source: India BESS database (Operational sheet), company filings and trade press. MWh on discharge basis; Adani Green on company-reported basis.')
op_v, op_f = dbv['Operational'], dbf['Operational']
proj = [r for r in range(5, 200) if op_v.cell(r, 2).value not in (None, 'Total')]
P0 = 14                                    # first project-list row
P1 = P0 + len(proj) - 1
header(ws, 4, ['Developer', 'Installed (MWh)', 'Share'])
devs = ['Adani Green', 'ACME Solar', 'Pace Digitek', 'IndiGrid', 'Juniper Green']
for i, d in enumerate(devs):
    r = 5 + i
    put(ws, r, 2, d)
    put(ws, r, 3, f'=SUMIF($C${P0}:$C${P1},B{r},$G${P0}:$G${P1})', NUM0)
    put(ws, r, 4, f'=C{r}/$C$11', '0%')
put(ws, 10, 2, 'Others'); put(ws, 10, 3, '=C11-SUM(C5:C9)', NUM0); put(ws, 10, 4, '=C10/$C$11', '0%')
put(ws, 11, 2, 'Total', bold=True); put(ws, 11, 3, f'=SUM($G${P0}:$G${P1})', NUM0, bold=True); put(ws, 11, 4, '=SUM(D5:D10)', '0%', bold=True)
for j in (2, 3, 4): ws.cell(11, j).border = Border(top=THIN, bottom=THIN)
put(ws, 12, 2, 'Project list (one row per commissioned project / phase)', bold=True)
header(ws, 13, ['Player', 'Owner / group', 'Project / phase', 'State', 'Type', 'Route', 'MWh', 'COD', 'COD FY', 'Source'])
for k, r in enumerate(proj):
    rr = P0 + k
    vals = [op_v.cell(r, 2).value, op_v.cell(r, 3).value, op_v.cell(r, 4).value, op_v.cell(r, 5).value,
            op_v.cell(r, 6).value, op_v.cell(r, 8).value]
    for j, v in enumerate(vals, start=2): put(ws, rr, j, v)
    put(ws, rr, 8, op_v.cell(r, 10).value, NUM0)
    put(ws, rr, 9, op_v.cell(r, 13).value, 'dd-mmm-yy')
    put(ws, rr, 10, op_v.cell(r, 14).value, '0')
    put(ws, rr, 11, op_v.cell(r, 15).value)
put(ws, P1 + 1, 2, 'Total', bold=True); put(ws, P1 + 1, 8, f'=SUM(H{P0}:H{P1})', NUM0, bold=True)
# owner column used by the SUMIF above sits in C; MWh in H -> fix references
for i in range(5, 10): ws.cell(i, 3).value = f'=SUMIF($C${P0}:$C${P1},B{i},$H${P0}:$H${P1})'
ws.cell(11, 3).value = f'=SUM($H${P0}:$H${P1})'
ws.freeze_panes = 'B14'
finish(ws, P1 + 1)

# ------------------------------------------------------------------ 2. Awards FY24-FY27
wa = wb.create_sheet('Awards FY24-27')
setup(wa, [16, 58, 14, 34, 16, 11, 11, 8, 9, 8, 10, 70])
title(wa, 1, 'Storage awarded since FY24 (~131 GWh), one row per winning bidder',
      'Source: India BESS database (UC - Stnd. BESS and UC - Hybrid Storage sheets, from Renewable_All_Bids_Master). FY27 = year to date. Blue = estimate (basis in last column).')
rows = []
sv, sf = dbv['UC - Stnd. BESS'], dbf['UC - Stnd. BESS']
for r in range(5, 126):
    fy = sv.cell(r, 9).value
    if fy not in (2024, 2025, 2026, 2027): continue
    mr = sv.cell(r, 15).value; m = mrows.get(mr)
    c = sf.cell(r, 5); est = bool(c.font and c.font.color and str(c.font.color.rgb).endswith('0000FF'))
    rows.append(['Standalone BESS', sv.cell(r, 2).value, sv.cell(r, 3).value,
                 (m[MI['Bidder Name']] if m else None) or sv.cell(r, 4).value, sv.cell(r, 4).value,
                 sv.cell(r, 7).value, sv.cell(r, 5).value, sv.cell(r, 6).value, sv.cell(r, 8).value, fy,
                 'Estimate' if est else 'Tender / filing', c.comment.text.strip() if (est and c.comment) else None])
hv, hf = dbv['UC - Hybrid Storage'], dbf['UC - Hybrid Storage']
for r in range(5, 226):
    fy, seg = hv.cell(r, 11).value, hv.cell(r, 2).value
    if fy not in (2024, 2025, 2026, 2027) or seg == 'Future award': continue
    mr = hv.cell(r, 17).value; m = mrows.get(mr)
    c = hf.cell(r, 7); est = bool(c.font and c.font.color and str(c.font.color.rgb).endswith('0000FF'))
    rows.append([seg, hv.cell(r, 3).value, hv.cell(r, 4).value,
                 (m[MI['Bidder Name']] if m else None) or hv.cell(r, 5).value, hv.cell(r, 5).value,
                 hv.cell(r, 6).value, hv.cell(r, 7).value, hv.cell(r, 8).value, hv.cell(r, 10).value, fy,
                 'Estimate' if est else 'Tender / filing', c.comment.text.strip() if (est and c.comment) else None])
rows.sort(key=lambda x: (x[8] or dt.datetime(1900, 1, 1), x[0]), reverse=True)
# summary block
segs = ['Standalone BESS', 'Solar + ESS', 'Hybrid + ESS', 'FDRE', 'Peak power', 'RTC']
D0 = 16; D1 = D0 + len(rows) - 1
header(wa, 4, ['Storage MWh by segment', 'FY24', 'FY25', 'FY26', 'FY27 YTD', 'Total'])
for i, s in enumerate(segs):
    r = 5 + i; put(wa, r, 2, s)
    for j, fy in enumerate((2024, 2025, 2026, 2027), start=3):
        put(wa, r, j, f'=SUMIFS($H${D0}:$H${D1},$B${D0}:$B${D1},$B{r},$K${D0}:$K${D1},{fy})', NUM0)
    put(wa, r, 7, f'=SUM(C{r}:F{r})', NUM0)
put(wa, 11, 2, 'Total', bold=True)
for j in range(3, 8):
    put(wa, 11, j, f'=SUM({L(j)}5:{L(j)}10)', NUM0, bold=True); wa.cell(11, j).border = Border(top=THIN, bottom=THIN)
wa.cell(11, 2).border = Border(top=THIN, bottom=THIN)
put(wa, 12, 2, 'of which estimated MWh'); put(wa, 12, 7, f'=SUMIFS($H${D0}:$H${D1},$L${D0}:$L${D1},"Estimate")', NUM0)
put(wa, 14, 2, 'Award list', bold=True)
header(wa, 15, ['Segment', 'Tender', 'State', 'Winning bidder', 'Developer group (database)', 'Contracted MW',
                'Storage MWh', 'Hours', 'Award month', 'Award FY', 'Basis', 'Estimate basis (database note)'])
for k, x in enumerate(rows):
    r = D0 + k; est = x[10] == 'Estimate'
    for j, v in enumerate(x[:5], start=2): put(wa, r, j, v.replace('\n', ' ') if isinstance(v, str) else v)
    put(wa, r, 7, x[5], NUM0); put(wa, r, 8, x[6], NUM0, blue=est); put(wa, r, 9, x[7], '0.0')
    put(wa, r, 10, x[8], DATE); put(wa, r, 11, x[9], '0'); put(wa, r, 12, x[10]); put(wa, r, 13, x[11])
wa.freeze_panes = f'B{D0}'
finish(wa, D1)

# ------------------------------------------------------------------ 3. Standalone BESS bids
wt = wb.create_sheet('Standalone bids')
setup(wt, [9, 60, 34, 10, 8, 14, 12, 40])
title(wt, 1, 'Standalone BESS winning bids since Jul-25 (Rs. lakh/MW/month)',
      'Source: Renewable_All_Bids_Master (ALL Schemes-Final), winning bids only. Tariff converted to Rs. lakh/MW/month; duration from tender name. Exhibit 4 = 2-hour tenders, capacity-weighted.')
rows_ = list(openpyxl.load_workbook(master_path, read_only=True, data_only=True)['ALL Schemes-Final'].iter_rows(min_row=2, values_only=True))
h = rows_[0]; ix = {k: i for i, k in enumerate(h) if k}
DUR_OVERRIDE = {'GUVNL 250MW BESS': 2, 'SECI BESS 2': 2, 'GUVNL BESS 250MW (500MWh)': 2}
def duration(name):
    if name.strip() in DUR_OVERRIDE: return DUR_OVERRIDE[name.strip()]
    m = re.search(r'([\d,.]+)\s*(GW|MW)\s*/\s*([\d,.]+)\s*(GWh|MWh)', name, re.I)
    if not m: return None
    mw = float(m.group(1).replace(',', '')) * (1000 if m.group(2).upper() == 'GW' else 1)
    mwh = float(m.group(3).replace(',', '')) * (1000 if m.group(4).upper() == 'GWH' else 1)
    return round(mwh / mw, 2)
def tariff(v):
    if v is None: return None, 'Tariff not in database'
    if isinstance(v, (int, float)):
        return float(v), (None if v < 4.5 else 'Check unit: value as entered in master')
    m = re.search(r'([\d,]{5,})', str(v))
    return (int(m.group(1).replace(',', '')) / 1e5, None) if m else (None, 'Unparsed: ' + str(v))
bids = []
for r in rows_[1:]:
    if r[ix['Complex Type']] != 'Standalone ESS' or r[ix['Won/Lost']] != 'Won': continue
    ad = r[ix['Award Date']]
    if not isinstance(ad, dt.datetime) or ad < dt.datetime(2025, 7, 1): continue
    name = str(r[ix['Bidding Scheme']]).replace('\n', ' ')
    t, note = tariff(r[ix['Tariff (INR/Kwh)']]); d = duration(name)
    in_ex4 = 'Yes' if (d == 2 and t is not None and note is None) else 'No'
    bids.append([ad, name, str(r[ix['Bidder Name']]).replace('\n', ' '), r[ix['Capacity Awarded']], d, t, in_ex4, note])
bids.sort(key=lambda x: (x[0], x[1], -(x[5] or 0)), reverse=True)
# tender-level (Exhibit 4) block with formulas
B0 = None
tenders = []
for b in bids:
    if b[6] == 'Yes' and (b[0], b[1]) not in tenders: tenders.append((b[0], b[1]))
tenders.sort()
T0 = 5; T1 = T0 + len(tenders) - 1
B0 = T1 + 5; B1 = B0 + len(bids) - 1
header(wt, 4, ['Award month', 'Tender (2-hour, in Exhibit 4)', 'MW awarded', 'Wtd. tariff', 'Min', 'Max'])
# header() writes from col B; place columns B..G
for k, (ad, name) in enumerate(tenders):
    r = T0 + k
    put(wt, r, 2, ad, DATE); put(wt, r, 3, name)
    crit = f'$C${B0}:$C${B1},$C{r},$H${B0}:$H${B1},"Yes"'
    put(wt, r, 4, f'=SUMIFS($E${B0}:$E${B1},{crit})', NUM0)
    put(wt, r, 5, f'=SUMPRODUCT(($C${B0}:$C${B1}=$C{r})*($H${B0}:$H${B1}="Yes")*$E${B0}:$E${B1}*$G${B0}:$G${B1})/D{r}', NUM2)
    put(wt, r, 6, f'=_xlfn.MINIFS($G${B0}:$G${B1},{crit})', NUM2)
    put(wt, r, 7, f'=_xlfn.MAXIFS($G${B0}:$G${B1},{crit})', NUM2)
put(wt, B0 - 2, 2, 'Bidder-level winning bids', bold=True)
header(wt, B0 - 1, ['Award month', 'Tender', 'Winning bidder', 'MW', 'Hours', 'Tariff (Rs. lakh/MW/month)', 'In Exhibit 4', 'Data check'])
for k, b in enumerate(bids):
    r = B0 + k
    put(wt, r, 2, b[0], DATE); put(wt, r, 3, b[1]); put(wt, r, 4, b[2]); put(wt, r, 5, b[3], NUM0)
    put(wt, r, 6, b[4], '0.0'); put(wt, r, 7, b[5], NUM2); put(wt, r, 8, b[6]); put(wt, r, 9, b[7])
    if b[7]: wt.cell(r, 9).font = font(color='C00000')
wt.freeze_panes = 'B5'
finish(wt, B1)

wb.save(out)
print(len(proj), 'projects;', len(rows), 'award rows;', len(tenders), 'Ex.4 tenders;', len(bids), 'bids')
