"""Qualiance International - short note (v4), 3-4 pages, point by point. Numbers from QUALIANCE_Model_v3.xlsx.
Run: python3 build_note_v4.py"""
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import openpyxl

M = '/home/user/Power/research/Qualiance_International/QUALIANCE_Model_v3.xlsx'
OUT = '/home/user/Power/research/Qualiance_International/Qualiance_International_Note_v4.docx'
wb = openpyxl.load_workbook(M, data_only=True)
fs, va, asm = wb['Financials'], wb['Valuation'], wb['Assumptions']
COL = {'FY24': 'E', 'FY25': 'F', 'FY26': 'G', 'FY27E': 'H', 'FY28E': 'I', 'FY29E': 'J', 'FY30E': 'K'}


def g(row, y, sheet=fs):
    return sheet[f'{COL[y]}{row}'].value


cr = lambda x: x / 10.0  # Rs. mn -> Rs. crore
CMP = va['C2'].value; TP = va['C35'].value; UP = va['C37'].value; EPS29 = va['C34'].value; RATING = va['C38'].value
MCAP = va['C4'].value / 10

d = docx.Document()
sec = d.sections[0]
sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
for side in ('left_margin', 'right_margin'):
    setattr(sec, side, Cm(1.7))
sec.top_margin, sec.bottom_margin = Cm(1.5), Cm(1.4)
st = d.styles['Normal']; st.font.name = 'Arial'; st.font.size = Pt(9.5)
st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Arial')
st.paragraph_format.space_after = Pt(2); st.paragraph_format.line_spacing = 1.05

# header / footer
hp = sec.header.paragraphs[0]
hp.text = f'Qualiance International Ltd  //  {"November 2026"}  //  Mcap Rs.{MCAP:,.0f} cr'
hp.runs[0].font.size = Pt(8); hp.runs[0].font.color.rgb = RGBColor(0x59, 0x59, 0x59)
hp.paragraph_format.tab_stops.add_tab_stop(Cm(17.6), alignment=2)
tab = hp.add_run('\tNSE SME: QUALIANCE'); tab.font.size = Pt(8); tab.font.color.rgb = RGBColor(0x59, 0x59, 0x59)
fp = sec.footer.paragraphs[0]
r = fp.add_run('Strictly Confidential - for internal circulation only'); r.font.size = Pt(8); r.font.color.rgb = RGBColor(0x59, 0x59, 0x59)


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd'); shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), hexcolor)
    tcPr.append(shd)


def heading(text):
    p = d.add_paragraph(); p.paragraph_format.space_before = Pt(7); p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text); r.bold = True; r.font.size = Pt(11.5); r.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
    # bottom border
    pPr = p._p.get_or_add_pPr(); bdr = OxmlElement('w:pBdr'); b = OxmlElement('w:bottom')
    for k, v in (('w:val', 'single'), ('w:sz', '6'), ('w:space', '1'), ('w:color', '1F3864')):
        b.set(qn(k), v)
    bdr.append(b); pPr.append(bdr)


def bullet(parts, level=0):
    p = d.add_paragraph(style='List Bullet' if level == 0 else 'List Bullet 2')
    p.paragraph_format.space_after = Pt(1.5)
    if isinstance(parts, str):
        parts = [(parts, False)]
    for t, b in parts:
        r = p.add_run(t); r.bold = b; r.font.size = Pt(9.5)
    return p


def para(text, size=9.5, bold=False, italic=False, color=None, after=2):
    p = d.add_paragraph(); r = p.add_run(text); r.font.size = Pt(size); r.bold = bold; r.italic = italic
    if color:
        r.font.color.rgb = RGBColor.from_string(color)
    p.paragraph_format.space_after = Pt(after)
    return p


def table(rows, widths, bold_rows=(), first_left=True, size=8.5):
    t = d.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblPr0 = t._tbl.tblPr
    lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'), 'fixed'); tblPr0.append(lay)
    for j, wcm in enumerate(widths):
        t.columns[j].width = Cm(wcm)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j); c.width = Cm(widths[j])
            c.paragraphs[0].text = ''
            run = c.paragraphs[0].add_run(str(val)); run.font.size = Pt(size)
            run.bold = (i == 0) or (i in bold_rows)
            c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT if (j == 0 and first_left) else WD_ALIGN_PARAGRAPH.RIGHT
            c.paragraphs[0].paragraph_format.space_after = Pt(0)
            if i == 0:
                shade(c, 'D9D9D9')
            if i < len(rows) - 1:
                c.paragraphs[0].paragraph_format.keep_with_next = True
        trPr = t.rows[i]._tr.get_or_add_trPr(); cs = OxmlElement('w:cantSplit'); trPr.append(cs)
    # thin borders grey
    tblPr = t._tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for e in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        x = OxmlElement(f'w:{e}'); x.set(qn('w:val'), 'single'); x.set(qn('w:sz'), '4'); x.set(qn('w:color'), 'BFBFBF'); borders.append(x)
    tblPr.append(borders)
    d.add_paragraph().paragraph_format.space_after = Pt(1)
    return t


def src(text):
    p = d.paragraphs[-1]
    r = p.add_run(text); r.italic = True; r.font.size = Pt(7.5); r.font.color.rgb = RGBColor(0x59, 0x59, 0x59)
    p.paragraph_format.space_after = Pt(3)


f0 = lambda x: f'{x:,.0f}'
f1 = lambda x: f'{x:,.1f}'
pc = lambda x: f'{x * 100:.1f}%'
par = lambda x: f'({abs(x):,.1f})' if x < 0 else f'{x:,.1f}'

# ---------------- title block ----------------
p = d.add_paragraph(); r = p.add_run('Qualiance International Ltd: Swiss Army jackets today, a brand factory tomorrow'); r.bold = True; r.font.size = Pt(15)
p.paragraph_format.space_after = Pt(2)
para(f'NSE SME: QUALIANCE  |  CMP Rs.{CMP:,.2f}  |  Mcap Rs.{MCAP:,.0f} cr  |  Rating: {RATING}  |  Target Rs.{TP:,.0f}  |  Upside {UP*100:+.0f}%  |  Analyst: Dheeraj Kripalani',
     9, bold=True, after=1)
para(f'November 2026  |  Valuation: 20x FY29E EPS of Rs.{EPS29:.1f}  |  CMP is the NSE close of 8-Nov-2026 (Rs.126.00 on 27-Nov-2026: upside {TP/126-1:+.0%}); replace with Bloomberg', 8, italic=True, color='595959', after=4)

heading('Investment view')
bullet([('A real niche. ', True), ('One of very few Asian factories qualified to make Swiss government technical clothing (army, customs, railways). That took 20 years and gives ~60% of sales.', False)])
bullet([('Swiss business is mature. ', True), ('Swiss bodies buy ~Rs.40-60 cr a year (Rs.50 cr typical); FY26 (Rs.61.5 cr) was a high year. Growth has to come from the new 10.8 lakh-piece factory (from July 2027) for brand performance wear.', False)])
bullet([('Our numbers: ', True), (f'revenue Rs.{cr(g(6,"FY27E")):.0f} cr in FY27E to Rs.{cr(g(6,"FY30E")):.0f} cr in FY30E; EBITDA margin ~17-18% (22% in FY26); EPS Rs.{g(125,"FY27E"):.1f} to Rs.{g(125,"FY30E"):.1f}.', False)])
bullet([('Valuation: ', True), (f'20x FY29E EPS of Rs.{EPS29:.1f} = Rs.{TP:,.0f}, {UP*100:+.0f}% from here. The stock trades at ~{CMP/EPS29:.0f}x FY29E. Cross-checks are lower: Rs.{va["I19"].value:,.0f} (12x EV/EBITDA) and Rs.{va["I27"].value:,.0f} (2x book).', False)])
bullet([('What can go wrong: ', True), ('the new factory earns less per piece or fills slower; one customer is 57% of sales; profit has not turned into cash; governance flags; thin trading (SME).', False)])

heading('The business in plain words')
bullet('Makes technical clothing in one factory in Tiruppur: waterproof and insulated army jackets, layered cold-weather gear, high-visibility railway wear, sun-protective (UPF 50) clothing.')
bullet('Buyers: ~60% Swiss government (Armasuisse, customs, SBB railways, cantons), ~20% one US buyer of UPF clothing, ~20% smaller Swiss and UK buyers. Top customer 57%, top 10 99.7% (RHP p.19).')
bullet('How orders are won: Swiss public tenders. The factory, fabric suppliers and samples are audited first, then bids are scored ~60% on technical merit and 40% on price. Several approved suppliers share each year\'s orders.')
bullet('How it earns: ~Rs.1,936 per garment in FY26, ~Rs.428 operating profit per garment. Materials ~43% of sales, mostly imported European fabric paid in cash.')
bullet('Cash is the weak spot: fabric is bought in bulk upfront and deliveries run over months, so working capital was ~195 days of sales in FY26.')
bullet('Listed on NSE SME in September 2026 at Rs.127; raised Rs.45 cr, of which Rs.38 cr builds the new factory (Rs.39 cr total, 600 machines).')
rows = [['Rs. cr', 'FY24', 'FY25', 'FY26', '1HFY27'],
        ['Revenue', '37.2', '53.1', '76.9', '31.0'],
        ['EBITDA margin', '13.2%', '15.3%', '21.9%', '17.0%'],
        ['PAT', '2.8', '4.9', '11.9', '3.7'],
        ['Pieces made (lakh)', '2.98', '3.52', '3.94', '~1.8'],
        ['Price per piece (Rs.)', '1,241', '1,502', '1,936', '~1,710'],
        ['Switzerland, % of sales', '56%', '59%', '81%', 'n.a.'],
        ['Cash from operations', '2.8', '(4.5)', '7.8', '8.9']]
table(rows, [5.2, 2.4, 2.4, 2.4, 2.4])
src('Source: RHP (restated FY24-FY26; production per chartered engineer), 1HFY27 results. 1HFY27 pieces and price are our estimate (production not disclosed).')

# ---------------- assumptions ----------------
heading('What drives our numbers')
bullet([('Existing plant: ', True), ('85% utilisation every year (3.8 lakh pieces); it is full and will not expand. Price Rs.1,800 a piece in FY27, below FY26\'s Rs.1,936, which was lifted by a one-off Rs.13.8 cr Swiss customs order, March-2025 production billed in FY26, and a weaker rupee. Then +2.5% a year (cost-plus).', False)])
bullet([('New factory: ', True), ('starts July 2027; fills to 30% / 50% / 80% of full-year capacity in FY28-FY30 (management: 30-35% / 60% / 90%).', False)])
bullet([('New factory price: Rs.1,600 a piece ', True), ('(+2.5% a year). Listed peers making brand garments get Rs.640-830 a piece (Pearl, Gokaldas, Banswara); management\'s Rs.180 cr peak implies ~Rs.1,960. A technical brand jacket sells to the brand for ~Rs.1,300-2,100, a track top or tee for Rs.350-1,300; we assume a mix of outer layers and some Swiss / SBB overflow.', False)])
bullet([('Costs: ', True), ('materials 46% (old plant) and 50% (new); labour Rs.420 a piece rising 4% a year, and 24% of sales at the new factory; overheads Rs.7 cr + 3% of sales, plus Rs.5 cr a year for the new factory. Result: EBITDA margin ~17-18%.', False)])
bullet([('Below EBITDA: ', True), ('currency gain only 1% of exports (it was 4.3% in FY26; the company does not hedge); interest ~10% on debt; tax 25.2%.', False)])
bullet([('Cash: ', True), ('inventory falls from 110 to 85 days and receivables from 65 to 55 days as brand work (90-day seasons) grows; capex Rs.32 cr in FY27 and Rs.7 cr in FY28. A small working-capital loan is needed in FY28.', False)])
Y = ['FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
_p = para('Forecast summary', 9.5, bold=True, after=1); _p.paragraph_format.keep_with_next = True
gs1 = lambda y: asm[f'{COL[y]}11'].value / 10
gs2 = lambda y: (asm[f'{COL[y]}20'].value or 0) / 10
rows = [['Rs. cr'] + ['FY26A', 'FY27E', 'FY28E', 'FY29E', 'FY30E'],
        ['Revenue'] + [f1(cr(g(6, y))) for y in Y],
        ['  Old plant (garments)'] + [f1(gs1(y)) for y in Y],
        ['  New factory (garments)'] + ['-', '-'] + [f1(gs2(y)) for y in Y[2:]],
        ['EBITDA'] + [f1(cr(g(14, y))) for y in Y],
        ['EBITDA margin'] + [pc(g(15, y)) for y in Y],
        ['PAT'] + [f1(cr(g(31, y))) for y in Y],
        ['EPS (Rs., post-IPO shares)'] + [f1(g(125, y)) for y in Y],
        ['ROE'] + [pc(g(116, y)) for y in Y],
        ['Cash from operations'] + [par(cr(g(64, y))) for y in Y],
        ['Net debt (negative = net cash)'] + [par(cr(g(108, y))) for y in Y]]
table(rows, [6.1, 2.3, 2.3, 2.3, 2.3, 2.3], bold_rows=(1, 6, 7))
src('Source: QUALIANCE_Model_v3.xlsx. FY26 is restated (audited PAT Rs.10.7 cr). FY26 EPS on post-IPO shares (13.45 mn).')

# ---------------- valuation ----------------
heading('Valuation')
bullet([('Target Rs.%s: 20x FY29E EPS of Rs.%.1f.' % (f0(TP), EPS29), True), (' FY29 is the first year with the new factory half full. Listed garment peers trade at 22-43x trailing earnings, but they are much larger and diversified, so we use 20x.', False)])
rows = [['FY29E, Rs. per share', 'Low', 'Base', 'High'],
        ['P/E (15x / 20x / 25x)', f0(va['I11'].value), f0(va['I12'].value), f0(va['I13'].value)],
        ['EV/EBITDA (10x / 12x / 14x)', f0(va['I18'].value), f0(va['I19'].value), f0(va['I20'].value)],
        ['P/BV (1.5x / 2.0x / 2.5x)', f0(va['I26'].value), f0(va['I27'].value), f0(va['I28'].value)]]
table(rows, [6.0, 2.6, 2.6, 2.6], bold_rows=(1,))
src(f'At CMP the stock is {CMP/EPS29:.1f}x FY29E EPS, {va["I17"].value:.1f}x FY29E EV/EBITDA and {va["I25"].value:.1f}x FY29E book.')
rows = [['FY26', 'P/E (x)', 'Net margin', 'Asset turnover', 'Leverage', 'ROE'],
        ['Gokaldas Exports', '42.7', '2.5%', '1.01', '1.86', '4.7%'],
        ['S P Apparels', '21.6', '6.4%', '1.04', '1.69', '11.2%'],
        ['KPR Mill', '40.0', '13.0%', '1.04', '1.20', '16.2%'],
        ['Pearl Global', '36.3', '5.4%', '1.72', '2.23', '20.6%'],
        ['Qualiance (pre-IPO)', f'{CMP/g(125,"FY26"):.1f}', pc(g(113, 'FY26')), f'{g(114,"FY26"):.2f}', f'{g(115,"FY26"):.2f}', pc(g(116, 'FY26'))]]
table(rows, [4.6, 2.3, 2.3, 2.6, 2.3, 2.3], bold_rows=(5,))
src('Peers: Screener, consolidated, prices of 27-Nov-2026; check on Bloomberg. DuPont on average balances. Qualiance P/E on FY26 EPS on post-IPO shares.')
bullet('Qualiance\'s 40% ROE came from margin (15% net vs 2.5-13% at peers), helped by currency gains (~27% of FY26 profit). After the IPO equity doubled, so ROE drops to ~14% in FY27E and recovers to ~22% by FY30E as the new factory earns.')

# ---------------- price fall ----------------
heading('Why the stock fell from Rs.236 to Rs.126')
bullet([('Listing frenzy: ', True), ('IPO at Rs.127, first-day close Rs.236 (+86%), about 27x FY26 earnings for an SME with one buyer at 57% of sales.', False)])
bullet([('Six lower circuits (15-22 Sep): ', True), ('listing-day buyers exited; heavy selling coincided with a promoter-family director (Krupa Badani) and the company secretary resigning ~10 days after listing.', False)])
bullet([('First results (30-Oct): ', True), ('1HFY27 revenue -19%, PAT -29%, margin 17% vs 19.5%, material cost 49% of sales; in the same presentation the new factory slipped from March to July 2027. The stock fell 20% on 2-Nov and 9% the next day.', False)])
bullet([('Thin trading since: ', True), ('3,000-40,000 shares a day at Rs.118-130. The business did not break; the market moved from "hot IPO" to "show me".', False)])

# ---------------- red flags ----------------
heading('Red flags and quirks')
bullet([('Loan to the promoter: ', True), ('Rs.3.76 cr lent to Vipul Badani at Mar-26 while the company owed banks Rs.28.5 cr; repaid at IPO (RHP p.182, p.189).', False)])
bullet([('Family pay tripled in FY26: ', True), ('Rs.2.31 cr vs Rs.0.84 cr, plus Rs.1.31 cr of reimbursements, ~22% of FY26 pre-tax profit (RHP p.189-190).', False)])
bullet([('Promoter selling before listing: ', True), ('13.37 lakh shares sold at Rs.127 in August 2026 (RHP p.63, p.65-66, p.83), while RHP p.67 says no promoter-group shares changed hands in the six months before filing.', False)])
bullet([('Related company: ', True), ('the RHP shows Silvertraq International (founded by a new director) bought Rs.2.25 cr of goods in each of FY24 and FY25; in the meeting management said the family D2C brand has no related-party dealings.', False)])
bullet([('Accounts: ', True), ('restated FY26 PAT Rs.11.9 cr vs audited Rs.10.7 cr; auditor changed; Rs.9.9 cr revaluation reserve with no detail; IPO costs 13% of the money raised.', False)])
bullet([('Cash conversion: ', True), ('FY23-FY26 profit Rs.21 cr vs free cash flow Rs.3 cr.', False)])

# ---------------- risks ----------------
heading('What would make us wrong')
bullet([('New factory economics: ', True), ('at peer prices (Rs.800 a piece) or a slower fill, FY29E EPS falls sharply. Tell-tale: first brand orders (volume, price per piece); 1HFY28 results.', False)])
bullet([('Swiss orders: ', True), ('a lost re-tender (some awards re-tender ~2028) hits ~60% of sales. Tell-tale: SBB tender results (Jan-Feb 2027) and the FY27 Swiss mix.', False)])
bullet([('Cash and governance: ', True), ('working capital keeps rising, or more money leaks to the family. Tell-tale: FY27 cash flow and the first annual report\'s related-party note.', False)])

heading('Questions for management')
qs = ['What garments and FOB price per piece are in the Agilitas and Skechers trials? India or export?',
      'The 10.8 lakh-piece capacity (~1,800 pieces a machine) looks sized for jackets: what product mix is it based on?',
      'How do you get to Rs.180 cr (~Rs.1,960 a piece) from the new factory: how much is brand outerwear, Swiss / SBB overflow or the US UPF buyer?',
      'What fill do you expect in FY28-FY30, what volumes are signed, and what do brands need before full programmes?',
      'Are July 2027 and the Rs.39 cr cost intact? How does the Rs.25 cr + Rs.15 cr split mentioned in the meeting reconcile with the RHP?',
      'What were 1HFY27 pieces and price per piece? Why did material cost rise to 49% of sales?',
      'Was the Rs.13.8 cr Swiss customs order a one-off? Which Swiss awards re-tender around 2028?',
      'What share did you win in the last SBB quotation rounds, and which plant will make the five pending tenders?',
      'How will working capital be funded as the new factory ramps, and when does inventory reach 81-85 days?',
      'Silvertraq bought Rs.2.25 cr of goods in FY24 and FY25 per the RHP: what were these sales, and why was this described as no related-party activity?']
for i, q in enumerate(qs, 1):
    p = d.add_paragraph(style='List Number'); p.paragraph_format.space_after = Pt(1)
    r = p.add_run(q); r.font.size = Pt(9)

heading('Bottom line')
para(f'Qualiance is a real, specialised business with a rare customer, but the Swiss business is mature and FY26 was a high year. '
     f'The value rests on the new factory: on our assumptions (Rs.1,600 a piece, 30/50/80% fill, ~18% margin) the stock is worth Rs.{TP:,.0f} at 20x FY29E, {UP*100:+.0f}% from here, so {RATING}. '
     'The first brand orders and their price per piece, the SBB tender results and FY27 cash flow will tell us if that holds; governance and cash conversion are the reasons to size the position carefully.', 9.5, after=4)
para('This note is for internal discussion and does not constitute investment advice.', 7.5, italic=True, color='595959')
d.save(OUT)
print('saved', OUT)
