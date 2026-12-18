"""New demand drivers model: data centres, EVs, green hydrogen -> power demand (bn units) and evening peak (GW)."""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.comments import Comment

OUT = '/home/user/Power/New_Demand_Drivers_Model.xlsx'
wb = openpyxl.Workbook()
F = 'Arial'
BLUE = Font(name=F, size=9, color='0000FF'); BLK = Font(name=F, size=9); GRN = Font(name=F, size=9, color='008000')
BOLD = Font(name=F, size=9, bold=True); HDR = Font(name=F, size=9, bold=True, color='FFFFFF')
TITLE = Font(name=F, size=11, bold=True)
NAVY = PatternFill('solid', fgColor='336699'); YEL = PatternFill('solid', fgColor='FFFF00'); GREY = PatternFill('solid', fgColor='F2F2F2')
thin = Border(bottom=Side(style='thin', color='BFBFBF'))

def hdr(ws, r, vals, c0=1):
    for j, v in enumerate(vals):
        c = ws.cell(r, c0 + j, v); c.font = HDR; c.fill = NAVY; c.alignment = Alignment(horizontal='center', wrap_text=True)

def put(ws, r, c, v, font=BLK, fmt=None, fill=None, note=None):
    cell = ws.cell(r, c, v); cell.font = font
    if fmt: cell.number_format = fmt
    if fill: cell.fill = fill
    if note: cell.comment = Comment(note, 'Avendus Spark Research')
    return cell

# ------------------------------------------------------------------ Inputs
I = wb.active; I.title = 'Inputs'
I['A1'] = 'New Demand Drivers – Inputs & Assumptions'; I['A1'].font = TITLE
I['A2'] = 'Blue = hardcoded input / assumption (edit these). Yellow fill = key judgement assumptions. Black = formula.'; I['A2'].font = Font(name=F, size=8, italic=True)
rows = [
    # label, value, fmt, unit, source/notes, key?
    ('INDIA DEMAND BASE', None, None, None, None, False),
    ('India energy requirement FY26', 1708.764, '#,##0', 'bn units', 'CEA (India_Power_Sector_DataBase, Supply Demand r9, FY26)', False),
    ('India non-solar (evening) peak, 8MFY27', 256.0, '0.0', 'GW', 'Grid-India daily data, computed (Industry deck p4)', False),
    ('Avg annual growth in energy requirement FY19-26', None, '#,##0', 'bn units/yr', 'formula below', False),
    ('India energy requirement FY19', 1274.564, '#,##0', 'bn units', 'CEA (Supply Demand r9, FY19)', False),
    ('DATA CENTRES', None, None, None, None, False),
    ('Operational capacity, H1 2026 (top-7 markets)', 1789, '#,##0', 'MW (IT)', 'Cushman & Wakefield, India Data Centre H1 2026 Update (23-Sep-26). Assumed IT load (consultant convention; not stated).', False),
    ('Operational capacity, 2025 (player-wise table)', 1453, '#,##0', 'MW (IT)', 'User-supplied player-wise table (2025)', False),
    ('Capacity added in H1 2026', 178, '#,##0', 'MW', 'Cushman & Wakefield H1 2026', False),
    ('Pipeline to 2030: under construction', 509, '#,##0', 'MW', 'Cushman & Wakefield H1 2026', False),
    ('Pipeline to 2030: planned', 3351, '#,##0', 'MW', 'Cushman & Wakefield H1 2026', False),
    ('Average IT utilisation', 0.70, '0%', '%', 'Assumption: 60-75% typical for colocation/hyperscale ramp', True),
    ('PUE (facility power / IT power)', 1.5, '0.00', 'x', 'Assumption: 1.4-1.6 typical for Indian facilities (hot climate)', True),
    ('Coincidence with evening peak', 0.95, '0%', '%', 'Assumption: DC load is flat 24x7', True),
    ('EVs', None, None, None, None, False),
    ('(per-vehicle assumptions in EV sheet)', None, None, None, None, False),
    ('GREEN HYDROGEN', None, None, None, None, False),
    ('Commissioned green H2 capacity (Feb-26)', 8000, '#,##0', 'tonnes/yr', 'MNRE / NGHM progress (Feb-26), as reported in trade press', False),
    ('Awarded green H2 production capacity (SIGHT Comp-II)', 862000, '#,##0', 'tonnes/yr', 'MNRE / SECI SIGHT awards to 19 companies, as reported', False),
    ('Electricity per kg H2 (electrolysis + balance of plant)', 55, '0', 'kWh/kg', 'Assumption: 50-55 kWh/kg typical for alkaline/PEM', True),
    ('Share of H2 power drawn from the grid', 0.10, '0%', '%', 'Assumption: most projects use dedicated captive RE + storage; grid only for balancing', True),
    ('Plant utilisation', 0.80, '0%', '%', 'Assumption', True),
    ('Coincidence with evening peak (grid share)', 0.50, '0%', '%', 'Assumption', True),
    ('HOURS', 8760, '#,##0', 'h/yr', '', False),
]
hdr(I, 4, ['Item', 'Value', 'Unit', 'Source / note'])
R = {}
r = 5
for lab, val, fmt, unit, src, key in rows:
    if val is None and unit is None:
        put(I, r, 1, lab, BOLD); r += 1; continue
    put(I, r, 1, lab)
    if lab.startswith('Avg annual growth'):
        put(I, r, 2, None)
    else:
        put(I, r, 2, val, BLUE, fmt, YEL if key else None)
    put(I, r, 3, unit); put(I, r, 4, src, Font(name=F, size=8, italic=True))
    R[lab] = f"Inputs!$B${r}"; r += 1
# formula for avg annual growth
gr = int(R['Avg annual growth in energy requirement FY19-26'].split('$')[-1])
I.cell(gr, 2, f"=({R['India energy requirement FY26']}-{R['India energy requirement FY19']})/7").number_format = '#,##0'
I.column_dimensions['A'].width = 52; I.column_dimensions['B'].width = 12; I.column_dimensions['C'].width = 12; I.column_dimensions['D'].width = 95

# ------------------------------------------------------------------ Data centres
D = wb.create_sheet('Data_Centres')
D['A1'] = 'Data Centres – capacity and power demand'; D['A1'].font = TITLE
hdr(D, 3, ['Market view', 'IT capacity (MW)', 'Avg facility draw (GW)', 'Energy (bn units/yr)', '% of FY26 India demand', 'Evening-peak load (GW)', '% of evening peak'])
views = [('Operational 2025 (player table)', f"={R['Operational capacity, 2025 (player-wise table)']}"),
         ('Operational H1 2026', f"={R['Operational capacity, H1 2026 (top-7 markets)']}"),
         ('Pipeline: under construction', f"={R['Pipeline to 2030: under construction']}"),
         ('Pipeline: planned', f"={R['Pipeline to 2030: planned']}"),
         ('Operational + full pipeline (2030, if all built)', '=B5+B6+B7')]
for i, (lab, f) in enumerate(views):
    rr = 4 + i
    put(D, rr, 1, lab, BOLD if 'if all' in lab or 'H1 2026' in lab else BLK)
    put(D, rr, 2, f, GRN if f.startswith('=Inputs') else BLK, '#,##0')
    put(D, rr, 3, f"=B{rr}*{R['Average IT utilisation']}*{R['PUE (facility power / IT power)']}/1000", BLK, '0.00')
    put(D, rr, 4, f"=C{rr}*{R['HOURS']}/1000", BLK, '0.0')   # GW x h = GWh; /1000 = bn units
    put(D, rr, 5, f"=D{rr}/{R['India energy requirement FY26']}", BLK, '0.0%')
    put(D, rr, 6, f"=C{rr}*{R['Coincidence with evening peak']}", BLK, '0.00')
    put(D, rr, 7, f"=F{rr}/{R['India non-solar (evening) peak, 8MFY27']}", BLK, '0.0%')
put(D, 10, 1, 'Annual addition at H1-26 run-rate (178MW per half-year x2)', BLK)
put(D, 10, 2, f"={R['Capacity added in H1 2026']}*2", BLK, '#,##0')
put(D, 10, 4, f"=B10*{R['Average IT utilisation']}*{R['PUE (facility power / IT power)']}/1000*{R['HOURS']}/1000", BLK, '0.0')
put(D, 10, 5, f"=D10/{R['Avg annual growth in energy requirement FY19-26']}", BLK, '0.0%', note='Share of India\'s average annual demand growth (FY19-26) that one year of DC additions represents')
put(D, 10, 8, '<- col E here = share of avg annual India demand growth', Font(name=F, size=8, italic=True))
# city split
put(D, 12, 1, 'City-wise (Cushman & Wakefield, H1 2026)', BOLD)
hdr(D, 13, ['City', 'Operational (MW)', 'Upcoming (MW)', 'Share of operational'])
cities = [('Mumbai', 890, 1726), ('Chennai', 214, 368), ('Delhi NCR', 183, 387), ('Bengaluru', 162, 100), ('Hyderabad', 151, 710), ('Pune', 133, 258), ('Kolkata', 22, 84)]
for i, (c, o, u) in enumerate(cities):
    rr = 14 + i
    put(D, rr, 1, c); put(D, rr, 2, o, BLUE, '#,##0'); put(D, rr, 3, u, BLUE, '#,##0'); put(D, rr, 4, f"=B{rr}/SUM($B$14:$B$20)", BLK, '0%')
put(D, 21, 1, 'Total of cities', BOLD); put(D, 21, 2, '=SUM(B14:B20)', BOLD, '#,##0'); put(D, 21, 3, '=SUM(C14:C20)', BOLD, '#,##0')
put(D, 22, 1, 'Note: city totals (1,755 / 3,633 MW) do not match C&W headline totals (1,789 / 3,860 MW); the source does not explain the gap.', Font(name=F, size=8, italic=True))
# player table (user data)
put(D, 24, 1, 'Player-wise capacity – 2025 (user-supplied; not updated: 2026 operator figures from public sources conflict widely)', BOLD)
hdr(D, 25, ['Player', 'Operational 2025 (MW)', 'Upcoming (MW)', 'Planned (MW)'])
players = [('STT Global Data Centres India', 224, 326, 550), ('NTT Global Data Centers', 299, 101, 400), ('CtrlS', 156, 805, 961), ('Nxtra by Airtel', 109, 291, 400),
           ('Sify Technologies', 141, 259, 400), ('Amazon Web Services', 112, 388, 500), ('Yotta', 47, 438, 485), ('AdaniConneX', 57, 336, 393),
           ('Princeton Digital Group', 12, 168, 180), ('Techno Digital', 10, 204, 214), ('L&T Cloudfiniti', 15, 186, 200), ('Iron Mountain', 28, 172, 200),
           ('Anant Raj Cloud', 13, 344, 357), ('Reliance Communications', 25, 160, 185), ('Digital Connexion', 12, 988, 1000), ('Lumina', 13, 587, 600), ('Others', 181, 794, 975)]
for i, (p, o, u, pl) in enumerate(players):
    rr = 26 + i
    put(D, rr, 1, p); put(D, rr, 2, o, BLUE, '#,##0'); put(D, rr, 3, u, BLUE, '#,##0'); put(D, rr, 4, pl, BLUE, '#,##0')
tr = 26 + len(players)
put(D, tr, 1, 'Total', BOLD)
for c in (2, 3, 4): put(D, tr, c, f"=SUM({openpyxl.utils.get_column_letter(c)}26:{openpyxl.utils.get_column_letter(c)}{tr-1})", BOLD, '#,##0')
put(D, tr + 1, 1, "Note: 'Planned' in the 2025 table (8,000MW) includes operational + upcoming (1,453 + 6,547). C&W's 2030 pipeline (3,860MW) is lower – a narrower definition of committed supply.", Font(name=F, size=8, italic=True))
for col, w in zip('ABCDEFGH', (52, 16, 16, 16, 16, 16, 14, 40)): D.column_dimensions[col].width = w

# ------------------------------------------------------------------ EVs
E = wb.create_sheet('EV')
E['A1'] = 'Electric vehicles – fleet and power demand'; E['A1'].font = TITLE
E['A2'] = 'Sales by FY (units). e2W from user (Avendus Spark auto data); other segments FY25-26 from Vahan-based industry reports; FY20-FY24 for non-2W are approximate (blue, verify).'; E['A2'].font = Font(name=F, size=8, italic=True)
yrs = ['FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26']
hdr(E, 4, ['Segment'] + yrs + ['Life (yrs)', 'Fleet FY26 (units)'])
sales = {'e2W': [26837, 44826, 252776, 728214, 948408, 1136674, 1381841],
         'e3W (e-rickshaw + L5)': [90000, 88000, 177000, 401000, 633000, 698000, 830818],
         'e4W (passenger)': [3000, 5000, 18000, 48000, 91000, 108700, 199952],
         'e-CV (goods 4W+)': [500, 800, 1500, 3000, 6000, 8850, 19648],
         'e-bus': [600, 500, 1200, 1900, 3600, 3475, 5039]}
life = {'e2W': 8, 'e3W (e-rickshaw + L5)': 6, 'e4W (passenger)': 12, 'e-CV (goods 4W+)': 10, 'e-bus': 12}
seg_rows = {}
for i, (s, v) in enumerate(sales.items()):
    rr = 5 + i; seg_rows[s] = rr
    put(E, rr, 1, s)
    for j, x in enumerate(v):
        approx = s != 'e2W' and j < 5
        put(E, rr, 2 + j, x, BLUE, '#,##0', note='Approximate (industry reports); verify' if approx and j == 0 else None)
    put(E, rr, 9, life[s], BLUE, '0', YEL)
    put(E, rr, 10, f"=SUM(B{rr}:H{rr})", BLK, '#,##0', note='All FY20-26 sales still on road (all within assumed life)')
put(E, 10, 1, 'Total EVs', BOLD)
for j in range(2, 11):
    if j == 9: continue
    put(E, 10, j, f"=SUM({openpyxl.utils.get_column_letter(j)}5:{openpyxl.utils.get_column_letter(j)}9)", BOLD, '#,##0')
# usage assumptions
hdr(E, 12, ['Segment', 'km / year', 'Wh/km (at the wall, incl. charging losses)', 'kWh / vehicle / yr', 'Energy FY26 fleet (bn units)', '% of FY26 India demand',
            '% of fleet charging at evening peak', 'Charger kW', 'Evening-peak load (GW)', '% of evening peak'])
use = {'e2W': (9000, 30, 0.20, 0.6), 'e3W (e-rickshaw + L5)': (30000, 60, 0.25, 1.2), 'e4W (passenger)': (12000, 150, 0.15, 3.3),
       'e-CV (goods 4W+)': (25000, 200, 0.20, 7.0), 'e-bus': (66000, 1200, 0.30, 60.0)}
for i, (s, (km, wh, sh, kw)) in enumerate(use.items()):
    rr = 13 + i; fr = seg_rows[s]
    put(E, rr, 1, s)
    put(E, rr, 2, km, BLUE, '#,##0', YEL); put(E, rr, 3, wh, BLUE, '#,##0', YEL)
    put(E, rr, 4, f"=B{rr}*C{rr}/1000", BLK, '#,##0')
    put(E, rr, 5, f"=J{fr}*D{rr}/1e9", BLK, '0.00')
    put(E, rr, 6, f"=E{rr}/{R['India energy requirement FY26']}", BLK, '0.00%')
    put(E, rr, 7, sh, BLUE, '0%', YEL); put(E, rr, 8, kw, BLUE, '0.0', YEL)
    put(E, rr, 9, f"=J{fr}*G{rr}*H{rr}/1e6", BLK, '0.00')
    put(E, rr, 10, f"=I{rr}/{R['India non-solar (evening) peak, 8MFY27']}", BLK, '0.00%')
put(E, 18, 1, 'Total EVs', BOLD)
for c, f in ((5, '0.00'), (6, '0.00%'), (9, '0.00'), (10, '0.00%')):
    L = openpyxl.utils.get_column_letter(c); put(E, 18, c, f"=SUM({L}13:{L}17)", BOLD, f)
notes = ['Assumptions (edit the yellow cells): e2W ~25 Wh/km + losses; e-rickshaws run ~100km/day x 300 days; e4W ~130 Wh/km + losses; e-bus ~1.0-1.2 kWh/km at 200km/day.',
         'Evening-peak share = fraction of the fleet plugged in during the 7-10pm peak hour; most 2W/4W charging is at home in the evening/night, buses at depots overnight.',
         'FY26 sales: e2W 1.38mn (user data, Vahan ~1.40mn); e3W 830,818; e4W 199,952; e-CV 19,648; e-bus 5,039 (Autocar Pro / IESA / EVStory, FY2026).']
for k, t in enumerate(notes): put(E, 20 + k, 1, t, Font(name=F, size=8, italic=True))
for col, w in zip('ABCDEFGHIJ', (26, 12, 16, 14, 16, 14, 16, 12, 16, 14)): E.column_dimensions[col].width = w

# ------------------------------------------------------------------ Green H2
H = wb.create_sheet('Green_H2')
H['A1'] = 'Green hydrogen – power demand'; H['A1'].font = TITLE
hdr(H, 3, ['View', 'H2 capacity (t/yr)', 'Total electricity at plant utilisation (bn units)', 'Grid electricity (bn units)', 'Grid % of FY26 India demand', 'Evening-peak grid load (GW)', '% of evening peak'])
for i, (lab, ref) in enumerate([('Commissioned (Feb-26)', R['Commissioned green H2 capacity (Feb-26)']), ('Awarded under SIGHT (if all built)', R['Awarded green H2 production capacity (SIGHT Comp-II)'])]):
    rr = 4 + i
    put(H, rr, 1, lab, BOLD if 'Awarded' in lab else BLK)
    put(H, rr, 2, f"={ref}", GRN, '#,##0')
    put(H, rr, 3, f"=B{rr}*{R['Plant utilisation']}*1000*{R['Electricity per kg H2 (electrolysis + balance of plant)']}/1e9", BLK, '0.0')   # t x util x 1000 kg x kWh/kg -> bn units
    put(H, rr, 4, f"=C{rr}*{R['Share of H2 power drawn from the grid']}", BLK, '0.0')
    put(H, rr, 5, f"=D{rr}/{R['India energy requirement FY26']}", BLK, '0.00%')
    put(H, rr, 6, f"=D{rr}*1000/{R['HOURS']}*{R['Coincidence with evening peak (grid share)']}", BLK, '0.00')   # bn units -> avg GW
    put(H, rr, 7, f"=F{rr}/{R['India non-solar (evening) peak, 8MFY27']}", BLK, '0.00%')
put(H, 7, 1, 'Total electricity of awarded capacity is large (~38bn units at 80% utilisation, ~2% of India demand), but most will come from dedicated captive RE – it drives RE capacity demand more than grid demand.', Font(name=F, size=8, italic=True))
for col, w in zip('ABCDEFG', (40, 16, 18, 18, 18, 18, 14)): H.column_dimensions[col].width = w

# ------------------------------------------------------------------ Summary
S = wb.create_sheet('Summary', 0)
S['A1'] = 'New Demand Drivers – Summary (feeds the slide)'; S['A1'].font = TITLE
S['A2'] = 'Today = latest actual (DC: H1-26 operational; EV: FY26 fleet; H2: commissioned). Pipeline = announced/awarded capacity if fully built – not a forecast.'; S['A2'].font = Font(name=F, size=8, italic=True)
hdr(S, 4, ['Driver', 'Energy today (bn units)', '% of FY26 demand', 'Evening-peak load today (GW)', '% of evening peak', 'Energy if pipeline built (bn units)', '% of FY26 demand', 'Evening-peak if pipeline built (GW)'])
sm = [('Data centres', '=Data_Centres!D5', '=Data_Centres!E5', '=Data_Centres!F5', '=Data_Centres!G5', '=Data_Centres!D8', '=Data_Centres!E8', '=Data_Centres!F8'),
      ('Electric vehicles', '=EV!E18', '=EV!F18', '=EV!I18', '=EV!J18', None, None, None),
      ('Green hydrogen (grid share)', '=Green_H2!D4', '=Green_H2!E4', '=Green_H2!F4', '=Green_H2!G4', '=Green_H2!D5', '=Green_H2!E5', '=Green_H2!F5')]
fm = ['0.0', '0.0%', '0.00', '0.0%', '0.0', '0.0%', '0.00']
for i, row in enumerate(sm):
    rr = 5 + i; put(S, rr, 1, row[0], BOLD)
    for j, v in enumerate(row[1:]):
        if v is None:
            put(S, rr, 2 + j, 'n/a (no forecast yet)', Font(name=F, size=8, italic=True)); continue
        put(S, rr, 2 + j, v, GRN, fm[j])
put(S, 8, 1, 'Total new loads', BOLD)
for j, f in enumerate(fm):
    L = openpyxl.utils.get_column_letter(2 + j)
    put(S, 8, 2 + j, f"=SUM({L}5:{L}7)", BOLD, f)
put(S, 10, 1, 'Context', BOLD)
put(S, 11, 1, 'India energy requirement FY26 (bn units)'); put(S, 11, 2, f"={R['India energy requirement FY26']}", GRN, '#,##0')
put(S, 12, 1, 'Avg annual growth in India demand FY19-26 (bn units/yr)'); put(S, 12, 2, f"={R['Avg annual growth in energy requirement FY19-26']}", GRN, '#,##0')
put(S, 13, 1, 'One year of DC additions at H1-26 pace (bn units)'); put(S, 13, 2, '=Data_Centres!D10', GRN, '0.0')
put(S, 14, 1, '...as % of avg annual India demand growth'); put(S, 14, 2, '=Data_Centres!E10', GRN, '0.0%')
put(S, 15, 1, 'India evening (non-solar) peak, 8MFY27 (GW)'); put(S, 15, 2, f"={R['India non-solar (evening) peak, 8MFY27']}", GRN, '0.0')
for col, w in zip('ABCDEFGH', (44, 16, 12, 16, 12, 18, 12, 18)): S.column_dimensions[col].width = w

for ws in wb.worksheets:
    ws.sheet_view.showGridLines = False
    ws.freeze_panes = None
wb.save(OUT)
print('saved', OUT)
