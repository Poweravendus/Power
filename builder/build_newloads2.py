"""Emerging loads model – one horizontal sheet: each driver is a column, every row is one simple step.
Capacity (MW) x oversizing factor x PLF x 8,760h x grid share -> energy (bn units); capacity x oversizing x peak coincidence x grid share -> evening-peak GW."""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter as L

OUT = '/home/user/Power/New_Demand_Drivers_Model.xlsx'
F = 'Arial'
BLUE = Font(name=F, size=9, color='0000FF'); BLK = Font(name=F, size=9); BOLD = Font(name=F, size=9, bold=True)
HDR = Font(name=F, size=9, bold=True, color='FFFFFF'); TITLE = Font(name=F, size=11, bold=True); NOTE = Font(name=F, size=8, italic=True)
NAVY = PatternFill('solid', fgColor='336699'); YEL = PatternFill('solid', fgColor='FFFF00'); SUB = PatternFill('solid', fgColor='D9E2F3')

wb = openpyxl.Workbook(); M = wb.active; M.title = 'Model'
M['A1'] = 'Emerging Loads – Data Centres, EVs, Green Hydrogen: contribution to India power demand'; M['A1'].font = TITLE
M['A2'] = 'Blue = input (yellow = key assumption, edit freely). Black = formula. Read down each column: capacity -> oversizing -> PLF -> energy -> peak -> growth share.'; M['A2'].font = NOTE

def c(r, col, v, font=BLK, fmt=None, fill=None):
    x = M.cell(r, col, v); x.font = font
    if fmt: x.number_format = fmt
    if fill: x.fill = fill
    return x

# ---------------- India base ----------------
c(4, 1, 'India base', BOLD)
base = [('India energy requirement FY26 (bn units)', 1708.764, '#,##0', 'CEA'),
        ('India energy requirement FY19 (bn units)', 1274.564, '#,##0', 'CEA'),
        ('Avg annual demand growth FY19-26 (bn units/yr)', '=(B5-B6)/7', '#,##0', 'Formula'),
        ('India evening (non-solar) peak, 8MFY27 (GW)', 256, '0', 'Grid-India daily data'),
        ('Hours in a year', 8760, '#,##0', '')]
for i, (lab, v, f, src) in enumerate(base):
    r = 5 + i; c(r, 1, lab); c(r, 2, v, BLK if str(v).startswith('=') else BLUE, f); c(r, 3, src, NOTE)
FY26, GROW, PEAK, HRS = '$B$5', '$B$7', '$B$8', '$B$9'

# ---------------- Main horizontal model ----------------
cols = ['Data centres\n(operational H1-26)', 'Data centres\n(pipeline to 2030)', 'EVs\n(FY26 fleet)', 'Green H2\n(commissioned)', 'Green H2\n(awarded, SIGHT)', 'Total today\n(DC + EV + H2 commissioned)']
HR = 12
c(HR - 1, 1, 'Model (drivers across, steps down)', BOLD)
c(HR, 1, 'Step', HDR, fill=NAVY)
for j, h in enumerate(cols):
    x = c(HR, 2 + j, h, HDR, fill=NAVY); x.alignment = Alignment(horizontal='center', wrap_text=True)
c(HR, 8, 'Unit', HDR, fill=NAVY); c(HR, 9, 'Basis / source', HDR, fill=NAVY)
M.row_dimensions[HR].height = 30
DC, DCP, EV, H2C, H2A, TOT = 2, 3, 4, 5, 6, 7

rows = {}  # name -> row number
def row(name, unit, basis, vals, fmt, key=False, bold=False):
    r = HR + 1 + len(rows); rows[name] = r
    c(r, 1, name, BOLD if bold else BLK)
    for col, v in vals.items():
        if v is None: continue
        is_in = not (isinstance(v, str) and v.startswith('='))
        c(r, col, v, BLUE if is_in else (BOLD if bold else BLK), fmt, YEL if (key and is_in) else None)
    c(r, 8, unit, NOTE); c(r, 9, basis, NOTE)
    return r

# EV detail lives below (rows defined later); placeholders filled after we know EV block rows
EVB = 40  # EV block header row

r_cap = row('Capacity today', 'MW', 'DC: IT load (C&W H1-26; pipeline 509 UC + 3,351 planned). EV: connected charging load = fleet x charger kW (EV block). H2: nameplate electrolyser MW = output t/yr x kWh/kg / 8,760h.',
            {DC: 1789, DCP: 3860, EV: f'=SUMPRODUCT({L(2)}{EVB+3}:{L(6)}{EVB+3},{L(2)}{EVB+7}:{L(6)}{EVB+7})/1000',
             H2C: '=B30*B31/B9', H2A: '=C30*B31/B9'}, '#,##0')
r_os = row('Oversizing factor', 'x', 'DC: PUE (facility power / IT power). EV: 1.0 (charging losses already in Wh/km). H2: 1.0 (55 kWh/kg includes balance of plant).',
           {DC: 1.5, DCP: f'={L(DC)}{HR+2}', EV: 1.0, H2C: 1.0, H2A: f'={L(H2C)}{HR+2}'}, '0.00', key=True)
r_plf = row('PLF / utilisation', '%', 'DC: IT utilisation 60-75%. EV: implied from fleet energy / connected load. H2: plant utilisation.',
            {DC: 0.70, DCP: f'={L(DC)}{HR+3}', EV: None, H2C: 0.80, H2A: f'={L(H2C)}{HR+3}'}, '0%', key=True)
r_grid = row('Share drawn from the grid', '%', 'H2: most projects run on dedicated captive RE + storage.',
             {DC: 1.0, DCP: 1.0, EV: 1.0, H2C: 0.10, H2A: f'={L(H2C)}{HR+4}'}, '0%', key=True)
r_en = row('Energy (bn units / yr)', 'bn units', 'Capacity x oversizing x PLF x 8,760h x grid share / 10^6',
           {col: f'={L(col)}{HR+1}*{L(col)}{HR+2}*{L(col)}{HR+3}*{HRS}*{L(col)}{HR+4}/1000000' for col in (DC, DCP, H2C, H2A)} |
           {EV: f'=SUMPRODUCT({L(2)}{EVB+3}:{L(6)}{EVB+3},{L(2)}{EVB+6}:{L(6)}{EVB+6})/1000000000', TOT: f'={L(DC)}{HR+5}+{L(EV)}{HR+5}+{L(H2C)}{HR+5}'}, '0.0', bold=True)
r_pct = row('% of FY26 India demand', '%', '', {col: f'={L(col)}{HR+5}/{FY26}' for col in (DC, DCP, EV, H2C, H2A, TOT)}, '0.0%')
r_coin = row('Share running at the evening peak', '%', 'DC flat 24x7. EV: weighted share of fleet charging 7-10pm (EV block). H2: part of grid draw.',
             {DC: 0.95, DCP: f'={L(DC)}{HR+7}', EV: None, H2C: 0.50, H2A: f'={L(H2C)}{HR+7}'}, '0%', key=True)
r_pk = row('Evening-peak load (GW)', 'GW', 'Capacity x oversizing x PLF x peak share x grid share / 1,000 (EV: fleet x charger kW x share charging)',
           {col: f'={L(col)}{HR+1}*{L(col)}{HR+2}*{L(col)}{HR+3}*{L(col)}{HR+7}*{L(col)}{HR+4}/1000' for col in (DC, DCP, H2C, H2A)} |
           {EV: f'=SUMPRODUCT({L(2)}{EVB+3}:{L(6)}{EVB+3},{L(2)}{EVB+7}:{L(6)}{EVB+7},{L(2)}{EVB+8}:{L(6)}{EVB+8})/1000000', TOT: f'={L(DC)}{HR+8}+{L(EV)}{HR+8}+{L(H2C)}{HR+8}'}, '0.0', bold=True)
r_pkp = row('% of evening peak', '%', '', {col: f'={L(col)}{HR+8}/{PEAK}' for col in (DC, DCP, EV, H2C, H2A, TOT)}, '0.0%')
r_add = row('Capacity added per year (latest)', 'MW/yr', 'DC: 178MW in H1-26 x2. EV: FY26 sales x charger kW. H2: too early to tell.',
            {DC: 356, EV: f'=SUMPRODUCT({L(2)}{EVB+2}:{L(6)}{EVB+2},{L(2)}{EVB+7}:{L(6)}{EVB+7})/1000'}, '#,##0')
r_adden = row('Energy added per year (bn units)', 'bn units/yr', 'DC: addition x oversizing x PLF x 8,760h. EV: FY26 sales x kWh per vehicle.',
              {DC: f'={L(DC)}{HR+10}*{L(DC)}{HR+2}*{L(DC)}{HR+3}*{HRS}/1000000',
               EV: f'=SUMPRODUCT({L(2)}{EVB+2}:{L(6)}{EVB+2},{L(2)}{EVB+6}:{L(6)}{EVB+6})/1000000000', TOT: f'={L(DC)}{HR+11}+{L(EV)}{HR+11}'}, '0.0', bold=True)
r_gs = row('Share of India\'s annual demand growth', '%', 'Energy added per year / avg annual demand growth FY19-26',
           {col: f'={L(col)}{HR+11}/{GROW}' for col in (DC, EV, TOT)}, '0%', bold=True)
# EV implied PLF and coincidence (formulas need EV block)
M.cell(r_plf, EV, f'={L(EV)}{HR+5}*1000000/({L(EV)}{HR+1}*{HRS})').number_format = '0%'; M.cell(r_plf, EV).font = BLK
M.cell(r_coin, EV, f'={L(EV)}{HR+8}*1000/{L(EV)}{HR+1}').number_format = '0%'; M.cell(r_coin, EV).font = BLK

# ---------------- Green H2 inputs (output basis) ----------------
c(29, 1, 'Green H2 inputs', BOLD)
c(30, 1, 'H2 output capacity (t/yr)'); c(30, 2, 8000, BLUE, '#,##0'); c(30, 3, 862000, BLUE, '#,##0'); c(30, 4, 'Col B: commissioned (Feb-26, MNRE/NGHM). Col C: awarded under SIGHT (19 companies).', NOTE)
c(31, 1, 'Electricity per kg H2 (kWh/kg)'); c(31, 2, 55, BLUE, '0', YEL); c(31, 4, 'Electrolysis + balance of plant, 50-55 typical', NOTE)

# ---------------- EV block (segments across) ----------------
c(EVB - 1, 1, 'EV block (segments across)', BOLD)
segs = ['e2W', 'e3W\n(e-rickshaw + L5)', 'e4W\n(passenger)', 'e-CV\n(goods 4W+)', 'e-bus']
c(EVB, 1, 'Item', HDR, fill=NAVY)
for j, h in enumerate(segs):
    x = c(EVB, 2 + j, h, HDR, fill=NAVY); x.alignment = Alignment(horizontal='center', wrap_text=True)
c(EVB, 7, 'Total', HDR, fill=NAVY); c(EVB, 8, 'Unit', HDR, fill=NAVY); c(EVB, 9, 'Basis / source', HDR, fill=NAVY)
M.row_dimensions[EVB].height = 30
sales_hist = {'e2W': [26837, 44826, 252776, 728214, 948408, 1136674, 1381841],
              'e3W': [90000, 88000, 177000, 401000, 633000, 698000, 830818],
              'e4W': [3000, 5000, 18000, 48000, 91000, 108700, 199952],
              'eCV': [500, 800, 1500, 3000, 6000, 8850, 19648],
              'bus': [600, 500, 1200, 1900, 3600, 3475, 5039]}
evrows = [
    ('Sales FY20-FY25 (cumulative)', [sum(v[:6]) for v in sales_hist.values()], '#,##0', 'units', 'e2W: user data. Others: FY25 from Vahan-based reports; FY20-24 approximate', False),
    ('Sales FY26', [v[6] for v in sales_hist.values()], '#,##0', 'units', 'e2W user data; e3W 830,818, e4W 199,952, e-CV 19,648, e-bus 5,039 (Autocar Pro / IESA / EVStory)', False),
    ('Fleet on road FY26', None, '#,##0', 'units', 'Sum of FY20-26 sales (all within vehicle life)', False),
    ('km per year', [9000, 30000, 12000, 25000, 66000], '#,##0', 'km', 'Assumption', True),
    ('Wh per km (at the wall)', [30, 60, 150, 200, 1200], '#,##0', 'Wh/km', 'Assumption, incl. charging losses', True),
    ('kWh per vehicle per year', None, '#,##0', 'kWh', 'km x Wh/km / 1,000', False),
    ('Charger kW', [0.6, 1.2, 3.3, 7.0, 60.0], '0.0', 'kW', 'Assumption: typical home/depot charger', True),
    ('Share of fleet charging at evening peak', [0.20, 0.25, 0.15, 0.20, 0.30], '0%', '%', 'Assumption: 7-10pm', True),
]
for i, (lab, vals, f, unit, src, key) in enumerate(evrows):
    r = EVB + 1 + i
    c(r, 1, lab)
    for j in range(5):
        col = 2 + j; ltr = L(col)
        if lab == 'Fleet on road FY26': v = f'={ltr}{EVB+1}+{ltr}{EVB+2}'
        elif lab == 'kWh per vehicle per year': v = f'={ltr}{EVB+4}*{ltr}{EVB+5}/1000'
        else: v = vals[j]
        isin = not (isinstance(v, str) and v.startswith('='))
        c(r, col, v, BLUE if isin else BLK, f, YEL if key and isin else None)
    if lab in ('Sales FY20-FY25 (cumulative)', 'Sales FY26', 'Fleet on road FY26'):
        c(r, 7, f'=SUM(B{r}:F{r})', BOLD, '#,##0')
    c(r, 8, unit, NOTE); c(r, 9, src, NOTE)

for col, w in zip('ABCDEFGHI', (44, 16, 16, 16, 16, 16, 18, 10, 90)):
    M.column_dimensions[col].width = w
M.sheet_view.showGridLines = False

# ---------------- Reference: DC data ----------------
R = wb.create_sheet('DC_reference')
R['A1'] = 'Data centre reference data (not used in calculations except via the Model inputs)'; R['A1'].font = TITLE
R['A3'] = 'City-wise, Cushman & Wakefield H1 2026'; R['A3'].font = BOLD
for j, h in enumerate(['City', 'Operational (MW)', 'Upcoming (MW)']):
    x = R.cell(4, 1 + j, h); x.font = HDR; x.fill = NAVY
for i, (ct, o, u) in enumerate([('Mumbai', 890, 1726), ('Chennai', 214, 368), ('Delhi NCR', 183, 387), ('Bengaluru', 162, 100), ('Hyderabad', 151, 710), ('Pune', 133, 258), ('Kolkata', 22, 84)]):
    R.cell(5 + i, 1, ct).font = BLK; R.cell(5 + i, 2, o).font = BLUE; R.cell(5 + i, 3, u).font = BLUE
R.cell(12, 1, 'Headline totals: 1,789MW operational; 3,860MW pipeline (509 UC + 3,351 planned). City figures sum to 1,755 / 3,633 (source gap).').font = NOTE
R['A14'] = 'Player-wise, 2025 (user-supplied; 2026 operator figures from public sources conflict)'; R['A14'].font = BOLD
for j, h in enumerate(['Player', 'Operational 2025', 'Upcoming', 'Planned']):
    x = R.cell(15, 1 + j, h); x.font = HDR; x.fill = NAVY
players = [('STT Global Data Centres India', 224, 326, 550), ('NTT Global Data Centers', 299, 101, 400), ('CtrlS', 156, 805, 961), ('Nxtra by Airtel', 109, 291, 400),
           ('Sify Technologies', 141, 259, 400), ('Amazon Web Services', 112, 388, 500), ('Yotta', 47, 438, 485), ('AdaniConneX', 57, 336, 393),
           ('Princeton Digital Group', 12, 168, 180), ('Techno Digital', 10, 204, 214), ('L&T Cloudfiniti', 15, 186, 200), ('Iron Mountain', 28, 172, 200),
           ('Anant Raj Cloud', 13, 344, 357), ('Reliance Communications', 25, 160, 185), ('Digital Connexion', 12, 988, 1000), ('Lumina', 13, 587, 600), ('Others', 181, 794, 975)]
for i, p in enumerate(players):
    for j, v in enumerate(p): R.cell(16 + i, 1 + j, v).font = BLK if j == 0 else BLUE
tr = 16 + len(players); R.cell(tr, 1, 'Total').font = BOLD
for j in (2, 3, 4): R.cell(tr, j, f'=SUM({L(j)}16:{L(j)}{tr-1})').font = BOLD
R.column_dimensions['A'].width = 34
for col in 'BCD': R.column_dimensions[col].width = 16
R.sheet_view.showGridLines = False
wb.save(OUT); print('saved; rows', rows)
