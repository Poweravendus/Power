# Takes the BESS tab of ACME_Solar_Project_List.xlsx as a separate workbook and updates it
# with ACME filings to 14-Dec-26. The project list workbook itself is not changed.
# Usage: python3 update_bess_tab.py <ACME_Solar_Project_List.xlsx> <recalculated copy for cached values> <out.xlsx>
import sys
import openpyxl
from openpyxl.styles import Font, PatternFill
from copy import copy

src, cached, out = sys.argv[1:4]
wb = openpyxl.load_workbook(src)
vals = openpyxl.load_workbook(cached, data_only=True)['BESS']
ws = wb['BESS']

# 1. Links to other tabs -> values (so the file stands alone)
for row in ws.iter_rows():
    for c in row:
        if isinstance(c.value, str) and c.value.startswith('=') and '!' in c.value:
            c.value = vals[c.coordinate].value
            f = copy(c.font); f.color = '000000'; c.font = f
for name in list(wb.sheetnames):
    if name != 'BESS':
        del wb[name]

BASE = 'https://www.acmesolar.in/assets/pdf/Stock-Exchange-Disclosures/'
SRC = {
    'kbu': ('ACME Key Business Update, 1-Dec-26', '01.12.2026_Press_Release_ACME_Solar_Key_Business_Update.pdf'),
    'surya': ('Reg-30, 23-Mar-26 (Surya full size)', '23.03.2026_Regulation_30_BESS_60MW_Phase1_ACME_Surya.pdf'),
    'live362': ('Press release, 23-Jul-26 (3.62 GWh live)', '23.07.2026_Press_Release_ACME_Solar_operationalizes_3.62_GWh_Battery_Energy_Storage_System_projects_in_Rajasthan.pdf'),
    'sun': ('Reg-30, 12-Jun-26 (Sun full)', 'Update-on-commissioning-of-additional-capacity-of-BESS-project-in-Rajasthan.pdf'),
    'hyb1': ('Reg-30, 26-Nov-26 (Hybrid Urja)', '26.11.2026_Regulation_30_Commissioning_of_Battery_Energy_Storage_Systems_BESS_Project.pdf'),
    'hyb2': ('Reg-30, 14-Dec-26 (Hybrid Urja)', '14.12.2026_Regulation_30_Update_on_commissioning_of_Battery_Energy_Storage_Systems_BESS_Project.pdf'),
    'sigma': ('Reg-30, 30-Nov-26 (Sigma NHPC)', '30.11.2026_Regulation_30_Update_on_commissioning_of_Battery_Energy_Storage_System_BESS_Project.pdf'),
    'tata': ('Reg-30, 25-Nov-26 (Sigma Tata)', '25.11.2026_Regulation_30_Update_on_commissioning_of_Battery_Energy_Storage_System_BESS_Project_2.pdf'),
    'kelan': ('Reg-30, 4-Dec-26 (Greentech Seventh, Kelan)', '04.12.2026_Regulation_30_Update_on_commissioning_of_Battery_Energy_Storage_System_BESS_Project.pdf'),
    'sanawara': ('Reg-30, 27-Nov-26 (Greentech Seventh, Sanawara)', '27.11.2026_Regulation_30_Update_on_commissioning_of_Battery_Energy_Storage_System_BESS_Project.pdf'),
    'rs6': ('PPA filing, 26-May-26 (Renewtech Sixth)', '26.05.2026_Regulation_30_Execution_of_Power_Purchase_Agreement.pdf'),
    'gt20': ('PPA press release, 19-Oct-26 (Greentech Twenty)', '19.10.2026_Press_Release_ACME_Solar_signs_PPA_for_300_MW_1200_MWh_assured_peak_supply_SECI_FDRE_Project_at_INR_6_per_unit.pdf'),
    'nhpc': ('Press release, 26-Jun-25 (Ninth/Tenth 275 MW / 550 MWh)', 'Intimation_Press_Release_ACME_Solar_wins_maiden_Standalone_BESS_project_for_NHPCs_bid_in_AP_with_cumulative_capacity_of_275_MW_550_MWh.pdf'),
    'suryo': ('Reg-30, 27-Aug-26 (Suryodaya full)', 'Intimation27082026_Update_on_Commissioning_of_Battery_Energy_Storage_System_(BESS)_project_in_Rajasthan.pdf'),
    'plat': ('PPA release, 25-Nov-25 (Platinum 200 MW part)', 'Intimation25112025.pdf'),
    'renew': ('Reg-30, 26-Nov-26 (Renewtech solar)', '26.11.2026_Regulation_30_Update_on_commissioning_of_Solar_component_of_the_Hybrid_Power_Project.pdf'),
    'alpha': ('PPA filing, 18-Nov-26 (Alpha)', '18.11.2026_Execution_of_Power_Purchase_Agreement.pdf'),
    'mntpc': ('PPA filing, 28-Oct-26 (Marigold NTPC)', '28.10.2026_Regulation_30_Execution_of_Power_Purchase_Agreement.pdf'),
    'g16': ('PPA filing, 16-Nov-26 (Greentech Sixteen)', '16.11.2026_Execution_of_Power_Purchase_Agreement.pdf'),
}
YEL = PatternFill('solid', fgColor='FFFF99')
log = []

def setv(cell, new, src=None, blue=True):
    c = ws[cell]
    old = c.value
    if old == new:
        return
    c.value = new
    c.fill = YEL
    f = copy(c.font)
    f.color = '0000FF' if blue and not (isinstance(new, str) and new.startswith('=')) else '000000'
    c.font = f
    log.append((cell, old, new, src))

# ---- Section 1: portfolio summary ----
setv('C5', 6982, 'kbu')
setv('E5', '1-Dec-26', 'kbu')
setv('H5', 'Installed operational BESS 6,982 MWh per ACME Key Business Update (1-Dec-26); was ~5.24 GWh in Q2 FY27 deck (28-Oct-26). '
           'Installed basis – ties to the sum of installed MWh in Reg-30 filings to 30-Nov-26 (row 77).', 'kbu')
setv('D30', 5.24, None)                 # was =C5/1000; keeps the Q2 FY27 figure now that C5 is Dec-26
setv('F14', '=D30*1000-C14', None)      # Q2 addition, unchanged at 1,619

# ---- Section 5: project-wise ----
setv('I46', 250, 'surya'); setv('J46', 1103.392 / 250, 'surya')
setv('P46', '250 MW / 1,103.392 MWh (Reg-30, 23-Mar-26 gives full size); fully live per ACME release 23-Jul-26 '
            '(3.62 GWh = Surya + Sun + Suryodaya). Earlier 245.536 MW was a media figure.', 'live362')
setv('J47', 1404.32 / 300, 'sun'); setv('N47', 1404.32, 'sun'); setv('O47', '14-Jun-26 (COD, full)', 'sun')
setv('P47', '300 MW / 1,404.32 MWh fully commissioned 12-Jun-26, COD 14-Jun-26 (Reg-30, 12-Jun-26). 1,409.34 was the earlier planned size.', 'sun')
setv('P48', 'Hybrid (solar+wind) – BESS not disclosed; 250.05 MW of 300 MW solar commissioned (Reg-30, 26-Nov-26).', 'renew')
setv('P49', 'Solar + ESS (SECI). ACME discloses 100 MW / 400 MWh ESS for the 200 MW part (PPA 25-Nov-25); 150 MW part n.d. – '
            'kept n.d. so col M covers the whole project; indicative only.', 'plat')
setv('G51', 'Partial', 'hyb1'); setv('I51', 280, 'hyb1'); setv('J51', 4, 'hyb1'); setv('N51', 357.48, 'hyb2')
setv('O51', '16-Dec-26 (partial)', 'hyb2')
setv('P51', '280 MW / 1,120 MWh contracted (1,316 installed). 89.37 MW / 357.48 MWh live: COD 27-Nov-26 and 16-Dec-26 '
            '(Reg-30, 26-Nov & 14-Dec-26).', 'hyb2')
setv('N52', 882.585, 'sigma'); setv('O52', '2-Dec-26 (partial)', 'sigma')
setv('P52', '250 MW / 1,069 MWh contracted (1,150 installed) at Neemri, Chittorgarh; 211.03 MW / 882.585 MWh live, latest COD '
            '2-Dec-26 (Reg-30, 30-Nov-26). 57.69 MW of FDRE capacity COD 21-Nov-26 (Reg-30, 19-Nov-26).', 'sigma')
setv('I53', 50, 'tata'); setv('J53', 209 / 50, 'tata'); setv('N53', 209.032, 'tata'); setv('O53', '26-Nov-26 (full)', 'tata')
setv('P53', '50 MW / 209 MWh contracted (220 installed); fully live, COD 22-Nov & 26-Nov-26 (Reg-30, 20-Nov & 25-Nov-26).', 'tata')
setv('I56', 450, 'sanawara'); setv('J56', 1800.166 / 450, 'sanawara'); setv('N56', 1340.32, 'kelan'); setv('O56', '6-Dec-26 (partial)', 'kelan')
setv('P56', 'Two PPAs with SJVN: Kelan 300 MW / 1,200 MWh (1,581 installed) – 282.12 MW / 1,128.48 MWh live, COD 6-Dec-26 '
            '(Reg-30, 4-Dec-26); Sanawara 150 MW / 600.166 MWh (803.5 installed) – 52.96 MW / 211.84 MWh live, COD 29-Nov-26 '
            '(Reg-30, 27-Nov-26).', 'kelan')
setv('P57', 'SECI assured peak: 300 MW / 1,200 MWh per ACME PPA filing (Reg-30, 26-May-26).', 'rs6')
setv('P59', '450 MWh; 225 MW = 275 MW total less Tenth 50 MW, per ACME release 26-Jun-25 (275 MW / 550 MWh).', 'nhpc')
setv('P60', '50 MW / 100 MWh per ACME release 26-Jun-25.', 'nhpc')
setv('P62', 'SECI assured peak at INR 6.00: 300 MW / 1,200 MWh per ACME PPA press release 19-Oct-26.', 'gt20')
setv('F64', 'Signed (18-Nov-26)', 'alpha'); setv('F66', 'Signed (28-Oct-26)', 'mntpc'); setv('F67', 'Signed (16-Nov-26)', 'g16')
setv('B63', 'Pipeline – LoA in Q2 FY27 deck (1,070 MW; deck: ~2.3 GWh BESS). Alpha, Marigold NTPC, Greentech Sixteen have since signed PPAs')
setv('P69', 'ACME Suryodaya: 300 MW / 1,354.224 MWh fully commissioned 27-Aug-26 (Reg-30, 27-Aug-26); no LT PPA – short-term peak sales.', 'suryo')
setv('B76', 'Total BESS commissioned to date per filings (col N, contracted basis) vs ACME total (row 5, installed basis)', None, blue=False)
setv('P76', 'Filings to 14-Dec-26, contracted (discharge) basis. ACME totals are installed basis – see row 77.', None)
setv('B77', 'Commissioned to date – installed basis per filings (vs ACME 1-Dec-26: 6,982 MWh)', 'kbu', blue=False)
setv('N77', '=1103.392+1404.32+1354.224+952.898+225.675+420.36+1481.44+240.72', 'kbu')
setv('K77', '=N77-C5', None)
setv('P77', 'Surya + Sun + Suryodaya + Sigma 952.9 + Sigma Tata 225.7 + Hybrid Urja 420.4 + Kelan 1,481.4 + Sanawara 240.7 (installed). '
            'At 30-Nov-26 the same sum is 6,982.47 = ACME 6,982; gap = Kelan 80.24 (4-Dec) + Hybrid Urja 120.36 (14-Dec).', 'kbu')
setv('B80', 'Note: BESS MW / MWh for Surya, Sun, Hybrid Urja, Sigma (both), Greentech Seventh, Suryodaya, Renewtech Sixth, Greentech Twenty '
            'and Ninth/Tenth are from ACME filings/releases (checked against acmesolar.in PDFs, Dec-26). Others undisclosed – col M is an '
            'indicative pro-rata of the deck aggregate. Deck ~17 / ~2.3 GWh look installed-basis while col K is contracted, so col M is '
            'somewhat overstated.', None, blue=False)
setv('E92', 'Partially commissioned (250.05 MW of 300 MW)', 'renew')
setv('B96', 'Post-deck: Hybrid Urja (BESS from 27-Nov-26) and Sigma Tata (BESS fully live 26-Nov-26) are also partly commissioned.', 'hyb1', blue=False)
setv('B2', ws['B2'].value + ' Updated 17-Dec-26 with ACME filings to 14-Dec-26: changed cells shaded yellow, listed in section 8. '
           'Links to the ACME Projects tab are now values.', None, blue=False)

# ---- Section 8: change log ----
r = 99
ws[f'B{r}'] = '8. CHANGE LOG – 17-Dec-26'; ws[f'B{r}'].font = Font(name='Arial', size=9, bold=True)
r += 1
for col, h in zip('BCDE', ['Cell', 'Old', 'New', 'Source']):
    ws[f'{col}{r}'] = h; ws[f'{col}{r}'].font = Font(name='Arial', size=9, bold=True)
r += 1
for cell, old, new, s in log:
    if cell in ('B2', 'B80'):
        continue
    def short(x):
        if isinstance(x, float): return round(x, 3)
        if isinstance(x, str) and x.startswith('='): x = 'formula ' + x
        return (str(x)[:60] + '…') if isinstance(x, str) and len(str(x)) > 60 else x
    ws[f'B{r}'] = cell; ws[f'C{r}'] = short(old); ws[f'D{r}'] = short(new)
    for col in 'BCD': ws[f'{col}{r}'].font = Font(name='Arial', size=9)
    if s:
        ws[f'E{r}'] = SRC[s][0]; ws[f'E{r}'].hyperlink = BASE + SRC[s][1]
        ws[f'E{r}'].font = Font(name='Arial', size=9, color='0563C1')
    ws.row_dimensions[r].height = 12
    r += 1
wb.save(out)
print('changes', len(log), 'saved', out)
