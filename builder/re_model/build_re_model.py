"""India_RE_Model.xlsx – 'RE Model' in the demand-supply model's style. No assumption block: every factor and build share is a row of
inputs (one cell per year). Awards by category from Renewable_All_Bids_Master.xlsx: vanilla solar/wind from 'Charts' rows 4-5; complex
split by type from 'ALL Schemes-Final' (SUMPRODUCT, works with the source closed). C&I from CI_Database 'Captive'; history from
India_Power_Sector_DataBase 'Renewables'. Writes feed_rows.json (rows the demand-supply model reads)."""
import json, re, datetime as dt, openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.styles.colors import Color
from openpyxl.utils import get_column_letter as L
from openpyxl.workbook.external_link.external import (ExternalLink, ExternalBook, ExternalSheetNames, ExternalSheetDataSet,
                                                      ExternalSheetData, ExternalRow, ExternalCell)
from openpyxl.packaging.relationship import Relationship
from openpyxl.workbook.properties import CalcProperties
FIN = '/home/user/Power/final/'; OUT = FIN + 'India_RE_Model.xlsx'
YRS = list(range(19, 35)); C = {y: L(4 + i) for i, y in enumerate(YRS)}          # FY19 = D ... FY34 = S
NUM = '#,##0_);(#,##0)'; PCT = '0%'; XF = '0.00"x"'
GREY = PatternFill('solid', fgColor=Color(theme=0, tint=-0.0499893185216834))
EST = PatternFill('solid', fgColor=Color(theme=9, tint=0.7999816888943144))
F = lambda **k: Font(name='Arial', size=9, **k)
thin = Side(style='thin')
wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'RE Model'

def add_link(path, target, sheet, addrs):
    src = openpyxl.load_workbook(path, data_only=True, read_only=True)[sheet]
    want = {}
    for a in addrs: want.setdefault(int(re.sub(r'[A-Z]', '', a)), []).append(a)
    rows = []
    for r, row in enumerate(src.iter_rows(min_row=min(want), max_row=max(want)), min(want)):
        if r not in want: continue
        cells = []
        for a in want[r]:
            ci = openpyxl.utils.column_index_from_string(re.sub(r'\d', '', a)) - 1
            v = row[ci].value if ci < len(row) else None
            if v is None: continue
            cells.append(ExternalCell(r=a, v=str(v), t=None if isinstance(v, (int, float)) and not isinstance(v, bool) else 'str'))
        if cells: rows.append(ExternalRow(r=r, cell=cells))
    lk = ExternalLink(externalBook=ExternalBook(sheetNames=ExternalSheetNames(sheetName=[sheet]),
          sheetDataSet=ExternalSheetDataSet(sheetData=[ExternalSheetData(sheetId=0, row=rows)]), id='rId1'))
    lk.file_link = Relationship(type='externalLinkPath', Target=target, TargetMode='External')
    wb._external_links.append(lk); return f"'[{len(wb._external_links)}]{sheet}'!"

BMC = {y: L(11 + i) for i, y in enumerate(range(19, 27))}; BMC[27] = 'S'
X1 = add_link(FIN + 'Renewable_All_Bids_Master.xlsx', 'Renewable_All_Bids_Master.xlsx', 'Charts', [f'{c}{r}' for r in (4, 5, 6) for c in BMC.values()])
N = 1980
X2 = add_link(FIN + 'Renewable_All_Bids_Master.xlsx', 'Renewable_All_Bids_Master.xlsx', 'ALL Schemes-Final', [f'{c}{r}' for r in range(3, N + 1) for c in 'GHITY'])
CIC = dict(zip(range(27, 31), ('AD', 'AE', 'AF', 'AG')))
X3 = add_link(FIN + 'CI_Database.xlsx', 'CI_Database.xlsx', 'Captive', [f'{c}{r}' for r in (46, 47) for c in CIC.values()])
DBC = {23: 'Z', 24: 'AA', 25: 'AB', 26: 'AC'}
X4 = add_link(FIN + 'India_Power_Sector_DataBase.xlsx', 'India_Power_Sector_DataBase.xlsx', 'Renewables',
              [f'{c}{r}' for r in (54, 55, 56, 57) for c in DBC.values()] + ['AC58', 'AC6'] + [f'{c}111' for c in ('AA', 'AB', 'AC')])

for r in range(1, 170):
    for c in range(1, 21):
        x = ws.cell(r, c); x.fill = GREY; x.font = F(); x.number_format = NUM
R = [3]
def nxt(k=1): R[0] += k; return R[0]
def title(text):
    r = nxt(2); ws.cell(r, 2, text).font = F(bold=True)
    for col in (2, 3): ws.cell(r, col).border = Border(bottom=thin)
    for y in YRS:
        h = ws[f'{C[y]}{r}']; h.value = f'FY{y}' + ('E' if y >= 27 else ''); h.font = F(bold=True); h.alignment = Alignment(horizontal='right'); h.border = Border(bottom=thin)
    return r
def line(text, vals, bold=False, inp=False, fmt=NUM, red=False):
    r = nxt(); ws.cell(r, 2, text).font = F(bold=bold, color='FF0000' if red else None)
    for y, v in vals.items():
        if v is None: continue
        x = ws[f'{C[y]}{r}']; x.value = v; x.number_format = fmt
        linked = isinstance(v, str) and "'[" in v
        x.font = F(bold=bold, color='FF0000' if red else ('0000FF' if (inp and (not isinstance(v, str) or linked)) or linked else None))
        if y >= 27: x.fill = EST
    return r
def carry(r, start=28, inp=True):
    for y in range(start, 35):
        x = ws[f'{C[y]}{r}']; x.value = f'={C[y-1]}{r}'; x.fill = EST
def blank(): nxt()
def sp(ctype, fy):
    rng = lambda c: f"{X2}${c}$3:${c}${N}"
    crit = ''.join(f'--({rng("I")}="{t}"),' for t in []) 
    types = ctype if isinstance(ctype, (list, tuple)) else [ctype]
    return '+'.join(f'SUMPRODUCT(--({rng("H")}="Complex"),--({rng("I")}="{t}"),--({rng("T")}="Won"),--({rng("Y")}={2000 + fy}),{rng("G")})' for t in types)

ws['B2'] = 'India - Renewable Energy (Solar and Wind) - Capacity Additions Model, MW'; ws['B2'].font = F(bold=True)
ws['B3'] = ('Source: Renewable_All_Bids_Master.xlsx (won bids by FY of LoA), CI_Database.xlsx (captive), India_Power_Sector_DataBase.xlsx (MNRE history), '
            'company filings (installed vs contracted capacity), Rajya Sabha USQ 264 (22-Dec-26), Avendus Spark Research'); ws['B3'].font = F(italic=True)

# ---------------- AWARDS ----------------
title('Capacity Awarded (contracted), MW')
r_sol = line('Solar', {**{y: f'={X1}{BMC[y]}4*1000' for y in range(19, 27)}, 27: f'={X1}S4*1000*12/8'}, inp=True); carry(r_sol)
r_win = line('Wind', {**{y: f'={X1}{BMC[y]}5*1000' for y in range(19, 27)}, 27: f'={X1}S5*1000*12/8'}, inp=True); carry(r_win)
CAT = [('Hybrid (incl. hybrid + storage)', ['Hybrid', 'Hybrid + ESS']), ('FDRE / RTC', ['FDRE', 'RTC']), ('Solar + storage / peak supply', ['Solar + ESS', 'Peak Power Supply'])]
r_cat = []
for lab, types in CAT:
    r = line(lab, {**{y: '=' + sp(types, y) for y in range(19, 27)}, 27: f'=({sp(types, 27)})*12/8'}, inp=True); carry(r); r_cat.append(r)
r_cx = line('Complex - total', {y: f'=SUM({C[y]}{r_cat[0]}:{C[y]}{r_cat[-1]})' for y in YRS}, bold=True)
line('Check: complex total vs Bids Master Charts row 6', {**{y: f'={C[y]}{r_cx}-{X1}{BMC[y]}6*1000' for y in range(19, 27)}, 27: f'={C[27]}{r_cx}-{X1}S6*1000*12/8'})

# ---------------- SOLAR ----------------
title('Solar Capacity to be Built from Awards, MW')
SF = (0.95, 2.0, 1.3); WF = (0.3, 1.0, 0.0)
r_sf = [line(f'Solar built per MW contracted – {CAT[i][0]} (x)', {y: SF[i] for y in YRS}, inp=True, fmt=XF) for i in range(3)]
blank()
r_s1 = line('Solar awards', {y: f'={C[y]}{r_sol}' for y in YRS})
r_s2 = [line(f'  {CAT[i][0]}', {y: f'={C[y]}{r_cat[i]}*{C[y]}{r_sf[i]}' for y in YRS}) for i in range(3)]
r_s3 = line('Less: awards without a buyer, not built', {24: -4000, 25: -4000, **{y: 0 for y in YRS if y not in (24, 25)}}, inp=True)
r_se = line('Solar capacity to be built', {y: f'=SUM({C[y]}{r_s1}:{C[y]}{r_s3})' for y in YRS}, bold=True)
blank()
title('Utility Solar Build-out by Award Year, MW')
r_b = [line(f'Share of the year\'s awards built {k} years later', {y: 1 / 3 for y in YRS}, inp=True, fmt=PCT) for k in (2, 3, 4)]
first = R[0] + 1
for ay in range(19, 33):
    line(f'FY{ay} awards', {y: f'={C[ay]}${r_se}*{C[ay]}${r_b[y-ay-2]}' for y in range(ay + 2, ay + 5) if y in C})
last = R[0]
r_ub = line('Utility solar built (model)', {y: f'=SUM({C[y]}{first}:{C[y]}{last})' for y in YRS if y >= 21}, bold=True)

title('Solar Annual Capacity Additions, MW')
r_cig = line('C&I - Ground Mounted (C&I database: captive solar less rooftop C&I)', {})
r_ug = line('Utility - Ground Mounted', {y: f'={C[y]}{r_ub}' for y in range(27, 35)})
r_gt = line('Ground Mounted - total (incl. hybrid solar)', {y: f'=({X4}{DBC[y]}54+{X4}{DBC[y]}56)-({X4}{DBC[y-1]}54+{X4}{DBC[y-1]}56)' for y in (24, 25, 26)})
r_rr = line('Rooftop (Suryaghar/Residential)', {27: 7000, **{y: 6500 for y in range(28, 35)}}, inp=True)
r_rc = line('Rooftop (C&I)', {y: 3000 for y in range(27, 35)}, inp=True)
r_rt = line('Rooftop - total', {**{y: f'={X4}{DBC[y]}55-{X4}{DBC[y-1]}55' for y in (24, 25, 26)}, **{y: f'={C[y]}{r_rr}+{C[y]}{r_rc}' for y in range(27, 35)}})
r_og = line('OffGrid / KUSUM', {**{y: f'={X4}{DBC[y]}57-{X4}{DBC[y-1]}57' for y in (24, 25, 26)}, **{y: 3000 for y in range(27, 35)}}, inp=True)
for y in range(27, 35):
    x = ws[f'{C[y]}{r_cig}']; x.value = f'={X3}{CIC[y]}46-{C[y]}{r_rc}' if y in CIC else f'={C[y-1]}{r_cig}'; x.fill = EST; x.font = F(color='0000FF' if y in CIC else None)
    x = ws[f'{C[y]}{r_gt}']; x.value = f'={C[y]}{r_cig}+{C[y]}{r_ug}'; x.fill = EST
r_st = line('Total solar additions', {y: f'={C[y]}{r_gt}+{C[y]}{r_rt}+{C[y]}{r_og}' for y in range(24, 35)}, bold=True)
line('%, yoy growth', {y: f'=IF(ISERROR({C[y]}{r_st}/{C[y-1]}{r_st}-1)," ",{C[y]}{r_st}/{C[y-1]}{r_st}-1)' for y in range(25, 35)}, fmt=PCT, red=True)
r_sc = line('Solar installed capacity, year end', {26: f'={X4}AC58', **{y: None for y in range(27, 35)}}, bold=True)
for y in range(27, 35): x = ws[f'{C[y]}{r_sc}']; x.value = f'={C[y-1]}{r_sc}+{C[y]}{r_st}'; x.font = F(bold=True); x.fill = EST

# ---------------- WIND ----------------
title('Wind Capacity to be Built from Awards, MW')
r_wf = [line(f'Wind built per MW contracted – {CAT[i][0]} (x)', {y: WF[i] for y in YRS}, inp=True, fmt=XF) for i in range(3)]
blank()
r_w1 = line('Wind awards', {y: f'={C[y]}{r_win}' for y in YRS})
r_w2 = [line(f'  {CAT[i][0]}', {y: f'={C[y]}{r_cat[i]}*{C[y]}{r_wf[i]}' for y in YRS}) for i in range(3)]
r_w3 = line('Less: awards without a buyer, not built', {24: -1000, 25: -1000, **{y: 0 for y in YRS if y not in (24, 25)}}, inp=True)
r_we = line('Wind capacity to be built', {y: f'=SUM({C[y]}{r_w1}:{C[y]}{r_w3})' for y in YRS}, bold=True)
blank()
title('Utility Wind Build-out by Award Year, MW')
r_wb = [line(f'Share of the year\'s awards built {k} years later', {y: 1 / 3 for y in YRS}, inp=True, fmt=PCT) for k in (2, 3, 4)]
first = R[0] + 1
for ay in range(19, 33):
    line(f'FY{ay} awards', {y: f'={C[ay]}${r_we}*{C[ay]}${r_wb[y-ay-2]}' for y in range(ay + 2, ay + 5) if y in C})
last = R[0]
r_uw = line('Utility wind built (model)', {y: f'=SUM({C[y]}{first}:{C[y]}{last})' for y in YRS if y >= 21}, bold=True)

title('Wind Annual Capacity Additions, MW')
r_wu = line('Utility wind', {y: f'={C[y]}{r_uw}' for y in range(27, 35)})
r_wc = line('C&I wind (C&I database: captive wind)', {y: (f'={X3}{CIC[y]}47' if y in CIC else None) for y in range(27, 35)}, inp=True); carry(r_wc, 31)
r_wt = line('Total wind additions', {**{y: f'={X4}{DBC[y]}111' for y in (24, 25, 26)}, **{y: f'={C[y]}{r_wu}+{C[y]}{r_wc}' for y in range(27, 35)}}, bold=True)
line('%, yoy growth', {y: f'=IF(ISERROR({C[y]}{r_wt}/{C[y-1]}{r_wt}-1)," ",{C[y]}{r_wt}/{C[y-1]}{r_wt}-1)' for y in range(25, 35)}, fmt=PCT, red=True)
r_wcap = line('Wind installed capacity, year end', {26: f'={X4}AC6'}, bold=True)
for y in range(27, 35): x = ws[f'{C[y]}{r_wcap}']; x.value = f'={C[y-1]}{r_wcap}+{C[y]}{r_wt}'; x.font = F(bold=True); x.fill = EST
ws.column_dimensions['A'].width = 2.7; ws.column_dimensions['B'].width = 52; ws.column_dimensions['C'].width = 4
for y in YRS: ws.column_dimensions[C[y]].width = 9.7
ws.sheet_view.showGridLines = False; ws.freeze_panes = 'D5'

ppt = openpyxl.load_workbook('/tmp/claude-0/s/825975579187/scratchpad/re_chk/out/Power_Data_PPT.xlsx', data_only=True)['RE_CEA_UC']
L2 = wb.create_sheet('CEA UC List'); L2.sheet_view.showGridLines = False
for r in range(1, ppt.max_row + 2):
    for c in range(1, ppt.max_column + 2):
        x = L2.cell(r, c); x.fill = GREY; x.font = F()
        v = ppt.cell(r, c).value if c <= ppt.max_column and r <= ppt.max_row else None
        if v is not None:
            x.value = v; x.font = F(bold=(r in (1, 5)))
            x.number_format = 'dd-mmm-yy' if isinstance(v, dt.datetime) else (NUM if isinstance(v, (int, float)) else 'General')
            if r == 5: x.border = Border(bottom=thin)
L2.column_dimensions['A'].width = 2.7
for c, w in zip('BCDEFGHIJKLM', (5, 30, 30, 26, 16, 9, 11, 13, 14, 12, 12, 8)): L2.column_dimensions[c].width = w
wb.properties.creator = 'Dheeraj Kripalani'; wb.properties.lastModifiedBy = 'Dheeraj Kripalani'
wb.calculation = CalcProperties(fullCalcOnLoad=True); wb.save(OUT)
feed = {'util': r_ug, 'ci': r_cig, 'roof_res': r_rr, 'roof_ci': r_rc, 'kusum': r_og, 'wind': r_wt, 'solar_total': r_st,
        'util_solar_built': r_ub, 'util_wind_built': r_uw, 'cols': {f'FY{y}': C[y] for y in YRS}}
json.dump(feed, open('/home/user/Power/builder/re_model/feed_rows.json', 'w'), indent=1); print('saved', feed)
