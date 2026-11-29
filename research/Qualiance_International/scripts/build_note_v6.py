"""Qualiance International - initiating note v6 (v5 + moat section) in the investor's report format
(research/_briefs/REPORT_FORMAT.md; built on research/_briefs/report_template.docx).
Numbers from QUALIANCE_Model_v3.xlsx. Run: python3 -I build_note_v5.py"""
import copy, json, os
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import openpyxl

BASE = '/home/user/Power/research/Qualiance_International'
TPL = '/home/user/Power/research/_briefs/report_template.docx'
OUT = f'{BASE}/Qualiance_International_Note_v6.docx'
CHART = f'{BASE}/notes/price_chart_v5.png'

wb = openpyxl.load_workbook(f'{BASE}/QUALIANCE_Model_v3.xlsx', data_only=True)
fs, va, asm = wb['Financials'], wb['Valuation'], wb['Assumptions']
COL = {'FY23': 'D', 'FY24': 'E', 'FY25': 'F', 'FY26': 'G', 'FY27E': 'H', 'FY28E': 'I', 'FY29E': 'J', 'FY30E': 'K'}
g = lambda row, y, sh=fs: sh[f'{COL[y]}{row}'].value
cr = lambda x: x / 10.0
f0 = lambda x: f'{x:,.0f}'
f1 = lambda x: f'{x:,.1f}'
pc = lambda x: f'{x * 100:.1f}%'
par = lambda x: f'({abs(x):,.1f})' if x < -0.05 else f'{x:,.1f}'
CMP = va['C2'].value; TP = va['C35'].value; UP = va['C37'].value; EPS29 = va['C34'].value; RATING = va['C38'].value
MCAP = va['C4'].value / 10
CMP27 = 126.00

# ---------------- price chart (Screener daily closes since listing) ----------------
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime
ph = json.load(open(f'{BASE}/notes/price_history_screener_2026-11-27.json'))
px = [v for v in ph['datasets'] if v['metric'] == 'Price'][0]['values']
dts = [datetime.strptime(a, '%Y-%m-%d') for a, _ in px]; pr = [float(b) for _, b in px]
fig, ax = plt.subplots(figsize=(6.3, 1.45), dpi=200)
ax.plot(dts, pr, color='#1F4E79', lw=1.4)
ax.axhline(127, color='#7F7F7F', lw=0.8, ls='--'); ax.text(dts[0], 129, 'IPO price Rs.127', ha='left', fontsize=7, color='#595959')
ax.xaxis.set_major_formatter(mdates.DateFormatter('%d-%b')); ax.tick_params(labelsize=7)
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)
ax.set_ylabel('Rs.', fontsize=7); ax.grid(axis='y', color='#E0E0E0', lw=0.5)
plt.tight_layout(); plt.savefig(CHART); plt.close()

# ---------------- document on the investor's template ----------------
d = docx.Document(TPL)
BLUE = RGBColor(0x0F, 0x47, 0x61); GREY = RGBColor(0x59, 0x59, 0x59)


def font(r, size=10, bold=False, italic=False, color=None, underline=False):
    r.font.name = 'Calibri'; r.font.size = Pt(size); r.bold = bold; r.italic = italic; r.underline = underline
    rpr = r._r.get_or_add_rPr(); rf = rpr.find(qn('w:rFonts'))
    for k in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rf.set(qn(k), 'Calibri')
    if color is not None:
        r.font.color.rgb = color


def pfmt(p, before=0, after=4, just=True, keep=False):
    f = p.paragraph_format; f.space_before = Pt(before); f.space_after = Pt(after); f.line_spacing = 1.08
    if just:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if keep:
        f.keep_with_next = True


def title(text):
    p = d.add_paragraph(); font(p.add_run(text), 12, bold=True); pfmt(p, 0, 10, just=False)


def heading(text):  # section heading: Calibri 11 bold, 0F4761, no rule
    p = d.add_paragraph(); font(p.add_run(text), 11, bold=True, color=BLUE); pfmt(p, 10, 3, keep=True)


def sub(text):  # sub-heading: bold black
    p = d.add_paragraph(); font(p.add_run(text), 10, bold=True); pfmt(p, 4, 2, keep=True)


def caption(text):
    p = d.add_paragraph(); font(p.add_run(text), 10, bold=True, underline=True); pfmt(p, 4, 2, just=False, keep=True)


def para(text, after=4):
    p = d.add_paragraph(); font(p.add_run(text), 10); pfmt(p, 0, after); return p


def numpr(p, numid, ilvl=0):
    pPr = p._p.get_or_add_pPr(); n = OxmlElement('w:numPr')
    a = OxmlElement('w:ilvl'); a.set(qn('w:val'), str(ilvl)); b = OxmlElement('w:numId'); b.set(qn('w:val'), str(numid))
    n.append(a); n.append(b); pPr.append(n)


def bullet(lead, text='', tick=False):
    """Pointer: square bullet (numId 9) or tick bullet (numId 20), bold lead phrase then plain text."""
    p = d.add_paragraph(style='List Bullet'); numpr(p, 20 if tick else 9)
    if lead:
        font(p.add_run(lead + (' ' if text else '')), 10, bold=True)
    if text:
        font(p.add_run(text), 10)
    pfmt(p, 0, 3); return p


def note(text):
    p = d.add_paragraph(); font(p.add_run(text), 8, italic=True, color=GREY); pfmt(p, 1, 6, just=False)


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr(); s = OxmlElement('w:shd')
    s.set(qn('w:val'), 'clear'); s.set(qn('w:color'), 'auto'); s.set(qn('w:fill'), fill); tcPr.append(s)


def table(rows, widths, bold_rows=(), size=9, left_cols=(0,)):
    t = d.add_table(rows=len(rows), cols=len(rows[0])); t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'), 'fixed'); t._tbl.tblPr.append(lay)
    for j, w in enumerate(widths):
        t.columns[j].width = Cm(w)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j); c.width = Cm(widths[j]); p = c.paragraphs[0]
            font(p.add_run(str(val)), size, bold=(i == 0 or i in bold_rows))
            p.paragraph_format.space_after = Pt(0); p.paragraph_format.space_before = Pt(0); p.paragraph_format.line_spacing = 1.0
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i == 0 else (WD_ALIGN_PARAGRAPH.LEFT if j in left_cols else WD_ALIGN_PARAGRAPH.RIGHT)
            if i == 0:
                shade(c, 'DDEBF7')
            elif i in bold_rows:
                shade(c, 'F2F2F2')
            p.paragraph_format.keep_with_next = True
        tr = t.rows[i]._tr.get_or_add_trPr(); tr.append(OxmlElement('w:cantSplit'))
    return t


# ---------------- title and key-information table (as in the PGInvIT note) ----------------
title('Qualiance International Ltd')
kt = d.add_table(rows=5, cols=6); kt.style = 'Table Grid'; kt.alignment = WD_TABLE_ALIGNMENT.CENTER; kt.autofit = False
KW = [2.9, 2.6, 3.1, 2.6, 2.4, 2.9]
for j, w in enumerate(KW):
    kt.columns[j].width = Cm(w)
key = [
    [('Name', 1), ('Qualiance International Ltd (NSE SME: QUALIANCE)', 0), None, None, ('Date', 1), ('29-Nov-26', 0)],
    [('Sector', 1), ('Textiles: technical and performance apparel', 0), None, None, ('Author', 1), ('Dheeraj Kripalani', 0)],
    [('Current Market Price (Rs)', 1), (f'{CMP:,.1f}', 0), ('Market Cap (Rs Crore)', 1), (f'{MCAP:,.0f}', 0), ('Rating', 1), (RATING, 0)],
    [('Target Price (Rs)', 1), (f'{TP:,.0f}', 0), ('Basis', 1), ('20x FY29E EPS', 0), ('Upside', 1), (f'{UP*100:.0f}%', 0)],
    [('Reason for Report: Initiating Coverage', 1), None, None, None, None, None]]
for i, row in enumerate(key):
    for j, v in enumerate(row):
        if v is None:
            continue
        c = kt.cell(i, j); c.width = Cm(KW[j]); p = c.paragraphs[0]
        font(p.add_run(v[0]), 9.5, bold=bool(v[1]))
        p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.0
        if v[1]:
            shade(c, 'D9D9D9')
kt.cell(0, 1).merge(kt.cell(0, 3)); kt.cell(1, 1).merge(kt.cell(1, 3)); kt.cell(4, 0).merge(kt.cell(4, 5))
note(f'CMP is the NSE close of 8-Nov-2026 used in the model (Rs.{CMP27:.2f} on 27-Nov-2026, upside {TP/CMP27-1:.0%}); to be replaced with Bloomberg. Rs. crore unless stated. FY = year to March. For internal discussion; not investment advice.')

# ---------------- 1. Company overview ----------------
heading('Company Overview')
bullet('What it does:', 'makes technical clothing in one owned factory in Tiruppur: waterproof and insulated army jackets, layered cold-weather systems, high-visibility railway wear and sun-protective (UPF 50) garments. Installed capacity 4.5 lakh pieces a year (RHP p.102, 112).')
bullet('History:', 'family garment business since 1994; private limited company in 2006; own audited factory from 2017 after an exclusive job-work arrangement ended. The Swiss link came through a former German customer who joined Swiss defence procurement.')
bullet('Listing:', 'NSE SME on 11-Sep-2026 at Rs.127. Raised Rs.45.1 crore (35.5 lakh new shares), of which Rs.38 crore builds a new factory. Post-issue shares 1.345 crore; promoter family (Badani) holds the majority.')
bullet('Size:', f'FY26 revenue Rs.{cr(g(6,"FY26")):.1f} crore, EBITDA Rs.{cr(g(14,"FY26")):.1f} crore ({pc(g(15,"FY26"))}), PAT Rs.{cr(g(31,"FY26")):.1f} crore (restated). 283 employees; no subsidiaries.')

# ---------------- 2. Business model ----------------
heading('Business Model')
bullet('Who buys:', 'about 60% Swiss government bodies (Armasuisse, customs and border, SBB railways, cantons), 20% one US buyer of UPF 50 clothing and 20% smaller Swiss and UK buyers. Top customer 56.9% of sales, top 10 99.7% (RHP p.19).')
bullet('How orders are won:', 'open Swiss public tenders. The factory, its fabric suppliers and samples (35-60 days to develop) are audited first; bids are then scored about 60% on technical merit and 40% on price. Each year\'s quantity is split across the approved suppliers through further price rounds.')
bullet('How it prices:', 'cost-plus. Fabric and freight changes are passed into each quote. FY26 price was about Rs.1,936 a garment, with about Rs.1,098 of value added (price less materials) per piece.')
bullet('Contract length:', 'tenders run for years; some to 2032, a group comes up for re-tender around 2028.')
bullet('Cash cycle (the weak spot):', 'about 80% of inputs are imported technical fabric, membranes and trims, mostly paid in cash (8-9 days of supplier credit). Swiss programmes buy fabric in bulk for deliveries spread over up to nine months, so inventory was 115 days of sales in FY26. Receivables: US buyer about 30 days, Indian brands about 45 days.')

# ---------------- 3. Industry ----------------
heading('Industry')
bullet('Market growth is low; Qualiance grew on share gain:', 'revenue rose 29% a year in FY23-FY26 while exports were flat. India\'s textile and garment exports fell 2.2% in FY26 to US$35.8 bn; garments fell 1.4% (GTRI). Garment exports were down 6.2% in April-September 2026 (CITI). Global apparel is expected to grow about 4.1% a year to 2034 (RHP industry overview p.94-99).')
bullet('Technical clothing grows faster:', 'Indian protective clothing (PPE) is expected to grow about 10.4% a year to 2033 (RHP p.94-99). Military, uniform and high-visibility workwear are niches where certification, not labour cost, decides the supplier.')
bullet('The Swiss niche is small and mature:', 'management puts the Swiss institutional market at about Rs.200 crore a year and its own share at 25-30%. Swiss bodies buy Rs.40-60 crore a year from Qualiance (Rs.50 crore in a typical year).')
bullet('Trade access is improving:', 'Switzerland removed duties on industrial goods, including garments, from January 2024, and the India-EFTA trade agreement (which includes Switzerland) took effect in October 2025. The India-UK agreement removes UK duty on Indian garments. US tariffs on Indian goods rose sharply in 2025 and matter for the US buyer (16.6% of FY26 sales).')

# ---------------- 4. Products ----------------
heading('Products')
bullet('Swiss military clothing:', 'multi-layer cold-weather systems, membrane and seam-sealed waterproof outerwear, bonded technical garments. The most complex and highest-priced work.')
bullet('Railway and government workwear:', 'high-visibility clothing for SBB (Swiss railways), customs and cantonal uniforms; must meet European safety standards.')
bullet('UV-protective clothing:', 'UPF 50 sun-protective garments for a US specialist brand; knitted, simpler and lower-priced.')
bullet('Woven vs knitted:', 'woven garments (jackets, trousers) are 71.6% of sales and knitted 28.5% (RHP p.19). Woven technical work is harder than Tiruppur\'s usual knitting, which is the moat.')
bullet('Price ladder (guide):', 'a technical brand jacket sells to the brand for about Rs.1,300-2,100 a piece; a track top or tee for about Rs.350-1,300. Listed Indian garment exporters average Rs.640-830 a piece (Pearl, Gokaldas, Banswara), against Rs.1,936 at Qualiance in FY26.')

# ---------------- 5. Segments ----------------
heading('Segments and Segmental Analysis')
para('The company reports one segment. The useful splits are by country and by buyer.')
caption('Garment sales by country, FY26')
table([['Country', 'Rs. crore', '% of total'],
       ['Switzerland', '61.5', '80.7%'], ['USA', '12.7', '16.6%'], ['UK', '1.2', '1.5%'], ['India', '0.9', '1.2%'],
       ['Total', '76.3', '100.0%']], [5.0, 3.0, 3.0], bold_rows=(5,))
note('Source: RHP p.103. Total excludes other operating revenue.')
bullet('Switzerland at 81% in FY26 was a high point:', 'it included a one-off Rs.13.8 crore Swiss customs order and March-2025 production billed in FY26. Management calls Rs.40-60 crore a typical Swiss year.')
bullet('Concentration is extreme:', 'one customer is 57% of sales and ten customers are 99.7%. A lost Swiss re-tender would remove most of the profit.')
bullet('New segment from FY28:', 'private-label performance wear for brands (Agilitas and Skechers trials so far), made in the new factory.')

# ---------------- 6. Historical numbers ----------------
heading('Historical Numbers and Commentary')
H = ['FY23', 'FY24', 'FY25', 'FY26']
caption('Annual financials (restated)')
table([['Rs. crore'] + H,
       ['Revenue'] + [f1(cr(g(6, y))) for y in H],
       ['Revenue growth'] + ['-'] + [pc(g(7, y)) for y in H[1:]],
       ['EBITDA'] + [f1(cr(g(14, y))) for y in H],
       ['EBITDA margin'] + [pc(g(15, y)) for y in H],
       ['Other income'] + [f1(cr(g(18, y))) for y in H],
       ['PAT'] + [f1(cr(g(31, y))) for y in H],
       ['Cash from operations'] + [par(cr(g(64, y))) for y in H],
       ['Net debt'] + [f1(cr(g(108, y))) for y in H],
       ['ROE'] + ['-'] + [pc(g(116, y)) for y in H[1:]],
       ['Pieces made (lakh)', '-', '2.98', '3.52', '3.94'],
       ['Price per piece (Rs.)', '-', '1,241', '1,502', '1,936']],
      [6.4, 2.4, 2.4, 2.4, 2.4], bold_rows=(1, 6))
note('Source: RHP restated statements p.154-157; DRHP for FY23; production per chartered engineer (RHP p.27). FY26 audited PAT Rs.10.7 crore.')
caption('Half-yearly trend')
table([['Rs. crore', '1HFY26', '2HFY26', '1HFY27', '1HFY27 yoy'],
       ['Revenue', '38.5', '38.4', '31.0', '-19%'],
       ['EBITDA margin', '19.5%', '24.3%', '17.0%', '-2.5 pts'],
       ['PAT', '5.2', '5.4', '3.7', '-29%']],
      [6.4, 2.4, 2.4, 2.4, 2.4])
note('Source: 1HFY27 results (30-Oct-2026), audited figures. SME companies report half-yearly.')
bullet('FY24-FY26:', 'revenue doubled as Swiss re-equipment orders grew and the price per piece rose 56%. Margin rose from 13% to 22% on the richer mix, operating leverage and a weak rupee.')
bullet('Profit quality is weaker than it looks:', 'currency gains were about 27% of FY26 profit (the company does not hedge); FY23-FY26 profit totalled Rs.21 crore but free cash flow only Rs.3 crore, because inventory and receivables absorbed the cash.')
bullet('1HFY27 reset:', 'revenue -19%, margin 17% and material cost 49% of sales as the high Swiss year rolled off. The plant ran at about 80%; about Rs.6 crore of goods were waiting for Swiss inspection at the half-year.')

# ---------------- 7. Value chain ----------------
heading('Value Chain')
bullet('1. Certified inputs:', 'technical fabrics, membranes, zips and trims from approved suppliers in Europe and Asia (about 80% imported). For Swiss contracts the supplier itself must be certified, which locks the chain together.')
bullet('2. Development and tender:', 'technical design and samples in 35-60 days; blind technical evaluation, field trials, then price.')
bullet('3. Manufacture:', 'bulk fabric buying, cutting, sewing, seam sealing and bonding, in-house testing.')
bullet('4. Buyer inspection and shipment:', 'Swiss inspectors pass each lot before it ships; payment follows (ECGC cover and document discounting; no lifetime bad debt, per management).')
bullet('Where Qualiance earns:', 'in steps 2 and 3: it makes about 1,600 complex garments a machine a year against about 12,800 basic knits at S P Apparels.')

# ---------------- 8. Growth drivers ----------------
heading('Moat')
bullet('Approved-supplier status:', 'Swiss buyers audit the factory, its fabric and membrane suppliers and samples before a bid is scored, and 60% of the score is technical. Qualiance took about 20 years to get there; a buyer switching supplier has to re-test the garment and its whole supply chain.')
bullet('Know-how:', 'membrane, seam-sealed and bonded woven garments are harder than Tiruppur\'s usual knitting; value added per piece rose from about Rs.715 to Rs.1,098 in FY24-FY26.')
bullet('But the moat is narrow:', 'several approved suppliers share every tender and price is still 40% of the score; awards come up for re-tender (some around 2028); the Swiss market is only about Rs.200 crore and mature; and margins were only 8.5% in FY23, so the moat has not always protected profit.')
bullet('No moat in the new business:', 'brand private-label work competes with every exporter in Tiruppur, Bangladesh and Vietnam, where listed peers earn Rs.640-830 a piece. By FY30E the new factory is about two-thirds of our revenue.')
bullet('Verdict:', 'a real but narrow moat around about 60% of today\'s sales (Swiss government work), which becomes a smaller part of the company as the new factory fills. We would not pay a premium multiple for it.', tick=True)

heading('Growth Drivers')
sub('Industry')
bullet('European defence spending:', 'armies are re-equipping and replacing kit, which supports multi-year uniform tenders.')
bullet('China plus one:', 'global brands are moving sourcing to India and other countries; India\'s trade deals with the UK and EFTA cut duties.')
bullet('Performance and outdoor wear:', 'demand for technical outerwear, athleisure and sun-protective clothing grows faster than basic apparel.')
sub('Company specific')
bullet('New factory (the main driver):', '10.8 lakh pieces a year on 600 machines at Avinashi (Tiruppur), Rs.39.1 crore cost, about 1,000 extra workers on today\'s ~340. Building by March 2027, commercial output from July 2027 (moved from March 2027).')
bullet('Brand programmes:', 'trial orders with Agilitas and Skechers after brand teams saw the expansion plan. No signed annual volumes yet.')
bullet('Swiss pipeline:', 'five SBB railway tenders worth about Rs.10 crore are decided in January-February 2027 (not yet won); some existing awards run to 2032.')

# ---------------- 9. Assumptions and forecast ----------------
heading('Our Assumptions and Future Numbers')
bullet('Existing plant:', '85% used every year (3.8 lakh pieces). Price Rs.1,800 a piece in FY27, below FY26\'s Rs.1,936 high point, then +2.5% a year.')
bullet('New factory:', 'starts July 2027; 30% / 50% / 80% of full-year capacity in FY28-FY30 (management 30-35% / 60% / 90%, peak Rs.180 crore, margins at FY26 levels). Price Rs.1,600 a piece, +2.5% a year: between listed peers (Rs.640-830) and management\'s implied Rs.1,960.')
bullet('Costs:', 'materials 46% of sales (old plant) and 50% (new); labour Rs.420 a piece rising 4% a year, and 24% of sales at the new factory; overheads Rs.7 crore plus 3% of sales, and Rs.5 crore a year for the new factory. EBITDA margin about 17-18%, against 21.9% in FY26.')
bullet('Below EBITDA:', 'currency gain 1% of exports (4.3% in FY26); interest about 10% on debt; tax 25.2%.')
bullet('Cash:', 'inventory falls from 110 to 85 days and receivables from 65 to 55 days as brand work grows; capex Rs.33.5 crore in FY27 and Rs.8.6 crore in FY28. A small working-capital loan is needed in FY28.')
Y = ['FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
gs1 = lambda y: asm[f'{COL[y]}11'].value / 10
gs2 = lambda y: (asm[f'{COL[y]}20'].value or 0) / 10
caption('Forecast summary')
table([['Rs. crore', 'FY26A', 'FY27E', 'FY28E', 'FY29E', 'FY30E'],
       ['Revenue'] + [f1(cr(g(6, y))) for y in Y],
       ['  Old plant garments'] + [f1(gs1(y)) for y in Y],
       ['  New factory garments', '-', '-'] + [f1(gs2(y)) for y in Y[2:]],
       ['Revenue growth'] + [pc(g(7, y)) for y in Y],
       ['EBITDA'] + [f1(cr(g(14, y))) for y in Y],
       ['EBITDA margin'] + [pc(g(15, y)) for y in Y],
       ['PAT'] + [f1(cr(g(31, y))) for y in Y],
       ['EPS (Rs., post-IPO shares)'] + [f1(g(125, y)) for y in Y],
       ['ROE'] + [pc(g(116, y)) for y in Y],
       ['Cash from operations'] + [par(cr(g(64, y))) for y in Y],
       ['Net debt (negative = net cash)'] + [par(cr(g(108, y))) for y in Y]],
      [5.8, 2.2, 2.2, 2.2, 2.2, 2.2], bold_rows=(1, 7, 8))
note('Source: QUALIANCE_Model_v3.xlsx. FY26 EPS on post-IPO shares (1.345 crore). FY27E ROE is low because the IPO doubled equity before the new factory earns.')

# ---------------- 10. Peer comparison ----------------
heading('Peer Comparison')
caption('Valuation, returns and price per piece (FY26)')
table([['Company', 'P/E (x)', 'Price per piece (Rs.)', 'Net margin', 'Asset turnover (x)', 'Leverage (x)', 'ROE'],
       ['Gokaldas Exports', '42.7', '765', '2.5%', '1.01', '1.86', '4.7%'],
       ['S P Apparels', '21.6', '136', '6.4%', '1.04', '1.69', '11.2%'],
       ['KPR Mill', '40.0', '175', '13.0%', '1.04', '1.20', '16.2%'],
       ['Pearl Global', '36.3', '643', '5.4%', '1.72', '2.23', '20.6%'],
       ['Qualiance', f'{CMP/g(125,"FY26"):.1f}', '1,936', pc(g(113, 'FY26')), f'{g(114,"FY26"):.2f}', f'{g(115,"FY26"):.2f}', pc(g(116, 'FY26'))]],
      [3.6, 1.8, 2.6, 2.0, 2.5, 2.1, 2.0], bold_rows=(5,))
note('Source: Screener (consolidated, trailing P/E, 27-Nov-2026), company reports; investor\'s per-piece workbook (Gokaldas India unit). DuPont on average balances. Qualiance P/E on FY26 EPS on post-IPO shares at CMP. To be checked on Bloomberg.')
bullet('Qualiance earns more per garment, not more per machine-hour:', 'its price per piece is 2.5-14x peers because each garment is complex and certified.')
bullet('Its 40% ROE came from margin, not efficiency:', '15% net margin vs 2.5-13% at peers, of which currency gains were about a quarter. Post-IPO ROE falls to about 14% in FY27E and recovers to about 22% by FY30E.')
bullet('Peers are not like-for-like:', 'they are many times larger and diversified across many brands. That is why we use 20x, below the peer range of 22-43x.')

# ---------------- 11. Outlook, valuation, target ----------------
heading('Our Outlook (Investment Thesis), Valuation and Target Price')
bullet('A real, rare franchise:', 'one of very few Asian factories qualified for Swiss government technical clothing; that took 20 years and is hard to copy.', tick=True)
bullet('But the Swiss business is mature:', 'growth must come from the new factory, and that factory makes brand clothing that sells for much less than Swiss jackets.', tick=True)
bullet('Our case:', f'revenue Rs.{cr(g(6,"FY27E")):.0f} crore in FY27E rising to Rs.{cr(g(6,"FY30E")):.0f} crore in FY30E at a 17-18% margin; EPS Rs.{g(125,"FY27E"):.1f} to Rs.{g(125,"FY30E"):.1f}.', tick=True)
bullet('Target Rs.%s, %s:' % (f0(TP), RATING), f'20x FY29E EPS of Rs.{EPS29:.1f}, {UP*100:.0f}% above the CMP of Rs.{CMP:.1f}. FY29 is the first year with the new factory half full. At the CMP the stock trades at {CMP/EPS29:.1f}x FY29E earnings.', tick=True)
caption('Valuation matrix, FY29E (Rs. per share)')
table([['Method', 'Low', 'Base', 'High', 'At CMP'],
       ['P/E (15x / 20x / 25x)', f0(va['I11'].value), f0(va['I12'].value), f0(va['I13'].value), f'{va["I10"].value:.1f}x'],
       ['EV/EBITDA (10x / 12x / 14x)', f0(va['I18'].value), f0(va['I19'].value), f0(va['I20'].value), f'{va["I17"].value:.1f}x'],
       ['P/BV (1.5x / 2.0x / 2.5x)', f0(va['I26'].value), f0(va['I27'].value), f0(va['I28'].value), f'{va["I25"].value:.1f}x']],
      [5.6, 2.4, 2.4, 2.4, 2.4], bold_rows=(1,))
note('Source: QUALIANCE_Model_v3.xlsx, Valuation sheet. EV/EBITDA targets deduct FY28E net debt. Primary method P/E; the other two are cross-checks.')
bullet('The cross-checks are lower:', f'Rs.{va["I19"].value:,.0f} at 12x EV/EBITDA and Rs.{va["I27"].value:,.0f} at 2x book. The target rests on the new factory earning Rs.1,600 a piece; at peer prices (about Rs.800) it would not hold.')
sub('Why the stock fell from Rs.236 to Rs.126')
bullet('Listing frenzy:', 'IPO at Rs.127, first-day close Rs.236 (+86%), about 27x FY26 earnings for an SME with one buyer at 57% of sales.')
bullet('Six lower circuits (15-22 Sep):', 'listing buyers exited; a promoter-family director (Krupa Badani) and the company secretary resigned about 10 days after listing.')
bullet('First results (30-Oct):', 'revenue -19%, PAT -29%; the new factory slipped from March to July 2027. The stock fell 20% on 2-Nov.')
bullet('Since then:', '3,000-40,000 shares a day at Rs.118-130. The business did not break; the market moved from "hot IPO" to "show me".')
d.add_picture(CHART, width=Cm(15.0)); d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
note('Share price since listing (Screener daily closes, 11-Sep to 27-Nov-2026).')

# ---------------- 12. Risks ----------------
heading('Risks')
bullet('New factory economics:', 'a lower price per piece or a slower fill cuts FY29E EPS sharply. Watch: first brand orders (volume and price), 1HFY28 results.')
bullet('Swiss re-tenders:', 'losing a re-tender (some around 2028) hits about 60% of sales (top customer 57%, top 10 99.7%). Watch: SBB tender results in January-February 2027.')
bullet('US tariffs:', 'the US buyer was 16.6% of FY26 sales; higher US duties on Indian garments could cut its orders.')
bullet('Currency:', 'unhedged; currency gains were about 27% of FY26 profit. A stronger rupee hurts twice (price and gains).')
bullet('Cash conversion:', 'working capital keeps absorbing profit; FY23-FY26 profit Rs.21 crore vs free cash flow Rs.3 crore.')
bullet('Governance:', 'Rs.3.76 crore lent to promoter Vipul Badani at Mar-26 while bank debt was Rs.28.5 crore, repaid at IPO (RHP p.182, 189); family pay tripled to Rs.2.31 crore in FY26 plus Rs.1.31 crore of reimbursements (RHP p.189-190); promoters sold 13.37 lakh shares at Rs.127 in August 2026 (RHP p.63, 65-66, 83); sales of Rs.2.25 crore a year to group company Silvertraq in FY24-FY25 (RHP related parties), while management said there are no related-party dealings.')
bullet('Accounts:', 'restated FY26 PAT Rs.11.9 crore vs audited Rs.10.7 crore; auditor changed; Rs.9.9 crore revaluation reserve without detail; IPO costs 13% of the money raised.')
bullet('Liquidity:', 'SME listing with thin trading; exits can be slow.')
sub('Questions for management')
for q in ['What garments and price per piece are in the Agilitas and Skechers trials, and what volumes for FY28?',
          'How is the Rs.180 crore peak (about Rs.1,960 a piece) built: brand outerwear, Swiss overflow or the US buyer?']:
    bullet('', q)
d.save(OUT)
print('saved', OUT)
