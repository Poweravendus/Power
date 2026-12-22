"""Foseco India - initiating note v1 in the investor's report format (13 sections incl. Moat).
All numbers from FOSECO_Model_v1.xlsx and notes/qfm_sensitivities.json. Run: python3 -I build_note_v1.py"""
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

BASE = '/home/user/Power/research/Foseco_India'
OUT = f'{BASE}/Foseco_India_Note_v1.docx'
CHART = f'{BASE}/notes/price_chart_v1.png'
wb = openpyxl.load_workbook(f'{BASE}/FOSECO_Model_v1.xlsx', data_only=True)
fs, va, asm, q = wb['Financials'], wb['Valuation'], wb['Assumptions'], wb['Qtrly']
S = json.load(open(f'{BASE}/notes/qfm_sensitivities.json'))
COL = {'FY23': 'D', 'FY24': 'E', 'FY25': 'F', 'FY26E': 'G', 'FY27E': 'H', 'FY28E': 'I', 'FY29E': 'J', 'FY30E': 'K'}
g = lambda r, y, sh=fs: sh[f'{COL[y]}{r}'].value
cr = lambda x: x / 10.0
f0 = lambda x: f'{x:,.0f}'; f1 = lambda x: f'{x:,.1f}'; pc = lambda x: f'{x * 100:.1f}%'
CMP = va['C2'].value; TP = va['C35'].value; UP = va['C37'].value; EPS28 = va['C34'].value; RATING = va['C38'].value
MCAP = va['C4'].value / 10; PE = va['C33'].value
OFFER = va['C46'].value; BLEND = va['C50'].value
B = S['base']['tp']
tp = lambda k: f"Rs.{S[k]['tp']:,.0f} ({S[k]['tp'] - B:+,.0f})"

ph = json.load(open(f'{BASE}/notes/price_history_screener_2026-12-22.json'))
px = [v for v in ph['datasets'] if v['metric'] == 'Price'][0]['values']
dts = [datetime.strptime(a, '%Y-%m-%d') for a, _ in px]; pr = [float(b) for _, b in px]
fig, ax = plt.subplots(figsize=(6.3, 1.7), dpi=200)
ax.plot(dts, pr, color='#1F4E79', lw=1.3)
ax.axhline(6584.6, color='#7F7F7F', lw=0.8, ls='--'); ax.text(dts[0], 6650, 'Open offer base price Rs.6,584.60', ha='left', fontsize=7, color='#595959')
ax.xaxis.set_major_formatter(mdates.DateFormatter('%b-%y')); ax.tick_params(labelsize=7)
for s_ in ('top', 'right'):
    ax.spines[s_].set_visible(False)
ax.set_ylabel('Rs.', fontsize=7); ax.grid(axis='y', color='#E0E0E0', lw=0.5)
plt.tight_layout(); plt.savefig(CHART); plt.close()

r = Report(); d = r.d
r.title('Foseco India Ltd')
kt = d.add_table(rows=5, cols=6); kt.style = 'Table Grid'; kt.alignment = WD_TABLE_ALIGNMENT.CENTER; kt.autofit = False
KW = [2.9, 2.6, 3.1, 2.6, 2.4, 2.9]
for j, w in enumerate(KW):
    kt.columns[j].width = Cm(w)
key = [[('Name', 1), ('Foseco India Ltd (NSE: FOSECOIND)', 0), None, None, ('Date', 1), ('22-Dec-26', 0)],
       [('Sector', 1), ('Industrials: foundry consumables', 0), None, None, ('Author', 1), ('Dheeraj Kripalani', 0)],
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
r.note(f'CMP is the NSE close of 22-Dec-2026 (Screener); to be replaced with Bloomberg. Rs. crore unless stated. FY = year to December (FY25 = Jan-Dec 2025). '
       f'Assumptions are our proposal and still to be agreed. Separately, the RHI Magnesita open offer is worth about Rs.{OFFER:,.0f} if it completes in 12 months.')

# 1
r.heading('Company Overview')
r.bullet('What it does:', 'India\'s leading supplier of foundry consumables: products a foundry uses up to make sound castings (feeding sleeves, filters, metal treatment, coatings, binders) and, since Nov-2025, crucibles for melting aluminium and other non-ferrous metals.')
r.bullet('Parent:', 'part of Vesuvius plc (UK), whose Foseco division is a global leader in foundry consumables. Promoters own 63.54% (Foseco Overseas 49.15%, Foseco UK 7.17%, Vesuvius Holdings 7.22%).')
r.bullet('Plants and people:', 'Sanaswadi (Pune) and Puducherry; FCIL\'s crucible plant at Chhatrapati Sambhajinagar (Aurangabad). 220 permanent employees at the standalone company (AR25).')
r.bullet('Acquisition:', 'bought 75% of Morganite Crucible India (now Foseco Crucible (India), FCIL; still listed) from Morgan Advanced Materials for 11.5 lakh new Foseco shares worth Rs.638 crore (Nov-2025, AR25 p.47).')
r.bullet('Takeover of the parent:', 'on 30-Nov-2026 RHI Magnesita agreed to buy Vesuvius plc (about GBP 1.38 bn). This triggers an indirect open offer for 26% of Foseco India at Rs.6,584.60 plus 10% a year until the offer document, conditional on the Vesuvius deal completing (PA, 1-Dec-2026).')
r.bullet('Size:', f'FY25 consolidated revenue Rs.{cr(g(6,"FY25")):,.0f} crore; 9MFY26 revenue Rs.{cr(q["J6"].value):,.0f} crore (+{q["J7"].value*100:.0f}% with FCIL; standalone +{q["J28"].value*100:.0f}%), EBITDA margin {pc(q["J16"].value)}; no debt and about Rs.{cr(-g(83,"FY25")):,.0f} crore of cash (Dec-25).')

# 2
r.heading('Business Model')
r.bullet('Who buys:', 'ferrous and non-ferrous foundries that make castings for cars, tractors, trucks, two-wheelers, railways, valves, wind and general engineering. India has thousands of foundries, about 90% of them small (AR25 MD&A).')
r.bullet('How it sells:', 'technical selling: Foseco engineers work on the foundry floor to cut defects, metal use and rejections. The consumable is a small part of a casting\'s cost but saves much more in metal and scrap.')
r.bullet('Technology from the parent:', 'products and know-how come from the Foseco group. India pays a 4.7% royalty and 2.0% consultancy fees: 6.7% of standalone revenue in FY25 (AR25 related parties).')
r.bullet('Mostly India:', 'exports only 3% of revenue. Traded goods (bought from group companies and others and resold) are rising: Rs.54.7 crore of purchases in 9MFY26 against Rs.18.2 crore a year earlier.')
r.bullet('Capital light:', f'suppliers fund the business: payables of about {g(82,"FY24"):.0f} days of revenue cover receivables of {g(81,"FY24"):.0f} days (FY24). Pre-deal pre-tax RoCE was about 31%.')

# 3
r.heading('Industry')
r.bullet('Castings:', 'India is the world\'s second-largest castings producer, at about 12 mn tonnes a year in 2024-25 (AR25 MD&A). Volume grows broadly with autos, tractors, capital goods and railways.')
r.bullet('Import substitution:', 'a 40% customs duty on Chinese iron castings from Jan-2025 is pushing work to Indian foundries (AR25).')
r.bullet('Exports of castings:', 'Indian foundries are winning US and European orders as US foundries close and European buyers add an Indian supplier ("Europe+1"); a castings maker such as Nelcast grew exports 78% in Jul-Sep 2026. More castings made in India means more consumables.')
r.bullet('Quality:', 'tighter quality demands from auto and export customers favour engineered consumables over cheap local products.')
r.para('In short: Foseco grows with Indian castings volume (about 6-8% a year) plus price, mix and new products. It is a picks-and-shovels play on the castings and Europe+1 story, with low risk of losing share.')

# 4
r.heading('Products')
r.bullet('Feeding systems:', 'insulating and exothermic sleeves that keep molten metal liquid where it is needed, so castings do not shrink and crack.')
r.bullet('Filtration:', 'ceramic foam and other filters that remove dirt from molten iron, steel and aluminium.')
r.bullet('Metal treatment:', 'inoculants and degassing for ferrous and non-ferrous metals.')
r.bullet('Coatings, binders and others:', 'mould coatings, binders, ladle and furnace linings, software.')
r.bullet('Crucibles (FCIL):', 'clay-graphite and silicon-carbide pots for melting aluminium, copper and zinc.')

# 5
r.heading('Segments and Segmental Analysis')
r.para('Foseco reports one segment. The useful split is the standalone business against the crucible subsidiary.')
r.caption('Revenue by business')
r.table([['Rs. crore', 'FY23', 'FY24', 'FY25', '9MFY26', 'FY26E'],
         ['Foseco standalone', f1(cr(g(5, 'FY23', asm))), f1(cr(g(5, 'FY24', asm))), f1(cr(g(5, 'FY25', asm))), f1(cr(q['J8'].value)), f1(cr(g(5, 'FY26E', asm)))],
         ['FCIL crucibles', '-', '-', f1(cr(g(7, 'FY25', asm))), f1(cr(q['J9'].value)), f1(cr(g(7, 'FY26E', asm)))],
         ['Total', f1(cr(g(6, 'FY23'))), f1(cr(g(6, 'FY24'))), f1(cr(g(6, 'FY25'))), f1(cr(q['J6'].value)), f1(cr(g(6, 'FY26E')))],
         ['Standalone EBITDA margin', pc(g(15, 'FY23', asm)), pc(g(15, 'FY24', asm)), pc(g(15, 'FY25', asm)), '17.7%', pc(g(15, 'FY26E', asm))],
         ['FCIL EBITDA margin (in consolidation)', '-', '-', pc(g(16, 'FY25', asm)), '38.1%', pc(g(16, 'FY26E', asm))]],
        [5.2, 2.0, 2.0, 2.0, 2.2, 2.2], bold_rows=(3,))
r.note('Source: annual reports; Q3FY26 results (consolidated less standalone). FY25 FCIL is 1.6 months only.')
r.bullet('Standalone grows steadily:', 'revenue +17% / +10% / +15% in FY23-FY25 and +19% in 9MFY26, at 17-18% margin.')
r.bullet('FCIL earns twice the margin:', 'crucibles earned 38% EBITDA margin in 9MFY26 against 24-27% in FCIL\'s own last two March years. The reason has not been explained (lower group charges, mix or one-offs).')

# 6
r.heading('Historical Numbers and Commentary')
H = ['FY23', 'FY24', 'FY25']
r.caption('Annual financials')
r.table([['Rs. crore', 'FY23', 'FY24', 'FY25'],
         ['Revenue', *[f1(cr(g(6, y))) for y in H]],
         ['Revenue growth', '-', pc(g(7, 'FY24')), pc(g(7, 'FY25'))],
         ['EBITDA', *[f1(cr(g(17, y))) for y in H]],
         ['EBITDA margin', *[pc(g(18, y)) for y in H]],
         ['Other income', *[f1(cr(g(21, y))) for y in H]],
         ['Exceptional items', *[f1(cr(g(26, y))) for y in H]],
         ['PAT to shareholders', *[f1(cr(g(33, y))) for y in H]],
         ['Cash from operations', *[f1(cr(g(68, y))) for y in H]],
         ['Net cash', *[f1(-cr(g(83, y))) for y in H]]],
        [7.0, 3.0, 3.0, 3.0], bold_rows=(1, 7))
r.note('Source: AR24 (FY23), AR25 (FY24 comparatives and FY25 consolidated). FY23 exceptional = gain on sale of leasehold rights; FY25 = deal costs.')
r.caption('Quarterly trend (consolidated)')
QL = ['C', 'D', 'E', 'F', 'G', 'H']
r.table([['Rs. crore', 'Q3FY25', 'Q4FY25', 'Q1FY26', 'Q2FY26', 'Q3FY26', 'Q4FY26E'],
         ['Revenue', *[f1(cr(q[f'{c}6'].value)) for c in QL]],
         ['of which standalone', *[f1(cr(q[f'{c}8'].value)) for c in QL]],
         ['EBITDA margin', *[pc(q[f'{c}16'].value) for c in QL]],
         ['PAT to shareholders', *[f1(cr(q[f'{c}26'].value)) for c in QL]]],
        [4.4, 2.1, 2.1, 2.1, 2.1, 2.1, 2.1])
r.note('Source: results filings; Q4FY25 and Q1FY26 derived. Q4FY26E is our estimate (FY26E less 9MFY26).')
r.bullet('FY23-FY25:', 'revenue grew 10-17% a year; standalone margin rose from 14.6% to 17.6%. Profit was flat at about Rs.73 crore because FY23 had a land-rights gain and FY25 had Rs.21.7 crore of deal costs.')
r.bullet('FY26 is a step-up:', 'FCIL adds about a quarter of revenue at a high margin; 9MFY26 consolidated EBITDA margin was 22% and PAT to shareholders rose 71%.')
r.bullet('Our Q4FY26E is cautious:', 'it implies standalone revenue +20% (Q3 was +32%) and PAT below Q3.')

# 7
r.heading('Value Chain')
r.bullet('1. Inputs:', 'refractory minerals, resins, ceramics, graphite and some products imported or traded from group companies.')
r.bullet('2. Technology:', 'formulations and know-how from the Foseco group, paid through royalty and fees.')
r.bullet('3. Manufacture:', 'Pune and Puducherry (consumables), FCIL plant (crucibles).')
r.bullet('4. Technical selling:', 'engineers at the customer\'s foundry; supply through direct sales and distributors to thousands of foundries.')
r.bullet('Where Foseco earns:', 'in steps 2 and 4: proven products plus on-site service that cuts the customer\'s scrap and metal cost.')

# 8 Moat
r.heading('Moat')
r.bullet('Small cost, big saving:', 'consumables are a small share of a casting\'s cost but decide whether it passes inspection; foundries rarely switch a working product to save a little money.')
r.bullet('Technical service and brand:', 'decades of on-site work with foundries, backed by the Foseco group\'s global products; market leader in most of its lines (AR25).')
r.bullet('Recurring demand:', 'used up in every melt, so revenue follows castings volume, not one-off capex.')
r.bullet('But the moat is partly rented:', 'technology belongs to the group, and India pays 6.7% of revenue for it; a new owner (RHI) could change these terms.')
r.bullet('Evidence:', 'standalone margins of 15-18% and pre-tax RoCE of about 30% before the deal are good but not exceptional; customers are price-sensitive small foundries, and local makers compete in simpler products.')
r.bullet('Verdict:', 'a real but moderate moat (service, brand, switching risk for the customer), held partly on licence from the parent. It supports a full peer multiple, not a large premium.', tick=True)

# 9
r.heading('Growth Drivers')
r.sub('Industry')
r.bullet('Castings volume:', 'autos, tractors, trucks, railways, capital goods and wind.')
r.bullet('Import substitution and exports:', 'duties on Chinese castings; US and European buyers moving castings to India (China+1, Europe+1).')
r.bullet('Quality upgrade:', 'export and auto customers need engineered consumables.')
r.sub('Company specific')
r.bullet('Crucibles:', 'FCIL sold through Foseco\'s foundry network; the Mehsana unit (Rs.43 crore) adds crucible, stopper and sleeve capacity.')
r.bullet('New products and traded range:', 'filling the range with group products sold through the Indian network.')
r.bullet('A new parent:', 'RHI Magnesita may bring refractory customers and products, or restructure the Indian listed companies; nothing has been announced.')

# 10
r.heading('Our Assumptions and Future Numbers')
r.bullet('Standalone:', '+19.3% in FY26E, then 13% / 12% / 11% / 11%, at a 17.5% EBITDA margin (FY25: 17.6%).')
r.bullet('FCIL:', 'Rs.195 crore in FY26E, then +10% / 10% / 9% / 9%; margin 37% in FY26E, then 32% as part of the recent jump reverses.')
r.bullet('Mehsana:', 'Rs.10 / 25 crore in FY27E / FY28E at 20% margin (a guess; nothing disclosed).')
r.bullet('Below EBITDA:', 'other income about 7% of cash; Rs.11.5 crore a year of amortisation of acquired intangibles; tax 26%; minority 25% of FCIL profit.')
r.bullet('What it means:', f'EPS of Rs.{g(95,"FY26E"):.0f} in FY26E, Rs.{g(95,"FY27E"):.0f} in FY27E (+{g(96,"FY27E")*100:.0f}%, as the FCIL margin eases) and Rs.{EPS28:.0f} in FY28E. No guidance is published to compare with.')
Y = ['FY25', 'FY26E', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
r.caption('Forecast summary')
r.table([['Rs. crore', 'FY25A', 'FY26E', 'FY27E', 'FY28E', 'FY29E', 'FY30E'],
         ['Revenue', *[f1(cr(g(6, y))) for y in Y]],
         ['Revenue growth', *[pc(g(7, y)) for y in Y]],
         ['EBITDA', *[f1(cr(g(17, y))) for y in Y]],
         ['EBITDA margin', *[pc(g(18, y)) for y in Y]],
         ['PAT to shareholders', *[f1(cr(g(33, y))) for y in Y]],
         ['EPS (Rs.)', *[f1(g(95, y)) for y in Y]],
         ['ROE (excl. goodwill)', *[pc(g(90, y)) for y in Y]],
         ['Cash from operations', *[f1(cr(g(68, y))) for y in Y]],
         ['Net cash', *[f1(-cr(g(83, y))) for y in Y]]],
        [4.8, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0], bold_rows=(1, 5, 6))
r.note('Source: FOSECO_Model_v1.xlsx. EPS on 75.4 lakh shares. FY25 EPS on year-end shares (reported weighted EPS Rs.110.46). Reported ROE is about 12% because of Rs.550 crore of goodwill and intangibles.')

# 11
r.heading('Peer Comparison')
r.caption('Valuation (trailing)')
rows = [['Company', 'P/E (x)', 'EV/EBITDA (x)', 'P/BV (x)']]
for i in range(5):
    rr = 57 + i
    pe = va[f'C{rr}'].value
    rows.append([va[f'B{rr}'].value.replace(' (memo; not in P/E average)', ' (memo)').replace(' (memo; no P/E)', ' (memo)'),
                 f'{pe:.1f}' if pe else '-', f'{va[f"D{rr}"].value:.1f}', f'{va[f"E{rr}"].value:.1f}'])
rows.append(['Average (P/E: first three)', f'{va["C62"].value:.1f}', f'{va["D63"].value:.1f}', f'{va["E63"].value:.1f}'])
rows.append(['Foseco India at CMP', f'{va["C64"].value:.1f}', f'{va["D64"].value:.1f}', f'{va["E64"].value:.1f}'])
r.table(rows, [6.6, 2.6, 2.8, 2.6], bold_rows=(6, 7))
r.note('Source: StockScans, 22-Dec-2026. Carborundum (depressed earnings) and RHI Magnesita India (no P/E) are left out of the P/E average. To be checked on Bloomberg.')
r.bullet('No clean peer:', 'nobody else listed in India makes foundry consumables; the closest are refractory and abrasive makers.')
r.bullet('Foseco already trades above the peer P/E:', f'{va["C64"].value:.0f}x trailing against about {va["C62"].value:.0f}x, and its own median since Oct-2025 is 41.5x. The market pays for steady growth, net cash and the Vesuvius parentage.')

# 12
r.heading('Our Outlook (Investment Thesis), Valuation and Target Price')
r.bullet('A steady compounder:', 'market leader in foundry consumables, debt-free, cash-generative, growing 11-13% a year with Indian castings.', tick=True)
r.bullet('Crucibles add growth and margin:', 'FCIL lifts group margin from about 18% to 20-22%, but 25% of it belongs to FCIL\'s public shareholders.', tick=True)
r.bullet('Fairly priced on fundamentals:', f'at Rs.{CMP:,.0f} the stock trades at {va["F10"].value:.0f}x FY26E and {va["H10"].value:.0f}x FY28E earnings. Target Rs.{TP:,.0f} ({PE:.0f}x FY28E EPS of Rs.{EPS28:.0f}), {UP*100:+.0f}%: {RATING}.', tick=True)
r.bullet('The open offer is the real upside:', f'Rs.6,584.60 plus 10% a year is Rs.{OFFER:,.0f} if the offer document comes 12 months after 30-Nov-2026, {va["C52"].value*100:.0f}% above CMP. At most about 71% of shares tendered are accepted, so a holder who tenders gets about Rs.{BLEND:,.0f} a share ({va["C51"].value*100:+.0f}%), if the Vesuvius deal completes.', tick=True)
r.caption('Valuation matrix, FY28E (Rs. per share)')
r.table([['Method', 'Low', 'Base', 'High', 'At CMP'],
         [f'P/E ({va["A11"].value}x / {va["A12"].value}x / {va["A13"].value}x)', f0(va['H11'].value), f0(va['H12'].value), f0(va['H13'].value), f'{va["H10"].value:.1f}x'],
         [f'EV/EBITDA ({va["A18"].value}x / {va["A19"].value}x / {va["A20"].value}x)', f0(va['H18'].value), f0(va['H19'].value), f0(va['H20'].value), f'{va["H17"].value:.1f}x'],
         [f'P/BV ({va["A26"].value}x / {va["A27"].value}x / {va["A28"].value}x)', f0(va['H26'].value), f0(va['H27'].value), f0(va['H28'].value), f'{va["H25"].value:.1f}x']],
        [5.6, 2.4, 2.4, 2.4, 2.4], bold_rows=(1,))
r.note('Source: FOSECO_Model_v1.xlsx, Valuation sheet. FY28E = year to December 2028. EV/EBITDA on EBITDA after the minority share of FCIL.')
r.bullet('The multiple matters most:', f'each 1x of P/E is worth about Rs.{EPS28:.0f} a share; at Foseco\'s own 41.5x median the value is about Rs.{41.5*EPS28:,.0f}. Operating answers move the target by Rs.100-400 at most.')
r.sub('Share price in the last year')
r.bullet('Feb to Sep 2026:', 'rose from about Rs.4,350 to Rs.6,850 as FCIL\'s profits came through; institutions bought in size (DIIs rose from 0.4% to 13.5% in the Sep quarter, most likely Morgan selling the shares it got in the deal; not confirmed).')
r.bullet('Since then:', 'drifted to about Rs.5,830 by late November; jumped to Rs.6,240 on the open offer (1-Dec) and is back at about Rs.5,970: the market is pricing in the time and risk of the Vesuvius deal.')
d.add_picture(CHART, width=Cm(15.0)); d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
r.note('Share price, Dec-2025 to Dec-2026 (Screener daily closes).')

# 13
r.heading('Risks')
r.bullet('The deal may not complete or may be slow:', 'antitrust reviews (RHI and Vesuvius both sell to steelmakers) and shareholder votes; if it fails, the offer floor disappears.')
r.bullet('Change of owner:', 'RHI could change royalty and fees, merge listed entities, or run Foseco differently. Royalty and fees are 6.7% of standalone revenue.')
r.bullet('FCIL margin:', f'if it falls back to 26%, the target is {tp("fc_m_26")}.')
r.bullet('Castings cycle:', f'autos, tractors (drought) and exports; standalone growth of 8% gives {tp("fs_slow_08")}.')
r.bullet('Margin mix:', f'more low-margin traded goods; standalone margin of 16% gives {tp("fs_m_16")}.')
r.bullet('Valuation:', 'the stock already trades above the peer multiple; a lower market multiple hurts more than any operating miss.')
r.sub('Questions for management')
for qq in ['When does RHI expect the Vesuvius deal to complete, and what are its plans for Foseco India (listing, mergers, royalty)?',
           'Why did FCIL\'s margin jump to 33-38%, and will the group now charge it royalty or fees?',
           'How much of Q3FY26 growth was traded goods, and at what margin?',
           'Is a merger of FCIL into Foseco India planned?']:
    r.bullet('', qq)
r.note('For internal discussion; not investment advice.')
r.save(OUT)
print('saved', OUT)
