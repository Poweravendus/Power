"""India_RE_Model.xlsx – 'RE Model' sheet in the demand-supply model's style (grey background theme0 tint -0.05, Arial 9, bold year
header with thin rule, growth in red, estimate columns light green theme9 tint 0.8), built the old 'Renewables' way: awards by FY
(linked to Renewable_All_Bids_Master.xlsx 'Charts' rows 4-6), oversizing, one build row per award year spread over years +2..+4, sum =
utility additions. Writes builder/re_model/feed_rows.json with the rows the demand-supply model reads."""
import json, datetime as dt, openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.styles.colors import Color
from openpyxl.utils import get_column_letter as L
from openpyxl.workbook.external_link.external import (ExternalLink, ExternalBook, ExternalSheetNames, ExternalSheetDataSet,
                                                      ExternalSheetData, ExternalRow, ExternalCell)
from openpyxl.packaging.relationship import Relationship
from openpyxl.workbook.properties import CalcProperties
OUT = '/home/user/Power/final/India_RE_Model.xlsx'; BM = '/home/user/Power/final/Renewable_All_Bids_Master.xlsx'
YRS = list(range(19, 35)); C = {y: L(4 + i) for i, y in enumerate(YRS)}          # FY19 = D ... FY34 = S
BMC = {y: L(11 + i) for i, y in enumerate(range(19, 27))}                       # Bids Master Charts: FY19 = K ... FY26 = R, YTDFY27 = S
NUM = '#,##0_);(#,##0)'
GREY = PatternFill('solid', fgColor=Color(theme=0, tint=-0.0499893185216834))
EST = PatternFill('solid', fgColor=Color(theme=9, tint=0.7999816888943144))
F = lambda **k: Font(name='Arial', size=9, **k)
thin = Side(style='thin')

wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'RE Model'
DB = '/home/user/Power/final/India_Power_Sector_DataBase.xlsx'; CI = '/home/user/Power/final/CI_Database.xlsx'
def add_link(path, target, sheet, addrs):
    src = openpyxl.load_workbook(path, data_only=True, read_only=True)[sheet]
    rows = {}
    for a in addrs:
        import re as _re
        rr = int(_re.sub(r'[A-Z]', '', a)); v = src[a].value
        if v is not None: rows.setdefault(rr, []).append(ExternalCell(r=a, v=str(v)))
    lk = ExternalLink(externalBook=ExternalBook(sheetNames=ExternalSheetNames(sheetName=[sheet]),
          sheetDataSet=ExternalSheetDataSet(sheetData=[ExternalSheetData(sheetId=0, row=[ExternalRow(r=r, cell=v) for r, v in sorted(rows.items())])]), id='rId1'))
    lk.file_link = Relationship(type='externalLinkPath', Target=target, TargetMode='External')
    wb._external_links.append(lk); return f"'[{len(wb._external_links)}]{sheet}'!"
EXT = add_link(BM, 'Renewable_All_Bids_Master.xlsx', 'Charts', [f'{c}{r}' for r in (4, 5, 6) for c in list(BMC.values()) + ['S']])
CIC = dict(zip(range(27, 31), ('AD', 'AE', 'AF', 'AG')))
XCI = add_link(CI, 'CI_Database.xlsx', 'Captive', [f'{c}{r}' for r in (46, 47) for c in CIC.values()])
DBC = {23: 'Z', 24: 'AA', 25: 'AB', 26: 'AC'}
XDB = add_link(DB, 'India_Power_Sector_DataBase.xlsx', 'Renewables', [f'{c}{r}' for r in (54, 55, 56, 57) for c in DBC.values()] + ['AC58', 'AC6'] + [f'{c}111' for c in ('AA', 'AB', 'AC')])
LAST = 20
for r in range(1, 140):
    for c in range(1, LAST + 1):
        x = ws.cell(r, c); x.fill = GREY; x.font = F(); x.number_format = NUM

R = [2]
def nxt(k=1): R[0] += k; return R[0]
def title(text):
    r = nxt(2); c = ws.cell(r, 2, text); c.font = F(bold=True)
    for y in YRS:
        h = ws[f'{C[y]}{r}']; h.value = f'FY{y}' + ('E' if y >= 27 else ''); h.font = F(bold=True); h.alignment = Alignment(horizontal='right'); h.border = Border(bottom=thin)
    ws.cell(r, 3).border = Border(bottom=thin); ws.cell(r, 2).border = Border(bottom=thin)
    return r
def line(text, vals, bold=False, inp=False, fmt=NUM, red=False):
    r = nxt(); ws.cell(r, 2, text).font = F(bold=bold, color='FF0000' if red else None)
    for y, v in vals.items():
        if v is None: continue
        x = ws[f'{C[y]}{r}']; x.value = v; x.number_format = fmt
        blue = inp and not (isinstance(v, str) and v.startswith('=') and '[1]' not in v)
        x.font = F(bold=bold, color='FF0000' if red else ('0000FF' if blue else None))
        if y >= 27: x.fill = EST
    return r
def blank(): nxt()
def lag(y, k, r): return f'{C[y-k]}{r}' if (y - k) in C else '0'

ws['B2'] = 'India - Renewable Energy (Solar and Wind) - Capacity Additions Model, MW'; ws['B2'].font = F(bold=True)
ws['B3'] = 'Source: Renewable_All_Bids_Master.xlsx (won bids by FY of LoA), CI_Database.xlsx (captive), India_Power_Sector_DataBase.xlsx (MNRE history), CEA, Rajya Sabha USQ 264 (22-Dec-26), Avendus Spark Research'; ws['B3'].font = F(italic=True)
ws['B4'] = 'Assumptions'; ws['B4'].font = F(bold=True)
A = {}
for k, (t, v, fmt) in enumerate([('Oversizing factor – complex awards as solar', 1.5, '0.0"x"'), ('Wind share of complex awards', 0.3, '0.0"x"'),
                                  ('Awarded since Apr-23 without signed PSA, MW', 33146, NUM), ('Share of it never built', 0.65, '0%'),
                                  ('Build in year 2 after award', 1 / 3, '0%'), ('Build in year 3 after award', 1 / 3, '0%'), ('Build in year 4 after award', None, '0%')], 5):
    ws.cell(k, 2, t); x = ws.cell(k, 3, v if v is not None else '=1-C9-C10'); x.number_format = fmt; x.font = F(color='0000FF' if v is not None else None); A[t] = f'$C${k}'
ws.cell(12, 2, 'Haircut on FY24–FY26 awards'); ws.cell(12, 3).number_format = '0.0%'
R[0] = 12
OV, WS_, UNS, LOST, B2, B3_, B4_ = (A[k] for k in A)

# ---------------- SOLAR ----------------
title('Solar Awarded, MW')
r_sa = line('Solar', {**{y: f'={EXT}{BMC[y]}4*1000' for y in range(19, 27)}, 27: f'={EXT}S4*1000*12/8', **{y: f'={C[y-1]}{{r}}' for y in range(28, 35)}}, inp=True)
for y in range(28, 35): ws[f'{C[y]}{r_sa}'] = f'={C[y-1]}{r_sa}'
r_ha = line('Hybrid / complex (hybrid, FDRE, RTC, RE + storage)', {**{y: f'={EXT}{BMC[y]}6*1000' for y in range(19, 27)}, 27: f'={EXT}S6*1000*12/8'}, inp=True)
for y in range(28, 35): ws[f'{C[y]}{r_ha}'] = f'={C[y-1]}{r_ha}'; ws[f'{C[y]}{r_ha}'].fill = EST
for y in range(28, 35): ws[f'{C[y]}{r_sa}'].fill = EST
r_st = line('Total awarded', {y: f'={C[y]}{r_sa}+{C[y]}{r_ha}' for y in YRS}, bold=True)
blank()
r_s1 = line('Solar', {y: f'={C[y]}{r_sa}' for y in YRS})
r_s2 = line('Hybrid x oversizing factor', {y: f'={C[y]}{r_ha}*{OV}' for y in YRS})
r_s3 = line('Less: awards without signed PSA, not built', {y: (f'=-({C[y]}{r_s1}+{C[y]}{r_s2})*$C$12' if y in (24, 25, 26) else 0) for y in YRS})
r_se = line('Solar capacity to be built', {y: f'=SUM({C[y]}{r_s1}:{C[y]}{r_s3})' for y in YRS}, bold=True)
blank()
t = title('Utility Solar Build-out by Award Year, MW')
first = R[0] + 1
for ay in range(19, 33):
    line(f'FY{ay} awards', {y: f'={C[ay]}${r_se}*' + {2: B2, 3: B3_, 4: B4_}[y - ay] for y in range(ay + 2, min(ay + 4, 34) + 1) if y in C})
last = R[0]
r_ub = line('Utility solar built (model)', {y: f'=SUM({C[y]}{first}:{C[y]}{last})' for y in YRS if y >= 21}, bold=True)
blank()
title('Solar Annual Capacity Additions, MW')
r_rc = None
r_cig = line('C&I - Ground Mounted (C&I database, captive solar less rooftop C&I)', {})
r_ug = line('Utility - Ground Mounted', {y: f'={C[y]}{r_ub}' for y in range(27, 35)})
r_gt = line('Ground Mounted - total (incl. hybrid solar)', {**{y: f'=({XDB}{DBC[y]}54+{XDB}{DBC[y]}56)-({XDB}{DBC[y-1]}54+{XDB}{DBC[y-1]}56)' for y in (24, 25, 26)}}, inp=True)
r_rr = line('Rooftop (Suryaghar/Residential)', {27: 7000, **{y: 6500 for y in range(28, 35)}}, inp=True)
r_rc = line('Rooftop (C&I)', {27: 3000, **{y: 3000 for y in range(28, 35)}}, inp=True)
r_rt = line('Rooftop - total', {**{y: f'={XDB}{DBC[y]}55-{XDB}{DBC[y-1]}55' for y in (24, 25, 26)}, **{y: f'={C[y]}{r_rr}+{C[y]}{r_rc}' for y in range(27, 35)}}, inp=True)
r_og = line('OffGrid / KUSUM', {**{y: f'={XDB}{DBC[y]}57-{XDB}{DBC[y-1]}57' for y in (24, 25, 26)}, **{y: 3000 for y in range(27, 35)}}, inp=True)
for y in range(27, 35):
    x = ws[f'{C[y]}{r_cig}']; x.value = (f'={XCI}{CIC[y]}46-{C[y]}{r_rc}' if y in CIC else f'={C[y-1]}{r_cig}'); x.fill = EST; x.font = F(color='0000FF' if y in CIC else None)
    x = ws[f'{C[y]}{r_gt}']; x.value = f'={C[y]}{r_cig}+{C[y]}{r_ug}'; x.fill = EST
r_sol = line('Total solar additions', {y: f'={C[y]}{r_gt}+{C[y]}{r_rt}+{C[y]}{r_og}' for y in range(24, 35)}, bold=True)
line('%, yoy growth', {y: f'=IF(ISERROR({C[y]}{r_sol}/{C[y-1]}{r_sol}-1)," ",{C[y]}{r_sol}/{C[y-1]}{r_sol}-1)' for y in range(25, 35)}, fmt='0%', red=True)
r_scap = line('Solar installed capacity, year end', {26: f'={XDB}AC58'}, inp=True, bold=True)
for y in range(27, 35): ws[f'{C[y]}{r_scap}'] = f'={C[y-1]}{r_scap}+{C[y]}{r_sol}'; ws[f'{C[y]}{r_scap}'].font = F(bold=True); ws[f'{C[y]}{r_scap}'].fill = EST

# ---------------- WIND ----------------
title('Wind Awarded, MW')
r_wa = line('Wind', {**{y: f'={EXT}{BMC[y]}5*1000' for y in range(19, 27)}, 27: f'={EXT}S5*1000*12/8'}, inp=True)
for y in range(28, 35): ws[f'{C[y]}{r_wa}'] = f'={C[y-1]}{r_wa}'; ws[f'{C[y]}{r_wa}'].fill = EST
r_wh = line('Hybrid / complex', {y: f'={C[y]}{r_ha}' for y in YRS})
blank()
r_w1 = line('Wind', {y: f'={C[y]}{r_wa}' for y in YRS})
r_w2 = line('Hybrid x wind share', {y: f'={C[y]}{r_wh}*{WS_}' for y in YRS})
r_w3 = line('Less: awards without signed PSA, not built', {y: (f'=-({C[y]}{r_w1}+{C[y]}{r_w2})*$C$12' if y in (24, 25, 26) else 0) for y in YRS})
r_we = line('Wind capacity to be built', {y: f'=SUM({C[y]}{r_w1}:{C[y]}{r_w3})' for y in YRS}, bold=True)
blank()
title('Utility Wind Build-out by Award Year, MW')
first = R[0] + 1
for ay in range(19, 33):
    line(f'FY{ay} awards', {y: f'={C[ay]}${r_we}*' + {2: B2, 3: B3_, 4: B4_}[y - ay] for y in range(ay + 2, min(ay + 4, 34) + 1) if y in C})
last = R[0]
r_wb = line('Utility wind built (model)', {y: f'=SUM({C[y]}{first}:{C[y]}{last})' for y in YRS if y >= 21}, bold=True)
blank()
title('Wind Annual Capacity Additions, MW')
r_wu = line('Utility wind', {y: f'={C[y]}{r_wb}' for y in range(27, 35)})
r_wc = line('C&I wind (C&I database, captive wind)', {y: (f'={XCI}{CIC[y]}47' if y in CIC else None) for y in range(27, 35)}, inp=True)
for y in range(31, 35): ws[f'{C[y]}{r_wc}'] = f'={C[y-1]}{r_wc}'; ws[f'{C[y]}{r_wc}'].fill = EST
r_win = line('Total wind additions', {**{y: f'={XDB}{DBC[y]}111' for y in (24, 25, 26)}, **{y: f'={C[y]}{r_wu}+{C[y]}{r_wc}' for y in range(27, 35)}}, inp=True, bold=True)
line('%, yoy growth', {y: f'=IF(ISERROR({C[y]}{r_win}/{C[y-1]}{r_win}-1)," ",{C[y]}{r_win}/{C[y-1]}{r_win}-1)' for y in range(25, 35)}, fmt='0%', red=True)
r_wcap = line('Wind installed capacity, year end', {26: f'={XDB}AC6'}, inp=True, bold=True)
for y in range(27, 35): ws[f'{C[y]}{r_wcap}'] = f'={C[y-1]}{r_wcap}+{C[y]}{r_win}'; ws[f'{C[y]}{r_wcap}'].font = F(bold=True); ws[f'{C[y]}{r_wcap}'].fill = EST

ws['C12'] = f'={UNS}*{LOST}/(SUM({C[24]}{r_st}:{C[26]}{r_st})+SUM({C[24]}{r_wa}:{C[26]}{r_wa}))'
ws.column_dimensions['A'].width = 2.7; ws.column_dimensions['B'].width = 40; ws.column_dimensions['C'].width = 9.7
for y in YRS: ws.column_dimensions[C[y]].width = 9.7
ws.sheet_view.showGridLines = False; ws.freeze_panes = 'D13'

# CEA under-construction list (data for the RE pipeline page)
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
wb.calculation = CalcProperties(fullCalcOnLoad=True)
wb.save(OUT)
feed = {'util': r_ug, 'ci': r_cig, 'roof_res': r_rr, 'roof_ci': r_rc, 'kusum': r_og, 'wind': r_win, 'solar_total': r_sol,
        'util_solar_built': r_ub, 'util_wind_built': r_wb, 'cols': {f'FY{y}': C[y] for y in YRS}}
json.dump(feed, open('/home/user/Power/builder/re_model/feed_rows.json', 'w'), indent=1); print('saved', feed)
