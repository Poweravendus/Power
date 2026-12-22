"""Ratnaveer Precision Engineering - initiating note v2 (base CCL case moved about halfway to management) in the investor's report format (research/_briefs/REPORT_FORMAT.md).
All numbers from RATNAVEER_Model_v2.xlsx (proposed single case) and notes/qfm_sensitivities.json.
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

BASE = '/home/user/Power/research/Ratnaveer_Precision'
OUT = f'{BASE}/Ratnaveer_Note_v2.docx'
CHART = f'{BASE}/exhibits/price_since_listing.png'
wb = openpyxl.load_workbook(f'{BASE}/RATNAVEER_Model_v2.xlsx', data_only=True)
fs, va, asm, q = wb['Financials'], wb['Valuation'], wb['Assumptions'], wb['Qtrly']
S = json.load(open(f'{BASE}/notes/qfm_sensitivities.json'))
COL = {'FY24': 'D', 'FY25': 'E', 'FY26': 'F', 'FY27E': 'G', 'FY28E': 'H', 'FY29E': 'I', 'FY30E': 'J'}
g = lambda r, y, sh=fs: sh[f'{COL[y]}{r}'].value
cr = lambda x: x / 10.0
f0 = lambda x: f'{x:,.0f}' if x >= 0 else f'({-x:,.0f})'; f1 = lambda x: f'{x:,.1f}' if x >= 0 else f'({-x:,.1f})'; f2 = lambda x: f'{x:,.2f}'; pc = lambda x: f'{x * 100:.1f}%'
CMP = va['C2'].value; TP = va['C35'].value; UP = va['C37'].value; EPS29 = va['C34'].value; RATING = va['C38'].value
MCAP = va['C5'].value / 10; PE = va['C33'].value; OWN = va['C41'].value; ADJ = va['C42'].value
so = wb['SOTP']; SOTP = so['C20'].value; SOTP_UP = so['C22'].value; SOTP_RT = so['C23'].value
B = S['base']['tp']
tp = lambda k: f"Rs.{S[k]['tp']:,.0f}"
dl = lambda k: f"{S[k]['tp'] - B:+,.0f}"

# ---- price chart (weekly since listing, plus the last day)
ph = json.load(open(f'{BASE}/notes/price_history_weekly_since_listing_screener_2026-12-22.json'))
px = [v for v in ph['datasets'] if v['metric'] == 'Price'][0]['values']
dts = [datetime.strptime(a, '%Y-%m-%d') for a, _ in px]; pr = [float(b) for _, b in px]
fig, ax = plt.subplots(figsize=(6.3, 1.4), dpi=200)
ax.plot(dts, pr, color='#1F4E79', lw=1.2)
ax.axhline(98, color='#A6A6A6', lw=0.6, ls='--')
ax.set_ylim(40, 560)
ax.text(dts[30], 68, 'IPO price Rs.98', fontsize=6.5, color='#595959')
marks = [('2025-12-05', 'QIP Rs.145', (-30, 28)), ('2026-09-11', 'Rights Rs.264', (-75, 18)),
         ('2026-11-27', 'CCL targets (26-Nov)', (-110, 12)), ('2026-12-22', '22-Dec: lower circuit', (-105, -22))]
for d_, lab, off in marks:
    k = min(range(len(dts)), key=lambda i: abs((dts[i] - datetime.strptime(d_, '%Y-%m-%d')).days))
    ax.annotate(lab, (dts[k], pr[k]), xytext=off, textcoords='offset points', fontsize=6.3, color='#595959',
                arrowprops=dict(arrowstyle='-', color='#7F7F7F', lw=0.5))
ax.xaxis.set_major_formatter(mdates.DateFormatter('%b-%y')); ax.tick_params(labelsize=7)
for s_ in ('top', 'right'):
    ax.spines[s_].set_visible(False)
ax.set_ylabel('Rs.', fontsize=7); ax.grid(axis='y', color='#E0E0E0', lw=0.5)
plt.tight_layout(); plt.savefig(CHART); plt.close()

r = Report(); d = r.d
r.title('Ratnaveer Precision Engineering Ltd')
kt = d.add_table(rows=5, cols=6); kt.style = 'Table Grid'; kt.alignment = WD_TABLE_ALIGNMENT.CENTER; kt.autofit = False
KW = [2.9, 2.6, 3.1, 2.6, 2.4, 2.9]
for j, w in enumerate(KW):
    kt.columns[j].width = Cm(w)
key = [[('Name', 1), ('Ratnaveer Precision Engineering Ltd (NSE: RATNAVEER)', 0), None, None, ('Date', 1), ('22-Dec-26', 0)],
       [('Sector', 1), ('Stainless steel products; copper clad laminates', 0), None, None, ('Author', 1), ('Dheeraj Kripalani', 0)],
       [('Current Market Price (Rs)', 1), (f'{CMP:,.2f}', 0), ('Market Cap (Rs Crore)', 1), (f'{MCAP:,.0f}', 0), ('Rating', 1), (SOTP_RT, 0)],
       [('Target Price (Rs)', 1), (f'{SOTP:,.0f}', 0), ('Basis', 1), ('SOTP, FY29E EV/EBITDA', 0), ('Upside', 1), (f'{SOTP_UP*100:.0f}%', 0)],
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
r.note(f'CMP is the NSE close of 22-Dec-2026, at the 20% lower circuit (prior close Rs.514.55; no company news explains the fall); to be replaced with Bloomberg. Market cap on 83.93 mn shares. '
       'Rs. crore unless stated. FY = year to March. Assumptions are our proposal and still to be agreed. For internal discussion; not investment advice.')

# 1
r.heading('Company Overview')
r.bullet('What it does:', 'a Vadodara stainless steel (SS) processor: polished finishing sheets, washers and sheet-metal parts, tubes and pipes, and (since FY26) nuts and bolts. It melts scrap and rolls its own strip for washers (AR26 p.10-13).')
r.bullet('What is new:', 'a five-line copper clad laminate (CCL) plant for printed circuit boards, 79.2 lakh sheets a year; line 1 due Feb-2027 (PR 26-Nov-2026).')
r.bullet('Owners:', 'founder Vijay Sanghavi (MD and also CFO) and family 38.7%; institutions about 4%; 62,461 shareholders (Sep-2026).')
r.bullet('Size:', f'FY26 revenue Rs.{cr(g(6,"FY26")):,.0f} crore, EBITDA Rs.{cr(g(14,"FY26")):,.0f} crore ({pc(g(15,"FY26"))}), PAT Rs.{cr(g(25,"FY26")):,.0f} crore; 45,571 t produced. Market cap Rs.{MCAP:,.0f} crore.')
r.bullet('Money raised:', 'about Rs.800 crore of equity in three years (IPO Sep-2023 at Rs.98, preferential, QIP at Rs.145, promoter warrants at Rs.143-159, rights at Rs.264) against Rs.184 crore of cumulative profit (LOF p.59-61).')

# 2
r.heading('Business Model')
r.bullet('A conversion spread on metal:', 'it buys SS coils (Jindal Stainless, Sambhav) and scrap, and about 75% is bought back-to-back against orders (Infomerics Apr-2026 p.4). Metal is about 84% of revenue; the company keeps a spread of about Rs.25 of EBITDA per kg.')
r.bullet('Volume, not price, drives profit:', 'tonnes doubled from 23,027 (FY24) to 45,571 (FY26) at 89% use of capacity (LOF p.30-31).')
r.bullet('Mix matters:', 'finishing sheets realise about Rs.161 per kg; washers, tubes and fasteners Rs.330-410. Moving tonnes to these lines is the margin story.')
r.bullet('Distributor-led and domestic:', 'top 10 customers are 56% of sales; western India is 85% of domestic sales; exports only 5% (LOF p.24-26).')
r.bullet('Working-capital heavy:', 'many SKUs and small orders; inventory 99 days and receivables 60 days in FY26. Free cash flow has been negative every year.')

# 3
r.heading('Industry')
r.sub('Stainless steel products')
r.bullet('What SS is:', 'steel with at least 10.5% chrome, often nickel; it does not rust. Grade 304 (8% nickel) is used in kitchens, pharma and food plants; 200-series (low nickel) in utensils and furniture.')
r.bullet('Prices:', 'follow nickel, chrome and the big mills\' list prices, and are passed through with a lag; inventory gains or losses swing quarterly margins.')
r.bullet('Demand:', 'Indian SS demand is expected to grow 7-8% a year (AR26 p.48, citing ISSDA) from lifts, metros, airports, appliances, process plants and solar mounting.')
r.bullet('Competition:', 'fragmented: unlisted polishing units, unorganised washer makers, and listed tube makers (Ratnamani, Venus Pipes, Suraj, Scoda Tubes).')
r.sub('Copper clad laminates')
r.bullet('What CCL is:', 'glass-fibre cloth soaked in epoxy with copper foil pressed on; the base board of every PCB and about 30% of a PCB\'s material cost (PIB, Jan-2026).')
r.bullet('Market:', 'India uses about Rs.5,000 crore a year, over 90% imported (company, PPT Q1FY27 p.7). Prices rose sharply in 2026 on AI-server demand and glass-cloth shortages (Kingboard\'s eighth rise in Oct-2026, Digitimes).')
r.bullet('Not empty for long:', 'Wipro\'s laminate project was approved under the ECMS scheme in Jan-2026 (PIB) and Kaynes has a laminate project; management says "there is no producer available in our country" (Q2FY27 call p.6).')

# 4
r.heading('Products')
FY26 = [('Finishing sheets', '52%', '35,142', '161', 'Lifts, kitchens, cladding, metro, airports'),
        ('Washers, sheet metal, solar hooks', '26%', '6,847', '406', 'Autos, rail, machinery, solar mounting, EU distributors'),
        ('Tubes and pipes', '7%', '2,095', '334', 'Oil and gas, pharma, food, power, water'),
        ('Fasteners (nuts, bolts)', '6%', '1,487', '399', 'Industrial; started FY26'),
        ('Scrap and other', '9%', '-', '-', 'Offcuts sold back to the market'),
        ('CCL (from FY27)', '-', '-', '-', 'PCB makers: autos, electronics, telecom')]
r.caption('FY26 product mix')
r.table([['Product', 'Share of revenue', 'Tonnes', 'Rs. per kg', 'Who buys'], *[list(x) for x in FY26]], [4.2, 2.2, 1.8, 1.8, 6.4], left_cols=(0, 4))
r.note('Source: LOF Aug-2026 p.27-31 (revenue share uses total income). AR26 p.10 shows a different split (washers and fasteners 14.7%); the company\'s product data are not consistent.')

# 5
r.heading('Segments and Segmental Analysis')
r.para('The company reports one segment (stainless steel) with a domestic / export split. We model two businesses: SS products and CCL.')
r.bullet('SS: growth from tonnes and mix.', f'Revenue per kg fell from Rs.{g(13,"FY24",asm):.0f} to Rs.{g(13,"FY26",asm):.0f} in FY26 because finishing-sheet realisation dropped from Rs.206 to Rs.161 per kg (unexplained); EBITDA per kg held at Rs.{g(35,"FY26",asm):.1f}.')
r.bullet('Exports:', 'Rs.44.9 / 49.9 / 55.2 crore in FY24-FY26 (7.6% / 5.6% / 5.2% of revenue); Germany is half (AR26 note 44 p.204). H1FY27 exports fell to 3.7%.')
r.bullet('CCL:', 'no revenue yet. Management projects Rs.49.5 / 653 / 2,005 crore in FY27-FY29 at a 25.9% EBITDA margin (PR 26-Nov-2026 p.4).')

# 6
r.heading('Historical Numbers and Commentary')
H3 = ['FY24', 'FY25', 'FY26']
r.caption('Annual financials (consolidated)')
r.table([['Rs. crore', 'FY24', 'FY25', 'FY26'],
         ['SS tonnes', *[f0(g(10, y, asm)) for y in H3]],
         ['Revenue', *[f1(cr(g(6, y))) for y in H3]],
         ['EBITDA (excl. other income)', *[f1(cr(g(14, y))) for y in H3]],
         ['EBITDA margin', *[pc(g(15, y)) for y in H3]],
         ['PAT', *[f1(cr(g(25, y))) for y in H3]],
         ['R&D raw material capitalised (not in cost)', *[f1(cr(g(81, y))) for y in H3]],
         ['CFO after interest', *[f1(cr(g(52, y))) for y in H3]],
         ['Equity raised', *[f1(cr(g(55, y))) for y in H3]],
         ['Net debt', *[f1(cr(g(67, y))) for y in H3]],
         ['ROE', '-', pc(g(73, 'FY25')), pc(g(73, 'FY26'))]],
        [7.0, 2.8, 2.8, 2.8], bold_rows=(2, 5))
r.note('Source: AR26 p.164-167 and AR25 p.108-111 (audited); tonnes LOF p.30-31; R&D AR24 p.111, AR25 p.151, AR26 p.207.')
r.caption('Quarterly trend')
QL = ['C', 'D', 'E', 'F', 'G', 'H']
r.table([['Rs. crore', 'Q1FY26', 'Q2FY26', 'Q3FY26', 'Q4FY26', 'Q1FY27', 'Q2FY27'],
         ['Revenue', *[f0(cr(q[f'{c}6'].value)) for c in QL]],
         ['EBITDA margin (excl. other income)', *[pc(q[f'{c}10'].value) for c in QL]],
         ['Other income', *[f1(cr(q[f'{c}11'].value)) for c in QL]],
         ['PAT', *[f1(cr(q[f'{c}16'].value)) for c in QL]]],
        [5.2, 1.9, 1.9, 1.9, 1.9, 1.9, 1.9])
r.note('Source: company results and presentations; Q3FY26 derived as FY26 less the other quarters.')
r.bullet('Fast growth, thin margins:', 'revenue +80% in two years; EBITDA margin 8-11%; ROE fell to 12% as equity grew faster than profit.')
r.bullet('Profit quality is weak:', 'capitalised R&D (99% raw material) was 75% of FY26 PBT. With it expensed, FY26 PAT would be about Rs.29 crore, not Rs.64 crore (model, R&D memo).')
r.bullet('Cash has not followed profit:', 'receivables +166% and advances to suppliers tripled to Rs.170 crore in FY26; CFO negative in FY26 and H1FY27.')

# 7
r.heading('Value Chain')
r.bullet('1. Inputs:', 'SS coils from Jindal Stainless and others; scrap. Top supplier 39% of purchases (LOF p.24).')
r.bullet('2. Melting and rolling (Units IV-V):', 'scrap to ingots to strip for washers; about 90% green power (company).')
r.bullet('3. Processing (Units I-III):', 'polishing lines, presses for washers and clips, tube mills, cold forging of nuts and bolts.')
r.bullet('4. CCL (Unit VI):', 'resin mixing, glass-cloth impregnation, lay-up with copper foil, pressing; Chinese equipment and a Chinese CTO (Q2FY27 call p.4).')
r.bullet('5. Sales:', 'distributors and stockists in western India; exports through 89 distributors in 31 countries (small in value).')

# 8
r.heading('Moat')
r.bullet('Scale and range in washers:', '3,300 washer SKUs, own strip from scrap, and claimed India\'s largest SS washer exporter.')
r.bullet('Backward integration:', 'melting scrap lowers washer raw-material cost.')
r.bullet('First-mover in CCL, maybe:', 'ECMS approval and a head start, but Wipro and Kaynes have approved projects and Chinese makers set the price.')
r.bullet('What the numbers show:', 'EBITDA margin 8-11%, ROE 12-17%, negative free cash flow and steady equity raising: no pricing power. Half the revenue (finishing sheets) is a commodity process with low entry barriers.')
r.bullet('Verdict:', 'no meaningful moat in SS; the CCL moat is unproven until customers qualify the product.', tick=True)

# 9
r.heading('Growth Drivers')
r.sub('Industry')
r.bullet('SS demand 7-8% a year;', 'infrastructure, lifts, appliances, solar mounting.')
r.bullet('Electronics localisation:', 'ECMS capital support, and a 2% incentive to buyers of Indian CCL (management, Q2FY27 call p.11).')
r.sub('Company specific')
r.bullet('Phase II:', 'about 21,700 t more capacity for washers, tubes, fasteners and clips (Infomerics p.5).')
r.bullet('CCL:', 'five lines by mid-2028 per management; claimed orders for "nearly 50%" of capacity (PR 21-Nov-2026), customers not named.')
r.bullet('Management\'s plan:', 'FY29 revenue Rs.3,914 crore and EBITDA Rs.775 crore (PR 26-Nov-2026), against Rs.1,069 crore and Rs.112 crore in FY26.')

# 10
r.heading('Our Assumptions and Future Numbers')
r.bullet('SS volume:', f'{f0(g(10,"FY27E",asm))} / {f0(g(10,"FY28E",asm))} / {f0(g(10,"FY29E",asm))} / {f0(g(10,"FY30E",asm))} t; realisation Rs.{g(13,"FY27E",asm):.0f} per kg in FY27E (mix), then +4% / +3% / +3%. SS revenue Rs.{cr(g(15,"FY29E",asm)):,.0f} crore in FY29E vs guidance Rs.1,909 crore.')
r.bullet('SS margin:', f'{pc(g(34,"FY27E",asm))} rising to {pc(g(34,"FY30E",asm))} (H1FY27 9.8%; guidance 12.25-13.4%).')
r.bullet('CCL:', f'line 1 from Mar-2027, later lines about three months behind schedule; utilisation 65% / 80% / 85% in FY28E-FY30E (claimed orders cover about 50%); Rs.{g(26,"FY29E",asm):,.0f} per sheet in FY29E, about halfway between the old plan (Rs.947) and the new one (Rs.2,531); EBITDA margin {pc(g(36,"FY29E",asm))}, management\'s own earlier guidance, vs 25.9% now guided. CCL revenue Rs.{cr(g(27,"FY29E",asm)):,.0f} crore in FY29E vs Rs.2,005 crore guided.')
r.bullet('Why halfway:', 'in v1 we cut line timing, utilisation, price and margin separately; stacked, those four cuts assumed everything goes wrong at once (target Rs.475). We keep the delay (it has already happened) and put the trust discount in the risks and the R&D check instead of in every line.')
r.bullet('Below EBITDA:', 'depreciation steps up with CCL; interest 8%; tax 16% rising to 22%; R&D capitalisation continues at 5% of SS revenue.')
r.bullet('Cash:', 'capex Rs.286 / 267 / 161 / 99 crore (incl. CCL, R&D and a Rs.100 crore subsidy in FY29-FY30); free cash flow turns positive only in FY30E; warrants bring Rs.45 crore in FY28E.')
Y = ['FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
r.caption('Forecast summary')
r.table([['Rs. crore', 'FY26A', 'FY27E', 'FY28E', 'FY29E', 'FY30E'],
         ['SS revenue', *[f0(cr(g(8, y))) for y in Y]],
         ['CCL revenue', *[f0(cr(g(9, y))) for y in Y]],
         ['Total revenue', *[f0(cr(g(6, y))) for y in Y]],
         ['EBITDA (excl. other income)', *[f1(cr(g(14, y))) for y in Y]],
         ['EBITDA margin', *[pc(g(15, y)) for y in Y]],
         ['PAT', *[f1(cr(g(25, y))) for y in Y]],
         ['EPS (Rs.)', *[f2(g(75, y)) for y in Y]],
         ['EPS with R&D expensed (Rs.)', *[f2(g(89, y)) for y in Y]],
         ['ROE', *[pc(g(73, y)) for y in Y]],
         ['Net debt / (net cash)', *[f0(cr(g(67, y))) for y in Y]]],
        [5.6, 2.1, 2.1, 2.1, 2.1, 2.1], bold_rows=(3, 7))
r.note('Source: RATNAVEER_Model_v2.xlsx. EPS on weighted shares (83.9 mn now, 87.7 mn after warrants).')

# 11
r.heading('Peer Comparison')
rows = [['Company', 'P/E (x)', 'EV/EBITDA (x)', 'P/BV (x)', 'OPM', 'ROE']]
for i in range(6):
    rr_ = 50 + i
    rows.append([va[f'B{rr_}'].value, f'{va[f"C{rr_}"].value:.1f}', f'{va[f"D{rr_}"].value:.1f}', f'{va[f"E{rr_}"].value:.1f}', pc(va[f'F{rr_}'].value), pc(va[f'G{rr_}'].value)])
rows.append(['Average', f'{va["C56"].value:.1f}', f'{va["D56"].value:.1f}', f'{va["E56"].value:.1f}', pc(va['F56'].value), pc(va['G56'].value)])
rows.append(['Ratnaveer at CMP (FY26A EPS, EBITDA, book)', f'{va["C57"].value:.1f}', f'{va["D57"].value:.1f}', f'{va["E57"].value:.1f}', pc(va['F57'].value), pc(va['G57'].value)])
r.table(rows, [5.4, 1.8, 2.3, 1.8, 1.8, 1.8], bold_rows=(7, 8))
r.note('Source: StockScans, 22-Dec-2026 (trailing); check on Bloomberg. No listed Indian CCL maker exists. Excluded: Jindal Stainless (steel mill), Welspun Specialty (192x), Remi Edelstahl, Prakash Steelage, Shah Metacorp (tiny or distressed), Sterling Tools (auto fasteners).')
r.bullet('Ratnaveer already trades above the peer average', f'on trailing earnings (45x the last four quarters\' EPS of Rs.9.08, {va["C57"].value:.0f}x FY26 EPS, vs 27x) with lower margins and returns than Venus or Ratnamani. The premium is entirely for CCL.')
r.bullet('Own history:', 'the stock\'s median P/E since listing is 19.3x (Screener, three years).')

# 12
r.heading('Our Outlook (Investment Thesis), Valuation and Target Price')
r.bullet('The SS business is real but ordinary:', 'tonnes doubled, but margins are thin, cash flow negative and reported profit leans on capitalised R&D.', tick=True)
r.bullet('CCL is a genuine opportunity with an unproven executor:', 'the timing, price per sheet and margin are all being promoted well above what the company itself said a month earlier.', tick=True)
r.bullet('Our case:', f'EPS Rs.{g(75,"FY27E"):.2f} / {g(75,"FY28E"):.2f} / {EPS29:.2f} in FY27E-FY29E, with CCL at Rs.{cr(g(9,"FY29E")):,.0f} crore of FY29E revenue (management: Rs.2,005 crore).', tick=True)
r.bullet(f'Target Rs.{SOTP:,.0f}, {SOTP_RT} (sum of the parts):', f'SS at 16x FY29E EV/EBITDA (the peer average) and CCL at 15x with a 25% discount until the plant runs, less net debt: {SOTP_UP*100:+.0f}%. The single 27x P/E on group EPS (Rs.{TP:,.0f}) treats CCL earnings like proven SS earnings; we now value them separately.', tick=True)
r.bullet(f'Cross-check: 27x P/E Rs.{TP:,.0f}, {RATING}:', f'{PE:.0f}x FY29E EPS (the plain peer average), {UP*100:+.0f}%. Cross-checks: own median P/E (19.3x) Rs.{OWN:,.0f} ({OWN/CMP-1:+.0%}); R&D expensed Rs.{ADJ:,.0f} ({ADJ/CMP-1:+.0%}). The upside is almost all CCL: if CCL fails the value is {tp("ccl_fails")}.', tick=True)
r.caption('Valuation matrix, FY29E (Rs. per share)')
r.table([['Method', 'Low', 'Base', 'High', 'At CMP'],
         [f'P/E ({va["A11"].value}x / {va["A12"].value}x / {va["A13"].value}x)', f0(va['I11'].value), f0(va['I12'].value), f0(va['I13'].value), f'{va["I10"].value:.1f}x'],
         [f'EV/EBITDA ({va["A18"].value}x / {va["A19"].value}x / {va["A20"].value}x)', f0(va['I18'].value), f0(va['I19'].value), f0(va['I20'].value), f'{va["I17"].value:.1f}x'],
         [f'P/BV ({va["A26"].value}x / {va["A27"].value}x / {va["A28"].value}x)', f0(va['I26'].value), f0(va['I27'].value), f0(va['I28'].value), f'{va["I25"].value:.1f}x']],
        [5.6, 2.4, 2.4, 2.4, 2.4], bold_rows=(1,))
r.note('Source: RATNAVEER_Model_v2.xlsx, Valuation sheet. Peer averages: P/E 27x, EV/EBITDA 16x, P/BV 2.8x. Per-share values on 87.7 mn diluted shares.')
r.caption('Sum of the parts, FY29E (primary)')
r.table([['Business', 'FY29E EBITDA (Rs. cr)', 'EV/EBITDA (x)', 'Discount', 'Value (Rs. cr)', 'Per share (Rs.)'],
         ['Stainless steel', f1(so['C5'].value/10), f"{so['C6'].value:.0f}", '-', f0(so['C7'].value/10), f0(so['C7'].value/so['C19'].value)],
         ['Copper clad laminates', f1(so['C10'].value/10), f"{so['C11'].value:.0f}", f"{so['C12'].value*100:.0f}%", f0(so['C13'].value/10), f0(so['C25'].value)],
         ['Less: net debt (Mar-28E)', '', '', '', f0(-so['C17'].value/10), f0(-so['C17'].value/so['C19'].value)],
         ['Equity value', '', '', '', f0(so['C18'].value/10), f0(SOTP)]],
        [4.4, 2.6, 2.0, 1.7, 2.3, 2.0], bold_rows=(4,))
r.note('Source: RATNAVEER_Model_v2.xlsx, SOTP sheet. 87.7 mn diluted shares. No listed Indian CCL maker; global makers re-rated from about 15-20x to 40-80x P/E in 2025-26 on AI demand (A-shares; industry report, low confidence). CCL at 10x / 20x: Rs.492 / Rs.662.')
r.bullet('What the price pays for CCL:', f"SS alone is worth about Rs.{so['C24'].value:,.0f} a share, so the CMP pays only about Rs.{so['C26'].value:,.0f} for CCL: about {so['C27'].value:.0f}x its FY29E EBITDA.")
r.sub('What is priced in')
r.bullet('The market is not paying for management\'s plan, or even ours:', f'Rs.{CMP:,.0f} is {va["I10"].value:.0f}x our FY29E EPS and only {CMP/S["ccl_mgmt_case"]["eps29"]:.0f}x the EPS management\'s CCL case implies. At 27x the price needs FY29E EPS of Rs.{va["C44"].value:.1f}, {va["C44"].value/EPS29-1:+.0%} vs our case.')
r.bullet('So the price assumes CCL is about a year late or much smaller:', f'a one-year delay gives {tp("ccl_delay_1yr")}; Rs.947 per sheet (the old plan) {tp("ccl_price_low_947")}; a 10% CCL margin {tp("ccl_margin_10")}; failure {tp("ccl_fails")}.')
r.bullet('The upside needs management to be right:', f'its price alone {tp("ccl_price_mgmt_2531")}; its margin alone {tp("ccl_margin_mgmt")}; its whole CCL case {tp("ccl_mgmt_case")}.')
r.sub('Share price')
r.bullet('Up four-fold in nine months, then a 20% fall:', 'Rs.131 at end-March 2026, Rs.264 rights issue in September, Rs.515 on 21-Dec after the CCL targets, Rs.411.65 at the lower circuit on 22-Dec with no company news. 630 bulk and block deals in 13 months, mostly trading desks (StockScans).')
d.add_picture(CHART, width=Cm(12.5)); d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
r.note('Share price since listing (Screener weekly closes; last point is the 22-Dec-2026 close).')

# 13
r.heading('Risks')
r.bullet('CCL execution:', f'delays already (Nov-2026 to Feb-2027); a Chinese technology partner and CTO; customer qualification. One-year delay {tp("ccl_delay_1yr")} ({dl("ccl_delay_1yr")}).')
r.bullet('CCL price cycle:', f'the 2026 laminate spike can reverse; Rs.1,200 per sheet gives {tp("ccl_price_1200")} ({dl("ccl_price_1200")}).')
r.bullet('Accounting:', 'R&D raw material capitalised (AR26 note 61 p.207; AR25 note 61A p.151); dies and tools Rs.83 crore capitalised in FY25; revenue booked on dispatch "which may precede transfer of control" (AR26 note 24.3 p.191); unexplained tax credit and an auditor emphasis on tax (AR26 note 18.2 p.188; Q2FY27 review p.3).')
r.bullet('Cash and working capital:', 'receivables +166% and an ageing table that does not reconcile (AR26 note 10.1 p.182); advances to suppliers Rs.170 crore (note 14 p.183); negative CFO; equity raised 3x cumulative profit.')
r.bullet('Governance and disclosure:', 'MD is also CFO; promoter took warrants at Rs.143-159 but skipped the rights at Rs.264 (LOF p.20); guidance changed within days; conflicting capacity, product and employee data (AR26 p.2, 9, 10; LOF p.27-31).')
r.bullet('Stock:', 'speculative trading, a 20% lower circuit on 22-Dec without an explanation; dilution from 3.8 mn warrants at Rs.159.')
r.sub('Questions for management')
for qq in ['Who are the CCL customers behind "50% of capacity", at what price per sheet and for how long?',
           'What physically is the Rs.56 crore of raw material capitalised as R&D in FY26, and why is it not a cost?',
           'Why are receivables and supplier advances growing far faster than sales, and when does operating cash flow turn positive?']:
    r.bullet('', qq)
r.save(OUT)
print('saved', OUT)
