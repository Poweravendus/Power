"""Build the CCL (copper clad laminate) industry note, v1 (23-Dec-2026).

Run:  python3 build_note.py
Inputs: ../notes/valuation_snapshot_2026-12-23.json, ../notes/ccl_stock_prices_daily_2025-2026.csv
Output: ../CCL_Industry_Note_v1.docx (and the chart PNG next to it).
Every number below is taken from ../notes/sources.md (source and date there).
"""
import csv
import json
import os
import sys
from datetime import date

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FixedFormatter
from docx.shared import Cm, Pt
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement

sys.path.insert(0, '/home/user/Power/research/_briefs')
from report_style import Report, font, shade  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
NOTES = os.path.join(ROOT, 'notes')
OUT = os.path.join(ROOT, 'CCL_Industry_Note_v1.docx')
CHART = os.path.join(ROOT, 'chart_ccl_stocks_indexed.png')

CNY_INR, HKD_INR, USD_INR = 13.84, 11.85, 92.83  # Yahoo Finance, 23-Dec-2026


def rs_from_rmb(x):
    return x * CNY_INR


# ---------------------------------------------------------------- chart
def build_chart():
    names = {'1888.HK': 'Kingboard', '600183.SS': 'Shengyi', '2383.TW': 'EMC',
             '6213.TW': 'ITEQ', '6274.TWO': 'TUC'}
    colors = ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac']  # validated slots 1-5 (light)
    rows = list(csv.DictReader(open(os.path.join(NOTES, 'ccl_stock_prices_daily_2025-2026.csv'))))
    fig, ax = plt.subplots(figsize=(6.4, 2.3), dpi=200)
    ends = []
    for (t, n), c in zip(names.items(), colors):
        pts = [(date.fromisoformat(r['date']), float(r[t])) for r in rows if r[t]]
        base = pts[0][1]
        xs = [p[0] for p in pts]
        ys = [p[1] / base * 100 for p in pts]
        ax.plot(xs, ys, color=c, lw=1.4)
        ends.append([ys[-1], n, c, xs[-1]])
    ax.set_yscale('log')
    ticks = [50, 100, 200, 400, 800, 1600]
    ax.yaxis.set_major_locator(FixedLocator(ticks))
    ax.yaxis.set_major_formatter(FixedFormatter([str(t) for t in ticks]))
    ax.yaxis.set_minor_locator(FixedLocator([]))
    ax.set_ylim(50, 2000)
    ax.grid(axis='y', color='#e6e6e6', lw=0.6)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'):
        ax.spines[s].set_color('#999999')
    ax.tick_params(colors='#555555', labelsize=7)
    ax.set_ylabel('Index, 2-Jan-2025 = 100 (log scale)', fontsize=7, color='#555555')
    # direct labels at line ends, spread so they do not collide
    ends.sort()
    last = 0
    for e in ends:
        y = max(e[0], last * 1.32) if last else e[0]
        ax.annotate(f'{e[1]} {e[0]:.0f}', xy=(e[3], e[0]), xytext=(e[3], y), fontsize=7,
                    color='#333333', ha='left', va='center',
                    textcoords='data', annotation_clip=False)
        last = y
    ax.set_xlim(date(2025, 1, 1), date(2027, 2, 15))
    fig.tight_layout()
    fig.savefig(CHART)
    plt.close(fig)


# ---------------------------------------------------------------- report helpers
r = Report()
d = r.d


def tbl(rows, widths, bold_rows=(), left_cols=(0,), size=8.5):
    return r.table(rows, widths, bold_rows=bold_rows, size=size, left_cols=left_cols)


def src(text):
    r.note('Source: ' + text)


# ---------------------------------------------------------------- data
val = json.load(open(os.path.join(NOTES, 'valuation_snapshot_2026-12-23.json')))['stocks']

# ---------------------------------------------------------------- title and key table
r.title('Copper Clad Laminates (CCL): India Industry Note')
kt = d.add_table(rows=3, cols=6); kt.style = 'Table Grid'; kt.alignment = WD_TABLE_ALIGNMENT.CENTER; kt.autofit = False
KW = [2.6, 3.4, 2.6, 2.6, 2.2, 3.0]
for j, w in enumerate(KW):
    kt.columns[j].width = Cm(w)
key = [
    [('Name', 1), ('Copper clad laminates (base material of PCBs)', 0), None, None, ('Date', 1), ('23-Dec-26', 0)],
    [('Sector', 1), ('Electronics materials; linked stock: Ratnaveer Precision (NSE: RATNAVEER)', 0), None, None, ('Author', 1), ('Dheeraj Kripalani', 0)],
    [('Reason for Report: Industry note to test the Ratnaveer CCL assumptions', 1), None, None, None, None, None]]
for i, row in enumerate(key):
    for j, v in enumerate(row):
        if v is None:
            continue
        c = kt.cell(i, j); c.width = Cm(KW[j]); p = c.paragraphs[0]
        font(p.add_run(v[0]), 9.5, bold=bool(v[1]))
        p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.0
        if v[1]:
            shade(c, 'D9D9D9')
kt.cell(0, 1).merge(kt.cell(0, 3)); kt.cell(1, 1).merge(kt.cell(1, 3)); kt.cell(2, 0).merge(kt.cell(2, 5))
r.note('Rs. conversions at 23-Dec-2026 rates: RMB 1 = Rs.13.84, HK$1 = Rs.11.85, US$1 = Rs.92.83. One standard sheet = 1,245 x 1,041 mm = 1.3 sq m. Facts carry a source; "opinion" marks broker or industry-body views; "our estimate" marks our arithmetic. Full log: notes/sources.md.')

# ---------------------------------------------------------------- 1. Summary
r.heading('Summary')
r.bullet('The product:', 'CCL is glass-fibre cloth soaked in epoxy resin and pressed between copper foils. Every PCB starts as a CCL sheet. It is about 30% of a PCB\'s material bill (PIB, 5-Jan-2026). The world market was about US$18.7bn in 2025 (+24%, Prismark), and China holds about three-quarters of it.', tick=True)
r.bullet('The cycle is at or near its peak:', 'AI servers, a glass-cloth shortage and copper took standard FR-4 sheet prices in China from about RMB 110 to RMB 370-390 (3.5x) by October 2026. UBS sees the peak around June 2027 (opinion). Standard thick-cloth FR-4, the grade a new Indian plant makes, stopped rising in October 2026 on weak appliance demand (Citi, 3-Dec-2026, opinion). Global CCL stocks are 48-80% below their mid-2026 highs.', tick=True)
r.bullet('India is small and import-fed:', 'India imported about 19,700 tonnes of CCL worth US$82m in 2025 (UN Comtrade): about 43-66 lakh sheets, 79% from China. The market is small because India still imports about 88% of its bare PCBs (boards made abroad already contain their laminate).', tick=True)
r.bullet('Too much Indian capacity is coming:', 'Ratnaveer\'s 79.2 lakh sheets a year alone is 1.2-1.8x India\'s 2025 imports. Wipro\'s plant is already running, and Kaynes, Syrma, Envair and Amber plan their own. ECMS (the electronics component scheme) gives laminate makers a 25% capex subsidy but no sales-linked incentive, and imports pay only about 5% duty.', tick=True)
r.bullet('Management\'s FY29 CCL case looks too high:', 'Rs.2,005 crore of revenue and a 25.9% margin need full plant output, more than India\'s entire import volume today, at peak-cycle margins.', tick=True)
r.bullet('Our model (v2) is roughly right on price but too high on volume:', 'Rs.2,000 a sheet in FY29E is a fair mid-cycle price for a standard sheet, and FY28E may be too low. 80% utilisation in FY29E is too high (55-65% fits the evidence better). A 20% margin is at the top of the range (15-16% is more likely). The three-month delay per line is reasonable, perhaps slightly optimistic.', tick=True)

# ---------------------------------------------------------------- 2. What CCL is
r.heading('What CCL Is and How It Is Made')
r.bullet('Making it:', 'woven glass-fibre cloth runs through a resin bath and a drying oven (a "treater"), which turns it into prepreg: glass cloth soaked in half-cured resin. Sheets of prepreg are stacked with copper foil on one or both sides, then pressed under heat until the resin cures. The result is CCL.')
r.bullet('Prepreg:', 'is sold on its own as well. It is the glue between layers in a multilayer board. A 10-layer board needs several CCL "cores" bonded together with prepreg.')
r.bullet('Sizes:', 'laminate is sold in full sheets (usually 1,245 x 1,041 mm) or cut into panels sized for the PCB maker\'s line. Thickness runs from 0.05 mm (thin cores) to 3.2 mm, with 1.6 mm the common board. Copper is measured in ounces: 1 oz is 35 microns thick.')
r.bullet('Key terms:', 'Tg (glass transition temperature) is the heat at which the resin softens; a higher Tg survives lead-free soldering and engine bays. Dk (dielectric constant) and Df (dissipation factor) measure how much a material slows and weakens a signal; low Dk and Df mean faster, cleaner signals. Thick cloth (style 7628) goes into standard boards; thin cloth (1080, 2116) goes into thin, high-layer boards.')
r.caption('CCL grades, from commodity to specialty')
tbl([['Grade', 'What is different', 'Used in', 'Main makers'],
     ['Standard FR-4 (Tg 130-140)', 'Glass and epoxy, flame retardant (FR)', 'Appliances, power supplies, LED, single- and double-sided boards', 'All; Ratnaveer\'s first product'],
     ['High-Tg FR-4 (Tg 150-180)', 'Resin stays stiff at higher heat', 'Automotive, multilayer boards', 'Kingboard, Shengyi, Nan Ya, ITEQ'],
     ['Halogen-free', 'Flame retardant without bromine', 'Phones, laptops', 'EMC (about one-third of this segment)'],
     ['High-speed / low-loss (M4 to M9)', 'Special resin (PPE), low-Dk glass, very smooth (HVLP) foil', 'AI servers, 800G switches, 5G', 'EMC, TUC, Panasonic, Shengyi, Doosan'],
     ['High-frequency (PTFE)', 'Lowest loss at radio frequencies', 'Radar, antennas, satellites', 'Rogers, Shengyi; Kaynes plans'],
     ['IC substrate (BT, ABF film)', 'For chip packages, not boards', 'GPUs, CPUs', 'Resonac 41%, MGC 23%, Doosan 19%']],
    [3.4, 4.3, 4.6, 4.1], left_cols=(0, 1, 2, 3))
src('Prismark (Oct-2025) for substrate shares; EMC ESG report 2024; Kaynes filing Aug-2025; HSBC via web search (Nov-2025) for grades. High-speed CCL sells at about 3-10x FR-4 per sq m depending on grade (vendor and broker estimates, opinion).')

# ---------------------------------------------------------------- 3. Value chain
r.heading('Value Chain and Costs')
r.bullet('Copper foil:', 'made by plating copper onto a drum. Main makers: Mitsui Kinzoku, Furukawa, Fukuda (Japan); Chang Chun, Co-Tech, Nan Ya (Taiwan); Kingboard (China). The smooth HVLP foils that AI boards need are short. In India, Indo Asia Copper has ECMS approval for a Rs.3,546 crore foil plant in Gujarat (Nov-2026).')
r.bullet('Glass yarn and cloth:', 'Nittobo (Japan) makes about 90% of T-glass, the low-expansion cloth used in AI and substrate boards (TrendForce, opinion). Others include Kingboard, Nan Ya, Taiwan Glass, Jushi, Grace Fabric, Fulltech and Asahi Kasei. We found no Indian electronic-grade glass yarn or cloth project.')
r.bullet('Resin:', 'epoxy plus hardeners (Ratnaveer lists epoxy, acetone, dicyandiamide, DMF and 2-methylimidazole: LOF p.84). High-speed grades use PPE resin; about 70% of high-purity PPE came from Saudi Arabia\'s Jubail complex, shut after drone attacks in March 2026 (ET via IPCA, May-2026).')
r.bullet('Integration matters:', 'after CCL come PCB fabricators (Kaynes, Syrma, Ascent/Amber, AT&S India, BCC Fuba in India), EMS assemblers (Dixon, Kaynes, Foxconn, Tata) and end products. Kingboard makes its own glass yarn, cloth, copper foil and resin. During the shortage that let it keep plants near full while some rivals partly stopped for lack of cloth (Kingboard 1H26 results, p.14). A new Indian maker buys all three inputs, often from the same rivals.')
r.caption('What a CCL sheet costs to make')
tbl([['Cost item', 'Share of cost', 'Comment'],
     ['Copper foil', '42%', 'Copper metal plus a processing fee; fees doubled in 2026 (UBS, opinion)'],
     ['Resin', '26%', 'Epoxy for FR-4; PPE and hydrocarbon for high-speed'],
     ['Glass fibre cloth', '19%', 'Thin and low-Dk cloth tightest; 2026 cloth prices up 124-181%'],
     ['Energy, labour, depreciation, other', 'about 13%', 'Balance (our estimate)'],
     ['CCL as share of PCB material bill', 'about 30%', 'PIB, 5-Jan-2026; 30-45% of PCB making cost (Investometry, opinion)']],
    [4.6, 2.4, 9.4], bold_rows=(5,), left_cols=(0, 2))
src('TrendForce (6-May-2026) for cost shares; UBS via 456x Research (13-Oct-2026) for 2026 glass-cloth and foil-fee moves; PIB (5-Jan-2026).')

# ---------------------------------------------------------------- 4. Global market
r.heading('Global Market and Players')
r.bullet('Size:', 'Prismark, the industry\'s reference source, puts rigid CCL (including prepreg, excluding flexible laminate) at US$15.0bn in 2024 and US$18.7bn in 2025. Paid research houses give US$14.5-23.7bn for 2025-26 because they define the market differently.')
r.bullet('Growth:', 'long-run forecasts are 5-8% a year (Fortune Business Insights 5.4% to 2034; MarketsandMarkets 8.2% to 2031, opinion). The 2024-25 jump came from high-speed CCL for AI, which grew 50% to US$4.2bn in 2024 (Prismark).')
r.bullet('Concentration:', 'the top 10 makers had 77% of 2024 sales and the top 4 had 49.7% (Prismark).')
r.bullet('Where it is made:', 'China accounted for 74.8% of laminate value and 80.2% of area consumed in 2024, and nearly 70% of high-speed output by value (Prismark). Taiwanese makers lead high-speed grades, with much of their capacity in mainland China. New plants are going to Thailand (Doosan from 2H-2028; Fulltech glass cloth from Q3-2027).')
r.caption('Global market size estimates (US$ bn)')
tbl([['Source (date)', 'Scope', '2024', '2025', 'Forecast'],
     ['Prismark (Oct-2025, Jun-2026)', 'Rigid CCL incl. prepreg', '15.0', '18.7', 'No number; outlook positive'],
     ['Fortune Business Insights (Dec-2026)', 'All CCL', '-', '20.5', '21.6 (2026); 33.0 (2034)'],
     ['MarketsandMarkets (11-Dec-2026)', 'Incl. flexible CCL', '-', '-', '23.7 (2026); 35.1 (2031)'],
     ['Other paid reports (web, 2026)', 'Various', '-', '14.5-21.5', '-']],
    [5.0, 3.8, 1.3, 1.8, 4.5], left_cols=(0, 1, 4))
src('Prismark posts of Oct-2025 and 24-Jun-2026; Fortune Business Insights; MarketsandMarkets press release via Yahoo Finance (11-Dec-2026).')
r.caption('Main makers')
tbl([['Company (listing)', 'Base', '2025 CCL sales', 'Share', 'Strength'],
     ['Elite Material, EMC (2383.TW)', 'Taiwan', 'US$3.03bn', '16.2%', 'No.1; AI server and switch boards; halogen-free'],
     ['Shengyi Technology (600183.SS)', 'China', 'US$2.47bn', 'about 13%', 'No.2; about 11 mn sheets a month; PTFE'],
     ['Kingboard Laminates (1888.HK)', 'Hong Kong / China', 'US$2.31bn', 'about 12%', 'No.3; fully integrated; over 10 mn sheets a month'],
     ['Nan Ya Plastics (1303.TW)', 'Taiwan', 'n.a.', 'top 4', 'Part of a plastics group; own cloth and foil'],
     ['ITEQ (6213.TW), TUC (6274.TWO)', 'Taiwan', 'US$1.0-1.1bn each', 'about 5-6% each', 'High-speed grades; TUC has M9 approval'],
     ['Panasonic, Resonac, MGC, Doosan, Isola, Rogers', 'Japan, Korea, US', 'n.a.', 'small', 'Megtron, substrates, PTFE niches']],
    [4.6, 2.3, 2.6, 2.1, 4.8], left_cols=(0, 1, 4))
src('Prismark (24-Jun-2026) for the top 3. ITEQ and TUC: 2025 revenue (TWD 33.1bn, 30.3bn, Yahoo Finance) at about TWD 31 per US$, shares our estimate. Capacity: UBS via 456x Research (13-Oct-2026, opinion); Kingboard 1H26 results p.15.')

# ---------------------------------------------------------------- 5. Cycle
r.heading('The 2025-26 Cycle: AI Demand, Glass-Cloth Shortage, Prices')
r.bullet('Demand:', 'AI servers use boards of 20 or more layers on low-loss laminate, and each new GPU generation (GB300, then Rubin) uses larger boards with more layers (TrendForce). Kingboard\'s shipments rose only 14% in 1H26, but its laminate EBITDA rose 170% (results p.15). Prices did the work.')
r.bullet('Glass cloth is the bottleneck:', 'cloth plants moved to AI-grade cloth, starving standard cloth. High-end weaving looms are "virtually impossible to source" (Kingboard, 1H26 p.18). Equipment lead times are 8-10 months for presses and 1.5-2 years for treaters. New glass-cloth projects produce from 2028-29 (UBS, opinion). Nittobo\'s new T-glass arrives from mid-2027 (TrendForce, opinion).')
r.bullet('Copper:', 'COMEX copper rose from US$4.26/lb (Jan-2025) to US$6.59 (Aug-2026) and is US$5.44 today. LME fell from US$14,449/t to 12,570 between 30-Oct and 19-Nov-2026, but laminate prices did not follow (Evertiq).')
r.bullet('Kingboard\'s price rises:', 'eight in 2026 and about 12 since Feb-2025, about +230% in total (Evertiq). Rounds included FR-4 +10% (28-Apr), FR-4 +10% with thin prepreg +20% (28-Aug), and +15% on thin-cloth products only (13-Oct). Citi expected another rise of over 10% on thin cloth in December, with thick cloth only "moderate" (3-Dec-2026, opinion).')
r.caption('Standard FR-4 sheet price in China (per sheet)')
tbl([['Point in the cycle', 'RMB', 'Rs. at today\'s rate', 'Source'],
     ['Before the cycle (2024 to early 2025)', 'about 110', 'about 1,520', 'UGPCB (tax-inclusive)'],
     ['Mid-2026', 'over 240', 'over 3,320', 'UGPCB'],
     ['After the Oct-2026 rise', '370-390', '5,120-5,400', 'Citi (opinion)'],
     ['2026 average (forecast)', 'about 233', 'about 3,220', 'UBS (opinion)'],
     ['Peak, about Jun-2027 (forecast)', 'about 443', 'about 6,130', 'UBS (opinion)'],
     ['Dec-2027 (forecast), then -10-20% a year from 2028', 'about 380', 'about 5,260', 'UBS (opinion)'],
     ['Ratnaveer guidance FY29 (Rs.2,531) / our model (Rs.2,000)', '183 / 145', '2,531 / 2,000', 'PR 26-Nov-2026; model v2']],
    [6.4, 2.2, 3.2, 4.6], bold_rows=(7,), left_cols=(0, 3))
src('UGPCB (Q3-2026), Citi via Futu (Oct-2026) and UBS via 456x Research (13-Oct-2026), all opinion. UBS prices are before tax; UGPCB includes 13% VAT. A Chinese price is not an Indian landed price: add freight and about 5.5% duty.')
r.bullet('Stress-testing "prices up 300%":', 'IPCA (the PCB makers\' association) told the Free Press Journal on 4-Aug-2026 that CCL prices were up "more than 300% over the past year". That overstated the position at the time. IPCA\'s own May newsletter said +50-60%, Amber said +60% (May-2026) and Electronics Weekly said +70% (Aug-2026). By November, a buyer\'s index put FR-4 (Tg150) at +248% to +351% against January 2025 (Evertiq). So "300%" fits some grades measured from early 2025 to late 2026. It does not fit a 12-month change as of August.')
r.bullet('Raw materials did not rise only "40-50%":', 'that was Ratnaveer\'s claim (Q2FY27 call p.7). Thick glass cloth rose 124% and thin cloth 181% on 2026 averages, and copper-foil fees doubled (UBS, opinion). Laminate makers\' margins still widened: Shengyi\'s gross margin went from 26% (2025) to 41.6% (Q3-2026).')
r.bullet('Where the cycle turns:', 'demand is splitting. Thin-cloth and high-speed grades are still short, possibly to 2027-28 (Citi). Thick-cloth standard FR-4 has been flat since October, and China\'s new looms mostly make thick cloth (Citi, 3-Dec-2026). New capacity: EMC 6.0 to 11.1 mn sheets a month by 2028; Shengyi +4 mn over two years; Kingboard +1.1 mn by end-2027 and +75% looms by 2028 (UBS, Kingboard). Our read: standard FR-4 is likely to fall first, from 2H-2027, just as Ratnaveer\'s lines 2-5 start.')
build_chart()
r.caption('CCL makers\' share prices, indexed (2-Jan-2025 = 100, log scale)')
d.add_picture(CHART, width=Cm(14.0))
src('Yahoo Finance daily closes to 23-Dec-2026. Peaks came in June to October 2026; the stocks are now 51-80% below those highs. Share prices have fallen ahead of profits, as in past cycles.')

# ---------------------------------------------------------------- 6. Valuations
r.heading('Global Valuations')
ord_ = [('1888.HK', 'Kingboard Laminates'), ('600183.SS', 'Shengyi Technology'), ('2383.TW', 'Elite Material (EMC)'),
        ('6213.TW', 'ITEQ'), ('6274.TWO', 'TUC'), ('1303.TW', 'Nan Ya Plastics (group)')]
pre22 = {'1888.HK': '14', '600183.SS': '23', '2383.TW': '12', '6213.TW': '14', '6274.TWO': '12', '1303.TW': 'n.a.'}
pre24 = {'1888.HK': '17', '600183.SS': '34', '2383.TW': '23', '6213.TW': '35', '6274.TWO': '20', '1303.TW': 'n.a.'}
rows = [['Company', 'Mcap Rs. cr', 'Trailing P/E', 'Forward P/E', 'EV/EBITDA', 'P/B', 'From peak', 'P/E end-22', 'P/E end-24']]
for t, n in ord_:
    v = val[t]
    rows.append([n, f"{v['mcap_rs_crore']:,}", f"{v['trailing_pe']:.1f}", f"{v['forward_pe']:.1f}", f"{v['ev_ebitda']:.1f}",
                 f"{v['pb']:.1f}", f"{(v['price'] / v['peak_close'] - 1) * 100:.0f}%", pre22[t], pre24[t]])
r.caption('Listed CCL makers on 23-Dec-2026')
tbl(rows, [3.6, 1.9, 1.5, 1.5, 1.6, 1.0, 1.5, 1.6, 1.6], size=8)
src('Yahoo Finance quoteSummary (23-Dec-2026; trailing = last 12 months, forward = next year consensus, EV/EBITDA trailing). Pre-AI P/E: our arithmetic from year-end price and that year\'s net profit (approximate). Nan Ya is a plastics group, not a pure CCL maker; no CCL-only valuation found. Panasonic, Doosan and Resonac are conglomerates; Isola is private.')
r.bullet('What the numbers say:', 'forward P/Es of 5-11x against trailing P/Es of 16-33x mean the market expects 2027 profits to be the peak and does not pay for them. Brokers cut target multiples while raising forecasts. Citi cut Kingboard\'s from 18x to 10x forward, calling 10x its "historical average". Goldman\'s implied 2027 P/E for Shengyi fell from 31x to 14.6x (Jun to Nov-2026, opinion).')
r.bullet('Before the AI re-rating:', 'at end-2022 the group traded at 12-23x trailing earnings. At end-2024, on weak 2023-24 profits, it traded at 17-35x. Through the cycle, mid-teens P/E on normal profits is a fair anchor (our estimate).')
r.bullet('For Ratnaveer:', 'CCL profits should not be valued above what the world\'s leaders get. That means about 10-15x mid-cycle earnings, not the 27x stainless-steel peer multiple in our model (our recommendation for the sum-of-parts).')

# ---------------------------------------------------------------- 7. India
r.heading('India: Demand, Imports and Policy')
r.caption('India\'s CCL imports (HS 741021, calendar years)')
tbl([['', '2019', '2020', '2021', '2022', '2023', '2024', '2025'],
     ['Value, US$ mn', '51.1', '42.4', '72.8', '80.1', '68.0', '78.4', '81.7'],
     ['Volume, tonnes', '13,951', '12,407', '15,244', '18,759', '19,581', '21,798', '19,723'],
     ['Unit value, US$/kg', '3.66', '3.41', '4.77', '4.27', '3.47', '3.60', '4.14'],
     ['China share of value', 'n.a.', 'n.a.', 'n.a.', 'n.a.', '86%', '86%', '79%']],
    [3.6] + [1.82] * 7)
src('UN Comtrade (India-reported imports, accessed 23-Dec-2026). Taiwan 4-10%, Thailand 3-6%, Korea 2-4% of 2023-25 value. 2026 data not yet published. Prepreg is classified elsewhere and is not included.')
r.bullet('Demand in sheets:', 'at 3-4.6 kg a sheet, the 2025 tonnage is about 43-66 lakh sheets a year, or 3.6-5.5 lakh a month (our estimate). That fits the company\'s "3 lakh+ sheets a month" (PPT Q1FY27 p.7). Wipro puts the double-sided and multilayer market at 1.5-2 lakh sheets (period not stated) and expects it to grow 2-3x "in a couple of years" (CircuitDigest, 16-Dec-2026).')
r.bullet('Demand in rupees:', 'the 2025 import bill was about Rs.715 crore, at pre-spike prices. With 2026 prices 2-3x higher, 2026 may reach Rs.1,500-2,500 crore (our estimate). The company\'s Rs.5,000 crore figure does not fit its own sheet count: Rs.5,000 crore over 36 lakh sheets is about Rs.13,900 a sheet.')
r.bullet('Import dependence:', 'close to 100%. BCC Fuba, a listed PCB maker, imported 97.9% of its laminate in FY25, paying Rs.1,528 per sq m (about Rs.1,980 a sheet landed) against Rs.1,613 in FY24 (AR FY25 p.105). Wipro says India imported 100% of its CCL, from China, Taiwan and Korea.')
r.bullet('Why the market is small:', 'India\'s bare-PCB market is about Rs.35,000 crore (FY25), but about 88% of boards are imported (ELCINA, 21-Dec-2026). Laminate demand comes only from boards made in India, roughly 13% of demand in FY24 (Avendus, opinion).')
r.bullet('Growth drivers:', 'domestic PCB output is forecast to grow about 45% a year to FY29 as local share rises from 13% to 31% (Avendus/EY, opinion). 24 PCB projects have ECMS approval (ELCINA, Nov-2026). A 30% anti-dumping duty applies to Chinese bare PCBs. ECMS pays multilayer-PCB makers an extra 1% incentive if their laminate is Indian. Phones and IT hardware (PLI), auto and EV electronics, defence and data centres add demand, but today most of those boards are imported.')
r.bullet('ECMS for laminate makers:', 'laminate, prepreg and copper foil are "supply chain" items. They get a 25% capex subsidy (5% of it tied to hiring) and no sales-linked incentive; the minimum investment is Rs.10 crore (Dhruva Advisors on MeitY rules, Apr-2025). State policies can add more: Syrma expects about 50% in total, mostly from the state, 6-12 months after filing (Q2FY27 call p.19). The subsidy cuts depreciation; it does not lift EBITDA.')
r.bullet('Duties:', 'basic customs duty on CCL is 5% plus a 0.5% surcharge (IGST is creditable). We found no anti-dumping duty on laminates. Industry is lobbying the other way: IPCA asked for duty-free CCL imports (4-Aug-2026) and ELCINA asked for duty cuts on PCB inputs (20-Dec-2026). Protection for an Indian maker is thin.')
r.caption('India vs China for a CCL maker')
tbl([['', 'China', 'India'],
     ['Scale', 'Kingboard alone: over 10 mn sheets a month', 'Ratnaveer at full capacity: 0.66 mn a month'],
     ['Raw materials', 'Own glass yarn, cloth, foil and resin (Kingboard, Nan Ya)', 'All imported; first foil plant only approved (Nov-2026); no glass-cloth project'],
     ['Technology', '30+ years; high-speed grades approved by AI customers', 'Chinese partners and engineers (Ratnaveer); no track record'],
     ['Customers', 'PCB clusters next door', 'Small PCB base; 88% of boards still imported'],
     ['Protection', '-', 'About 5.5% duty, no anti-dumping, users lobbying for zero duty']],
    [2.6, 6.8, 7.0], left_cols=(0, 1, 2))
src('Kingboard 1H26 results; Ratnaveer filings; ECMS release (Nov-2026); ELCINA; IPCA; Treayo/Seair (duty).')

# ---------------------------------------------------------------- 8. Indian projects
r.heading('Indian Projects and Competition')
tbl([['Project', 'Status', 'Capacity / size', 'Timing', 'Grades'],
     ['Wipro Electronic Materials (Doddaballapur, Karnataka)', 'ECMS approved Jan-2026; +Rs.1,033 crore Aug-2026', '400,000 sheets (period not stated); first plan 6 mn+ sheets incl. prepreg for Rs.500 crore', 'Operating (Dec-2026); second plant planned', 'Multilayer, communications, premium auto'],
     ['Ratnaveer Precision (Vadodara, Gujarat)', 'ECMS approved 30-Mar-2026; Rs.338 crore', '79.2 lakh sheets a year (5 lines)', 'Line 1 Feb-2027; line 5 Jun-2028', 'FR-4 and prepreg'],
     ['Kaynes Circuits (Tamil Nadu)', 'ECMS tranche 1, Oct-2025: Rs.1,167 crore', 'Rs.6,875 crore output over six years', 'Phase 2, about 3 years from approval', 'High-frequency, low-loss; captive'],
     ['Syrma SGS (Naidupeta, AP)', 'Part of Rs.1,595 crore ECMS complex', 'Not disclosed', 'Phase 2 (after PCBs); reportedly postponed', 'For own boards and other Indian PCB makers'],
     ['Envair Electrodyne (Odisha)', 'State in-principle approval 4-May-2026; ECMS applied', '31.2 lakh sq m a year (about 24 lakh sheets); Rs.137 crore', 'Two years', 'Not stated'],
     ['Amber Enterprises', 'JV talks', 'Not disclosed', '"By FY29-30"', 'Captive']],
    [3.6, 3.4, 3.9, 2.8, 2.7], left_cols=(0, 1, 2, 3, 4), size=8)
src('PIB (27-Oct-2025, 5-Jan-2026); CircuitDigest (16-Dec-2026); Deccan Herald (Jul-2025); Amber Q1FY27 call p.10 (14-Aug-2026); Kaynes AR FY26 p.19, Q2FY26 call p.10; Syrma AR FY26 p.7, 43; Envair filing (May-2026); Investometry (28-Nov-2026) for Syrma.')
r.bullet('Policy aims for the whole market:', 'we found no meaningful Indian FR-4 maker before Wipro (directory listings are mostly traders). ECMS proposals "are expected to cover the entirety of India\'s future demand for copper-clad laminates" (ET via IPCA, May-2026). Add Ratnaveer, Envair and Wipro\'s first plan and India would have about 1.6 crore sheets a year of capacity before Kaynes, Syrma and Amber, against 43-66 lakh sheets of imports in 2025 (our estimate).')

# ---------------------------------------------------------------- 9. New entrant
r.heading('How a New Entrant Wins (or Fails)')
r.bullet('Qualification:', 'a PCB maker tests a new laminate against its datasheet in its own lab. Where the end customer (a carmaker, telecom or defence buyer) approves materials, or a UL file (flammability listing) is needed per board build, it takes longer. We use 6-18 months as a rule of thumb; no published standard exists. Management\'s ramp of 30% in month 1 to 85% by April 2027 is faster than that.')
r.bullet('What it can make first:', 'standard thick-cloth FR-4 for single- and double-sided and low-layer boards. High-speed grades need low-Dk cloth and HVLP foil that are allocated to incumbents, plus years of approval in AI supply chains. That keeps a new plant in the grade where the cycle is turning first.')
r.bullet('Pricing:', 'buyers will pay the landed import price or less: the Chinese price plus freight and about 5.5% duty. Indian advantages are shorter lead times (imports take at least two months from order, says Wipro) and less working capital tied up.')
r.bullet('Copper sets a floor:', 'a 1.6 mm sheet with 1 oz copper on both sides holds about 0.8 kg of copper, worth about Rs.880 at today\'s price (our estimate). Rs.947 a sheet (Ratnaveer\'s earlier plan) cannot be that product. Ratnaveer\'s sheet size, thickness, copper weight and prepreg share should be asked.')
r.caption('EBITDA margins of global makers through the cycle')
tbl([['', '2018', '2019', '2020', '2021', '2022', '2023', '2024', '2025', '2026 YTD'],
     ['Kingboard (integrated)', '24.8%', '22.5%', '24.9%', '31.9%', '19.6%', '14.6%', '16.0%', '20.6%', '27.7% (1H)'],
     ['Shengyi', '-', '-', '-', '-', '15.4%', '14.5%', '15.6%', '19.7%', '26.5% (9M)'],
     ['EMC', '-', '-', '-', '-', '18.7%', '21.8%', '22.6%', '23.0%', '32.3% (Q3)'],
     ['ITEQ (not integrated)', '-', '-', '-', '-', '12.3%', '9.8%', '10.2%', '12.3%', '19.4% (TTM)'],
     ['TUC (not integrated)', '-', '-', '-', '-', '11.4%', '12.8%', '16.8%', '16.7%', '24.5% (TTM)']],
    [3.3] + [1.33] * 8 + [2.4], size=8)
src('Kingboard annual and interim results 2019-2026 (company EBITDA over revenue, our arithmetic); others: Yahoo Finance normalised EBITDA (23-Dec-2026). Kingboard averaged 21.9% over 2018-25 and fell to 14.6% in the 2023 trough. Shengyi\'s gross margin: 26.5% (2021), 18.7% (2023), 41.6% (Q3-2026).')
r.bullet('Capacity math:', 'Ratnaveer\'s 79.2 lakh sheets is about 6.6% of Kingboard\'s monthly output and about 1.4% of world rigid-CCL area (2024). In India it is 1.2-1.8x total 2025 imports. To run at 80% in FY29, it needs about 50 lakh sheets of sales, roughly all of India\'s 2025 imports, while competing with Wipro.')

# ---------------------------------------------------------------- 10. Ratnaveer
r.heading('What It Means for Ratnaveer')
r.caption('Management claims tested against industry facts')
tbl([['Claim', 'Industry evidence', 'Verdict'],
     ['"No producer in India" (Q2FY27 call p.6-7)', 'Wipro\'s plant is operational (late 2026); Kaynes, Syrma, Envair and Amber are planned', 'Out of date'],
     ['Orders for about 50% of capacity (PR 21-Nov-2026)', '39.6 lakh sheets is 60-90% of India\'s 2025 imports; no names; the covering letter says "LOIs"; product not yet qualified', 'Treat as letters of intent'],
     ['Rs.2,531 a sheet implied for FY29', '= RMB 183: about half of today\'s Chinese spot but 1.7x the pre-cycle level; it would need prices to stay high after the expected 2028 fall; 2.7x the Rs.947 in its own plan five days earlier', 'Possible in FY28, high for FY29'],
     ['25.9% EBITDA margin', 'Integrated leaders\' peak (Kingboard 27.7% in 1H26, 31.9% in 2021); 15-22% through the cycle; non-integrated makers 10-17%', 'Too high'],
     ['Rs.2,005 crore CCL revenue in FY29', 'Needs all 79.2 lakh sheets sold in FY29 with line 5 only from Jun-2028; more than India\'s entire import volume', 'Too high'],
     ['"Prices +300%, raw materials +40-50%"', 'Prices 2.5-4.5x since Jan-2025 (by Nov-2026); glass cloth +124-181%, foil fees 2x', 'Price roughly right; inputs understated']],
    [4.4, 8.6, 3.4], left_cols=(0, 1, 2), size=8)
src('Ratnaveer PRs (21 and 26-Nov-2026), Q2FY27 call (3-Nov-2026), filing Nov-2026 p.1; industry facts as in sections above.')
r.caption('Our model inputs (v2): verdict and recommendation (model not changed)')
tbl([['Input (v2)', 'Verdict', 'Reason', 'Suggested'],
     ['Price Rs.2,000 a sheet, FY27E-FY29E (Rs.1,900 FY30E)', 'Reasonable for FY29E; FY28E may be low', 'Pre-cycle Chinese FR-4 about Rs.1,520 at today\'s rate; India landed about Rs.1,980 in FY25; copper and the rupee now higher. FY28 falls near the price peak (Rs.5,000+ in China)', 'FY28E Rs.2,500-3,000; FY29E Rs.2,000-2,200; FY30E Rs.1,900. Lower if the sheet mix is thin or prepreg-heavy'],
     ['Utilisation 80% in FY29E (65% FY28E, 85% FY30E)', 'Too high', '80% of 62.1 lakh = about 50 lakh sheets, roughly all 2025 imports, in year two, against Wipro and others, as FR-4 turns', 'FY29E 55-65%; FY30E 70-75%'],
     ['EBITDA margin 20% (15% FY28E)', 'High end', 'Non-integrated makers 10-17%; Kingboard trough 14.6%; ECMS gives no sales-linked incentive; inputs bought from rivals', 'FY29E 15-16%; 20% only if prices hold'],
     ['About 3 months late per line', 'Reasonable, slightly optimistic', 'Line 1 slipped 3 months; schedule changed twice in November; treaters take 1.5-2 years to deliver; Chinese vendors busy', 'Keep 3 months for line 2; test 6 months for lines 3-5']],
    [3.5, 2.4, 6.2, 4.3], left_cols=(0, 1, 2, 3), size=8)
src('Model inputs from research/Ratnaveer_Precision/notes/assumptions_proposed.md (v2, 22-Dec-2026). Suggestions are ours and for the investor to decide.')
r.bullet('Net effect:', 'we may be too conservative on FY28E price (even a 40% discount to Chinese spot is about Rs.3,000 a sheet, but volume that year is only about 15 lakh sheets). We are not conservative enough on FY29E volume and margin: the plant\'s second year coincides with the likely down-leg in standard FR-4 and with new Indian rivals.')

# ---------------------------------------------------------------- 11. Risks
r.heading('Risks')
r.bullet('Cycle turn and Chinese supply:', 'when thick-cloth FR-4 prices fall (likely from 2H-2027), Chinese makers with spare capacity can ship to India over a 5.5% duty, with no anti-dumping duty in place.')
r.bullet('Indian overcapacity:', 'ECMS-backed projects aim to cover all of India\'s demand. Ratnaveer alone exceeds today\'s imports, so it needs exports or very fast PCB localisation.')
r.bullet('Raw materials:', 'glass cloth and copper foil are imported, often from integrated rivals, in a shortage. Integrated makers kept running in 2026 while others stopped for lack of cloth.')
r.bullet('Technology and people:', 'there is one Chinese technology partner, a Chinese CTO and 22 Chinese engineers installing the lines. The company has no electronics-materials track record, and UL and customer approvals are still ahead.')
r.bullet('Policy:', 'IPCA and ELCINA lobby for duty-free CCL. ECMS subsidy cash comes late (claims follow completion; 6-12 months to receive).')
r.bullet('Upside risks:', 'the shortage lasts into 2028 (UBS, opinion); Indian PCB output grows at the forecast 45% a year; India gets anti-dumping duty on CCL; Ratnaveer exports into Asia\'s shortage.')

# ---------------------------------------------------------------- 12. Sources
r.heading('Sources')
r.note('Prismark (Oct-2025, Jun-2026); TrendForce (6-May-2026); Evertiq / Confidee index (23-Nov-2026); Digitimes (31-Aug, 6-Nov-2026); Kingboard Laminates results 2019-1H26 (HKEX); Yahoo Finance prices, valuations and fundamentals (23-Dec-2026); UBS (12-Oct-2026), Citi (3-Dec-2026), Goldman Sachs and Nomura via 456x Research (13-Oct, 9-Nov-2026) and BigGo Finance (opinion).')
r.note('India: UN Comtrade HS 741021; PIB ECMS releases (27-Oct-2025, 5-Jan-2026); Dhruva Advisors on ECMS (11-Apr-2025); IPCA e-newsletters (May, Jun-2026); Free Press Journal (4-Aug-2026); ELCINA via Maritime Gateway (21-Dec-2026); Avendus/EY (Nov-2025); CircuitDigest (16-Dec-2026); Investometry (28-Nov-2026). Filings via StockScans: Ratnaveer, Amber, Kaynes, Syrma, BCC Fuba, Envair. Full log with URLs: notes/sources.md.')

r.save(OUT)
print('saved', OUT)
