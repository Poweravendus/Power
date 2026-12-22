"""Nelcast - initiating note v1 in the investor's report format (research/_briefs/REPORT_FORMAT.md).
All numbers from NELCAST_Model_v1.xlsx (proposed single case) and notes/qfm_sensitivities.json.
Run: python3 -I build_note_v1.py"""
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

BASE = '/home/user/Power/research/Nelcast'
OUT = f'{BASE}/Nelcast_Note_v1.docx'
CHART = f'{BASE}/exhibits/price_1y.png'
wb = openpyxl.load_workbook(f'{BASE}/NELCAST_Model_v1.xlsx', data_only=True)
fs, va, asm, q = wb['Financials'], wb['Valuation'], wb['Assumptions'], wb['Qtrly']
S = json.load(open(f'{BASE}/notes/qfm_sensitivities.json'))
COL = {'FY24': 'D', 'FY25': 'E', 'FY26': 'F', 'FY27E': 'G', 'FY28E': 'H', 'FY29E': 'I', 'FY30E': 'J'}
g = lambda r, y, sh=fs: sh[f'{COL[y]}{r}'].value
cr = lambda x: x / 10.0
f0 = lambda x: f'{x:,.0f}'; f1 = lambda x: f'{x:,.1f}'; f2 = lambda x: f'{x:,.2f}'; pc = lambda x: f'{x * 100:.1f}%'
CMP = va['C2'].value; TP = va['C35'].value; UP = va['C37'].value; EPS29 = va['C34'].value; RATING = va['C38'].value
MCAP = va['C4'].value / 10; PE = va['C33'].value; OWN = va['C41'].value
B = S['base']['tp']
tp = lambda k: f"Rs.{S[k]['tp']:,.0f}"
dl = lambda k: f"{S[k]['tp'] - B:+,.0f}"

# ---- price chart (1 year)
ph = json.load(open(f'{BASE}/notes/price_history_screener_2026-12-22.json'))
px = [v for v in ph['datasets'] if v['metric'] == 'Price'][0]['values']
dts = [datetime.strptime(a, '%Y-%m-%d') for a, _ in px]; pr = [float(b) for _, b in px]
fig, ax = plt.subplots(figsize=(6.3, 1.6), dpi=200)
ax.plot(dts, pr, color='#1F4E79', lw=1.3)
i4 = [k for k, d_ in enumerate(dts) if d_.strftime('%Y-%m-%d') == '2026-12-04']
if i4:
    ax.annotate('4-Dec: theme radar', (dts[i4[0]], pr[i4[0]]), xytext=(-95, 8), textcoords='offset points', fontsize=6.5, color='#595959',
                arrowprops=dict(arrowstyle='-', color='#7F7F7F', lw=0.6))
ax.xaxis.set_major_formatter(mdates.DateFormatter('%b-%y')); ax.tick_params(labelsize=7)
for s_ in ('top', 'right'):
    ax.spines[s_].set_visible(False)
ax.set_ylabel('Rs.', fontsize=7); ax.grid(axis='y', color='#E0E0E0', lw=0.5)
plt.tight_layout(); plt.savefig(CHART); plt.close()

r = Report(); d = r.d
r.title('Nelcast Ltd')
kt = d.add_table(rows=5, cols=6); kt.style = 'Table Grid'; kt.alignment = WD_TABLE_ALIGNMENT.CENTER; kt.autofit = False
KW = [2.9, 2.6, 3.1, 2.6, 2.4, 2.9]
for j, w in enumerate(KW):
    kt.columns[j].width = Cm(w)
key = [[('Name', 1), ('Nelcast Ltd (NSE: NELCAST)', 0), None, None, ('Date', 1), ('22-Dec-26', 0)],
       [('Sector', 1), ('Auto components: iron castings', 0), None, None, ('Author', 1), ('Dheeraj Kripalani', 0)],
       [('Current Market Price (Rs)', 1), (f'{CMP:,.2f}', 0), ('Market Cap (Rs Crore)', 1), (f'{MCAP:,.0f}', 0), ('Rating', 1), (RATING, 0)],
       [('Target Price (Rs)', 1), (f'{TP:,.0f}', 0), ('Basis', 1), (f'{PE:.0f}x FY29E EPS', 0), ('Upside', 1), (f'{UP*100:.0f}%', 0)],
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
r.note('CMP is the NSE close of 22-Dec-2026 (Screener); to be replaced with Bloomberg. Rs. crore unless stated. FY = year to March. '
       'Assumptions are our proposal and still to be agreed. For internal discussion; not investment advice.')

# 1
r.heading('Company Overview')
r.bullet('What it does:', 'India\'s largest ductile iron jobbing foundry: heavy iron castings such as axle housings, differential carriers and transmission housings for trucks, tractors, off-highway equipment and railways (PPT Q2FY27 p.10-11).')
r.bullet('Plants:', 'three near Chennai (Gudur 60,000 t, Ponneri 40,000 t, Pedapariya 60,000 t): 160,000 t of capacity, with 50,000 t more possible "with minimal investment" (PPT p.12, 18).')
r.bullet('Owners:', 'promoter family (P. Radhakrishna Reddy, founded 1982; MD P. Deepak) 74.87%. Institutions own about 0.1%, so the stock is almost uncovered.')
r.bullet('Size:', f'FY26 revenue Rs.{cr(g(6,"FY26")):,.0f} crore, EBITDA Rs.{cr(g(17,"FY26")):,.0f} crore ({pc(g(18,"FY26"))}), PAT Rs.{cr(g(30,"FY26")):,.0f} crore; 91,304 t produced. Market cap Rs.{MCAP:,.0f} crore.')

# 2
r.heading('Business Model')
r.bullet('A conversion business:', 'it buys pig iron and steel scrap (44% of revenue), melts and moulds them, and sells castings at about Rs.145-160 per kg. EBITDA is about Rs.12-14 per kg, so margins are thin (7-9%).')
r.bullet('Volume drives profit:', 'power, labour and plant costs are largely fixed per plant, so more tonnes lift EBITDA per kg. Utilisation was only 57% in FY26.')
r.bullet('Metal costs are passed on with a lag:', 'prices are reset roughly quarterly; the Q1FY27 lag cost about Rs.4 per kg (Q1FY27 call).')
r.bullet('Sticky customers:', 'about 80% of export parts and 50-60% of domestic parts are single-sourced (PPT p.16). Three customers are 40.6% of revenue (AR FY26 note 38).')
r.bullet('Moving up the chain:', 'a Rs.75 crore machining investment (deployed by H2FY28) adds machining and sub-assembly at customers\' request.')

# 3
r.heading('Industry')
r.bullet('Domestic end-markets grow slowly:', 'tractors about 5-6% a year in the medium term (flat in FY27); M&HCV 5-8% a year (company, citing ICRA/CRISIL). Tractor volumes record 11.6 lakh units in FY26, so a drought year is a real risk.')
r.bullet('Global castings are moving to India:', 'US foundries are closing, buyers want a second source outside China, and Indian foundries are competitive on cost and quality (Q2FY27 call).')
r.sub('The Europe+1 theme')
r.bullet('What it is:', 'European manufacturers adding India as a second supplier, helped by the India-EU trade deal (signing in Dec-2026, in force 2027).')
r.bullet('Where Nelcast stands:', 'it has won one large European truck maker and some orders from customers whose European supplier was going bankrupt. Management says Europe is "a little more circumspect" and "doesn\'t look like it will be a very large percentage" yet (Q1FY27 call p.3, 9).')
r.bullet('Our read:', 'the export jump so far is the US (truck share gains, US foundry closures), not Europe. Europe is an option for FY29 and beyond, not in today\'s numbers. The US tariff on India fell to 17% in the 15-Dec India-US deal, which helps the part that is real today.')
r.bullet('Watch:', 'whether the EU carbon border tax (CBAM) applies to iron castings, which could absorb part of the duty gain.')

# 4
r.heading('Products')
r.bullet('Trucks (M&HCV, 35% of H1FY27 revenue):', 'differential carriers, axle housings, bogie suspension brackets.')
r.bullet('Tractors (27%):', 'transmission and rear axle housings, 4WD axle housings; new 500 kg front and rear axles for high-HP tractors.')
r.bullet('Exports (about 34%):', 'machined castings for North American trucks and US farm equipment; South-East Asia and Europe smaller.')
r.bullet('Others (about 4%):', 'off-highway (forklift axles), railways (brake discs, metro baseplates), passenger vehicles.')

# 5
r.heading('Segments and Segmental Analysis')
r.para('One reportable segment. The useful split is domestic vs exports, and by end-market.')
EX = lambda y: cr(g(12, y, asm))
r.caption('Domestic and exports')
r.table([['Rs. crore', 'FY24', 'FY25', 'FY26', 'H1FY27'],
         ['Exports', f0(EX('FY24')), f0(EX('FY25')), f0(EX('FY26')), '254'],
         ['Domestic', *[f0(cr(g(15, y, asm))) for y in ('FY24', 'FY25', 'FY26')], f0(cr(q['I6'].value) - 254.1)],
         ['Total revenue', *[f0(cr(g(6, y))) for y in ('FY24', 'FY25', 'FY26')], f0(cr(q['I6'].value))],
         ['Exports, % of revenue', *[pc(g(14, y, asm)) for y in ('FY24', 'FY25', 'FY26')], pc(254.1 / cr(q['I6'].value))]],
        [5.8, 2.4, 2.4, 2.4, 2.4], bold_rows=(3,))
r.note('Source: PPT Q2FY27 p.19; AR FY26 note 38; model.')
r.bullet('Exports swing with the US:', 'flat at Rs.445 crore in FY24-FY25, -14% in FY26 as US customers paused on tariffs, then +78% in Q2FY27.')
r.bullet('Domestic grew in FY26:', 'tractors had a record year and trucks recovered; FY27 tractor demand is expected to be flat.')

# 6
r.heading('Historical Numbers and Commentary')
H3 = ['FY24', 'FY25', 'FY26']
r.caption('Annual financials')
r.table([['Rs. crore', 'FY24', 'FY25', 'FY26'],
         ['Tonnes', *[f0(g(6, y, asm)) for y in H3]],
         ['Realisation (Rs./kg)', *[f1(g(8, y, asm)) for y in H3]],
         ['Revenue', *[f1(cr(g(6, y))) for y in H3]],
         ['EBITDA (excl. other income)', *[f1(cr(g(17, y))) for y in H3]],
         ['EBITDA margin', *[pc(g(18, y)) for y in H3]],
         ['EBITDA per kg, incl. other income (Rs.)', *[f1(g(28, y, asm)) for y in H3]],
         ['PAT', *[f1(cr(g(30, y))) for y in H3]],
         ['  of which land-sale gains', '17.8', '3.8', '-'],
         ['Free cash flow (after interest)', *[f1(cr(g(63, y))) for y in H3]],
         ['Net debt', *[f1(cr(g(75, y))) for y in H3]],
         ['ROE', '-', pc(g(81, 'FY25')), pc(g(81, 'FY26'))]],
        [6.4, 3.0, 3.0, 3.0], bold_rows=(3, 7))
r.note('Source: AR FY25 and FY26 (standalone, audited); AR FY26 p.22 for tonnes.')
r.caption('Quarterly trend')
QL = ['C', 'D', 'E', 'F', 'G', 'H']
r.table([['Rs. crore', 'Q1FY26', 'Q2FY26', 'Q3FY26', 'Q4FY26', 'Q1FY27', 'Q2FY27'],
         ['Revenue', *[f0(cr(q[f'{c}6'].value)) for c in QL]],
         ['EBITDA margin', *[pc(q[f'{c}10'].value) for c in QL]],
         ['EBITDA per kg incl. other income (Rs.)', *[f1(q[f'{c}21'].value) for c in QL]],
         ['PAT', *[f1(cr(q[f'{c}16'].value)) for c in QL]]],
        [5.2, 1.9, 1.9, 1.9, 1.9, 1.9, 1.9])
r.note('Source: StockScans standalone quarters; tonnes from company data (Q3-Q4FY26 derived). Per-kg figures derived from rounded quarterly data (company: Q1FY27 Rs.9.48). Q1FY27 hit by labour shortages and plant stoppages.')
r.bullet('Ten years of low growth:', 'production was 92,533 t in FY19 and 91,304 t in FY26. Revenue rose mainly through metal prices; margins stayed at 6-9%.')
r.bullet('Profit quality:', 'FY24 PAT included Rs.17.8 crore of land-sale gains; without it FY26 PAT is the best "clean" year so far.')
r.bullet('Lumpy quarters:', 'EBITDA per kg swung from Rs.9.5 (Q1FY27, company figure) to Rs.14.3 (Q2FY27): metal-price lags, freight and plant stoppages move it by Rs.3-5 a quarter.')

# 7
r.heading('Value Chain')
r.bullet('1. Inputs:', 'pig iron, steel scrap (Chennai auto hub supplies scrap), ferro-alloys, silica sand from Gudur; power (65-70% renewable, Q1FY27 call); it owns 93% of NC Energy, a power-generation company.')
r.bullet('2. Pattern and method design:', 'with the customer; new parts take months of sampling and validation.')
r.bullet('3. Melting, moulding and pouring:', 'high-pressure green-sand moulding lines (DISA, KW, Sinto).')
r.bullet('4. Fettling and machining:', 'cleaning and finishing are largely outsourced today (Rs.215 crore in FY26); machining is coming in-house.')
r.bullet('5. Delivery:', 'to OEMs and tier-1s in India; machined castings by sea from Chennai and Krishnapatnam ports to North America and Europe.')

# 8
r.heading('Moat')
r.bullet('Scale and range:', 'the largest ductile iron jobbing foundry in India, with castings up to 400-500 kg that few Indian foundries can make.')
r.bullet('Switching costs:', 'single-sourced parts (80% of exports) need months of validation to move; customers rarely switch mid-programme.')
r.bullet('Location:', 'scrap, sand and ports close to the plants; a cost edge over US and European foundries.')
r.bullet('But it is a commodity-like business:', 'EBITDA margins of 6-11% for a decade, ROE of 2-10%, and metal costs passed on with a lag. Customers set prices; Nelcast earns a conversion fee.')
r.bullet('Verdict:', 'a modest moat: scale and qualification protect volumes, not margins. Returns depend on utilisation, not pricing power.', tick=True)

# 9
r.heading('Growth Drivers')
r.sub('Industry')
r.bullet('Global sourcing shift:', 'US foundry closures, China+1, and Europe+1 starting.')
r.bullet('Heavier vehicles:', 'four-wheel-drive tractors and heavy tippers moving to cast axles (12 cast-axle part numbers developed, Q1FY27 call).')
r.sub('Company specific')
r.bullet('New products:', 'heavy tractor parts, cast axles and US agri large castings, guided at a Rs.200-250 crore run-rate by end-FY27.')
r.bullet('Capacity is already built:', 'moving from 57% to 75%+ utilisation needs little capex.')
r.bullet('Machining:', 'more value per kg from H2FY28.')
r.bullet('Management\'s plan:', '130,000 t in 2-3 years; EBITDA Rs.15 per kg in FY27 and "a prospect of Rs.18" in three years; exports +50% from about Rs.500 crore.')

# 10
r.heading('Our Assumptions and Future Numbers')
r.bullet('Volume:', '98,000 t in FY27E, then 106,000 / 115,000 / 123,000 t (72% use in FY29E), below the 130,000 t guidance.')
r.bullet('Realisation:', 'Rs.156 per kg in FY27E, then +3% / +2% / +2% (mix and machining).')
r.bullet('Exports:', '+36% in FY27E, then +12% / +12% / +10%: about Rs.200 crore more over three years, close to the guided "majority" of Rs.250 crore.')
r.bullet('Costs:', 'materials 44.3% of revenue; power Rs.16.3 and fettling/machining Rs.27.0 per kg in FY27E (+3% a year); other costs Rs.127 crore, +6% a year.')
r.bullet('Result:', f'EBITDA per kg (company basis) Rs.{g(28,"FY27E",asm):.1f} / {g(28,"FY28E",asm):.1f} / {g(28,"FY29E",asm):.1f}: below the Rs.15 and Rs.18 guidance. H2FY27E is about Rs.13.5, under Q2FY27\'s Rs.14.3.')
r.bullet('Cash:', 'capex Rs.65 / 80 / 40 / 45 crore (incl. machining); receivables fall from 97 to 92 days; borrowings about Rs.200-250 crore. Free cash flow is negative in FY27-FY28 as working capital and machining absorb cash.')
Y = ['FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
r.caption('Forecast summary')
r.table([['Rs. crore', 'FY26A', 'FY27E', 'FY28E', 'FY29E', 'FY30E'],
         ['Tonnes', *[f0(g(6, y, asm)) for y in Y]],
         ['Revenue', *[f1(cr(g(6, y))) for y in Y]],
         ['Revenue growth', *[pc(g(7, y)) for y in Y]],
         ['EBITDA (excl. other income)', *[f1(cr(g(17, y))) for y in Y]],
         ['EBITDA margin', *[pc(g(18, y)) for y in Y]],
         ['EBITDA per kg incl. other income (Rs.)', *[f1(g(28, y, asm)) for y in Y]],
         ['PAT', *[f1(cr(g(30, y))) for y in Y]],
         ['EPS (Rs.)', *[f2(g(83, y)) for y in Y]],
         ['ROE', *[pc(g(81, y)) for y in Y]],
         ['Net debt', *[f1(cr(g(75, y))) for y in Y]]],
        [5.6, 2.1, 2.1, 2.1, 2.1, 2.1], bold_rows=(2, 7, 8))
r.note('Source: NELCAST_Model_v1.xlsx.')

# 11
r.heading('Peer Comparison')
rows = [['Company', 'P/E (x)', 'EV/EBITDA (x)', 'P/BV (x)', 'Why a peer']]
for i in range(4):
    rr_ = 46 + i
    rows.append([va[f'B{rr_}'].value, f'{va[f"C{rr_}"].value:.1f}', f'{va[f"D{rr_}"].value:.1f}', f'{va[f"E{rr_}"].value:.1f}', va[f'F{rr_}'].value])
rows.append(['Average', f'{va["C50"].value:.1f}', f'{va["D50"].value:.1f}', f'{va["E50"].value:.1f}', ''])
rows.append(['Nelcast (FY26A at CMP)', f'{va["C51"].value:.1f}', f'{va["D51"].value:.1f}', f'{va["E51"].value:.1f}', '3-year median P/E 24.6x'])
r.table(rows, [3.8, 1.7, 2.2, 1.7, 7.0], bold_rows=(5, 6), left_cols=(0, 4))
r.note('Source: StockScans, 22-Dec-2026 (trailing); check on Bloomberg. Excluded: AIA Engineering, Bharat Forge, Electrosteel Castings, PTC Industries (different businesses).')
r.bullet('The peer range is very wide (17-47x):', 'Kirloskar Ferrous, the closest iron-casting business, trades at 17x; the premium peers (Steelcast, Happy Forgings) are more specialised, higher-margin businesses.')
r.bullet('Nelcast has re-rated:', 'from a 25x median to 36-40x trailing in a year, on the export story.')

# 12
r.heading('Our Outlook (Investment Thesis), Valuation and Target Price')
r.bullet('Real momentum:', 'record Q2FY27, exports +78%, new products in production and machining coming. Volume growth on existing capacity is the most profitable growth a foundry can get.', tick=True)
r.bullet('But Europe+1 is mostly a label here:', 'today\'s export jump is the US. Europe is a small, early win.', tick=True)
r.bullet('Our case:', f'EPS Rs.{g(83,"FY27E"):.2f} / {g(83,"FY28E"):.2f} / {EPS29:.2f} in FY27E-FY29E, on volume rising 26% by FY29E and EBITDA per kg reaching about Rs.14.6, below management\'s plan.', tick=True)
r.bullet(f'Target Rs.{TP:,.0f}, {RATING}:', f'{PE:.0f}x FY29E EPS (the plain peer average), {UP*100:+.0f}%. At Nelcast\'s own 3-year median P/E (24.6x) it is Rs.{OWN:,.0f}, {OWN/CMP-1:+.0%}: a HOLD.', tick=True)
r.caption('Valuation matrix, FY29E (Rs. per share)')
r.table([['Method', 'Low', 'Base', 'High', 'At CMP'],
         [f'P/E ({va["A11"].value}x / {va["A12"].value}x / {va["A13"].value}x)', f0(va['I11'].value), f0(va['I12'].value), f0(va['I13'].value), f'{va["I10"].value:.1f}x'],
         [f'EV/EBITDA ({va["A18"].value}x / {va["A19"].value}x / {va["A20"].value}x)', f0(va['I18'].value), f0(va['I19'].value), f0(va['I20'].value), f'{va["I17"].value:.1f}x'],
         [f'P/BV ({va["A26"].value}x / {va["A27"].value:.0f}x / {va["A28"].value}x)', f0(va['I26'].value), f0(va['I27'].value), f0(va['I28'].value), f'{va["I25"].value:.1f}x']],
        [5.6, 2.4, 2.4, 2.4, 2.4], bold_rows=(1,))
r.note('Source: NELCAST_Model_v1.xlsx, Valuation sheet. Peer averages: P/E 36x, EV/EBITDA 20x, P/BV 5x.')
r.sub('What is priced in')
r.bullet('At its own history, the price already pays for our case:', f'Rs.{CMP:,.0f} is {va["I10"].value:.0f}x our FY29E EPS, about its 3-year median of 24.6x. So the market already discounts volume +26% and margins near Rs.14.6 per kg.')
r.bullet('The upside needs one of two things:', f'the re-rating to peer multiples holds (Rs.{TP:,.0f}), or management\'s volume plan happens ({tp("volume_mgmt")} at 36x).')
r.bullet('The downside is real:', f'flat realisation after FY27 gives {tp("real_flat")}; a weak volume year {tp("volume_low")}. Each Rs.1 per kg of EBITDA in FY29E is worth about Rs.36 a share.')
r.sub('Share price')
r.bullet('Doubled in a year:', f'Rs.107 a year ago, Rs.161 on 4-Dec when our theme radar flagged it, Rs.{CMP:,.0f} now (+38% since). The exchanges asked about the price and volume on 3 and 10 December; the company said nothing was pending.')
d.add_picture(CHART, width=Cm(15.0)); d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
r.note('Share price, last 12 months (Screener daily closes to 22-Dec-2026).')

# 13
r.heading('Risks')
r.bullet('Operating leverage cuts both ways:', f'a 1-point rise in materials gives {tp("mat_plus1")} ({dl("mat_plus1")}); fettling +Rs.2 per kg {tp("fet_plus2")} ({dl("fet_plus2")}).')
r.bullet('US demand and tariffs:', f'exports are mostly US trucks and farm equipment; a pre-buy before January emission rules could reverse. Exports flat after FY27 gives {tp("exports_flat")}.')
r.bullet('Tractor cycle:', 'tractors are 27% of revenue after a record FY26; a drought year would cut volumes.')
r.bullet('Concentration:', 'three customers are 40.6% of revenue.')
r.bullet('Working capital and debt:', 'receivables near 98 days; free cash flow negative in FY27-FY28 in our case while machining is built.')
r.bullet('Valuation:', 'the stock has doubled; at its own historical multiple the upside is near zero.')
r.bullet('Earnings quality:', 'past land-sale gains (FY24 Rs.17.8 crore) inflated PAT; no governance red flags found (related-party payments about Rs.6.8 crore, AR FY26 note 50).')
r.sub('Questions for management')
for qq in ['Exports by country and customer: how much of Q2FY27\'s Rs.141 crore is Europe?',
           'What tonnage do you plan for FY28 and FY29, and how much is signed?',
           'What takes EBITDA per kg from Rs.13.6 to Rs.15 and Rs.18, and is the guidance including other income?',
           'Will the US pre-buy before January emission rules reverse in FY28?',
           'Machining: capex by year, revenue and margin added, and funding.']:
    r.bullet('', qq)
r.save(OUT)
print('saved', OUT)
