"""Bonfiglioli Transmissions - initiating note v3 (v2 + moat section) in the investor's report format (research/_briefs/REPORT_FORMAT.md).
All numbers from BONFIG_Model_v3.xlsx (proposed single case) and notes/qfm_sensitivities.json.
Run: python3 -I build_note_v2.py"""
import json, sys
sys.path.insert(0, '/home/user/Power/research/_briefs')
from report_style import Report, font, shade
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
import openpyxl
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime

BASE = '/home/user/Power/research/Bonfiglioli_Transmissions'
OUT = f'{BASE}/Bonfiglioli_Transmissions_Note_v3.docx'
CHART = f'{BASE}/exhibits/price_since_listing.png'
wb = openpyxl.load_workbook(f'{BASE}/BONFIG_Model_v3.xlsx', data_only=True)
fs, va, asm, q = wb['Financials'], wb['Valuation'], wb['Assumptions'], wb['Qtrly']
S = json.load(open(f'{BASE}/notes/qfm_sensitivities.json'))
COL = {'FY23': 'D', 'FY24': 'E', 'FY25': 'F', 'FY26E': 'G', 'FY27E': 'H', 'FY28E': 'I', 'FY29E': 'J', 'FY30E': 'K'}
g = lambda r, y, sh=fs: sh[f'{COL[y]}{r}'].value
cr = lambda x: x / 10.0
f0 = lambda x: f'{x:,.0f}'; f1 = lambda x: f'{x:,.1f}'; pc = lambda x: f'{x * 100:.1f}%'
CMP = va['C2'].value; TP = va['C35'].value; UP = va['C37'].value; EPS28 = va['C34'].value; RATING = va['C38'].value
MCAP = va['C4'].value / 10; PE = va['C33'].value
B = S['base']['tp']
tp = lambda k: f"Rs.{S[k]['tp']:,.0f} ({S[k]['tp'] - B:+,.0f})"

# ---- price chart since listing
ph = json.load(open(f'{BASE}/notes/price_history_screener_2026-11-29.json'))
px = [v for v in ph['datasets'] if v['metric'] == 'Price'][0]['values']
dts = [datetime.strptime(a, '%Y-%m-%d') for a, _ in px]; pr = [float(b) for _, b in px]
fig, ax = plt.subplots(figsize=(6.3, 1.7), dpi=200)
ax.plot(dts, pr, color='#1F4E79', lw=1.4)
ax.axhline(586, color='#7F7F7F', lw=0.8, ls='--'); ax.text(dts[-1], 592, 'IPO price Rs.586', ha='right', fontsize=7, color='#595959')
ax.xaxis.set_major_formatter(mdates.DateFormatter('%d-%b')); ax.tick_params(labelsize=7)
for s_ in ('top', 'right'):
    ax.spines[s_].set_visible(False)
ax.set_ylabel('Rs.', fontsize=7); ax.grid(axis='y', color='#E0E0E0', lw=0.5)
plt.tight_layout(); plt.savefig(CHART); plt.close()

r = Report()
d = r.d
r.title('Bonfiglioli Transmissions Ltd')
kt = d.add_table(rows=5, cols=6); kt.style = 'Table Grid'; kt.alignment = WD_TABLE_ALIGNMENT.CENTER; kt.autofit = False
KW = [2.9, 2.6, 3.1, 2.6, 2.4, 2.9]
for j, w in enumerate(KW):
    kt.columns[j].width = Cm(w)
key = [[('Name', 1), ('Bonfiglioli Transmissions Ltd (NSE: BONFIG)', 0), None, None, ('Date', 1), ('29-Nov-26', 0)],
       [('Sector', 1), ('Capital goods: gearboxes and drives', 0), None, None, ('Author', 1), ('Dheeraj Kripalani', 0)],
       [('Current Market Price (Rs)', 1), (f'{CMP:,.1f}', 0), ('Market Cap (Rs Crore)', 1), (f'{MCAP:,.0f}', 0), ('Rating', 1), (RATING, 0)],
       [('Target Price (Rs)', 1), (f'{TP:,.0f}', 0), ('Basis', 1), (f'{PE:.0f}x FY28E EPS', 0), ('Upside', 1), (f'{UP*100:.0f}%', 0)],
       [('Reason for Report: Initiating Coverage', 1), None, None, None, None, None]]
for i, row_ in enumerate(key):
    for j, val in enumerate(row_):
        if val is None:
            continue
        c = kt.cell(i, j); c.width = Cm(KW[j]); p = c.paragraphs[0]
        font(p.add_run(val[0]), 9.5, bold=bool(val[1])); p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.0
        if val[1]:
            shade(c, 'D9D9D9')
kt.cell(0, 1).merge(kt.cell(0, 3)); kt.cell(1, 1).merge(kt.cell(1, 3)); kt.cell(4, 0).merge(kt.cell(4, 5))
r.note('CMP is the NSE close of 26-Nov-2026 (Rs.803.00 on 27-Nov-2026); to be replaced with Bloomberg. Rs. crore unless stated. FY = year to December (FY25 = Jan-Dec 2025). '
       'Assumptions are our proposal and are still to be agreed.')

# 1
r.heading('Company Overview')
r.bullet('What it does:', 'makes gearboxes, gear motors and planetary drives, the parts that turn a motor\'s fast spin into slow, strong motion, for factory machines, construction and farm equipment, and wind turbines. It made 3.4 lakh units across 11,857 product codes in FY25 (Pros p.209, 233).')
r.bullet('Parent:', 'the Indian arm of Bonfiglioli S.p.A., a family-owned Italian group with FY25 revenue of EUR 1.17 bn (about Rs.11,560 crore). India is about 15% of group revenue but about 32% of group EBITDA (Call p.4).')
r.bullet('Plants:', 'Thirumudivakkam, Chennai (off-highway and wind; owned), Mannur, Chennai (industrial; leased) and Talegaon, Pune (industrial). 1,032 people including contract staff, 627 on the roll (Jun-26).')
r.bullet('Listing:', 'listed on 23-Oct-2026. The parent sold 23% at Rs.586 (Rs.2,534 crore) in an offer for sale; the company raised nothing. The parent still owns 77% (average cost Rs.6.77 a share, Pros p.51).')
r.bullet('Size:', f'FY25 revenue Rs.{cr(g(6,"FY25")):,.0f} crore, EBITDA margin {pc(g(17,"FY25"))}, PAT Rs.{cr(g(31,"FY25")):,.0f} crore; no debt and Rs.{cr(g(52,"FY25")):,.0f} crore of cash. 9MFY26 revenue +23%, PAT +41%.')

# 2
r.heading('Business Model')
r.bullet('Who buys:', 'direct sales to equipment makers 63% of FY25 revenue, dealers 19% (mainly gear motors), group companies 15%, others 2% (Pros p.208). Top 10 customers about 32-36%; GE was the largest in FY25 at 11.4%.')
r.bullet('Licensed technology:', 'designs, brand and research belong to the parent. India pays a 6% royalty on licensed-product sales (about 4.45% of revenue) plus group service fees (about 2.4%): 6.8% of revenue in total (LicAgr cl.5; Pros p.253, 318).')
r.bullet('Where it may sell:', 'on its own only in India, Pakistan, Bangladesh, Sri Lanka and Nepal; outside these, only to group companies with the parent\'s consent. Exports (30% of revenue, US 15.5%) therefore mostly go through the group.')
r.bullet('Suppliers:', 'castings, forgings, gears, bearings and motors; the sister company Bonfiglioli Riduttori is the largest supplier (15-20% of raw-material purchases, Pros p.21).')
r.bullet('Returns:', f'capital-light: revenue is about 6x net fixed assets; FY25 ROE {pc(g(85,"FY25"))} and pre-tax RoCE {pc(g(86,"FY25"))}. It pays out 40-50% of profit as dividends.')
r.bullet('Cash cycle:', f'working capital is about {pc(g(75,"FY25"))} of revenue. Group companies take about 150 days to pay against about 84 days for other customers (Pros p.330).')

# 3
r.heading('Industry')
r.bullet('Gear motors (below 15 kNm):', 'Rs.2,965 crore in FY26, growing 8.0% a year to Rs.4,350 crore in FY31; Bonfiglioli has about 25% (Pros p.156-157, 206).')
r.bullet('Heavy-duty gearboxes (above 15 kNm):', 'Rs.4,040 crore growing 7.5% a year; Elecon, Premium, Flender and Shanthi hold 77%. This is the market the new plant enters (Pros p.151-153).')
r.bullet('Off-highway drives:', 'Rs.1,950 crore growing 9.6% a year to Rs.3,090 crore; Bonfiglioli has about 32% of the non-captive market (Pros p.168, 206).')
r.bullet('Wind drives:', 'Rs.935 crore growing 9.9% a year to Rs.1,500 crore; Bonfiglioli supplies about 68% of domestic yaw and pitch drive demand. Globally US$1.0 bn in CY25, US$1.4 bn by CY31 (Pros p.174-178).')
r.para('In short: its markets grow 8-10% a year (Frost & Sullivan in the prospectus). Bonfiglioli already leads three of them, so growth well above 10% needs new programmes, exports through the group, or the new heavy-duty market.')

# 4
r.heading('Products')
r.bullet('Gearboxes (61% of FY25 sales):', 'planetary, helical and bevel units; the heavy-torque drives for wind turbines and for the tracks and swing of excavators and cranes.')
r.bullet('Gear motors (29%):', 'gearbox and motor in one unit, for conveyors, packaging, food processing and material handling; sold largely through dealers.')
r.bullet('Others (10%):', 'spares, electric motors and inverters.')
r.bullet('Wind drives:', 'yaw drives turn the turbine head to face the wind; pitch drives turn the blades. Each turbine uses several of each.')

# 5
r.heading('Segments and Segmental Analysis')
H = ['FY23', 'FY24', 'FY25']
seg = lambda rr, y: cr(asm[f'{COL[y]}{rr}'].value)
rows = [['Rs. crore', 'FY23', 'FY24', 'FY25', 'Share FY25', '9MFY26 growth']]
for lab, rr, q9 in (('Industry & Automation', 5, 32), ('Off-Highway Mobility', 7, 33), ('Wind', 9, 34)):
    rows.append([lab] + [f0(seg(rr, y)) for y in H] + [pc(seg(rr, 'FY25') / cr(g(6, 'FY25'))), pc(q[f'J{q9}'].value)])
rows.append(['Others', *[f0(seg(11, y)) for y in H], pc(seg(11, 'FY25') / cr(g(6, 'FY25'))), '-'])
rows.append(['Total', *[f0(cr(g(6, y))) for y in H], '100.0%', pc(q['J7'].value)])
r.caption('Revenue by business')
r.table(rows, [4.8, 2.0, 2.0, 2.0, 2.3, 2.6], bold_rows=(5,))
r.note('Source: Prospectus p.207, 219-220; investor presentation (12-Nov-2026) for 9MFY26.')
r.bullet('Off-highway is the growth engine:', '+43% in 9MFY26 on new programmes such as John Deere. About 5 points of the 23% company growth came from new programmes, 14 from existing business and 3.5 from price (Call p.15-16).')
r.bullet('Wind has stalled:', 'GE, the largest customer, cut its purchases by about 30% in 9MFY26 while other wind customers grew 22% (Call p.11). Wind was 32% of FY25 revenue.')
r.bullet('Geography:', 'India 72% of FY25 sales, USA 15.5%, Europe about 5%; US exports fell from 58% to 48% of exports in 9MFY26 (Pros p.227; Call p.16).')

# 6
r.heading('Historical Numbers and Commentary')
r.caption('Annual financials (restated, standalone)')
r.table([['Rs. crore', 'FY23', 'FY24', 'FY25', '9MFY26'],
         ['Revenue', *[f1(cr(g(6, y))) for y in H], f1(cr(q['J6'].value))],
         ['Revenue growth', '-', pc(g(7, 'FY24')), pc(g(7, 'FY25')), pc(q['J7'].value)],
         ['EBITDA', *[f1(cr(g(16, y))) for y in H], f1(cr(q['J13'].value))],
         ['EBITDA margin', *[pc(g(17, y)) for y in H], pc(q['J14'].value)],
         ['PAT', *[f1(cr(g(31, y))) for y in H], f1(cr(q['J22'].value))],
         ['Royalty + group fees, % of revenue', *[pc(g(79, y)) for y in H], '7.0%'],
         ['Cash from operations', *[f1(cr(g(60, y))) for y in H], '-'],
         ['Net cash', *[f1(-cr(g(77, y))) for y in H], '-'],
         ['ROE', '-', pc(g(85, 'FY24')), pc(g(85, 'FY25')), '-']],
        [6.4, 2.4, 2.4, 2.4, 2.4], bold_rows=(1, 5))
r.note('Source: Prospectus p.284-286 (restated); Q3FY26 results. 9MFY26 royalty + fees is the H1FY26 figure (Pros p.318).')
r.caption('Quarterly trend')
QL = ['C', 'D', 'E', 'F', 'G', 'H']
r.table([['Rs. crore', 'Q3FY25', 'Q4FY25', 'Q1FY26', 'Q2FY26', 'Q3FY26', 'Q4FY26E'],
         ['Revenue', *[f1(cr(q[f'{c}6'].value)) for c in QL]],
         ['Revenue growth, yoy', '-', '-', '-', '-', pc(q['G7'].value), pc(q['H7'].value)],
         ['EBITDA margin', *[pc(q[f'{c}14'].value) for c in QL]],
         ['PAT', *[f1(cr(q[f'{c}22'].value)) for c in QL]]],
        [4.4, 2.1, 2.1, 2.1, 2.1, 2.1, 2.1])
r.note('Source: results filings; Q4FY25 and Q1FY26 derived. Q4FY26E is our estimate (FY26E less 9MFY26).')
r.bullet('FY23-FY25:', 'revenue grew under 10% a year, but EBITDA margin rose from 14.5% to 18.4% on better mix, price and a weaker rupee. FY24-FY25 revenue also included one-off transfer-pricing refunds from the parent (Rs.14.1 and 8.0 crore).')
r.bullet('FY26 is a step-up:', 'revenue +23% and margin 19.7% in 9MFY26. Management says the margin was helped by currency and price rises ahead of costs, and expects it to "temper down".')
r.bullet('Cash conversion slipped:', f'cash from operations was {g(78,"FY25"):.2f}x PAT in FY25 as receivables rose to 94 days; dividends of Rs.115 crore in FY25 and Rs.110 crore in H1FY26 went mostly to the parent before the IPO.')

# 7
r.heading('Value Chain')
r.bullet('1. Inputs:', 'steel castings and forgings, bearings, motors and some components from the group (largest supplier: Bonfiglioli Riduttori).')
r.bullet('2. Design and technology:', 'from the parent and group research company (BTSPL); India pays royalty and fees, and any improvement it makes belongs to the parent.')
r.bullet('3. Manufacture:', 'gear cutting, grinding, heat treatment, machining and assembly in Chennai and Pune; 75% of available machine hours used in H1FY26.')
r.bullet('4. Sales:', 'to equipment makers (direct), to dealers (gear motors), and to group companies for export.')
r.bullet('Where India earns:', 'low-cost, high-quality manufacturing for the group. India\'s EBITDA margin is about twice the group\'s, which is also why the royalty and fee levels matter.')

# 8
r.heading('Moat')
r.bullet('Designed into customers\' machines:', 'drives for wind turbines, excavators and tractors are engineered into a platform and tested for years; once qualified, an equipment maker rarely changes supplier during the life of the model. This is why new programmes (such as John Deere) add revenue for many years.')
r.bullet('Scale and share:', 'about 25% of Indian gear motors, 32% of non-captive off-highway drives and about 68% of domestic wind drive demand (Pros p.206), with 11,857 product codes and a dealer network for gear motors (19% of sales).')
r.bullet('Group technology and customers:', 'the Bonfiglioli brand, designs and research, and the group\'s global customers, who now buy from India (exports to group about 21% of revenue).')
r.bullet('Low-cost manufacturing for the group:', 'India earns about twice the group\'s EBITDA margin, so the group has a reason to move more production here.')
r.bullet('But the moat is rented:', 'the technology, brand and territory belong to the parent; the licence renews yearly and can end at 3 months\' notice; India pays 6.8% of revenue for it; and it cannot sell outside South Asia except through the group.')
r.bullet('Evidence:', 'returns are high (pre-tax RoCE about 35%, ROE about 26%), but margins are in line with peers (18-22%), and revenue grew under 10% a year in FY23-FY25. The moat protects returns more than it drives growth. In the heavy-duty market it has no moat yet: Elecon, Premium, Flender and Shanthi hold 77%.')
r.bullet('Verdict:', 'a wide moat in wind and off-highway drives through design-in and share, held on licence from the parent. It supports a full peer multiple, not a premium to it.', tick=True)

r.heading('Growth Drivers')
r.sub('Industry')
r.bullet('Factory automation and capex:', 'conveyors, packaging and material handling drive gear-motor demand (8% market growth).')
r.bullet('Construction and farm mechanisation:', 'excavators, cranes and tractors use more hydraulic and electric drives (9.6%).')
r.bullet('Wind capacity additions:', 'India and export turbine demand (9.9%), and global makers sourcing drives outside China.')
r.sub('Company specific')
r.bullet('New programmes:', 'John Deere and other off-highway platforms added about 5 points of growth in 9MFY26.')
r.bullet('More sourcing by the group from India:', 'exports to group companies were about 21% of revenue in 9MFY26 (Call p.10).')
r.bullet('Heavy-duty plant (Talegaon):', 'capex of about Rs.100 crore in FY26 and Rs.150 crore in FY27; building starts Q2 2027, meaningful only after CY28; the Mannur unit moves to Talegaon in H2 2028.')

# 9
r.heading('Our Assumptions and Future Numbers')
r.bullet('Industry & Automation:', '+23% in FY26E, then 12% / 11% / 10% / 10%: market 8% plus some share gain.')
r.bullet('Off-highway:', '+38% in FY26E, then 15% / 12% / 10% / 10% as new programmes ramp up.')
r.bullet('Wind:', '+2.5% in FY26E, then 6% / 8% / 8% / 8%: below the 9.9% market because of GE and US tariffs.')
r.bullet('Heavy-duty plant:', 'Rs.10 / 40 / 80 crore of revenue in FY28E-FY30E at 66% material cost, with Rs.2-12 crore a year of fixed costs from FY27E.')
r.bullet('Margin:', 'materials 61.3% in FY26E, then 62.3% as the 2026 price and currency benefit fades; EBITDA margin 19.6% in FY26E, then about 18%. Royalty 4.45% and fees 2.4% unchanged.')
r.bullet('Cash and capex:', 'receivables 90 days, inventory 60 days; capex Rs.100 / 150 / 120 / 100 / 100 crore; dividends 40% of the previous year\'s PAT.')
r.bullet('What it means:', 'revenue growth of about 11% a year after FY26, against guidance of about 20% in FY26 and 15% a year after; margin near 18% against guidance of about 18.5%. FY27E EPS grows only about 3% as the margin normalises.')
Y = ['FY25', 'FY26E', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
r.caption('Forecast summary')
r.table([['Rs. crore', 'FY25A', 'FY26E', 'FY27E', 'FY28E', 'FY29E', 'FY30E'],
         ['Revenue', *[f1(cr(g(6, y))) for y in Y]],
         ['Revenue growth', *[pc(g(7, y)) for y in Y]],
         ['EBITDA', *[f1(cr(g(16, y))) for y in Y]],
         ['EBITDA margin', *[pc(g(17, y)) for y in Y]],
         ['PAT', *[f1(cr(g(31, y))) for y in Y]],
         ['EPS (Rs.)', *[f1(g(90, y)) for y in Y]],
         ['EPS growth', *[pc(g(91, y)) for y in Y]],
         ['ROE', *[pc(g(85, y)) for y in Y]],
         ['Cash from operations', *[f1(cr(g(60, y))) for y in Y]],
         ['Net cash', *[f1(-cr(g(77, y))) for y in Y]]],
        [4.8, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0], bold_rows=(1, 5, 6))
r.note('Source: BONFIG_Model_v3.xlsx. EPS on 18.80 crore shares (after the 1:2 bonus of January 2026).')

# 10
r.heading('Peer Comparison')
r.caption('Valuation and margins')
rows = [['Company', 'P/E (x)', 'EV/EBITDA (x)', 'P/BV (x)', 'EBITDA margin']]
for i in range(4):
    rr = 44 + i
    rows.append([va[f'B{rr}'].value, f'{va[f"C{rr}"].value:.1f}', f'{va[f"D{rr}"].value:.1f}', f'{va[f"E{rr}"].value:.1f}', pc(va[f'F{rr}'].value)])
rows.append(['Average', f'{va["C48"].value:.1f}', f'{va["D48"].value:.1f}', f'{va["E48"].value:.1f}', pc(va['F48'].value)])
rows.append(['Bonfiglioli (FY25A at CMP)', f'{va["C49"].value:.1f}', f'{va["D49"].value:.1f}', f'{va["E49"].value:.1f}', pc(va['F49'].value)])
r.table(rows, [5.4, 2.4, 2.8, 2.4, 2.8], bold_rows=(5, 6))
r.note('Source: Screener (consolidated, trailing, 27-Nov-2026); EBITDA margins Prospectus p.119. To be checked on Bloomberg.')
r.bullet('Bonfiglioli is already priced above its peers:', f'{va["C49"].value:.0f}x FY25 earnings and {va["F10"].value:.0f}x our FY26E, against a peer average of {va["C48"].value:.0f}x.')
r.bullet('For the premium:', 'higher returns (ROE about 26-29%), net cash, the largest share in three markets, and a parent that sources more from India.')
r.bullet('Against it:', 'the parent owns the technology and limits where India can sell; 6.8% of revenue goes back to the parent; one wind customer (GE) is shrinking.')

# 11
r.heading('Our Outlook (Investment Thesis), Valuation and Target Price')
r.bullet('A high-quality business:', 'market leader in its niches, capital-light, net cash, 25%+ ROE, backed by a global technology owner.', tick=True)
r.bullet('Priced as one:', f'at Rs.{CMP:,.0f} the stock trades at {va["F10"].value:.0f}x FY26E and {va["H10"].value:.0f}x FY28E earnings; the price already assumes steady double-digit growth.', tick=True)
r.bullet('Our case:', f'revenue grows about 11% a year after FY26 and margin settles near 18%; EPS Rs.{g(90,"FY26E"):.1f} in FY26E, Rs.{g(90,"FY27E"):.1f} in FY27E (+3%) and Rs.{EPS28:.1f} in FY28E.', tick=True)
r.bullet(f'Target Rs.{TP:,.0f}, {RATING}:', f'{PE:.0f}x FY28E (year to Dec-2028) EPS of Rs.{EPS28:.1f}, the plain peer average with no discount; {UP*100:+.0f}% from Rs.{CMP:,.2f}.', tick=True)
r.caption('Valuation matrix, FY28E (Rs. per share)')
r.table([['Method', 'Low', 'Base', 'High', 'At CMP'],
         [f'P/E ({va["A11"].value}x / {va["A12"].value}x / {va["A13"].value}x)', f0(va['H11'].value), f0(va['H12'].value), f0(va['H13'].value), f'{va["H10"].value:.1f}x'],
         [f'EV/EBITDA ({va["A18"].value}x / {va["A19"].value}x / {va["A20"].value}x)', f0(va['H18'].value), f0(va['H19'].value), f0(va['H20'].value), f'{va["H17"].value:.1f}x'],
         [f'P/BV ({va["A26"].value}x / {va["A27"].value}x / {va["A28"].value}x)', f0(va['H26'].value), f0(va['H27'].value), f0(va['H28'].value), f'{va["H25"].value:.1f}x']],
        [5.6, 2.4, 2.4, 2.4, 2.4], bold_rows=(1,))
r.note('Source: BONFIG_Model_v3.xlsx, Valuation sheet. Multiples are the peer averages (low and high about 25% either side). FY28E = year to December 2028, the closest 12 months to FY29E for March-year companies.')
r.bullet('The multiple matters more than our numbers:', f'each 1x of P/E is worth about Rs.{EPS28:.0f} a share; 40x gives Rs.{40*EPS28:,.0f} and 55x Rs.{55*EPS28:,.0f}. Management\'s 15% growth would add only about Rs.{S["guidance_15"]["tp"]-B:,.0f}.')
r.bullet('Cross-checks are lower:', f'Rs.{va["H19"].value:,.0f} at 28x EV/EBITDA and Rs.{va["H27"].value:,.0f} at 7x book.')
r.sub('Share price since listing')
r.bullet('Weak listing:', 'listed on 23-Oct-2026 at Rs.574.50, below the Rs.586 issue price, on 3.7 crore shares traded.')
r.bullet('Re-rated on results:', 'Q3FY26 results (12-Nov) showed revenue +30% and PAT +38%; the stock rose 10% on 13-Nov to Rs.794.50 and has held Rs.785-825 since: up 37% from listing.')
d.add_picture(CHART, width=Cm(15.0)); d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
r.note('Share price since listing (Screener daily closes, 23-Oct to 27-Nov-2026).')

# 12
r.heading('Risks')
r.bullet('Dependence on the parent:', 'the licence renews yearly and can end at 3 months\' notice; improvements belong to the parent; India may sell outside South Asia only to the group (LicAgr p.4-6).')
r.bullet('Royalty and fees:', f'tax officers disallowed part of the service fees in five assessment years (Pros p.338). If royalty rose to 6% of all revenue the target would be {tp("roy_60")}.')
r.bullet('Margin normalisation:', f'materials back at FY24 levels (63.3%) gives {tp("mat_633")}; management itself expects the 2026 margin to fall.')
r.bullet('Wind and GE:', f'GE was 11.4% of FY25 revenue and is down about 30%; another fall in wind gives {tp("wind_ge_loss")}. US tariffs affect exports (US 15.5% of sales).')
r.bullet('Group receivables:', f'group companies pay in about 150 days. If receivables rise to 110 days (we assume 90), FY28E net cash is about Rs.{(S["rec_110"]["nd28"]-S["base"]["nd28"])/10:,.0f} crore lower.')
r.bullet('Valuation:', 'at 47x, a slowdown or a lower market multiple would hurt more than any operating miss.')
r.bullet('Controls:', 'the auditor noted the audit trail was not enabled for all transactions and backups were not kept daily in India (FY25); the Mannur lease is not adequately stamped (Pros p.240, 345-346).')
r.sub('Questions for management')
for qq in ['What is the order or programme pipeline for FY27 by business, and how much is new programmes like John Deere?',
           'How much of FY27 wind depends on GE recovering, and what do US tariffs do to exports through the group?',
           'Which part of the 19.7% 9MFY26 margin is currency and price timing, and what is the normal margin?',
           'Will the royalty base or the service fees change now that minority shareholders share the profit?',
           'Why do group companies take about 150 days to pay, and will this come down?',
           'What revenue and margin do you expect from the heavy-duty plant, and from which customers?']:
    r.bullet('', qq)
r.note('This note is for internal discussion and does not constitute investment advice.')
r.save(OUT)
print('saved', OUT)
