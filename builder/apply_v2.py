"""Build India_Power_Sector_DataBase_v2.xlsx and India_Day-Wise_Peak_Demand_v2.xlsx (Section 1 – demand).
XML-level edits only: charts, external links, comments and all other sheets are left byte-identical."""
import sys, datetime, openpyxl
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch')
from xlsxpatch import Book
from openpyxl.formula.translate import Translator
from openpyxl.utils import get_column_letter as gl, column_index_from_string as ci

SRC = '/tmp/claude-0/s/825975579187/scratchpad/db/India_Power_Sector_DataBase.xlsx'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/user/Power/India_Power_Sector_DataBase_v2.xlsx'
LOG = []   # (sheet, cells, change, reason)

b = Book(SRC)
NAVY = '336699'
# house format of the original database: Arial 9, red notes in rows 1-2, FY header bold in row 3 from column E,
# block title bold with a thin bottom border in column B, numbers #,##0_);(#,##0), values in black
S = dict(title=b.style(color='FF0000'), hdr=b.style(bold=True, halign='right'), blk=b.style(bold=True, bottom=True),
         txt=b.style(), bold=b.style(bold=True), note=b.style(color='FF0000'),
         in0=b.style(fmt='#,##0_);(#,##0)'), in1=b.style(fmt='#,##0.0_);(#,##0.0)'), inp=b.style(fmt='0%'),
         est0=b.style(fmt='#,##0_);(#,##0)', fill='FFF2CC'), est1=b.style(fmt='#,##0.0_);(#,##0.0)', fill='FFF2CC'),
         f0=b.style(fmt='#,##0_);(#,##0)'), f1=b.style(fmt='#,##0.0_);(#,##0.0)'), fp=b.style(fmt='0.0%'), fb0=b.style(bold=True, fmt='#,##0_);(#,##0)'), fbp=b.style(bold=True, fmt='0.0%'))
S['blkline'] = b.style(bottom=True)

# =====================================================================================
# 1. Supply Demand: repoint the YTD columns (AH/AI) to 8MFY26 vs 8MFY27
# =====================================================================================
sd = 'Supply Demand'
st3 = b.get_cell(sd, 'AH3').get('s')
b.set_cell(sd, 'AH2', string='8MFY26 (Apr–Nov 25)', style=st3); b.set_cell(sd, 'AI2', string='8MFY27 (Apr–Nov 26)', style=st3)
for r in (5, 6):
    b.set_cell(sd, f'AH{r}', formula=f'=MAX(GK{r}:GR{r})'); b.set_cell(sd, f'AI{r}', formula=f'=MAX(GW{r}:HD{r})')
for r in (9, 10):
    b.set_cell(sd, f'AH{r}', formula=f'=SUM(GK{r}:GR{r})'); b.set_cell(sd, f'AI{r}', formula=f'=SUM(GW{r}:HD{r})')
LOG.append((sd, 'AH2:AI10', 'YTD columns now compare 8MFY26 (Apr–Nov 25, GK:GR) vs 8MFY27 (Apr–Nov 26, GW:HD); labels added in row 2',
            'Old formulas compared Apr–Aug FY20 (DQ:DU) with Apr–Aug FY21 (EC:EG) for peak, and with 10 months EO:EX for energy – inconsistent and stale'))

# =====================================================================================
# 2. Data sheet: extend Sep-26 .. Nov-26 (DW:DY) by copying the DV formula pattern
# =====================================================================================
wbv = openpyxl.load_workbook(SRC, read_only=True)
wsD = wbv['Data']
dv = {r: row[0] for r, row in enumerate(wsD.iter_rows(min_row=1, max_row=wsD.max_row, min_col=126, max_col=126, values_only=True), start=1)}
n_f = 0
for r, f in dv.items():
    if isinstance(f, str) and f.startswith('='):
        sty = b.get_cell('Data', f'DV{r}').get('s')
        for k, col in enumerate(('DW', 'DX', 'DY'), start=1):
            b.set_cell('Data', f'{col}{r}', formula=Translator(f, origin=f'DV{r}').translate_formula(f'{col}{r}'), style=sty)
        n_f += 1
dim = b.sheet('Data').find('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}dimension')
if dim is not None: dim.set('ref', dim.get('ref').split(':')[0] + ':DY' + ''.join(ch for ch in dim.get('ref').split(':')[1] if ch.isdigit()))
LOG.append(('Data', 'DW1:DY58', f'Extended 3 months (Sep–Nov 26): {n_f} formulas per column copied from DV with references shifted',
            'Summary sheet stopped at Aug-26 while source sheets run to Nov-26'))

# Nov-26 renewables CUF (rows 21-22) needs Nov-26 RE capacity, which the Renewables sheet does not have yet (stops Oct-26)
for r in (21, 22):
    c = b.get_cell('Data', f'DY{r}')
    if c is not None: c.getparent().remove(c)
LOG.append(('Data', 'DY21:DY22', 'Left blank for Nov-26', 'Renewables capacity in the Renewables sheet stops at Oct-26 – fill when updated'))
# drop stale cached values of cells that depend on the edited YTD formulas (Excel recalculates on open)
NSM = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
for col in ('AH', 'AI'):
    for r in (7, 8, 11, 12, 14, 15):
        c = b.get_cell(sd, f'{col}{r}')
        if c is not None:
            for v in c.findall(NSM + 'v'): c.remove(v)

# =====================================================================================
# 3. Qtrly: regenerate 1QFY25 and extend to 2QFY27 (consistent formulas)
# =====================================================================================
q = 'Qtrly'
sh_h, sh_4, sh_5 = (b.get_cell(q, f'W{r}').get('s') for r in (3, 4, 5))
for n in range(20, 30):                       # n=0 -> 1QFY20 in column D
    col = gl(4 + n); c1, c3 = gl(121 + 3 * n), gl(123 + 3 * n)
    fy, qq = 20 + n // 4, n % 4 + 1
    b.set_cell(q, f'{col}3', string=f'{qq}QFY{fy}', style=sh_h)
    b.set_cell(q, f'{col}4', formula=f"=MAX('Supply Demand'!{c1}5:{c3}5)", style=sh_4)
    b.set_cell(q, f'{col}6', formula=f"=SUM('Supply Demand'!{c1}9:{c3}9)", style=sh_4)
    lag = gl(4 + n - 16)
    b.set_cell(q, f'{col}5', formula=f'=({col}4/{lag}4)^(1/4)-1', style=sh_5)
    b.set_cell(q, f'{col}7', formula=f'=({col}6/{lag}6)^(1/4)-1', style=sh_5)
LOG.append((q, 'X3:AG7', 'Rebuilt 1QFY25 and added 2QFY25–2QFY27 (quarterly peak = MAX of 3 months, energy = SUM; 4-year CAGR vs same quarter 4 years earlier)',
            "1QFY25 peak formula covered Apr-24 to May-25 (14 months, FY:GL) and its CAGR used a 5-year lag; 1QFY25 energy was blank; sheet stopped at 1QFY25"))

# =====================================================================================
# 4. New Section-1 data sheets (values, sources, estimate flags)
# =====================================================================================
def col_of(j):
    return 'B' if j == 0 else gl(4 + j)          # label in B, values from E (as in the original sheets)

def table(sheet, r0, title, header, rows, styles, notes=(), widths=None):
    """Header row r0 (bold, values from column E), block title r0+1 (bold, underlined B..last), data from r0+2."""
    ncol = max(len(header), max(len(x) for x in rows))
    for j, h in enumerate(header):
        if j: b.set_cell(sheet, f'{col_of(j)}{r0}', string=h, style=S['hdr'])
    b.set_cell(sheet, f'B{r0+1}', string=title, style=S['blk'])
    for c in range(3, 4 + ncol): b.set_cell(sheet, f'{gl(c)}{r0+1}', style=S['blkline'])
    for i, row in enumerate(rows):
        r = r0 + 2 + i
        for j, v in enumerate(row):
            if v is None: continue
            ref = f'{col_of(j)}{r}'; st = styles[i][j] if isinstance(styles[i], (list, tuple)) else styles[i]
            if isinstance(v, str) and v.startswith('='):
                b.set_cell(sheet, ref, formula=Translator(v, origin=f'{gl(1+j)}{r}').translate_formula(ref), style=st)
            elif isinstance(v, str): b.set_cell(sheet, ref, string=v, style=S['txt'] if j == 0 else st)
            else: b.set_cell(sheet, ref, value=v, style=st)
    r = r0 + 2 + len(rows)
    for k, t in enumerate(notes): b.set_cell(sheet, f'B{r+k}', string=t, style=S['note'])
    return r + len(notes) + 1

def sheet(name, label_w=40, text_cols=(), freeze='E5'):
    w = {'B': label_w}
    for c in text_cols: w[c] = 70
    return b.add_sheet(name, widths=w, freeze=freeze)

# ---- 4a. Consumption by category
sh = sheet('S1_Consumption_Mix', 40)
b.set_cell(sh, 'B1', string='Electricity consumption by category – India (utilities + non-utilities/captive), bn units', style=S['title'])
b.set_cell(sh, 'B2', string='FY18–FY24: CEA General Review (Table 9.1 / 9.3A) via C&I Database (Captive sheet rows 186–192). FY25: CEA provisional via BEE (May-26). FY25E/FY26E: C&I Database in-sheet estimates (shaded).', style=S['note'])
yrs = ['FY18', 'FY19', 'FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25 CEA prov.', 'FY25E (C&I DB)', 'FY26E (C&I DB)']
ci_db = {'Domestic': [273545, 288243, 308745, 330809, 339780, 353156, 369060, 388160, 391511],
         'Commercial': [93755, 98228, 106047, 86950, 97121, 117231, 128623, 135280, 136448],
         'Industrial (incl. captive)': [468613, 519196, 532820, 508776, 556481, 593895, 640626, 669200, 686907],
         'Traction': [17433, 18837, 19148, 14668, 21935, 30028, 33918, 35673, 35981],
         'Agriculture': [199247, 213409, 211295, 221303, 228451, 243852, 275485, 289743, 292244]}
tot_db = [1123427, 1209971, 1248086, 1230207, 1316764, 1440312, 1540587, 1615738, 1641616]
prov = {'Domestic': 409000, 'Commercial': '=0.08*I11', 'Industrial (incl. captive)': '=0.42*I11', 'Traction': '=0.02*I11', 'Agriculture': '=0.17*I11'}
rows, sty = [], []
for k, v in ci_db.items():
    rows.append([k] + [x / 1000 for x in v[:7]] + [prov[k] if isinstance(prov[k], str) else prov[k] / 1000] + [x / 1000 for x in v[7:]])
    sty.append([S['txt']] + [S['in1']] * 7 + [S['f1'] if isinstance(prov[k], str) else S['in1']] + [S['est1']] * 2)
rows.append(['Others (lighting, water works, misc.)'] + [f'={gl(c)}11-SUM({gl(c)}5:{gl(c)}9)' for c in range(2, 12)])
sty.append([S['txt']] + [S['f1']] * 10)
rows.append(['Total consumption'] + [x / 1000 for x in tot_db[:7]] + [1623.0] + [x / 1000 for x in tot_db[7:]])
sty.append([S['bold']] + [S['in1']] * 8 + [S['est1']] * 2)
r = table(sh, 3, 'Consumption by category (bn units)', ['Category'] + yrs, rows, sty)
shares = [[k] + [f'={gl(c)}{5+i}/{gl(c)}$11' for c in range(2, 12)] for i, k in enumerate(list(ci_db) + ['Others'])]
r = table(sh, r, 'Share of total', ['Category'] + yrs, shares, [[S['txt']] + [S['fp']] * 10] * len(shares))
incr = [[k, f'=H{5+i}-C{5+i}', f'=(H{5+i}-C{5+i})/(H$11-C$11)'] for i, k in enumerate(list(ci_db) + ['Others'])] + [['Total', '=H11-C11', '=1']]
r = table(sh, r, 'Increase FY19 → FY24 (latest CEA actual)', ['Category', 'Increase (bn units)', 'Share of increase'], incr, [[S['txt'], S['f1'], S['fp']]] * len(incr),
          notes=['FY25 CEA provisional: total 1,623 TWh and domestic 409 TWh are as published; other categories = published rounded shares (industry 42%, agriculture 17%, commercial 8%, railways 2%) x total, so ±1pp.',
                 'Note: the C&I DB FY25E (1,616 total, 388 domestic) understated FY25 – actual domestic grew ~11% vs FY24 (369 → 409). FY26E is still an estimate; replace when CEA publishes.'])
LOG.append((sh, 'new sheet', 'Consumption by category FY18–FY26 + shares + FY19→24 increase', 'Previously only in the C&I Database / CleanMax deck; FY25 provisional actual added'))

# ---- 4b. Industrial consumption by source (captive)
sh = sheet('S1_Industrial_Captive', 40)
b.set_cell(sh, 'B1', string='Industrial electricity consumption by source – India, bn units', style=S['title'])
b.set_cell(sh, 'B2', string='Source: CEA General Review via C&I Database (Captive sheet); as used in Avendus Spark CleanMax initiation (Sep-26). FY25E–FY26E estimates (shaded).', style=S['note'])
iy = ['FY19', 'FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25E', 'FY26E']
ind = {'Grid – industry without captive plants': [264, 256, 229, 280, 283, 321, 340, 335], 'Grid imports by captive users': [83, 81, 91, 101, 135, 129, 133, 142],
       'Captive self-generation': [172, 196, 189, 175, 176, 190, 196, 209]}
rows = [[k] + v for k, v in ind.items()] + [['Total industrial consumption'] + [f'=SUM({gl(c)}5:{gl(c)}7)' for c in range(2, 10)],
        ['Self-generation share of industrial use'] + [f'={gl(c)}7/{gl(c)}8' for c in range(2, 10)],
        ['Grid share of captive users\' consumption'] + [f'={gl(c)}6/({gl(c)}6+{gl(c)}7)' for c in range(2, 10)]]
sty = [[S['txt']] + [S['in0']] * 6 + [S['est0']] * 2] * 3 + [[S['bold']] + [S['fb0']] * 8, [S['txt']] + [S['fp']] * 8, [S['txt']] + [S['fp']] * 8]
table(sh, 3, 'Industrial consumption by source (bn units)', ['Source'] + iy, rows, sty)
LOG.append((sh, 'new sheet', 'Grid vs captive industrial consumption FY19–FY26E', 'Used on the Industry driver slide'))

# ---- 4c. IIP
sh = sheet('S1_IIP', 30)
b.set_cell(sh, 'B1', string='Index of Industrial Production (general index, base 2011-12 = 100, rebased FY12 = 100)', style=S['title'])
b.set_cell(sh, 'B2', string='Source: MoSPI / PIB (compounded from published YoY growth) as used in Avendus Spark India Power Sector Outlook (Jul-26). MoSPI has since released a 2022-23 base series.', style=S['note'])
iipy = [f'FY{y}' for y in range(12, 27)]
iipv = [100.0, 101.0, 100.9, 103.7, 107.2, 112.1, 117.1, 121.5, 120.5, 110.4, 123.0, 129.4, 136.9, 142.4, 148.2]
rows = [['IIP index (FY12=100)'] + iipv, ['YoY growth'] + [None] + [f'={gl(c)}5/{gl(c-1)}5-1' for c in range(3, 17)]]
table(sh, 3, 'IIP', ['Item'] + iipy, rows, [[S['txt']] + [S['in1']] * 15, [S['txt']] + [S['fp']] * 15],
      notes=['Average growth FY23–FY26 vs pre-Covid FY13–FY20: see Section 1 Industry slide (4.8% vs 2.4%).'])
LOG.append((sh, 'new sheet', 'IIP FY12–FY26', 'Industry driver; add FY27 monthly when compiled'))

# ---- 4d. AC volumes
sh = sheet('S1_AC_Volumes', 32)
b.set_cell(sh, 'B1', string='Room air-conditioner (RAC) sales volume – India, mn units', style=S['title'])
b.set_cell(sh, 'B2', string='Source: Industry, Avendus Spark Research (consumer durables team; user-supplied). FY11 is an estimate (shaded).', style=S['note'])
acy = [f'FY{y}' for y in range(11, 27)]
acv = [3.1, 3.2, 3.4, 4.0, 4.4, 5.0, 5.5, 6.2, 6.5, 7.0, 5.2, 6.4, 8.4, 9.5, 12.8, 11.3]
rows = [['RAC sales (mn units)'] + acv, ['YoY growth'] + [None] + [f'={gl(c)}5/{gl(c-1)}5-1' for c in range(3, 18)],
        ['AC stock in use (10-yr life, mn)'] + [None] * 9 + [f'=SUM({gl(c-9)}5:{gl(c)}5)' for c in range(11, 18)]]
table(sh, 3, 'RAC volumes', ['Item'] + acy, rows, [[S['txt'], S['est1']] + [S['in1']] * 15, [S['txt']] + [S['fp']] * 16, [S['txt']] + [S['f1']] * 16])
table(sh, 9, 'AC penetration (% of households)', ['Country', 'Penetration'], [['USA', 0.90], ['China', 0.80], ['India', 0.10]], [[S['txt'], S['inp']]] * 3,
      notes=['Source: News articles, Avendus Spark Research.'])
LOG.append((sh, 'new sheet', 'RAC volumes FY11–FY26, YoY, AC stock; penetration', 'Cooling driver'))

# ---- 4e. Rainfall & reservoirs
sh = sheet('S1_Rainfall_Reservoir', 24, freeze='C4')
b.set_cell(sh, 'B1', string='2026 south-west monsoon: rainfall deviation by state, and reservoir levels (Dec-26)', style=S['title'])
b.set_cell(sh, 'B2', string='Source: IMD, Central Water Commission, as published in Avendus Spark Strategy "Keeping the Faith" (Dec-26). State values read from map labels – verify against IMD.', style=S['note'])
rain = [('Punjab', -40), ('Himachal Pradesh', -10), ('Uttarakhand', 9), ('Haryana', -23), ('Delhi', 4), ('Uttar Pradesh', 8), ('Rajasthan', -22), ('Sikkim', 9),
        ('Arunachal Pradesh', -44), ('Bihar', -32), ('Assam', -28), ('Nagaland', 6), ('Meghalaya', -60), ('Manipur', -46), ('Madhya Pradesh', -4), ('Jharkhand', -4),
        ('Tripura', -16), ('West Bengal', 1), ('Gujarat', -10), ('Mizoram', -19), ('Chhattisgarh', 5), ('Odisha', 29), ('Maharashtra', -19), ('Telangana', -18),
        ('Goa', -34), ('Karnataka', -30), ('Andhra Pradesh', -25), ('Puducherry', -40), ('Tamil Nadu', -20), ('Kerala', -28)]
r = table(sh, 3, 'Rainfall deviation from LPA, last 6 months to Dec-26', ['State', 'Deviation'], [[s, v / 100] for s, v in rain], [[S['txt'], S['inp']]] * len(rain))
res = [('All India', 87, 75, 59), ('South', 84, 71, 36), ('West', 95, 80, 66), ('North', 83, 68, 49), ('Central', 88, 78, 76), ('East', 79, 74, 74),
       ('Tamil Nadu', 92, 73, 37), ('Karnataka', 80, 70, 41), ('Andhra Pradesh', 89, 65, 25), ('Telangana', 87, 78, 29), ('Kerala', 80, 75, 64), ('Maharashtra', 95, 85, 65)]
rr0 = r + 2
table(sh, r, 'Reservoir storage (% of live capacity)', ['Region / state', 'Dec-25', '10-yr normal', 'Dec-26', 'Dec-26 as % of normal'],
      [[n, a / 100, b_ / 100, c / 100, f'=D{rr0+i}/C{rr0+i}'] for i, (n, a, b_, c) in enumerate(res)], [[S['txt'], S['inp'], S['inp'], S['inp'], S['fp']]] * len(res),
      notes=['Column order inferred from the source table: Dec-26 / 10-yr normal reproduces the published "% of normal" (e.g. South 36/71 = 51%).'])
LOG.append((sh, 'new sheet', 'State rainfall deviation 2026; reservoir levels Dec-25/Dec-26', 'Weather driver; verify against IMD/CWC'))

# ---- 4f. Data centres
sh = sheet('S1_Data_Centres', 30, freeze='C4')
b.set_cell(sh, 'B1', string='Data centres – India operational IT capacity, pipeline, city and player split', style=S['title'])
tl = [('2020', 375, 'PIB (Aug-26 release: ~375MW in 2020)'), ('End-2024', '=B7-161', 'C&W H1-25: 1,280MW less 161MW added in H1-25'),
      ('H1 2025', 1280, 'Cushman & Wakefield India DC Update H1 2025'), ('End-2025', '=B9-178', 'C&W H1-26: 1,789MW less 178MW added in H1-26'),
      ('H1 2026', 1789, 'Cushman & Wakefield India DC H1 2026 Update (23-Sep-26)'), ('2030 if pipeline built', '=B9+3860', 'C&W: 509MW under construction + 3,351MW planned')]
r = table(sh, 3, 'Operational IT capacity (MW)', ['Point in time', 'MW', 'Source'], [[a, v, s] for a, v, s in tl],
          [[S['txt'], S['f0'] if isinstance(v, str) else S['in0'], S['note']] for _, v, _ in tl], notes=['CY2025 additions (same source) = End-2025 – End-2024 = 492MW.'])
cities = [('Mumbai', 890, 1726), ('Chennai', 214, 368), ('Delhi NCR', 183, 387), ('Bengaluru', 162, 100), ('Hyderabad', 151, 710), ('Pune', 133, 258), ('Kolkata', 22, 84)]
r = table(sh, r, 'City-wise, C&W H1 2026 (MW)', ['City', 'Operational', 'Upcoming'], [list(x) for x in cities], [[S['txt'], S['in0'], S['in0']]] * len(cities),
          notes=['City totals (1,755 / 3,633MW) differ from C&W headline totals (1,789 / 3,860MW); source does not explain the gap.'])
players = [('STT Global Data Centres India', 224, 326, 550), ('NTT Global Data Centers', 299, 101, 400), ('CtrlS', 156, 805, 961), ('Nxtra by Airtel', 109, 291, 400),
           ('Sify Technologies', 141, 259, 400), ('Amazon Web Services', 112, 388, 500), ('Yotta', 47, 438, 485), ('AdaniConneX', 57, 336, 393),
           ('Princeton Digital Group', 12, 168, 180), ('Techno Digital', 10, 204, 214), ('L&T Cloudfiniti', 15, 186, 200), ('Iron Mountain', 28, 172, 200),
           ('Anant Raj Cloud', 13, 344, 357), ('Reliance Communications', 25, 160, 185), ('Digital Connexion', 12, 988, 1000), ('Lumina', 13, 587, 600), ('Others', 181, 794, 975)]
table(sh, r, 'Player-wise, 2025 (user-supplied; not updated – 2026 operator figures from public sources conflict)', ['Player', 'Operational 2025', 'Upcoming', 'Planned'],
      [list(p) for p in players], [[S['txt'], S['in0'], S['in0'], S['in0']]] * len(players))
LOG.append((sh, 'new sheet', 'DC capacity timeline (same-source C&W), city split, pipeline, player table 2025', 'Emerging loads'))

# ---- 4g. EV sales
sh = sheet('S1_EV_Sales', 28, text_cols=('L',))
b.set_cell(sh, 'B1', string='Electric vehicle sales by segment – India, units', style=S['title'])
evy = ['FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26']
ev = {'e2W': [26837, 44826, 252776, 728214, 948408, 1136674, 1381841], 'e3W (e-rickshaw + L5)': [90000, 88000, 177000, 401000, 633000, 698000, 830818],
      'e4W (passenger)': [1044, 4804, 17674, 40425, 80465, 96330, 180780], 'e-CV (goods 4W+)': [500, 800, 1500, 3000, 6000, 8850, 19648],
      'e-bus': [600, 500, 1200, 1900, 3600, 3475, 5039]}
own = ('e2W', 'e4W (passenger)')
rows = [[k] + v + ['Avendus Spark auto data (retail)' if k in own else 'FY26: Autocar Pro / IESA / EVStory; FY25 back-calculated from FY26 growth; FY20–24 approximate'] for k, v in ev.items()]
sty = [[S['txt']] + [S['in0']] * 7 + [S['note']] if k in own else [S['txt']] + [S['est0']] * 5 + [S['in0']] * 2 + [S['note']] for k in ev]
rows.append(['Total EVs'] + [f'=SUM({gl(c)}5:{gl(c)}9)' for c in range(2, 9)] + [''])
sty.append([S['bold']] + [S['fb0']] * 7 + [S['note']])
table(sh, 3, 'EV sales (units)', ['Segment'] + evy + ['Source'], rows, sty, notes=['Shaded = approximate; replace with Vahan actuals.'])
LOG.append((sh, 'new sheet', 'EV sales by segment FY20–FY26', 'Emerging loads. e2W and e4W: Avendus Spark auto data; e3W, e-CV, e-bus FY20–24 approximate'))

# ---- 4h. Green H2
sh = sheet('S1_Green_H2', 44, text_cols=('G',), freeze='C4')
b.set_cell(sh, 'B1', string='Green hydrogen – capacity commissioned and awarded', style=S['title'])
table(sh, 3, 'Green H2', ['Item', 'Value', 'Unit', 'Source'],
      [['Commissioned production capacity (Feb-26)', 8000, 't H2/yr', 'MNRE / NGHM progress, as reported (Energetica India, Mar-26)'],
       ['Awarded production capacity (SIGHT Comp-II)', 862000, 't H2/yr', 'SECI SIGHT awards to 19 companies, as reported'],
       ['Electrolyser manufacturing awarded', 3000, 'MW/yr', 'SIGHT Comp-I, 15 companies, as reported'],
       ['Target (National Green Hydrogen Mission)', 5000000, 't H2/yr by 2030', 'MNRE']],
      [[S['txt'], S['in0'], S['txt'], S['note']]] * 4)
LOG.append((sh, 'new sheet', 'Green H2 commissioned/awarded', 'Emerging loads'))

# =====================================================================================
# 5. Change log sheet
# =====================================================================================
sh = b.add_sheet('S1_Change_Log', widths={'B': 24, 'C': 16, 'D': 90, 'E': 90}, freeze='B5')
b.set_cell(sh, 'B1', string=f'v2 change log – Section 1 (Demand) – {datetime.date(2026,12,18):%d-%b-%Y}', style=S['title'])
b.set_cell(sh, 'B2', string='All other sheets, charts (69), external links and comments are unchanged from v1. Workbook recalculates fully on open.', style=S['note'])
for j, h in enumerate(['Sheet', 'Cells', 'Change', 'Why']): b.set_cell(sh, f'{gl(2+j)}4', string=h, style=S['blk'])
for i, (a, c_, d, e) in enumerate(LOG):
    for j, v in enumerate((a, c_, d, e)): b.set_cell(sh, f'{gl(2+j)}{5+i}', string=v, style=S['txt'])
b.save(OUT)
print('saved', OUT, len(LOG), 'log entries')
