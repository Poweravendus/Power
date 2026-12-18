"""Emerging loads: how much of India's FY20 -> FY26 increase in power demand came from data centres, EVs and green H2,
and how big the announced pipeline is. One horizontal sheet; drivers down, steps across."""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter as L

OUT = '/home/user/Power/New_Demand_Drivers_Model.xlsx'
F = 'Arial'
BLUE = Font(name=F, size=9, color='0000FF'); BLK = Font(name=F, size=9); BOLD = Font(name=F, size=9, bold=True)
HDR = Font(name=F, size=9, bold=True, color='FFFFFF'); TITLE = Font(name=F, size=11, bold=True); NOTE = Font(name=F, size=8, italic=True)
NAVY = PatternFill('solid', fgColor='336699'); YEL = PatternFill('solid', fgColor='FFFF00'); TOTF = PatternFill('solid', fgColor='D9E2F3')

wb = openpyxl.Workbook(); M = wb.active; M.title = 'Model'
def c(r, col, v, font=BLK, fmt=None, fill=None, wrap=False):
    x = M.cell(r, col, v); x.font = font
    if fmt: x.number_format = fmt
    if fill: x.fill = fill
    if wrap: x.alignment = Alignment(wrap_text=True, vertical='center', horizontal='center')
    return x
def isf(v): return isinstance(v, str) and v.startswith('=')

M['A1'] = "Emerging Loads – share of India's FY20 to FY26 increase in power demand, and the pipeline ahead"; M['A1'].font = TITLE
M['A2'] = 'Read across each row: level FY20 to level FY26 to change to energy per unit to added demand to share of India\'s increase to pipeline. Blue = input (yellow = key assumption), black = formula.'; M['A2'].font = NOTE

# ---------------- Assumptions (one horizontal row) ----------------
c(4, 1, 'Assumptions', BOLD)
ah = ['DC PUE (facility / IT power)', 'DC IT utilisation', 'H2 electricity (kWh/kg)', 'H2 plant utilisation', 'H2 share from grid', 'Hours / year']
av = [1.5, 0.70, 55, 0.80, 0.10, 8760]; af = ['0.00', '0%', '0', '0%', '0%', '#,##0']
for j, (h, v, f) in enumerate(zip(ah, av, af)):
    c(5, 2 + j, h, HDR, fill=NAVY, wrap=True); c(6, 2 + j, v, BLUE, f, YEL if j < 5 else None)
M.row_dimensions[5].height = 30
PUE, UTIL, KWH, H2U, H2G, HRS = '$B$6', '$C$6', '$D$6', '$E$6', '$F$6', '$G$6'

# ---------------- Main table ----------------
H = 9
heads = ['Driver', 'Level FY20', 'Level FY26', 'Change FY20–FY26', 'Unit', 'Energy per unit (bn units / yr)', 'Added demand FY20–FY26 (bn units)',
         "Share of India's FY20–FY26 increase", 'Announced pipeline (if built)', 'Pipeline demand (bn units / yr)', 'Pipeline vs FY20–FY26 addition', 'Source / basis']
for j, h in enumerate(heads):
    c(H, 1 + j, h, HDR, fill=NAVY, wrap=True)
M.row_dimensions[H].height = 42
EVB = 22  # EV segment block header row
r_ind, r_dc, r_ev, r_h2, r_tot = 10, 11, 12, 13, 14
# India
c(r_ind, 1, 'India energy requirement', BOLD)
c(r_ind, 2, 1290.247, BLUE, '#,##0'); c(r_ind, 3, 1708.764, BLUE, '#,##0'); c(r_ind, 4, f'=C{r_ind}-B{r_ind}', BOLD, '#,##0'); c(r_ind, 5, 'bn units')
c(r_ind, 7, f'=D{r_ind}', BOLD, '#,##0'); c(r_ind, 8, 1, BOLD, '0%')
c(r_ind, 12, 'CEA (India_Power_Sector_DataBase, Supply Demand r9)', NOTE)
# Data centres
c(r_dc, 1, 'Data centres')
c(r_dc, 2, 375, BLUE, '#,##0'); c(r_dc, 3, 1611, BLUE, '#,##0'); c(r_dc, 4, f'=C{r_dc}-B{r_dc}', BLK, '#,##0'); c(r_dc, 5, 'MW (IT)')
c(r_dc, 6, f'={PUE}*{UTIL}*{HRS}/1000000', BLK, '0.0000'); c(r_dc, 7, f'=D{r_dc}*F{r_dc}', BLK, '0.0'); c(r_dc, 8, f'=G{r_dc}/$G${r_ind}', BLK, '0.0%')
c(r_dc, 9, 3860, BLUE, '#,##0'); c(r_dc, 10, f'=I{r_dc}*F{r_dc}', BLK, '0.0'); c(r_dc, 11, f'=J{r_dc}/G{r_dc}', BLK, '0.0"x"')
c(r_dc, 12, 'FY20: ~375MW (PIB, 2020; consistent with C&W "more than tripled since 2019"). FY26: 1,611MW at end-2025 (C&W: 1,789 H1-26 less 178 added in H1-26). Pipeline: C&W to 2030 (509 UC + 3,351 planned).', NOTE)
# EVs
c(r_ev, 1, 'Electric vehicles')
c(r_ev, 2, f'=G{EVB+1}', BLK, '#,##0'); c(r_ev, 3, f'=G{EVB+3}', BLK, '#,##0'); c(r_ev, 4, f'=G{EVB+2}', BLK, '#,##0'); c(r_ev, 5, 'vehicles')
c(r_ev, 6, f'=G{r_ev}/D{r_ev}', BLK, '0.0000000'); c(r_ev, 7, f'=SUMPRODUCT(B{EVB+2}:F{EVB+2},B{EVB+6}:F{EVB+6})/1000000000', BLK, '0.0'); c(r_ev, 8, f'=G{r_ev}/$G${r_ind}', BLK, '0.0%')
c(r_ev, 9, 'n/a', NOTE); c(r_ev, 12, 'Change = EVs sold FY21–FY26 (EV block). Level = FY20 sales / fleet FY26 (FY20–26 sales). Pre-FY20 fleet (mainly unregistered e-rickshaws) ignored.', NOTE)
# Green H2
c(r_h2, 1, 'Green hydrogen (grid share)')
c(r_h2, 2, 0, BLUE, '#,##0'); c(r_h2, 3, 8000, BLUE, '#,##0'); c(r_h2, 4, f'=C{r_h2}-B{r_h2}', BLK, '#,##0'); c(r_h2, 5, 't H2 / yr')
c(r_h2, 6, f'={KWH}*1000*{H2U}*{H2G}/1000000000', BLK, '0.0000000'); c(r_h2, 7, f'=D{r_h2}*F{r_h2}', BLK, '0.00'); c(r_h2, 8, f'=G{r_h2}/$G${r_ind}', BLK, '0.0%')
c(r_h2, 9, 862000, BLUE, '#,##0'); c(r_h2, 10, f'=I{r_h2}*F{r_h2}', BLK, '0.0')
c(r_h2, 12, 'FY26: 8,000 t/yr commissioned (MNRE/NGHM, Feb-26). Pipeline: 862,000 t/yr awarded under SIGHT. Grid share only (rest on captive RE).', NOTE)
# Total
c(r_tot, 1, 'Total emerging loads', BOLD, fill=TOTF)
for col in range(2, 13): c(r_tot, col, None, fill=TOTF)
c(r_tot, 7, f'=SUM(G{r_dc}:G{r_h2})', BOLD, '0.0', TOTF); c(r_tot, 8, f'=G{r_tot}/$G${r_ind}', BOLD, '0.0%', TOTF)
c(r_tot, 10, f'=SUM(J{r_dc}:J{r_h2})', BOLD, '0.0', TOTF)
c(r_tot, 12, 'Everything else (weather, industry, cooling, homes, agriculture) = the rest of India\'s increase', NOTE, fill=TOTF)
c(15, 1, 'Everything else'); c(15, 7, f'=G{r_ind}-G{r_tot}', BLK, '#,##0'); c(15, 8, f'=G15/$G${r_ind}', BLK, '0.0%')

# ---------------- EV segment block (segments across) ----------------
c(EVB - 1, 1, 'EV block – segments across', BOLD)
for j, h in enumerate(['Item', 'e2W', 'e3W (e-rickshaw + L5)', 'e4W (passenger)', 'e-CV (goods 4W+)', 'e-bus', 'Total', 'Unit', 'Source / basis']):
    c(EVB, 1 + j, h, HDR, fill=NAVY, wrap=True)
M.row_dimensions[EVB].height = 30
sales = {'e2W': [26837, 44826, 252776, 728214, 948408, 1136674, 1381841], 'e3W': [90000, 88000, 177000, 401000, 633000, 698000, 830818],
         'e4W': [1044, 4804, 17674, 40425, 80465, 96330, 180780], 'eCV': [500, 800, 1500, 3000, 6000, 8850, 19648], 'bus': [600, 500, 1200, 1900, 3600, 3475, 5039]}
blk = [('Sales FY20', [v[0] for v in sales.values()], '#,##0', 'units', 'e2W, e4W: Avendus Spark auto data. e3W, e-CV, e-bus: approximate (Vahan-based reports) – verify'),
       ('Sales FY21–FY26 (added)', [sum(v[1:]) for v in sales.values()], '#,##0', 'units', 'e2W and e4W FY20–26: Avendus Spark auto data. FY26: e3W 830,818; e-CV 19,648; e-bus 5,039 (Autocar Pro / IESA / EVStory). FY21–24 e3W, e-CV, e-bus approximate'),
       ('Fleet FY26 (FY20–26 sales)', None, '#,##0', 'units', 'FY20 + FY21–26 sales'),
       ('km per year', [9000, 30000, 12000, 25000, 66000], '#,##0', 'km', 'Assumption'),
       ('Wh per km (at the wall)', [30, 60, 150, 200, 1200], '#,##0', 'Wh/km', 'Assumption, incl. charging losses'),
       ('kWh per vehicle per year', None, '#,##0', 'kWh', 'km x Wh/km / 1,000')]
for i, (lab, vals, f, unit, src) in enumerate(blk):
    r = EVB + 1 + i; c(r, 1, lab)
    for j in range(5):
        col = 2 + j; ltr = L(col)
        if lab.startswith('Fleet'): v = f'={ltr}{EVB+1}+{ltr}{EVB+2}'
        elif lab.startswith('kWh'): v = f'={ltr}{EVB+4}*{ltr}{EVB+5}/1000'
        else: v = vals[j]
        c(r, col, v, BLK if isf(v) else BLUE, f, YEL if (not isf(v) and lab in ('km per year', 'Wh per km (at the wall)')) else None)
    if lab.startswith(('Sales', 'Fleet')): c(r, 7, f'=SUM(B{r}:F{r})', BOLD, '#,##0')
    c(r, 8, unit, NOTE); c(r, 9, src, NOTE)
c(EVB + 7, 1, 'Sales FY26')
for j, v in enumerate([s_[6] for s_ in sales.values()]): c(EVB + 7, 2 + j, v, BLUE, '#,##0')
c(EVB + 7, 7, f'=SUM(B{EVB+7}:F{EVB+7})', BOLD, '#,##0'); c(EVB + 7, 8, 'units', NOTE); c(EVB + 7, 9, 'Also included in FY21–FY26 row above', NOTE)
c(EVB + 9, 1, 'Note: added demand = vehicles sold FY21–FY26 x kWh per vehicle (full-year consumption at FY26).', NOTE)
# growth block
c(17, 1, 'Growth FY20 to FY26 (CAGR, 6 years)', BOLD)
c(18, 1, 'India power demand'); c(18, 2, f'=(C{r_ind}/B{r_ind})^(1/6)-1', BLK, '0.0%')
c(19, 1, 'Data centre IT capacity'); c(19, 2, f'=(C{r_dc}/B{r_dc})^(1/6)-1', BLK, '0.0%')
c(20, 1, 'EV sales (all segments)'); c(20, 2, f'=(G{EVB+7}/G{EVB+1})^(1/6)-1', BLK, '0.0%'); c(20, 3, 'FY20 e3W, e-CV, e-bus sales approximate – base-sensitive', NOTE)

# ---------------- Cooling (room ACs) – core driver, same method ----------------
CB = 34
c(CB, 1, 'Cooling – room ACs in use (core driver, not an emerging load)', BOLD)
for j, h in enumerate(['Item', 'FY20', 'FY26', 'Change FY20–FY26', 'Unit', 'Basis / source']):
    c(CB + 1, 1 + j, h, HDR, fill=NAVY, wrap=True)
M.row_dimensions[CB + 1].height = 30
c(CB + 2, 1, 'AC stock in use (10-year life)'); c(CB + 2, 2, '=SUM(AC_sales!B3:B12)', BLK, '0.0'); c(CB + 2, 3, '=SUM(AC_sales!B9:B18)', BLK, '0.0')
c(CB + 2, 4, f'=C{CB+2}-B{CB+2}', BLK, '0.0'); c(CB + 2, 5, 'mn units'); c(CB + 2, 6, 'FY20 = FY11–FY20 sales; FY26 = FY17–FY26 sales (AC_sales tab)', NOTE)
c(CB + 3, 1, 'Average power draw when running'); c(CB + 3, 2, 1.2, BLUE, '0.0', YEL); c(CB + 3, 5, 'kW'); c(CB + 3, 6, 'Assumption: 1.5-ton split ~1.2-1.5kW; inverter units draw less', NOTE)
c(CB + 4, 1, 'Running hours per year'); c(CB + 4, 2, 850, BLUE, '#,##0', YEL); c(CB + 4, 5, 'hours'); c(CB + 4, 6, 'Assumption: ~6–8h a day over ~120–150 hot days', NOTE)
c(CB + 5, 1, 'kWh per AC per year'); c(CB + 5, 2, f'=B{CB+3}*B{CB+4}', BLK, '#,##0'); c(CB + 5, 5, 'kWh')
c(CB + 6, 1, 'Energy (bn units)', BOLD); c(CB + 6, 2, f'=B{CB+2}*$B${CB+5}/1000', BOLD, '0.0'); c(CB + 6, 3, f'=C{CB+2}*$B${CB+5}/1000', BOLD, '0.0'); c(CB + 6, 4, f'=C{CB+6}-B{CB+6}', BOLD, '0.0'); c(CB + 6, 5, 'bn units')
c(CB + 7, 1, '% of India demand'); c(CB + 7, 2, f'=B{CB+6}/B{r_ind}', BLK, '0.0%'); c(CB + 7, 3, f'=C{CB+6}/C{r_ind}', BLK, '0.0%')
c(CB + 8, 1, "Share of India's FY20–FY26 increase", BOLD); c(CB + 8, 4, f'=D{CB+6}/G{r_ind}', BOLD, '0.0%')
c(CB + 9, 1, 'Share of ACs running at the evening peak'); c(CB + 9, 2, 0.30, BLUE, '0%', YEL); c(CB + 9, 6, 'Assumption', NOTE)
c(CB + 10, 1, 'Evening-peak load (GW)', BOLD); c(CB + 10, 3, f'=C{CB+2}*B{CB+3}*B{CB+9}', BOLD, '0.0'); c(CB + 10, 5, 'GW'); c(CB + 10, 6, 'mn units x kW x share = GW', NOTE)
c(CB + 11, 1, '% of evening peak (256GW)'); c(CB + 11, 3, f'=C{CB+10}/256', BLK, '0.0%')
c(CB + 12, 1, 'Room ACs only – excludes fans, coolers and commercial central air-conditioning, so total cooling demand is higher.', NOTE)

for col, w in zip('ABCDEFGHIJKL', (30, 12, 12, 14, 10, 14, 16, 14, 14, 14, 14, 95)):
    M.column_dimensions[col].width = w
M.sheet_view.showGridLines = False

# ---------------- Reference ----------------
A = wb.create_sheet('AC_sales')
A['A1'] = 'Room AC sales volumes (mn units)'; A['A1'].font = TITLE
for j, h in enumerate(['FY', 'RAC sales (mn units)', 'Source']):
    x = A.cell(2, 1 + j, h); x.font = HDR; x.fill = NAVY
acs = [('FY11', 3.1, 'Estimate (FY12 growth of 2% applied backwards)')] + [(f'FY{y}', v, 'Industry, Avendus Spark Research (user-supplied)') for y, v in
       zip(range(12, 27), [3.2, 3.4, 4.0, 4.4, 5.0, 5.5, 6.2, 6.5, 7.0, 5.2, 6.4, 8.4, 9.5, 12.8, 11.3])]
for i, (y, v, src) in enumerate(acs):
    A.cell(3 + i, 1, y).font = BLK; x = A.cell(3 + i, 2, v); x.font = BLUE; x.number_format = '0.0'; A.cell(3 + i, 3, src).font = NOTE
A.cell(3, 2).fill = YEL
A.column_dimensions['A'].width = 10; A.column_dimensions['B'].width = 20; A.column_dimensions['C'].width = 50
A.sheet_view.showGridLines = False
R = wb.create_sheet('DC_reference')
R['A1'] = 'Data centre reference data'; R['A1'].font = TITLE
for j, h in enumerate(['Point in time', 'Operational IT capacity (MW)', 'Source']):
    x = R.cell(3, 1 + j, h); x.font = HDR; x.fill = NAVY
tl = [('2020', 375, 'PIB (Aug-26 release: ~375MW in 2020 to 1.57GW Aug-26)'), ('End-2024', '=B6-161', 'C&W H1 2025: 1,280MW less 161MW added in H1 2025'),
      ('H1 2025', 1280, 'Cushman & Wakefield India Data Centre Update H1 2025'), ('End-2025', '=B8-178', 'C&W H1 2026: 1,789MW less 178MW added in H1 2026'),
      ('H1 2026', 1789, 'Cushman & Wakefield India Data Centre H1 2026 Update (23-Sep-26)'), ('2030 if pipeline built', '=B8+3860', 'C&W: 509MW under construction + 3,351MW planned')]
for i, (p, v, s) in enumerate(tl):
    R.cell(4 + i, 1, p).font = BLK; x = R.cell(4 + i, 2, v); x.font = BLK if isf(v) else BLUE; x.number_format = '#,##0'; R.cell(4 + i, 3, s).font = NOTE
R.cell(11, 1, 'CY2025 additions (same source)').font = BOLD; R.cell(11, 2, '=B7-B5').number_format = '#,##0'; R.cell(11, 2).font = BOLD
R['A13'] = 'City-wise, C&W H1 2026'; R['A13'].font = BOLD
for j, h in enumerate(['City', 'Operational (MW)', 'Upcoming (MW)']):
    x = R.cell(14, 1 + j, h); x.font = HDR; x.fill = NAVY
for i, (ct, o, u) in enumerate([('Mumbai', 890, 1726), ('Chennai', 214, 368), ('Delhi NCR', 183, 387), ('Bengaluru', 162, 100), ('Hyderabad', 151, 710), ('Pune', 133, 258), ('Kolkata', 22, 84)]):
    R.cell(15 + i, 1, ct).font = BLK; R.cell(15 + i, 2, o).font = BLUE; R.cell(15 + i, 3, u).font = BLUE
R['A23'] = 'Player-wise, 2025 (user-supplied; not updated)'; R['A23'].font = BOLD
for j, h in enumerate(['Player', 'Operational 2025', 'Upcoming', 'Planned']):
    x = R.cell(24, 1 + j, h); x.font = HDR; x.fill = NAVY
players = [('STT Global Data Centres India', 224, 326, 550), ('NTT Global Data Centers', 299, 101, 400), ('CtrlS', 156, 805, 961), ('Nxtra by Airtel', 109, 291, 400),
           ('Sify Technologies', 141, 259, 400), ('Amazon Web Services', 112, 388, 500), ('Yotta', 47, 438, 485), ('AdaniConneX', 57, 336, 393),
           ('Princeton Digital Group', 12, 168, 180), ('Techno Digital', 10, 204, 214), ('L&T Cloudfiniti', 15, 186, 200), ('Iron Mountain', 28, 172, 200),
           ('Anant Raj Cloud', 13, 344, 357), ('Reliance Communications', 25, 160, 185), ('Digital Connexion', 12, 988, 1000), ('Lumina', 13, 587, 600), ('Others', 181, 794, 975)]
for i, p in enumerate(players):
    for j, v in enumerate(p): R.cell(25 + i, 1 + j, v).font = BLK if j == 0 else BLUE
R.column_dimensions['A'].width = 32; R.column_dimensions['B'].width = 22; R.column_dimensions['C'].width = 70; R.column_dimensions['D'].width = 12
R.sheet_view.showGridLines = False
wb.save(OUT); print('saved')
