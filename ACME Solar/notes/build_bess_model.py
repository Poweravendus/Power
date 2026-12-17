# Builds ACME_BESS_Model_Dec26.xlsx: project-wise BESS (battery) model from ACME filings.
# Usage: python3 build_bess_model.py <out.xlsx>
# Does not touch ACME_Solar_Project_List.xlsx.
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.utils import get_column_letter

BASE = 'https://www.acmesolar.in/assets/pdf/'
L = {
    'surya': ('Reg-30, 23-Mar-26 (full size)', 'Stock-Exchange-Disclosures/23.03.2026_Regulation_30_BESS_60MW_Phase1_ACME_Surya.pdf'),
    'live362': ('Press release, 23-Jul-26 (3.62 GWh live)', 'Stock-Exchange-Disclosures/23.07.2026_Press_Release_ACME_Solar_operationalizes_3.62_GWh_Battery_Energy_Storage_System_projects_in_Rajasthan.pdf'),
    'sun': ('Reg-30, 12-Jun-26', 'Stock-Exchange-Disclosures/Update-on-commissioning-of-additional-capacity-of-BESS-project-in-Rajasthan.pdf'),
    'plat': ('PPA press release, 25-Nov-25', 'Stock-Exchange-Disclosures/Intimation25112025.pdf'),
    'hyb': ('Reg-30, 14-Dec-26', 'Stock-Exchange-Disclosures/14.12.2026_Regulation_30_Update_on_commissioning_of_Battery_Energy_Storage_Systems_BESS_Project.pdf'),
    'sigma': ('Reg-30, 30-Nov-26', 'Stock-Exchange-Disclosures/30.11.2026_Regulation_30_Update_on_commissioning_of_Battery_Energy_Storage_System_BESS_Project.pdf'),
    'tata': ('Reg-30, 25-Nov-26', 'Stock-Exchange-Disclosures/25.11.2026_Regulation_30_Update_on_commissioning_of_Battery_Energy_Storage_System_BESS_Project_2.pdf'),
    'gt7': ('Reg-30, 4-Dec-26 (Kelan)', 'Stock-Exchange-Disclosures/04.12.2026_Regulation_30_Update_on_commissioning_of_Battery_Energy_Storage_System_BESS_Project.pdf'),
    'gt7b': ('Reg-30, 27-Nov-26 (Sanawara)', 'Stock-Exchange-Disclosures/27.11.2026_Regulation_30_Update_on_commissioning_of_Battery_Energy_Storage_System_BESS_Project.pdf'),
    'rs6': ('PPA filing, 26-May-26', 'Stock-Exchange-Disclosures/26.05.2026_Regulation_30_Execution_of_Power_Purchase_Agreement.pdf'),
    'gt20': ('PPA press release, 19-Oct-26', 'Stock-Exchange-Disclosures/19.10.2026_Press_Release_ACME_Solar_signs_PPA_for_300_MW_1200_MWh_assured_peak_supply_SECI_FDRE_Project_at_INR_6_per_unit.pdf'),
    'nhpc': ('Press release, 26-Jun-25 (275 MW / 550 MWh)', 'Stock-Exchange-Disclosures/Intimation_Press_Release_ACME_Solar_wins_maiden_Standalone_BESS_project_for_NHPCs_bid_in_AP_with_cumulative_capacity_of_275_MW_550_MWh.pdf'),
    'suryo': ('Reg-30, 27-Aug-26', 'Stock-Exchange-Disclosures/Intimation27082026_Update_on_Commissioning_of_Battery_Energy_Storage_System_(BESS)_project_in_Rajasthan.pdf'),
    'oct1': ('Press release, 1-Oct-26 (4.96 GWh live)', 'Stock-Exchange-Disclosures/01.10.2026_Press_Release_ACME_Solar_operationalizes_additional_cumulative_BESS_capacity_of_107.36_MW_437.49_MWh_in_Rajasthan.pdf'),
    'deck': ('Q2 FY27 investor presentation', 'Results-and-Presentations/Investors-Presentation/Q2_FY_27_Investor_Presentation.pdf'),
}

# name, gen MW, BESS MW (ACME), MWh contracted (ACME), MWh Project Data, MWh Key Sheet table,
# live 30-Sep MW, MWh, live latest MW, MWh, latest COD, source key, note
N = None
UC = [
    ('Acme Surya Power', 250, 250, 1103.392, 1100, 1103.392, 250, 1103.392, 250, 1103.392, 'Fully live by Jul-26', 'surya',
     'Fully live per 23-Jul-26 press release (3.62 GWh = Surya + Sun + Suryodaya). Solar still under installation. Key Sheet uses 245.5 MW from a media report.'),
    ('Acme Sun Power', 320, 300, 1404.32, 1408, 1409.34, 300, 1404.32, 300, 1404.32, '14-Jun-26', 'sun',
     'Key Sheet 1,409.34 MWh is the earlier planned size. Solar still under installation.'),
    ('Acme Renewtech (hybrid, no BESS)', 300, N, N, 0, '–', 0, 0, 0, 0, '–', N, 'No BESS in configuration.'),
    ('Acme Platinum Urja', 350, N, N, 600, 'n.d.', 0, 0, 0, 0, '–', 'plat',
     '200 MW part has 100 MW / 400 MWh ESS (PPA 25-Nov-25); 150 MW part not disclosed. Project Data ~600 MWh used.'),
    ('Acme Venus Urja', 400, N, N, 1760, 'n.d.', 0, 0, 0, 0, '–', N, 'Project Data (scaled from Surya, 4.4 MWh per MW).'),
    ('Acme Hybrid Urja', 280, 280, 1120, 1232, 'n.d.', 0, 0, 89.37, 357.48, '16-Dec-26', 'hyb',
     'Installed 1,316 MWh. Live: 255.12 MWh (COD 27-Nov-26) + 102.36 MWh (COD 16-Dec-26).'),
    ('ACME Sigma Urja (NHPC)', 250, 250, 1069, 1100, 1069, 53.73, 222.969, 211.03, 882.585, '2-Dec-26', 'sigma',
     'Installed 1,150 MWh. Separately, 57.69 MW of FDRE capacity declared COD 21-Nov-26 (Reg-30, 19-Nov-26).'),
    ('ACME Sigma Urja (Tata Power-D)', 50, 50, 209, 220, 'n.d.', 0, 0, 50.36, 209.032, '26-Nov-26', 'tata',
     'Fully live. Installed 225.7 MWh.'),
    ('Acme Urja One (SECI)', 380, N, N, 1500, 'n.d.', 0, 0, 0, 0, '–', N, 'Project Data.'),
    ('Acme Urja One (NHPC)', 250, N, N, 750, 'n.d.', 0, 0, 0, 0, '–', N, 'Project Data.'),
    ('ACME Greentech Seventh', 450, 450, 1800.166, 2000, 1200, 159.58, 638.32, 335.08, 1340.32, '6-Dec-26', 'gt7',
     'Two PPAs: Kelan 300 MW / 1,200 MWh (live 282.12 MW / 1,128.48 MWh, COD 6-Dec-26) + Sanawara 150 MW / 600.166 MWh '
     '(live 52.96 MW / 211.84 MWh, COD 29-Nov-26, Reg-30 27-Nov-26). Installed 1,581 + 803.5 MWh. Key Sheet table has Kelan only.'),
    ('ACME Renewtech Sixth', 300, 300, 1200, 1333.333, 1200, 0, 0, 0, 0, '–', 'rs6',
     'ACME PPA filing confirms 300 MW / 1,200 MWh (Key Sheet cites a media report).'),
    ('ACME Renewtech Fifth (hybrid, no BESS)', 300, N, N, 0, '–', 0, 0, 0, 0, '–', N, 'No BESS (Project Data "Renewtech Second").'),
    ('ACME Marigold Urja (REMCL)', 130, N, N, 1550, 'n.d.', 0, 0, 0, 0, '–', N, 'Project Data ~1,500–1,600 MWh (mid-point).'),
    ('ACME Greentech Twenty', 300, 300, 1200, 1333.333, 1200, 0, 0, 0, 0, '–', 'gt20', ''),
    ('ACME Greentech Ninth (standalone)', 0, 225, 450, N, 450, 0, 0, 0, 0, '–', 'nhpc',
     'Standalone BESS, NHPC capacity-charge PPA (2 hours). Release gives 275 MW / 550 MWh in total, Tenth 50 MW / 100 MWh.'),
    ('ACME Greentech Tenth (standalone)', 0, 50, 100, N, 100, 0, 0, 0, 0, '–', 'nhpc', 'As above.'),
]
OP = [
    ('ACME Suryodaya (standalone, memo)', 0, 300, 1354.224, N, 1354.224, 300, 1354.224, 300, 1354.224, '29-Aug-26', 'suryo',
     'No long-term PPA (deck: ~1,300 MWh yet to be allocated). Not part of the 8,370 MW generation portfolio.'),
]
PIPE = [
    ('Acme Alpha Renewables', 150, N, N, 170.51, 'none', 0, 0, 0, 0, '–', N, 'Project Data. Key Sheet table says no BESS.'),
    ('Acme Omega Urja (solar, no BESS)', 300, N, N, 0, '–', 0, 0, 0, 0, '–', N, 'Plain solar, no BESS.'),
    ('Acme Marigold Urja (NTPC)', 400, N, N, 1760, 'n.d.', 0, 0, 0, 0, '–', N, 'Project Data (scaled from Surya).'),
    ('Acme Greentech Sixteen', 220, N, N, 500, 'n.d.', 0, 0, 0, 0, '–', N, 'Project Data row "Renewtech Fourth" (~500 MWh).'),
]

HDR = ['Project', 'Gen MW (contracted)', 'BESS MW – ACME', 'BESS MWh – ACME (contracted)', 'BESS MWh – Project Data',
       'BESS MWh – Key Sheet table', 'MWh used', 'Basis', 'MW used', 'Live 30-Sep-26 MW', 'Live 30-Sep-26 MWh',
       'Live latest MW', 'Live latest MWh', 'Latest COD', 'Still to commission MWh', '% live', 'Source', 'Notes']
# columns B..S
COL = {h: get_column_letter(i + 2) for i, h in enumerate(HDR)}

wb = Workbook()
ws = wb.active
ws.title = 'BESS'
ws.sheet_view.showGridlines = False
F = lambda **k: Font(name='Arial', size=9, **k)
BLUE = '0000FF'
NUM = '#,##0_);(#,##0)'
thin = Side(style='thin', color='808080')

def put(r, c, v, bold=False, color=None, fmt=None, wrap=False, italic=False):
    cell = ws[f'{c}{r}']
    cell.value = v
    cell.font = F(bold=bold, color=color, italic=italic)
    if fmt: cell.number_format = fmt
    elif isinstance(v, (int, float)) or (isinstance(v, str) and v.startswith('=')): cell.number_format = NUM
    if wrap: cell.alignment = Alignment(wrap_text=True, vertical='top')
    return cell

r = 2
put(r, 'B', 'ACME Solar – BESS (battery) model, project-wise', bold=True); r += 1
put(r, 'B', 'ACME filings up to 14-Dec-26. Blue = input from source; black = formula. MWh = contracted (discharge) MWh. '
            '"MWh used" = ACME filing where disclosed, else Project Data. MW used = ACME MW, else MWh ÷ 4.', italic=True); r += 2
hr = r
for h in HDR:
    put(r, COL[h], h, bold=True, wrap=True)
    ws[f'{COL[h]}{r}'].border = Border(bottom=thin)
ws.row_dimensions[r].height = 36
r += 1

def section(title, rows):
    global r
    put(r, 'B', title, bold=True); r += 1
    first = r
    for (name, gen, mw, mwh, pd, ks, l30mw, l30mwh, lmw, lmwh, cod, src, note) in rows:
        put(r, COL['Project'], name)
        for h, v in [('Gen MW (contracted)', gen), ('BESS MW – ACME', mw), ('BESS MWh – ACME (contracted)', mwh),
                     ('BESS MWh – Project Data', pd), ('BESS MWh – Key Sheet table', ks), ('Live 30-Sep-26 MW', l30mw),
                     ('Live 30-Sep-26 MWh', l30mwh), ('Live latest MW', lmw), ('Live latest MWh', lmwh)]:
            if v is not None: put(r, COL[h], v, color=BLUE)
        put(r, COL['Latest COD'], cod, color=BLUE)
        e, fcol, g = COL['BESS MW – ACME'], COL['BESS MWh – ACME (contracted)'], COL['BESS MWh – Project Data']
        put(r, COL['MWh used'], f'=IF({fcol}{r}<>"",{fcol}{r},{g}{r})')
        put(r, COL['Basis'], f'=IF({fcol}{r}<>"","ACME","Project Data")')
        put(r, COL['MW used'], f'=IF({e}{r}<>"",{e}{r},{COL["MWh used"]}{r}/4)')
        put(r, COL['Still to commission MWh'], f'={COL["MWh used"]}{r}-{COL["Live latest MWh"]}{r}')
        put(r, COL['% live'], f'=IFERROR({COL["Live latest MWh"]}{r}/{COL["MWh used"]}{r},0)', fmt='0%')
        if src:
            c = put(r, COL['Source'], L[src][0], color='0563C1')
            c.hyperlink = BASE + L[src][1]
        put(r, COL['Notes'], note, wrap=False)
        r += 1
    last = r - 1
    put(r, 'B', 'Sub total', bold=True)
    for h in ['Gen MW (contracted)', 'MWh used', 'MW used', 'Live 30-Sep-26 MW', 'Live 30-Sep-26 MWh', 'Live latest MW',
              'Live latest MWh', 'Still to commission MWh']:
        put(r, COL[h], f'=SUM({COL[h]}{first}:{COL[h]}{last})', bold=True)
        ws[f'{COL[h]}{r}'].border = Border(top=thin)
    put(r, COL['% live'], f'=IFERROR({COL["Live latest MWh"]}{r}/{COL["MWh used"]}{r},0)', bold=True, fmt='0%')
    sub = r
    r += 2
    return first, last, sub

uc = section('Under construction – PPA signed (incl. partly commissioned)', UC)
op = section('Operating standalone BESS (not in generation portfolio)', OP)
pp = section('Pipeline – LoA in Q2 FY27 deck (Alpha, Marigold NTPC, Greentech Sixteen have since signed PPAs)', PIPE)

put(r, 'B', 'Total (UC + standalone + pipeline)', bold=True)
for h in ['Gen MW (contracted)', 'MWh used', 'MW used', 'Live 30-Sep-26 MW', 'Live 30-Sep-26 MWh', 'Live latest MW',
          'Live latest MWh', 'Still to commission MWh']:
    put(r, COL[h], f'={COL[h]}{uc[2]}+{COL[h]}{op[2]}+{COL[h]}{pp[2]}', bold=True)
    ws[f'{COL[h]}{r}'].border = Border(top=thin, bottom=thin)
put(r, COL['% live'], f'=IFERROR({COL["Live latest MWh"]}{r}/{COL["MWh used"]}{r},0)', bold=True, fmt='0%')
tot = r
r += 2
put(r, 'B', 'Memo (not in totals): Project Data also lists "SPV 1" – 50 MW FDRE, 400 MWh – which is not on the Key Sheet, '
            'the Q2 FY27 deck or the 1-Dec-26 update.', italic=True)
r += 3

# ---- Reconciliation ----
put(r, 'B', 'Reconciliation to ACME', bold=True); r += 1
for c, h in zip(['B', 'E', 'F', 'G', 'H'], ['Item', 'Model', 'Compare to', 'Difference', 'Source / comment']):
    put(r, c, h, bold=True); ws[f'{c}{r}'].border = Border(bottom=thin)
r += 1
U, Lw, Lx, M30, MU = COL['MWh used'], COL['Live latest MWh'], COL['Live latest MW'], COL['Live 30-Sep-26 MWh'], COL['MW used']
s1 = uc[0]  # Surya row, s1+1 Sun
sy = op[0]  # Suryodaya
rec = [
    ('BESS in UC PPA-signed projects (MWh)', f'={U}{uc[2]}', 17000, 'deck', '"~17 GWh" – deck p.5 / p.30; gap likely because ACME counts installed MWh (filed installed sizes are 8–34% above contracted)'),
    ('BESS in pipeline (MWh)', f'={U}{pp[2]}', 2300, 'deck', '"~2.3 GWh" – deck p.31'),
    ('Portfolio BESS incl. Suryodaya (MWh)', f'={U}{tot}', 20000, 'deck', '"~20 GWh" – deck p.23 / p.26'),
    ('Live at 30-Sep-26 – all batteries (MWh)', f'={M30}{tot}', 4960, 'oct1', '4.96 GWh incl. 30-Sep phases; ACME figure looks installed-basis'),
    ('Live at 30-Sep-26 – fully commissioned only (MWh)', f'={M30}{s1}+{M30}{s1+1}+{M30}{sy}', 3866.956, None,
     'Compared with Key Sheet Operational column (3,867 MWh)'),
    ('Live at 30-Sep-26 – fully commissioned only (MW)', f'={COL["Live 30-Sep-26 MW"]}{s1}+{COL["Live 30-Sep-26 MW"]}{s1+1}+{COL["Live 30-Sep-26 MW"]}{sy}', 845.536, None,
     'Compared with Key Sheet Operational column (845.5 MW)'),
    ('Live latest, to 16-Dec-26 (MWh)', f'={Lw}{tot}', None, None, 'No ACME total published after 1-Oct-26'),
]
for item, model, acme, src, comment in rec:
    put(r, 'B', item)
    put(r, 'E', model)
    if acme is not None:
        put(r, 'F', acme, color=BLUE)
        put(r, 'G', f'=E{r}-F{r}')
    c = put(r, 'H', comment)
    if src:
        c.hyperlink = BASE + L[src][1]; c.font = F(color='0563C1')
    r += 1

# ---- formatting per user standard (Arial 9, row 12, col 8, col A 2, no gridlines) ----
for row in ws.iter_rows(min_row=1, max_row=r + 2, min_col=1, max_col=20):
    for c in row:
        if c.font is None or c.font.name != 'Arial':
            c.font = F()
for i in range(1, r + 3):
    if i != hr:
        ws.row_dimensions[i].height = 12
for i in range(1, 21):
    ws.column_dimensions[get_column_letter(i)].width = 8
ws.column_dimensions['A'].width = 2
ws.column_dimensions['B'].width = 30   # project names
ws.column_dimensions[COL['Source']].width = 34
ws.column_dimensions[COL['Notes']].width = 90
ws.freeze_panes = f'C{hr + 1}'
wb.save(sys.argv[1])
print('saved', sys.argv[1], 'total row', tot)
