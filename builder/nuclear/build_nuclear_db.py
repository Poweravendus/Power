"""Nuclear database (unit level), house format. Output: /home/user/Power/Nuclear_Database.xlsx"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as gl

OUT = '/home/user/Power/Nuclear_Database.xlsx'
F = Font(name='Arial', size=9); FB = Font(name='Arial', size=9, bold=True); FW = Font(name='Arial', size=9, bold=True, color='FFFFFF')
FT = Font(name='Arial', size=10, bold=True, color='C00000'); FBL = Font(name='Arial', size=9, color='0000FF'); FI = Font(name='Arial', size=8, italic=True, color='595959')
NAVY = PatternFill('solid', fgColor='336699'); T1 = PatternFill('solid', fgColor='E4ECF5'); T2 = PatternFill('solid', fgColor='C9D7E8'); SEC = PatternFill('solid', fgColor='ADC1D6')
thin = Side(style='thin', color='BFBFBF')

wb = openpyxl.Workbook(); wb.remove(wb.active)

def sheet(name, title, note, header, rows, widths, num_cols=(), input_cols=(), sec_rows=()):
    ws = wb.create_sheet(name); ws.sheet_view.showGridLines = False
    ws.column_dimensions['A'].width = 2
    ws['B1'] = title; ws['B1'].font = FT
    ws['B2'] = note; ws['B2'].font = FI
    for j, h in enumerate(header):
        c = ws.cell(4, j + 2, h); c.font = FW; c.fill = NAVY; c.alignment = Alignment(wrap_text=True, vertical='center', horizontal='left' if j == 0 else 'center')
    ws.row_dimensions[4].height = 30
    for i, r in enumerate(rows):
        rr = 5 + i
        for j, v in enumerate(r):
            c = ws.cell(rr, j + 2, v); c.font = FB if i in sec_rows else F
            c.fill = SEC if i in sec_rows else (T1 if i % 2 == 0 else T2)
            c.border = Border(bottom=thin)
            if j in input_cols and i not in sec_rows: c.font = FBL
            if j in num_cols and isinstance(v, (int, float)):
                c.number_format = '#,##0' if (isinstance(v, int) or abs(v) >= 100) else '0.0'; c.alignment = Alignment(horizontal='right')
            else:
                c.alignment = Alignment(wrap_text=True, vertical='top')
    for j, w in enumerate(widths): ws.column_dimensions[gl(j + 2)].width = w
    ws.freeze_panes = 'C5'
    return ws

# 1. Operating fleet
op = [
 ('Tarapur (TAPS)', 'TAPS-1', 'Maharashtra', 'BWR', 160, 'NPCIL', 1969), ('Tarapur (TAPS)', 'TAPS-2', 'Maharashtra', 'BWR', 160, 'NPCIL', 1969),
 ('Tarapur (TAPS)', 'TAPS-3', 'Maharashtra', 'PHWR', 540, 'NPCIL', 2006), ('Tarapur (TAPS)', 'TAPS-4', 'Maharashtra', 'PHWR', 540, 'NPCIL', 2005),
 ('Rawatbhata (RAPS/RAPP)', 'RAPS-2', 'Rajasthan', 'PHWR', 200, 'NPCIL', 1981), ('Rawatbhata (RAPS/RAPP)', 'RAPS-3', 'Rajasthan', 'PHWR', 220, 'NPCIL', 2000),
 ('Rawatbhata (RAPS/RAPP)', 'RAPS-4', 'Rajasthan', 'PHWR', 220, 'NPCIL', 2000), ('Rawatbhata (RAPS/RAPP)', 'RAPS-5', 'Rajasthan', 'PHWR', 220, 'NPCIL', 2010),
 ('Rawatbhata (RAPS/RAPP)', 'RAPS-6', 'Rajasthan', 'PHWR', 220, 'NPCIL', 2010), ('Rawatbhata (RAPS/RAPP)', 'RAPP-7', 'Rajasthan', 'PHWR (700)', 700, 'NPCIL', 2025),
 ('Kalpakkam (MAPS)', 'MAPS-1', 'Tamil Nadu', 'PHWR', 220, 'NPCIL', 1984), ('Kalpakkam (MAPS)', 'MAPS-2', 'Tamil Nadu', 'PHWR', 220, 'NPCIL', 1986),
 ('Narora (NAPS)', 'NAPS-1', 'Uttar Pradesh', 'PHWR', 220, 'NPCIL', 1991), ('Narora (NAPS)', 'NAPS-2', 'Uttar Pradesh', 'PHWR', 220, 'NPCIL', 1992),
 ('Kakrapar (KAPS/KAPP)', 'KAPS-1', 'Gujarat', 'PHWR', 220, 'NPCIL', 1993), ('Kakrapar (KAPS/KAPP)', 'KAPS-2', 'Gujarat', 'PHWR', 220, 'NPCIL', 1995),
 ('Kakrapar (KAPS/KAPP)', 'KAPP-3', 'Gujarat', 'PHWR (700)', 700, 'NPCIL', 2023), ('Kakrapar (KAPS/KAPP)', 'KAPP-4', 'Gujarat', 'PHWR (700)', 700, 'NPCIL', 2024),
 ('Kaiga', 'Kaiga-1', 'Karnataka', 'PHWR', 220, 'NPCIL', 2000), ('Kaiga', 'Kaiga-2', 'Karnataka', 'PHWR', 220, 'NPCIL', 2000),
 ('Kaiga', 'Kaiga-3', 'Karnataka', 'PHWR', 220, 'NPCIL', 2007), ('Kaiga', 'Kaiga-4', 'Karnataka', 'PHWR', 220, 'NPCIL', 2011),
 ('Kudankulam (KKNPP)', 'KKNPP-1', 'Tamil Nadu', 'VVER-1000 (Russia)', 1000, 'NPCIL', 2014), ('Kudankulam (KKNPP)', 'KKNPP-2', 'Tamil Nadu', 'VVER-1000 (Russia)', 1000, 'NPCIL', 2017)]
rows = [list(r) for r in op] + [['Total (24 reactors)', '', '', '', sum(r[4] for r in op), '', '']]
sheet('Nuc_Operating', 'India - operating nuclear reactors (24 units, 8,780MW)',
      'Source: NPCIL, DAE (PIB), World Nuclear Association reactor database. Year = commercial operation. Excludes RAPS-1 (100MW, long-term shutdown). Highest operating capacity at one time: ~8,066MW (DAE year-end review 2026).',
      ['Station', 'Unit', 'State', 'Type', 'MW', 'Operator', 'Commercial operation (year)'], rows, [24, 11, 14, 18, 8, 9, 14], num_cols=(4, 6), sec_rows=(len(rows) - 1,))

# 2. Pipeline
pipe = [
 ['UNDER CONSTRUCTION (~6.6GW)', '', '', '', '', '', '', '', ''],
 ['RAPP-8', 'Rawatbhata, Rajasthan', 'PHWR 700', 700, 'NPCIL', '2011', "Mar'27 (CEA)", 'FY28', 'Sister unit RAPP-7 commercial Apr-25'],
 ['PFBR', 'Kalpakkam, Tamil Nadu', 'Fast breeder 500', 500, 'BHAVINI', '2004', "Criticality 6-Apr-26; completion target Dec-26", 'FY28', 'First-of-a-kind; power ramp-up after criticality'],
 ['KKNPP-3', 'Kudankulam, Tamil Nadu', 'VVER-1000', 1000, 'NPCIL', '2017', "2026-27 (minister, Feb-26); 2030 (parl. committee)", 'FY29', '81% physical progress (units 3-4, Jan-26); commissioning activities from Apr-26'],
 ['KKNPP-4', 'Kudankulam, Tamil Nadu', 'VVER-1000', 1000, 'NPCIL', '2017', "2027-28 (NPCIL); 2030 (parl. committee)", 'FY30', ''],
 ['KKNPP-5', 'Kudankulam, Tamil Nadu', 'VVER-1000', 1000, 'NPCIL', '2021', '2030 (minister, Feb-26)', 'FY32', ''],
 ['KKNPP-6', 'Kudankulam, Tamil Nadu', 'VVER-1000', 1000, 'NPCIL', '2022', '2030 (minister, Feb-26)', 'FY33', ''],
 ['GHAVP-1', 'Gorakhpur, Haryana', 'PHWR 700', 700, 'NPCIL', 'Aug-26 (first pour, ECCS pit)', "Commercial Mar-31 (govt target, 2025)", 'FY33', '~6 years from first pour (DAE reply, Aug-26)'],
 ['GHAVP-2', 'Gorakhpur, Haryana', 'PHWR 700', 700, 'NPCIL', '', '', 'FY34', ''],
 ['SANCTIONED - FLEET MODE (~7GW)', '', '', '', '', '', '', '', ''],
 ['MBRAPP-1 to 4', 'Mahi Banswara, Rajasthan', 'PHWR 700 x4', 2800, 'ASHVINI (NPCIL 51%, NTPC 49%)', "~Aug-27 (planned)", 'Unit 1 sync Nov-32; others 6 months apart (NTPC)', 'FY33-FY35', 'Nuclear island EPC tender ~Rs280bn (Jul-26)'],
 ['Kaiga-5, 6', 'Kaiga, Karnataka', 'PHWR 700 x2', 1400, 'NPCIL', '', '', 'After FY32', 'Part of 10-unit fleet sanction (Jun-2017)'],
 ['GHAVP-3, 4', 'Gorakhpur, Haryana', 'PHWR 700 x2', 1400, 'NPCIL', '', 'Pre-project (DAE, Aug-26)', 'After FY32', 'Steam generator dispatched early'],
 ['Chutka-1, 2', 'Mandla, Madhya Pradesh', 'PHWR 700 x2', 1400, 'NPCIL', '', '', 'After FY32', ''],
 ['PROPOSED - FOREIGN TECHNOLOGY (not in the 22.5GW plan)', '', '', '', '', '', '', '', ''],
 ['Jaitapur 1-6', 'Ratnagiri, Maharashtra', 'EPR 1,650 x6 (EDF)', 9900, 'NPCIL', '', 'Techno-commercial terms pending (Feb-26)', 'Not before FY35', 'Spent Rs5.6bn to date; liability and local opposition'],
 ['Kovvada 1-6', 'Srikakulam, Andhra Pradesh', 'AP1000 x6 (Westinghouse)', 7248, 'NPCIL', '', 'Techno-commercial offer not yet submitted', 'Not before FY35', 'Land acquired (2,080 acres)'],
 ['NTPC own fleet (NPUNL)', 'Bihar, MP, Odisha (sites studied)', 'PWR / SMR', 30000, 'NTPC', '', 'Target 30GW by FY47', 'FY35+', 'NDAs with Rosatom, EDF; SMR talks with Holtec'],
]
sheet('Nuc_Pipeline', 'India - nuclear pipeline: under construction, sanctioned and proposed',
      "Source: CEA, DAE (PIB, Parliament replies), NPCIL, NTPC disclosures, World Nuclear News, S&P Global. 'Proposed expected FY' (blue) = for discussion with the user before it enters the demand-supply model.",
      ['Unit', 'Location', 'Type / MW', 'MW', 'Owner', 'Construction start', 'Official / latest date', 'Proposed expected FY', 'Notes'], pipe,
      [18, 22, 18, 8, 20, 16, 30, 12, 36], num_cols=(3,), input_cols=(7,), sec_rows=(0, 9, 14))

# 3. Delays and causes
dl = [
 ['Kakrapar-3', 700, 'Dec-15', 'Jan-21 (grid)', 5.1, 'Late supply of large domestic equipment (steam generators); suppliers cautious under the 2010 nuclear liability law; post-Fukushima design reviews', 'NPCIL statement (Jul-2016) via WNISR; MoSPI status report'],
 ['Kakrapar-4', 700, 'Dec-15', 'Feb-24 (grid)', 8.2, 'Same as Kakrapar-3; NPCIL built the 700MW pair sequentially as first units of the new design', 'NPCIL (Jul-2016); WNA'],
 ['RAPP-7', 700, 'Dec-16', 'Apr-25 (commercial)', 8.3, 'Same equipment and liability issues as Kakrapar-3/4; late financial sanction', 'NPCIL (Jul-2016); MoSPI; PIB'],
 ['PFBR', 500, '2010', 'Apr-26 (criticality only)', 16.3, 'First-of-a-kind design: sodium coolant circuit problems and design changes at each stage; design changes after the 2004 tsunami; weak component procurement at BHAVINI (CAG 2014); cost Rs34.9bn to ~Rs81.8bn', 'CAG (2015); Parliament reply (2020); The Wire; BHAVINI'],
 ['Kudankulam 3-4', 2000, '2023 (approx.)', '2026-27 (minister) / 2030 (parl. committee)', None, 'Covid disruption, then Russia-Ukraine war: sanctions, payments and shipping problems for Russian-supplied equipment; contractor issues; unit 3-4 cost up 73% (DAE)', 'S&P Global (Aug-26); Lok Sabha (Mar-2022); The Federal'],
 ['Gorakhpur 1-2', 1400, 'Unit 1 by 2025 (initial)', 'First pour Aug-26; commercial ~2031-32', None, 'Little site work in 2014-21 (land, approvals), Covid; poor soil needed extensive ground improvement before construction', 'World Nuclear News; PIB (2025); DAE reply (Aug-26)'],
 ['Jaitapur / Kovvada', 17148, 'Agreements from 2009-10', 'No construction contract', None, 'Nuclear liability law deterred foreign vendors; techno-commercial terms unresolved; local opposition at Jaitapur', 'World Nuclear News; Millennium Post (Feb-26); Construction World'],
]
sheet('Nuc_Delays', 'Why Indian nuclear projects run late - unit by unit',
      'Years late = actual date minus original scheduled completion. Causes as stated by NPCIL, DAE, CAG and Parliament replies; media used only where the official source is quoted.',
      ['Project', 'MW', 'Original date', 'Actual / latest', 'Years late', 'Why it slipped', 'Source'], dl, [16, 8, 16, 26, 9, 70, 34], num_cols=(1, 4))

# 4. Costs
cs = [['Kakrapar 3-4', 1400, 165.8, None, 'Sanctioned cost Rs16,580cr', 'Rajya Sabha reply (Dec-2023)'],
      ['Fleet mode 10 x 700MW', 7000, 1050.0, None, 'Rs1,05,000cr (Jun-2017 sanction)', 'PIB (2017)'],
      ['Mahi Banswara 1-4', 2800, 420.0, None, 'Rs42,000cr', 'NTPC annual report FY26'],
      ['PFBR', 500, 81.8, None, 'Revised Rs8,181cr (original Rs3,492cr)', 'The Wire / BusinessLine (Apr-26)'],
      ['Kudankulam 3-4', 2000, 398.5, None, 'Sanctioned Rs39,849cr; cost since up 73% (DAE)', 'Rajya Sabha reply (Dec-2023); S&P Global'],
      ['Reference: new coal (median)', 1, None, 120, 'CEA project costs, units under construction', 'CEA Broad Status (Oct-26)']]
ws = sheet('Nuc_Costs', 'Nuclear capital cost - Rs bn and Rs mn per MW',
      'Rs mn/MW = Rs bn x 1,000 / MW. Sanctioned (not final) costs unless stated.',
      ['Project', 'MW', 'Cost, Rs bn', 'Rs mn per MW', 'Basis', 'Source'], cs, [26, 8, 11, 12, 40, 34], num_cols=(1, 2, 3))
for r in range(5, 10): ws.cell(r, 5).value = f'=D{r}*1000/C{r}'; ws.cell(r, 5).number_format = '#,##0'; ws.cell(r, 5).font = F

# 5. The 22.5GW plan
pl = [['Operating (Nov-26)', 8780, '24 reactors'], ['Under construction', 6600, 'RAPP-8, PFBR, Kudankulam 3-6, Gorakhpur 1-2'],
      ['Sanctioned fleet-mode units', 7000, 'Mahi Banswara 1-4, Kaiga 5-6, Gorakhpur 3-4, Chutka 1-2'], ['DAE plan for 2031-32', 22480, 'PIB (Parliament reply, Jul-2025)']]
ws = sheet('Nuc_Plan', "DAE plan: 22,480MW by 2031-32 - what it needs", 'Operating + under construction + sanctioned = ~22.4GW, i.e. every unit must be complete by FY32.',
      ['Block', 'MW', 'Units'], pl, [30, 10, 60], num_cols=(1,), sec_rows=(3,))

# 6. Sources
src = [['DAE / PIB - 22,480MW by 2031-32', 'https://www.pib.gov.in/PressReleseDetailm.aspx?PRID=2147275'],
       ['PIB - PFBR first criticality (Apr-26)', 'https://pib.gov.in/PressReleasePage.aspx?PRID=2249581'],
       ['MoSPI - project implementation status (original dates)', 'http://www.uatipm.mospi.gov.in/Content/ArchiveReport/quarterly/2013-14/January-March-2014.pdf'],
       ['World Nuclear Association - India', 'https://world-nuclear.org/information-library/country-profiles/countries-g-n/india'],
       ['S&P Global - Kudankulam cost surge as delays mount (Aug-26)', 'https://www.spglobal.com/energy/en/news-research/latest-news/electric-power/081226-new-nuclear-reactors-at-indias-kudankulam-face-55-cost-surge-as-delays-mount'],
       ['Business Standard - CAG on BHAVINI / PFBR delay', 'https://www.business-standard.com/article/pti-stories/bhavini-responsible-for-delay-in-commissioning-of-pfbr-cag-115073001688_1.html'],
       ['The Wire - PFBR deadline and cost', 'https://science.thewire.in/the-sciences/prototype-fast-breeder-reactor-dae-bhavini-npcil-liquid-sodium-coolant-purchase-orders/'],
       ['World Nuclear News - Gorakhpur slated for 2031', 'https://www.world-nuclear-news.org/articles/indias-gorakhpur-slated-for-2031-operation'],
       ['PIB - GHAVP review (2025)', 'https://www.pib.gov.in/PressReleasePage.aspx?PRID=2136359'],
       ['World Nuclear News - French and US vendor talks', 'https://world-nuclear-news.org/Articles/India-says-French-and-US-vendor-talks-ongoing'],
       ['Millennium Post - Jaitapur (Feb-26)', 'https://www.millenniumpost.in/business/lescure-hopes-jaitapur-nuclear-project-to-take-off-on-reform-measures-648779'],
       ['NTPC - Q4FY26 disclosure (Mahi Banswara timeline)', 'https://assets.stockscans.in/docs/h34ze2eatx6gjhmuzjd5xjv5.pdf#page=9'],
       ['NTPC - annual report FY26', 'https://assets.stockscans.in/docs/cm7jqlcyw1gkk2agh6jtrsne.pdf#page=17'],
       ['Rajya Sabha - Kakrapar, Kudankulam sanctioned costs', 'https://rsdebate.nic.in/bitstream/123456789/746005/1/PQ_262_07122023_U481_p246_p249.pdf'],
       ['World Nuclear News - SHANTI Bill passed (Dec-25)', 'https://wnn.world-nuclear.org/articles/indias-shanti-bill-completes-legislative-process'],
       ['The Federal - Kudankulam 3-4 (parliamentary committee)', 'https://thefederal.com/the-federal-special/kudankulam-hydro-test-russian-collaboration-nuclear-plant-241133']]
sheet('Nuc_Sources', 'Sources', '', ['Document', 'Link'], src, [60, 110])
wb.save(OUT); print('saved', OUT)
