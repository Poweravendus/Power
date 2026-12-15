"""Backup workbook for the JSW Infra / Ramayapatnam company update.
One sheet per slide (slides 2-15): every claim with value, basis, source and page/cell; exhibit data with
native charts; Link_Map lists every model-derived cell for later linking to the analyst's models."""
import sys, datetime as dt, openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as CL
from openpyxl.chart import BarChart, LineChart, Reference, Series
from openpyxl.chart.label import DataLabelList
from openpyxl.worksheet.hyperlink import Hyperlink

OUT = sys.argv[1]
U = '/root/.claude/uploads/2c0b58ce-5fd3-51e5-88c1-06a103f7e73a/'
MF = {'JSW': U + 'f61ec202-JSW_Infra_2.xlsx', 'OLD': U + '23690ef9-JSW_Infra_1.xlsx',
      'APSEZ': U + '56c61a15-Adani_Ports__SEZ_1.xlsx', 'BAND': U + 'a9e0e84c-valuation_band_JSW_Infra.xlsx'}
MNAME = {'JSW': 'JSW Infra_2.xlsx', 'OLD': 'JSW Infra_1.xlsx', 'APSEZ': 'Adani Ports & SEZ_1.xlsx', 'BAND': 'valuation band_JSW Infra.xlsx'}
_wb = {}
def MW(k):
    if k not in _wb: _wb[k] = openpyxl.load_workbook(MF[k], data_only=True)
    return _wb[k]
def mv(k, ref):
    """value of a model reference like "Valuation!J11" or "Consol!P180+Consol!P181"."""
    tot = 0
    for part in ref.split('+'):
        sh, c = part.split('!'); v = MW(k)[sh.strip("'")][c].value
        if isinstance(v, (dt.datetime, str)): return v
        tot += v or 0
    return tot

# ---------------- styles
F = 'Arial'
def font(b=False, col='000000', sz=9, i=False, u=False): return Font(name=F, bold=b, color=col, size=sz, italic=i, underline='single' if u else None)
BLUE, GREEN, BLACK, RED, GREY = '0000FF', '008000', '000000', 'C00000', '808080'
NAVY = '336699'
fill = lambda c: PatternFill('solid', fgColor=c)
HDR, LIGHT, YEL, MGMT, EST, PUB, CALC = fill(NAVY), fill('DCE6F1'), fill('FFFF00'), fill('FFF2CC'), fill('FCE4D6'), fill('E2EFDA'), fill('F2F2F2')
thin = Side(style='thin', color='BFBFBF'); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WR = Alignment(wrap_text=True, vertical='top'); CEN = Alignment(horizontal='center', vertical='top', wrap_text=True)
BASIS_FILL = {'Public': PUB, 'Model': LIGHT, 'Calc': CALC, 'Estimate': EST, 'Mgmt': MGMT, 'Internal': CALC}

wb = Workbook(); wb.remove(wb.active)
LINKS = []        # (sheet, cell, value, model key, model ref, description)
def link(ws, cell, k, ref, desc, fmt=None):
    ref = ref.replace("'Ramayapatnam Valuation'!", '\x00').replace('Ramayapatnam Valuation!', "'Ramayapatnam Valuation'!").replace('\x00', "'Ramayapatnam Valuation'!")
    v = mv(k, ref)
    c = ws[cell]; c.value = v; c.font = font(col=BLUE); c.number_format = fmt or c.number_format
    LINKS.append((ws.title, cell, v, k, ref, desc))
    return v

def setw(ws, widths):
    for i, w in enumerate(widths, 1): ws.column_dimensions[CL(i)].width = w

def title(ws, slide_no, slide_title, headline):
    ws['A1'] = f'Slide {slide_no} – {slide_title}'; ws['A1'].font = font(True, NAVY, 14)
    ws['A2'] = headline; ws['A2'].font = font(False, BLACK, 10, i=True)
    ws['A3'] = '← Index'; ws['A3'].hyperlink = "#'Index'!A1"; ws['A3'].font = font(col='0563C1', u=True)
    ws.sheet_view.showGridLines = False

# ---------------- sources
SRC = [
 # id, document, publisher / author, date, type, location (local file or URL), web url
 ('D01', 'JSW Infrastructure – Reg. 30 disclosure: LoA for Ramayapatnam port (with press release)', 'JSW Infrastructure (BSE/NSE)', '09-Dec-2026', 'Exchange filing', 'ramayapatnam_docs/raw/jsw/2026-12-09_JSWINFRA_Reg30_LoA_Ramayapatnam_APMB_with_press_release.pdf', ''),
 ('D02', 'APMB website – Ramayapatnam port salient features (saved copy)', 'AP Maritime Board', '16-Apr-2026', 'Government website', 'ramayapatnam_docs/raw/apmb/2026-04-16_APMB_website_Ramayapatnam_port_factsheet.txt', ''),
 ('D03', 'Rajya Sabha USQ 2850–2852 (RITES TEFR; Krishnapatnam exclusivity)', 'Ministry of Shipping', '07-Jan-2019', 'Parliament reply', 'ramayapatnam_docs/raw/parliament/2019-01-07_RajyaSabha_USQ2850-2852_shipping_RITES_TEFR_Krishnapatnam_exclusivity.pdf', ''),
 ('D04', 'Lok Sabha debate – major port at Ramayapatnam vs Dugarajapatnam', 'Lok Sabha', '06-Mar-2018', 'Parliament debate', 'ramayapatnam_docs/raw/parliament/2018-03-06_LokSabha_major_port_at_Ramayapatnam_vs_Dugarajapatnam.txt', ''),
 ('D05', 'APMB EoI for port operators (DOP-12/29/2024), incl. Ramayapatnam', 'AP Maritime Board', '07-Oct-2024', 'Tender document', 'ramayapatnam_docs/raw/tender/2024-10-10_APMB_EoI_port_operators_incl_Ramayapatnam_DOP-12-29-2024.pdf', ''),
 ('D06', 'BPCL – MoU for refinery near Ramayapatnam (exchange filing)', 'BPCL', '28-Oct-2025', 'Exchange filing', 'ramayapatnam_docs/raw/related_listed_cos/2025-10-28_BPCL_filing_MoU_OIL_Ramayapatnam_refinery_near_port.pdf', ''),
 ('D07', 'AP High Court WP 27691/2026 – B. Malathi v State (land for port ancillary industries)', 'AP High Court', '09-Dec-2026', 'Court order', 'ramayapatnam_docs/raw/court/2026-12-09_APHC_WP27691-2026_B_Malathi_v_State_LA_for_port_ancillary_industries.pdf', ''),
 ('W01', 'AP govt clears JSW Infrastructure’s bid to operate Ramayapatnam port for 30 years', 'Telugu360', 'Dec-2026', 'News', 'ramayapatnam_docs/raw/web/W01.pdf', 'https://www.telugu360.com/ap-govt-clears-jsw-infrastructures-bid-to-operate-ramayapatnam-port-for-30-years/'),
 ('W02', 'Ramayapatnam port project gets a fillip as JSW Infra enters as port operator', 'Bozok Media', '04-Dec-2026', 'News', 'ramayapatnam_docs/raw/web/W02.pdf', 'https://www.bozokmedia.com/en/national/2026/12/04/ramayapatnam-port-project-gets-a-fillip-as-jsw-infra-enters-as-port-operator-463542/'),
 ('W03', 'Andhra Pradesh defends Ramayapatnam port’s operation under PPP model (IANS)', 'AP7AM / IANS', 'Jul-2026', 'News', 'ramayapatnam_docs/raw/web/W03.pdf', 'https://www.ap7am.com/en/131402/andhra-pradesh-defends-ramayapatnam-ports-operation-under-ppp-model'),
 ('W04', 'Andhra Pradesh clears JSW Infrastructure’s Ramayapatnam port bid', 'Maritime Gateway', 'Dec-2026', 'News', 'ramayapatnam_docs/raw/web/W04.pdf', 'https://www.maritimegateway.com/andhra-pradesh-clears-jsw-infrastructures-ramayapatnam-port-bid-formal-award-awaited/'),
 ('W05', 'JSW Infra secures Ramayapatnam port contract under DBFOT model', 'Swarajya', 'Dec-2026', 'News', 'ramayapatnam_docs/raw/web/W05.pdf', 'https://swarajyamag.com/news-brief/jsw-infra-secures-ramayapatnam-port-contract-in-andhra-pradesh-under-dbfot-model-privatisation-agreement'),
 ('W06', 'Govt approved DPR of Ramayapatnam port to develop under landlord model', 'The Hans India', '15-Jun-2020', 'News', 'ramayapatnam_docs/raw/web/W06.pdf', 'https://thehansindia.com/andhra-pradesh/govt-approved-dpr-of-ramayapatnam-port-to-develop-under-landlord-model-628203'),
 ('W07', 'Navayuga-led JV secures Rs 2,634 cr Ramayapatnam port project', 'NBM&CW', '2021', 'News (not saved: site timed out)', '', 'https://www.nbmcw.com/news/navayuga-led-jv-secures-2-634-cr-ramayapatnam-port-project.html'),
 ('W08', 'AP govt extends deadline to contractor for Rs 5,000 cr Ramayapatnam port works', 'Deccan Chronicle', '2026', 'News', 'ramayapatnam_docs/raw/web/W08.pdf', 'https://www.deccanchronicle.com/southern-states/andhra-pradesh/ap-govt-extends-deadline-to-contractor-for-rs5000-cr-ramayapatnam-port-works-1969865'),
 ('W09', 'Ramayapatnam port 80.5% complete, to be operational by year end: Centre', 'Deccan Chronicle', '21-Jul-2026', 'News (Rajya Sabha reply)', 'ramayapatnam_docs/raw/web/W09.pdf', 'https://www.deccanchronicle.com/southern-states/andhra-pradesh/ramayapatnam-port-805-complete-to-be-operational-by-year-end-centre-1972824'),
 ('W10', 'Bids for Ramayapatnam operator invited by APMB (Jul-2026)', 'India Sea Trade News', 'Jul-2026', 'News (not saved: blocked)', '', 'https://indiaseatradenews.com/?p=149259'),
 ('W11', 'JSW Infra inks pact with Karnataka govt for Keni port project', 'Maritime Gateway', '29-Nov-2023', 'News', 'ramayapatnam_docs/raw/web/W11.pdf', 'https://www.maritimegateway.com/jsw-infra-inks-pact-with-karnataka-govt-for-keni-port-project/'),
 ('W12', 'Karnataka Maritime Board issues Letter of Award to JSW Infrastructure (Keni)', 'Indian Infrastructure', '16-Nov-2023', 'News', 'ramayapatnam_docs/raw/web/W12.pdf', 'https://indianinfrastructure.com/2023/11/16/the-karnataka-maritime-board-has-issued-letter-of-award-to-jsw-infrastructure/'),
 ('W13', 'APSEZ completes Rs 12,000 cr acquisition of Krishnapatnam Port', 'Adani Ports', '05-Oct-2020', 'Company release', 'ramayapatnam_docs/raw/web/W13.pdf', 'https://adaniports.com/newsroom/media-releases/adani-ports-and-sez-ltd-completes-rs-12000-cr-acquisition-of-krishnapatnam-port-company-ltd-kpcl'),
 ('W14', 'Adani Ports increases its ownership from 75% to 100% in Krishnapatnam Port', 'Adani Ports', '05-Apr-2021', 'Company release', 'ramayapatnam_docs/raw/web/W14.pdf', 'https://www.adaniports.com/newsroom/media-releases/adani-ports-increases-its-ownership-from-75-to-100-in-krishnapatnam-port'),
 ('W15', 'Krishnapatnam Port: the coal hub of India (technical paper)', 'Port Technology International', 'n.a.', 'Technical paper (not saved: 403)', '', 'https://www.porttechnology.org/technical-papers/krishnapatnam_port_the_coal_hub_of_india/'),
 ('W16', 'J M Baxi – vessel handling at Krishnapatnam port', 'J M Baxi newsletter', 'n.a.', 'Industry newsletter', 'ramayapatnam_docs/raw/web/W16.pdf', 'https://www.jmbaxi.com/newsletter/issue-xxvii/j-m-baxi-and-co-vessel-handling-at-krishnapatnam-port.html'),
 ('W17', 'BPCL’s Rs 1.03 lakh crore refinery gets environmental clearance', 'Deccan Chronicle', 'Oct-2026', 'News', 'ramayapatnam_docs/raw/web/W17.pdf', 'https://www.deccanchronicle.com/southern-states/andhra-pradesh/bpcls-rs-103-lakh-crore-refinery-gets-environmental-clearance-2000028'),
 ('W18', 'BPCL board clears Rs 1,26,656 crore Ramayapatnam refinery & petchem complex', 'Indian Chemical News', '28-Nov-2026', 'News', 'ramayapatnam_docs/raw/web/W18.pdf', 'https://www.indianchemicalnews.com/petro-chemical/bpcl-board-clears-rs-126656-crore-ramayapatnam-refinery-and-petrochemical-complex-32834'),
 ('W19', 'JSW Infrastructure raises Rs 7,503 crore via QIP', 'HDFC Sky', 'Jul-2026', 'News', 'ramayapatnam_docs/raw/web/W19.pdf', 'https://hdfcsky.com/news/jsw-infrastructure-raises-rs-7503-crore-via-qip'),
 ('W20', 'JSW Infrastructure Q2 FY27 investor presentation', 'JSW Infrastructure (BSE)', '27-Oct-2026', 'Company presentation', 'ramayapatnam_docs/raw/web/W20.pdf', 'https://www.bseindia.com/xml-data/corpfiling/AttachLive/7316b083-7bd5-4f8d-9232-3ed6f926c525.pdf'),
 ('W21', 'AP to issue RFP to appoint operator for managing Ramayapatnam port', 'BizzBuzz', '2026', 'News', 'ramayapatnam_docs/raw/web/W21.pdf', 'https://www.bizzbuzz.news/national/andhrapradesh/ap-to-issue-rfp-to-appoint-operator-for-managing-ramayapatnam-port-1395683'),
 ('I01', 'JSW Infra model – latest (incl. Ramayapatnam)', 'Avendus Spark', 'Dec-2026', 'Internal model', 'JSW_Infra_2.xlsx', ''),
 ('I02', 'JSW Infra model – previous (before Ramayapatnam)', 'Avendus Spark', 'Oct-2026', 'Internal model', 'JSW_Infra_1.xlsx', ''),
 ('I03', 'Adani Ports & SEZ model (Krishnapatnam sheet)', 'Avendus Spark', 'Dec-2026', 'Internal model', 'Adani_Ports__SEZ_1.xlsx', ''),
 ('I04', 'JSW Infra 12M forward EV/EBITDA band (Bloomberg consensus)', 'Bloomberg / Avendus Spark', '15-Dec-2026', 'Internal workbook', 'valuation_band_JSW_Infra.xlsx', ''),
 ('I05', 'JSW Infrastructure Outlook Review 2QFY27', 'Avendus Spark', '28-Oct-2026', 'Published report', 'JSW_Infra_2QFY27_Outlook_Review.pptx', ''),
 ('I06', 'Management meet notes – Ramayapatnam deep-dive (INTERNAL, not cited on slides)', 'Avendus Spark', 'Dec-2026', 'Internal notes', 'jsw-infra-mgmt-meet-dec26_1.pdf', ''),
 ('I07', 'StockScans – prices and returns (CMP Rs 318.3, APSEZ Rs 1,837.9)', 'StockScans', '15-Dec-2026', 'Market data', 'https://stockscans.in', ''),
 ('I08', 'Ports Sector Update – Strengthening the Duopoly (valuation summary format; APSEZ TP history)', 'Avendus Spark', '08-Jun-2026', 'Published report', 'Ports_Sector_Update_Strengthening_the_Duopoly.pptx', ''),
 ('I09', 'Kotak Institutional Equities – JSW Infrastructure (Keni royalty Rs 17.25/t) – competitor, INTERNAL only', 'Kotak', '09-Dec-2026', 'Broker note', 'Kotak_JSW_Infrastructure__December_09__2026_1.pdf', ''),
]
SRCD = {s[0]: s for s in SRC}

# ---------------- claims writer
SHEETS = []   # (slide no, sheet name, slide title, claim count)
def claims(ws, rows, start, names):
    """rows: (panel, claim, value, unit, basis, src, loc, model, note). value may be '=formula' with {name} placeholders,
    or ('L', key, ref) for a linked model value."""
    hdr = ['#', 'Panel', 'Claim as on slide', 'Value', 'Unit', 'Basis', 'Source', 'Document name → page (where to read)', 'Page / line / cell', 'Model cell (to link)', 'Note / check']
    for j, h in enumerate(hdr, 1):
        c = ws.cell(start, j, h); c.font = font(True, 'FFFFFF'); c.fill = HDR; c.alignment = CEN; c.border = BOX
    r = start
    for i, (panel, claim, val, unit, basis, src, loc, model, note) in enumerate(rows, 1):
        r += 1
        ws.cell(r, 1, f'{ws.title[:3]}.{i:02d}'); ws.cell(r, 2, panel); ws.cell(r, 3, claim)
        vc = ws.cell(r, 4)
        if isinstance(val, tuple) and val[0] == 'L':
            _, k, ref = val
            link(ws, vc.coordinate, k, ref, f'{ws.title}: {claim[:60]}')
            model = model or f'{MNAME[k]} › {ref}'
        elif isinstance(val, str) and val.startswith('='):
            vc.value = val.format(**names); vc.font = font()
        else:
            vc.value = val; vc.font = font(col=BLACK if basis != 'Model' else BLUE)
        if isinstance(unit, str) and unit.startswith('fmt:'):
            vc.number_format = unit[4:]; unit = ''
        ids = [x.strip() for x in str(src or '').replace(',', '/').split('/') if x.strip()]
        nm = '; '.join(f'{x}: {SRCD[x][1]}' for x in ids if x in SRCD)
        docpg = (nm + (f'  →  {loc}' if loc else '')) if nm else ''
        ws.cell(r, 5, unit); ws.cell(r, 6, basis); ws.cell(r, 7, src); ws.cell(r, 8, docpg); ws.cell(r, 9, loc); ws.cell(r, 10, model); ws.cell(r, 11, note)
        for j in range(1, 12):
            c = ws.cell(r, j); c.border = BOX
            c.alignment = WR if j in (2, 3, 8, 9, 10, 11) else CEN
            if j != 4: c.font = font()
        ws.cell(r, 6).fill = BASIS_FILL.get(basis, CALC)
        if src in SRCD and SRCD[src][5]:
            loc_ = SRCD[src][5]; ws.cell(r, 7).hyperlink = loc_ if loc_.startswith('http') else '../../' + loc_ if loc_.startswith('ramayapatnam_docs') else None
            if ws.cell(r, 7).hyperlink: ws.cell(r, 7).font = font(col='0563C1', u=True)
            if ws.cell(r, 7).hyperlink and docpg: ws.cell(r, 8).hyperlink = ws.cell(r, 7).hyperlink; ws.cell(r, 8).font = font(col='0563C1', u=True)
    return r

def block_hdr(ws, r, text):
    ws.cell(r, 1, text).font = font(True, NAVY, 11); return r + 1

def table(ws, r0, c0, header, rows, fmt='#,##0;(#,##0);-', bold_rows=()):
    """header: list of column headings (first = label). rows: (label, [cells]) – each cell value or ('L',k,ref) or '=formula'.
    returns dict label -> row number"""
    for j, h in enumerate(header):
        c = ws.cell(r0, c0 + j, h); c.font = font(True, 'FFFFFF'); c.fill = HDR; c.alignment = CEN; c.border = BOX
    pos = {}
    for i, (lab, vals) in enumerate(rows, 1):
        r = r0 + i; pos[lab] = r
        lc = ws.cell(r, c0, lab); lc.font = font(lab in bold_rows); lc.fill = LIGHT; lc.border = BOX
        if vals is None:
            lc.font = font(True, NAVY); continue
        for j, v in enumerate(vals, 1):
            c = ws.cell(r, c0 + j); c.border = BOX; c.alignment = Alignment(horizontal='right')
            f_ = fmt[j - 1] if isinstance(fmt, list) else fmt
            if isinstance(v, tuple) and v[0] == 'L':
                link(ws, c.coordinate, v[1], v[2], f'{ws.title}: {lab} / {header[j]}', f_)
            else:
                c.value = v; c.number_format = f_; c.font = font(lab in bold_rows, BLUE if isinstance(v, (int, float)) and not isinstance(v, bool) else BLACK)
            if lab in bold_rows: c.font = Font(name=F, size=9, bold=True, color=c.font.color.rgb if c.font.color else BLACK)
    return pos

def bar(ws, anchor, title_, cats, vals_cols, names=None, stacked=False, w=12, h=6.5, colors=None, pct=False):
    ch = BarChart(); ch.type = 'col'; ch.title = title_; ch.style = 10; ch.roundedCorners = False
    ch.height, ch.width = h, w
    if stacked: ch.grouping = 'stacked'; ch.overlap = 100
    for k, ref in enumerate(vals_cols):
        s = Series(ref, title=names[k] if names else None); ch.series.append(s)
        if colors and k < len(colors):
            s.graphicalProperties.solidFill = colors[k]; s.graphicalProperties.line.solidFill = colors[k]
    ch.set_categories(cats)
    ch.dataLabels = DataLabelList(); ch.dataLabels.showVal = True
    for a_ in ('showSerName','showCatName','showLegendKey','showPercent','showLeaderLines'): setattr(ch.dataLabels, a_, False)
    ch.y_axis.delete = False; ch.x_axis.delete = False; ch.y_axis.majorGridlines = None
    if pct: ch.y_axis.numFmt = '0.0%'
    if names: ch.legend.position = 'b'; ch.legend.overlay = False
    else: ch.legend = None
    if ch.title: ch.title.overlay = False
    ws.add_chart(ch, anchor)

def ref(ws, c1, r1, c2=None, r2=None): return Reference(ws, min_col=c1, min_row=r1, max_col=c2 or c1, max_row=r2 or r1)

def new(slide_no, short, slide_title, headline, widths=(7, 16, 60, 12, 9, 10, 8, 48, 14, 28, 36)):
    ws = wb.create_sheet(f'S{slide_no:02d}_{short}'); title(ws, slide_no, slide_title, headline); setw(ws, widths)
    ws.freeze_panes = 'A5'
    return ws

YR = lambda y: f'FY{y}'
JV = {'FY24': 'D', 'FY25': 'E', 'FY26': 'F', 'FY27E': 'G', 'FY28E': 'H', 'FY29E': 'I', 'FY30E': 'J'}   # JSW Valuation sheet
RV = 'Ramayapatnam Valuation'
RVq = "'Ramayapatnam Valuation'"

# =====================================================================================================
# S02 – front page
ws = new(2, 'FrontPage', 'First page: Ramayapatnam: Paying Up for Time', 'ADD, TP Rs 360; key messages of the note')
ex = 40; names = {}
r = block_hdr(ws, ex, 'Workings')
ws.cell(r, 2, 'CMP, Rs'); link(ws, f'D{r}', 'JSW', 'Valuation!C2', 'CMP (model Valuation sheet)'); names['cmp'] = f'D{r}'; ws.cell(r, 7, 'I07'); CMPREF = f"'S02_FrontPage'!D{r}"; r += 1
ws.cell(r, 2, 'TP @18x FY28E EV/EBITDA, Rs'); link(ws, f'D{r}', 'JSW', 'Valuation!H34', 'TP 18x FY28E'); names['tp'] = f'D{r}'; r += 1
ws.cell(r, 2, 'Upside'); ws.cell(r, 4, f'=ROUND({names["tp"]},-1)/{names["cmp"]}-1').number_format = '0.0%'; names['up'] = f'D{r}'; r += 1
ws.cell(r, 2, 'Capex FY27E–FY30E, Rs mn'); ws.cell(r, 4, '=SUM(F{0}:I{0})'.format(r + 1)); names['capex'] = f'D{r}'
for j, col in enumerate('PQRS'): link(ws, f'{"FGHI"[j]}{r + 1}', 'JSW', f'Consol!{col}190', f'Capex {["FY27E","FY28E","FY29E","FY30E"][j]}')
ws.cell(r + 1, 2, '  FY27E–FY30E capex (Consol row 190)'); r += 2
rows = [
 ('Para 1', 'Concession 30 years, extendable by 20 years', '30 + 20', 'years', 'Public', 'D01', 'p.2', '', ''),
 ('Para 1', 'Phase-I capacity 34 MTPA, scalable to 138.5 MTPA', '34.04 / 138.54', 'MTPA', 'Public', 'D02', 'line 18', '', 'APMB salient features'),
 ('Para 1', 'Rs 15 bn upfront premium', 15, 'Rs bn', 'Public', 'W03', 'p.4', '', 'Rs 1,500 cr; 50% at conditions precedent, 50% at COD'),
 ('Para 1', '10.08% revenue share, ~1.8x the next-highest bid', '=10.08/5.51', 'fmt:0.0"x"', 'Calc', 'W01', 'p.1', '', 'Bids 10.08% vs 5.51%'),
 ('Para 1', 'APMB keeps a 12% non-dilutable stake', 0.12, 'fmt:0%', 'Public', 'W03', 'p.3', '', '“In return for the land” is our framing: land is leased at Rs 1/acre/yr (W03 p.2)'),
 ('Para 1', '~80% of the state’s marine works already built', 0.8055, 'fmt:0.0%', 'Public', 'W09', 'p.1', '', 'Rajya Sabha reply, Jul-26'),
 ('Para 1', 'Operations from Mar-29E', ('L', 'JSW', f'{RV}!D109'), 'fmt:mmm-yy', 'Model', 'I01', f'{RV}!D109', '', ''),
 ('Para 1', '~3 years ahead of Keni (Dec-31E)', ('L', 'JSW', f'{RV}!C109'), 'fmt:mmm-yy', 'Model', 'I01', f'{RV}!C109', '', 'Gap Mar-29 → Dec-31 = 33 months'),
 ('Para 2', 'ADD, TP Rs 360 (Rs 357 rounded) at 18x FY28E EV/EBITDA', '={tp}', 'fmt:#,##0.0', 'Model', 'I01', 'Valuation!H34', '', ''),
 ('Para 2', '~13% upside from CMP (on rounded TP Rs 360)', '={up}', 'fmt:0.0%', 'Calc', 'I07', 'CMP 15-Dec-26', '', 'Within ADD band (5–15%)'),
 ('Para 2', 'Ramayapatnam adds 34 MTPA (+9%) to FY30E capacity', "='S09_ChangeEst'!F6", 'fmt:0.0%', 'Calc', 'I01/I02', 'see S09', '', ''),
 ('Para 2', '~Rs 5.1 bn (+7%) to FY30E EBITDA', ('L', 'JSW', f'{RV}!F16'), 'fmt:#,##0', 'Model', 'I01', f'{RV}!F16 / F17', '', ''),
 ('Para 2', '~50% of Phase-I volumes from JSW Group cargo', 0.5, 'fmt:0%', 'Mgmt', 'I06', 'p.1', '', 'Cargo mix 50/50 is management guidance; not a separate model line'),
 ('Para 2', 'Phase I needs ~44% more capital per tonne than Keni', "='S07_KeniEcon'!D11/'S07_KeniEcon'!C11-1", 'fmt:0%', 'Calc', 'I01', f'{RV}!C113:D113', '', ''),
 ('Para 2', '~5% post-tax ROCE vs ~13% at Keni', "='S07_KeniEcon'!D24", 'fmt:0.0%', 'Calc', 'I01', f'{RV}!C124:D124', '', ''),
 ('Para 2', '~36% of Ramayapatnam EV reaches JSW vs ~74% at Keni', "='S08_ValueFlow'!D25", 'fmt:0%', 'Calc', 'Analyst', 'see S08', '', 'Value-flow analysis (analyst worksheet, rebuilt in S08)'),
 ('Para 2', '~Rs 283 bn capex FY27–30E', '={capex}', 'fmt:#,##0', 'Calc', 'I01', 'Consol!P190:S190', '', ''),
 ('Para 2', 'FCFF negative until FY30E', ('L', 'JSW', 'Consol!R200'), 'fmt:#,##0;(#,##0)', 'Model', 'I01', 'Consol!P200:S200', '', 'FY29E shown; FY30E positive'),
 ('Para 2', 'Net debt/EBITDA peaks at ~2.5x in FY29E', ('L', 'JSW', f'{RV}!E40'), 'fmt:0.0"x"', 'Model', 'I01', f'{RV}!E40', '', 'OPEN: depends on Rs 40 bn in Consol!P80/P111; ~3.2x without it'),
 ('Para 3', 'Krishnapatnam ~90 km south, same hinterland', 90, 'km', 'Public', 'D02', 'APMB factsheet', '', ''),
 ('Para 3', '10.08% revenue share vs ~2.7% at Krishnapatnam', ('L', 'APSEZ', 'Krishnapatnam!Y68'), 'fmt:0.0%', 'Model', 'I03', 'Krishnapatnam!Y68', '', 'APSEZ model assumption'),
 ('Para 3', 'Phase-I takes 80,000 DWT vs capesize at Krishnapatnam', '80,000 / 200,000', 'DWT', 'Public', 'D05 / W16', 'p.7 / p.1', '', ''),
 ('Para 3', 'Krishnapatnam ~92% utilisation in FY30E', ('L', 'APSEZ', 'Krishnapatnam!Y7'), 'fmt:0%', 'Model', 'I03', 'Krishnapatnam!Y7', '', ''),
 ('Para 3', 'Stock at 19.4x 12M fwd EV/EBITDA vs 23.9x average since Jan-24; 18x near –2 SD (18.4x)', ('L', 'BAND', "'Valuation Band'!AF12"), 'fmt:0.0"x"', 'Model', 'I04', "'Valuation Band'!AF12:AJ12; latest col T", '', 'Average shown; see S12 band data'),
 ('Risks', 'Krishnapatnam’s exclusivity claim', 'Text', '', 'Public', 'D03', 'p.3', '', 'Site within Krishnapatnam exclusive-rights area (2019 reply)'),
 ('Risks', 'Award subject to pending High Court cases', 'Text', '', 'Public', 'W01', 'p.1', '', 'Not on slide – consider adding'),
 ('Table', 'Index performance (1m / 6m / 12m): NIFTY 3.0 / 8.6 / –0.5; JSW Infra –6.2 / 8.1 / 16.6', 'Text', '%', 'Public', 'I07', '15-Dec-26', '', ''),
]
end = claims(ws, rows, 5, names); SHEETS.append((2, ws.title, 'First page', len(rows)))

# =====================================================================================================
# S03 – factsheet
ws = new(3, 'Factsheet', 'Ramayapatnam asset factsheet + JSW port map', 'Ramayapatnam: ~80% pre-built by the state; JSW’s Rs 75 bn Phase-I outlay targets a 34 MTPA, coal-led port by FY29')
rows = [
 ('Map', 'Operational capacity 186 MTPA', 186, 'MTPA', 'Public', 'W20', 'p.6', '', 'Q2 FY27 presentation'),
 ('Map', 'Under development ~180 MTPA = 146.3 signed/awarded + 34.0 Ramayapatnam', '=146.3+34', 'MTPA', 'Public', 'W20', 'p.6', '', 'Ports 120 + terminals 26.3'),
 ('Map', 'Port / terminal capacities shown on map', 'see S10', 'MTPA', 'Model', 'I01', 'Assumptions!M88:P110', '', 'Same as port-wise capacity table'),
 ('Overview', 'Greenfield non-major port under APMB on DBFOT', 'Text', '', 'Public', 'W05', 'p.1', '', ''),
 ('Overview', 'Full tariff freedom, own berth design, adjacencies (marine services, storage, blending)', 'Text', '', 'Mgmt', 'I06', 'p.1', '', 'Management view'),
 ('Overview', 'Prakasam district; ~90 km north of Krishnapatnam', 90, 'km', 'Public', 'D02', 'APMB factsheet', '', ''),
 ('Overview', 'Krishnapatnam ~75 MTPA', ('L', 'APSEZ', 'Krishnapatnam!U4'), 'MTPA', 'Model', 'I03', 'Krishnapatnam!U4', '', 'FY26'),
 ('Overview', '~Rs 40 bn spent by the state', 40, 'Rs bn', 'Mgmt', 'I06', 'p.8', '', 'Consistent with ~81% of Rs 49.2 bn'),
 ('Overview', 'Rs 49 bn revised cost', 49.23, 'Rs bn', 'Public', 'W08', 'p.2', '', 'Revised sanction Rs 4,923 cr, 16-Feb-24'),
 ('Overview', '~81% done', 0.8055, 'fmt:0.0%', 'Public', 'W09', 'p.1', '', 'Jul-26'),
 ('Concession', 'LoA 8-Dec-26 (APMB)', dt.datetime(2026, 12, 8), 'fmt:dd-mmm-yy', 'Public', 'D01', 'p.1', '', ''),
 ('Concession', 'Tenure 30 yrs, extendable by 20', '30 + 20', 'years', 'Public', 'D01', 'p.2', '', 'Extension condition not public'),
 ('Concession', 'Revenue share 10.08% of gross revenue', 0.1008, 'fmt:0.00%', 'Public', 'D01 / W01', 'p.1', '', ''),
 ('Concession', 'APMB stake 12% (no cash)', 0.12, 'fmt:0%', 'Public', 'W03', 'p.3', '', 'Non-dilutable'),
 ('Concession', 'Upfront premium Rs 15 bn: 50% on conditions precedent, 50% at COD', ('L', 'JSW', 'Ramayapatnam!N220'), 'fmt:#,##0', 'Public', 'W03', 'p.4', 'Ramayapatnam!N220', 'Model phasing P219 / R219'),
 ('Concession', 'Bids: JSW 10.08% | Bothra–KSPL 5.51% | Vishwa Samudra 4.50%', 'see S04', '', 'Public', 'W01', 'p.1', '', ''),
 ('Concession', 'COD FY29E (~27 months from LoA)', ('L', 'JSW', f'{RV}!D109'), 'fmt:mmm-yy', 'Model', 'I01', f'{RV}!D109', '', ''),
 ('Concession', 'Interim operations possible pre-COD', 'Text', '', 'Mgmt', 'I06', 'p.1', '', ''),
 ('Capacity', 'Phase I 34 MTPA, largely bulk; 4 berths', 34.04, 'MTPA', 'Public', 'D02 / D05', 'line 18 / p.7', '', ''),
 ('Capacity', 'Vessel / draft 80,000 DWT; –16 m CD', 80000, 'DWT', 'Public', 'D05', 'p.7', '', ''),
 ('Capacity', 'Land 850 acres (Phase I)', 850.79, 'acres', 'Public', 'D02', 'line 17', '', ''),
 ('Capacity', 'Master plan 138.5 MTPA', 138.54, 'MTPA', 'Public', 'D02', 'line 18', '', ''),
 ('Capacity', 'Phase II +34 MTPA for ~Rs 25 bn', ('L', 'JSW', 'Ramayapatnam!N242'), 'fmt:#,##0', 'Model', 'I01', 'Ramayapatnam!N242', '', 'Management guidance; Kotak assumes ~Rs 1,700/t'),
 ('Capacity', 'Next phase triggered at ~50% utilisation', 0.5, 'fmt:0%', 'Mgmt', 'I06', 'p.1', '', ''),
 ('Capacity', 'Master plan vessel 2,00,000 DWT; –20.2 m CD', 200000, 'DWT', 'Public', 'D02', 'APMB factsheet', '', 'EoI (D05) says 1,20,000 DWT for Phase II'),
 ('Capex', 'Total outlay Rs 75 bn', ('L', 'JSW', 'Ramayapatnam!R83'), 'fmt:#,##0', 'Model', 'I01', 'Ramayapatnam!R83', '', 'Rs mn'),
 ('Capex', 'incl. 15.0 premium', ('L', 'JSW', 'Ramayapatnam!N220'), 'fmt:#,##0', 'Model', 'I01', 'Ramayapatnam!N220', '', ''),
 ('Capex', '8.0 GST credit', ('L', 'JSW', 'Ramayapatnam!R232'), 'fmt:#,##0', 'Model', 'I01', 'Ramayapatnam!R232', '', ''),
 ('Capex', 'Net gross block 67.0 (ex-GST)', ('L', 'JSW', 'Ramayapatnam!S228'), 'fmt:#,##0', 'Model', 'I01', 'Ramayapatnam!S228', '', ''),
 ('Capex', 'Scope: mechanisation, covered coal sheds', 'Text', '', 'Mgmt', 'I06', 'p.2', '', ''),
 ('Capex', '7.4 km rail link to Tettu', 7.4, 'km', 'Public', 'W09', 'p.1', '', 'APMB page says 5.0 km; EoI 7.6 km'),
 ('Funding', '~59 debt (incl. ~6 on GST credit)', ('L', 'JSW', 'Ramayapatnam!R236'), 'fmt:#,##0', 'Model', 'I01', 'Ramayapatnam!R236', '', ''),
 ('Funding', '~16 equity (incl. premium)', ('L', 'JSW', 'Ramayapatnam!R65'), 'fmt:#,##0', 'Model', 'I01', 'Ramayapatnam!R65', '', 'Corrected from ~13'),
 ('Funding', 'Total asset cost ~115 (GoAP ~40 + JSW 75)', '=40+75', 'Rs bn', 'Calc', 'I06 / I01', '', '', ''),
 ('Funding', 'Consolidated net debt/EBITDA capped ≤2.5x', 2.5, 'fmt:0.0"x"', 'Mgmt', 'I06', 'p.1', '', ''),
 ('Cargo', 'Mix 50% group / 50% third party', 0.5, 'fmt:0%', 'Mgmt', 'I06', 'p.1', '', ''),
 ('Cargo', 'Anchor: 10–11 MTPA Vijayanagar coking coal via Krishnapatnam (+5 MTPA with expansion)', '10–11', 'MTPA', 'Mgmt', 'I06', 'p.2', '', ''),
 ('Cargo', 'Third party: thermal coal, cement, granite, agri', 'Text', '', 'Mgmt', 'I06', 'p.3', '', ''),
 ('Cargo', 'BPCL refinery 9 MTPA, COD target Jul-32', 9, 'MTPA', 'Public', 'W18', 'p.1', '', 'Investment Rs 1,26,656 cr (board, 28-Nov-26)'),
 ('Cargo', 'Earmarked berth for BPCL', 'Text', '', 'Public', 'W17', 'p.2', '', ''),
 ('Cargo', 'VRC Rs 80–100/t', '80–100', 'Rs/t', 'Mgmt', 'I06', 'p.1', '', ''),
 ('Economics', 'Realisation ~Rs 550/t (FY30E)', ('L', 'JSW', 'Ramayapatnam!S210'), 'Rs/t', 'Model', 'I01', 'Ramayapatnam!S210', '', ''),
 ('Economics', 'EBITDA margin ~50% after revenue share', ('L', 'JSW', 'Ramayapatnam!S24'), 'fmt:0%', 'Model', 'I01', 'Ramayapatnam!S24', '', ''),
 ('Economics', '~Rs 275/t EBITDA', '=D{a}*D{b}', 'Rs/t', 'Calc', 'I01', '', '', ''),
 ('Economics', 'Krishnapatnam Rs 400–530/t; 60–61% margin', ('L', 'APSEZ', 'Krishnapatnam!U75'), 'fmt:0.0%', 'Model', 'I03 / I06', 'Krishnapatnam!U75', '', 'Rs/t range from management'),
 ('Execution', '80.6% done (Jul-26); deadline extended twice to Dec-26', 0.8055, 'fmt:0.0%', 'Public', 'W09 / W08', 'p.1 / p.2', '', ''),
 ('Execution', 'Road ~90–95%, rail ~30–35% done', '90–95 / 30–35', '%', 'Mgmt', 'I06 / W09', 'p.1 / p.1', '', 'Rail 30% in W09'),
 ('Execution', 'Keni awaits environmental clearance; COD Dec-31E (our estimate)', ('L', 'JSW', f'{RV}!C109'), 'fmt:mmm-yy', 'Model', 'I05 / I01', f'Outlook Review p.? / {RV}!C109', '', 'Mgmt said FY30 in Oct-26; we assume Dec-31'),
]
names = {}
# fill the {a}/{b} placeholders for the EBITDA/t calc with the two rows above it
idx = [i for i, rr in enumerate(rows) if rr[1].startswith('~Rs 275')][0]
rows[idx] = rows[idx][:2] + (f'=D{6 + idx - 2}*D{6 + idx - 1}',) + rows[idx][3:]
claims(ws, rows, 5, names); SHEETS.append((3, ws.title, 'Factsheet', len(rows)))

# =====================================================================================================
# S04 – story slide
ws = new(4, 'Story', 'From state project to JSW: timeline, bidding, sweat equity, cost vs Keni', 'From state project to JSW: how Ramayapatnam was structured and awarded')
ex = 70
r = block_hdr(ws, ex, 'Exhibit A – Revenue share bid to APMB (% of gross revenue)')
pa = table(ws, r, 2, ['Bidder', 'Bid'], [('JSW Infrastructure', [0.1008]), ('Bothra–Kakinada Seaports', [0.0551]), ('Vishwa Samudra Engg.', [0.045])], fmt='0.00%')
bar(ws, f'E{r}', 'Revenue share bid (% of gross revenue)', ref(ws, 2, r + 1, None, r + 3), [ref(ws, 3, r + 1, None, r + 3)], w=11, h=6)
for rr in range(r + 1, r + 4): ws.cell(rr, 3).font = font(col=BLACK)
bidr = r + 1
r = r + 15
r = block_hdr(ws, r, 'Exhibit B – Capex per MTPA (Rs bn): Ramayapatnam vs Keni')
hdr = ['Item', 'Capital, Rs mn', 'Capacity, MTPA', 'Rs bn / MTPA']
t0 = r
ws.cell(t0, 2)
pb = table(ws, t0, 2, hdr, [
  ('Ph-I (34)', [('L', 'JSW', f'{RV}!D111'), ('L', 'JSW', f'{RV}!D110'), f'=C{t0+1}/D{t0+1}/1000']),
  ('Ph-II (+34)', [('L', 'JSW', 'Ramayapatnam!N242'), 34, f'=C{t0+2}/D{t0+2}/1000']),
  ('Ph-I+II (68)', [f'=C{t0+1}+C{t0+2}', f'=D{t0+1}+D{t0+2}', f'=C{t0+3}/D{t0+3}/1000']),
  ('Keni (30)', [('L', 'JSW', f'{RV}!C111'), ('L', 'JSW', f'{RV}!C110'), f'=C{t0+4}/D{t0+4}/1000'])],
  fmt=['#,##0', '#,##0', '0.00'])
bar(ws, f'G{t0}', 'Capex per MTPA (Rs bn)', ref(ws, 2, t0 + 1, None, t0 + 4), [ref(ws, 5, t0 + 1, None, t0 + 4)], w=11, h=6)
capr = t0
r = t0 + 15
r = block_hdr(ws, r, 'Exhibit C – LoA to commissioning (months)')
t1 = r
pc = table(ws, t1, 2, ['Port', 'LoA', 'COD', 'Months'], [
  ('Ramayapatnam', [dt.datetime(2026, 12, 8), ('L', 'JSW', f'{RV}!D109'), f'=DATEDIF(C{t1+1},D{t1+1},"m")']),
  ('Keni', [dt.datetime(2023, 11, 16), ('L', 'JSW', f'{RV}!C109'), f'=DATEDIF(C{t1+2},D{t1+2},"m")'])], fmt=['dd-mmm-yy', 'dd-mmm-yy', '0'])
bar(ws, f'G{t1}', 'LoA to commissioning (months)', ref(ws, 2, t1 + 1, None, t1 + 2), [ref(ws, 5, t1 + 1, None, t1 + 2)], w=11, h=5)
r = t1 + 13
r = block_hdr(ws, r, 'Workings')
w0 = r
ws.cell(w0, 2, 'Ramayapatnam FY32E revenue (Rs mn)'); link(ws, f'D{w0}', 'JSW', 'Ramayapatnam!U16', 'FY32E revenue')
ws.cell(w0 + 1, 2, 'Ramayapatnam FY32E EBITDA (Rs mn)'); link(ws, f'D{w0+1}', 'JSW', 'Ramayapatnam!U23', 'FY32E EBITDA')
ws.cell(w0 + 2, 2, 'Ramayapatnam FY32E PBT (Rs mn)'); link(ws, f'D{w0+2}', 'JSW', 'Ramayapatnam!U35', 'FY32E PBT')
for j, col in enumerate('STU'): link(ws, f'{"FGH"[j]}{w0+3}', 'JSW', f'Ramayapatnam!{col}23', f'EBITDA FY{30+j}E')
ws.cell(w0 + 3, 2, 'Ramayapatnam EBITDA FY30E / FY31E / FY32E (F:H)'); ws.cell(w0 + 3, 4, f'=SUM(F{w0+3}:H{w0+3})')
N = dict(b1=f'C{bidr}', b2=f'C{bidr+1}', rev=f'D{w0}', ebd=f'D{w0+1}', pbt=f'D{w0+2}', e3=f'D{w0+3}',
         c1=f'E{capr+1}', c2=f'E{capr+2}', c12=f'E{capr+3}', ck=f'E{capr+4}', m1=f'E{t1+1}', m2=f'E{t1+2}')
rows = [
 ('Timeline', '2014: AP Reorganisation Act – Centre to build a major port in AP', 'Text', '', 'Public', 'D04', 'whole text', '', 'Act named Dugarajapatnam; Ramayapatnam pushed as substitute'),
 ('Timeline', 'Oct-17: RITES study finds Ramayapatnam viable', 'Text', '', 'Public', 'D03', 'p.3', '', ''),
 ('Timeline', 'Jun-20: State approves DPR, landlord model via RPDCL; Ph-I Rs 37 bn', 3736.14, 'Rs cr', 'Public', 'W06', 'p.2', '', 'GO MS No 2'),
 ('Timeline', 'Mar-23: previous govt nominates 2 captive berths to JSW; not implemented', 'Text', '', 'Public', 'W01', 'p.1', '', 'Order of 10-Mar-23, annulled Dec-26'),
 ('Timeline', 'Jul-21: EPC to Navayuga–Aurobindo JV (Rs 26 bn); works start Jun-22', 2634.65, 'Rs cr', 'Public', 'D02 / W07', 'APMB factsheet', '', 'Agreement 30-Jul-21; commencement 24-Jun-22'),
 ('Timeline', 'Feb–Jun-24: cost revised to Rs 49 bn; new govt takes office (~50% built)', 4923, 'Rs cr', 'Public', 'W08', 'p.2', '', '“~50% built” is the minister’s claim – not independently verified'),
 ('Timeline', 'Oct-24: APMB invites EoI from port operators', dt.datetime(2024, 10, 7), 'fmt:dd-mmm-yy', 'Public', 'D05', 'p.3', '', ''),
 ('Timeline', 'Jul-26: RFP issued for whole port on DBFOT, bid on revenue share', 'Text', '', 'Public', 'W21 / W10', 'p.1', '', 'Corrected from “Jun-26 approved”'),
 ('Timeline', 'Dec-26: LoA to JSW (8-Dec); 2023 nomination cancelled', dt.datetime(2026, 12, 8), 'fmt:dd-mmm-yy', 'Public', 'D01 / W01', 'p.1 / p.1', '', ''),
 ('Bidding', 'JSW 10.08% vs Bothra–KSPL 5.51% vs Vishwa Samudra 4.50%', '={b1}', 'fmt:0.00%', 'Public', 'W01', 'p.1', '', 'Exhibit A'),
 ('Bidding', '1.8x the next bid', '={b1}/{b2}', 'fmt:0.0"x"', 'Calc', 'W01', '', '', ''),
 ('Bidding', '+4.6 pp', '=({b1}-{b2})*100', 'fmt:0.0', 'Calc', 'W01', '', '', ''),
 ('Bidding', 'Fixed by APMB: Rs 15 bn premium | 12% equity | 30+20 yrs; 3 financial bidders', 'Text', '', 'Public', 'W03 / W01', 'p.3–4 / p.1', '', ''),
 ('Bidding', 'Captive cargo 10–11 MTPA fills ~30% of Phase I', '=10.5/34', 'fmt:0%', 'Mgmt', 'I06', 'p.2', '', ''),
 ('Bidding', 'We model Rs 550/t (FY30E) vs Rs 400–530/t at Krishnapatnam', ('L', 'JSW', 'Ramayapatnam!S210'), 'Rs/t', 'Model', 'I01 / I06', 'Ramayapatnam!S210', '', ''),
 ('Bidding', 'Cost of the gap ~Rs 0.6 bn in FY32E', '=({b1}-{b2})*{rev}', 'fmt:#,##0', 'Calc', 'I01', 'Ramayapatnam!U16', '', 'Rs mn'),
 ('Bidding', '~9% of FY32E EBITDA', '=({b1}-{b2})*{rev}/{ebd}', 'fmt:0%', 'Calc', 'I01', 'Ramayapatnam!U23', '', ''),
 ('Sweat equity', '~2,550 acres leased at Rs 1/acre (850 Ph-I + ~1,700 expansion)', 2538.42, 'acres', 'Public', 'W03 / D02', 'p.2 / APMB', '', 'Phases A–D 2,538.42 acres'),
 ('Sweat equity', '~80% of state’s works done (Jul-26)', 0.8055, 'fmt:0.0%', 'Public', 'W09', 'p.1', '', ''),
 ('Sweat equity', '12% of FY32E EBITDA is ~Rs 0.8 bn', '=0.12*{ebd}', 'fmt:#,##0', 'Calc', 'I01', 'Ramayapatnam!U23', '', 'Rs mn'),
 ('Sweat equity', 'Port turns profitable ~FY32E', '={pbt}', 'fmt:#,##0;(#,##0)', 'Calc', 'I01', 'Ramayapatnam!U35', '', 'PBT ≈ breakeven'),
 ('Sweat equity', 'LoA to COD: Ramayapatnam 27 months', '={m1}', 'months', 'Calc', 'D01 / I01', 'Exhibit C', '', ''),
 ('Sweat equity', 'LoA to COD: Keni 97 months', '={m2}', 'months', 'Calc', 'W12 / I01', 'Exhibit C', '', 'Keni LoA 16-Nov-23'),
 ('Cost vs Keni', 'Ph-I Rs 1.97 bn/MTPA', '={c1}', 'fmt:0.00', 'Calc', 'I01', 'Exhibit B', '', ''),
 ('Cost vs Keni', 'Ph-II Rs 0.74 bn/MTPA', '={c2}', 'fmt:0.00', 'Calc', 'I01', 'Exhibit B', '', ''),
 ('Cost vs Keni', 'Ph-I+II Rs 1.35 bn/MTPA vs Keni Rs 1.37 bn/MTPA', '={c12}', 'fmt:0.00', 'Calc', 'I01', 'Exhibit B', '', ''),
 ('Cost vs Keni', 'Phase I ~45% above Keni per tonne', '={c1}/{ck}-1', 'fmt:0%', 'Calc', 'I01', 'Exhibit B', '', ''),
 ('Cost vs Keni', '~Rs 17 bn of EBITDA in FY30–32E before Keni starts', '={e3}', 'fmt:#,##0', 'Calc', 'I01', 'Ramayapatnam!S23:U23', '', 'Rs mn'),
 ('Cost vs Keni', 'Revenue share 10.08% vs royalty only at Keni', 'Text', '', 'Internal', 'I09', 'Keni royalty Rs 17.25/t', '', 'Competitor source – not cited on slide'),
]
claims(ws, rows, 5, N); SHEETS.append((4, ws.title, 'Story', len(rows)))

# =====================================================================================================
# S05 – advantages
ws = new(5, 'Advantages', 'Ramayapatnam’s edge', 'Ramayapatnam’s edge: captive cargo, a proven coal hinterland and private-port freedoms')
rows = [
 ('1 Map', 'Today: coking coal imports via Krishnapatnam (~10 MTPA est.)', 10, 'MTPA', 'Mgmt', 'I06', 'p.2', '', 'Mgmt says 10–11 MTPA; shown as our estimate'),
 ('1 Map', '~50% of volumes from group cargo (FY30E ~9.4 of 18.7 MT)', '=0.5*D8', 'MT', 'Calc', 'I06 / I01', 'p.1 / Ramayapatnam!S209', '', ''),
 ('1 Map', 'FY30E Ramayapatnam volume', ('L', 'JSW', 'Ramayapatnam!S209'), 'MT', 'Model', 'I01', 'Ramayapatnam!S209', '', ''),
 ('1 Map', 'Cargo shift ~90 km', 90, 'km', 'Public', 'D02', 'APMB factsheet', '', ''),
 ('2', '~57 MT of coal a year through Krishnapatnam', ('L', 'APSEZ', 'Krishnapatnam!U17'), 'MT', 'Model', 'I03', 'Krishnapatnam!U17', '', 'FY26'),
 ('2', 'Third-party targets: thermal coal, cement, granite, agri', 'Text', '', 'Mgmt', 'I06', 'p.3', '', ''),
 ('3', '138.5 MTPA master plan', 138.54, 'MTPA', 'Public', 'D02', 'line 18', '', ''),
 ('3', 'Own design; adjacencies; no legacy workforce or pensions', 'Text', '', 'Mgmt', 'I06', 'p.1 / p.5', '', ''),
 ('4', '1–1.5 months of volume in covered coal storage', '1–1.5', 'months', 'Mgmt', 'I06', 'p.1', '', ''),
 ('4', 'Covered sheds, stackers, reclaimers, cranes in Phase I scope', 'Text', '', 'Mgmt', 'I06', 'p.2', '', ''),
 ('4', '7.4 km rail link to Tettu (under construction)', 7.4, 'km', 'Public', 'W09', 'p.1', '', ''),
 ('4', 'Environmental clearances in place', 'Text', '', 'Mgmt', 'I06', 'p.1', '', 'ToR minutes D08 not saved; check MoEFCC EC letter'),
 ('5', 'BPCL refinery 9 MTPA next to the port, COD target Jul-32', 9, 'MTPA', 'Public', 'W18', 'p.1', '', 'Site in Gudlur / Kavali mandals'),
 ('5', 'A liquid berth at the port earmarked for BPCL', 'Text', '', 'Public', 'W17', 'p.2', '', ''),
 ('5', 'Pilotage and towage at ~Rs 80–100/t', '80–100', 'Rs/t', 'Mgmt', 'I06', 'p.1', '', ''),
 ('6', 'Concession allows cargo handling before COD', 'Text', '', 'Mgmt', 'I06', 'p.1', '', ''),
 ('6', '10–20 bps lower debt cost with the state as a shareholder', '10–20', 'bps', 'Mgmt', 'I06', 'p.11', '', 'OPEN: management claim only'),
 ('6', '~Rs 59 bn of debt', ('L', 'JSW', 'Ramayapatnam!R236'), 'fmt:#,##0', 'Model', 'I01', 'Ramayapatnam!R236', '', 'Rs mn'),
]
claims(ws, rows, 5, {}); SHEETS.append((5, ws.title, 'Advantages', len(rows)))

# =====================================================================================================
# S06 – Krishnapatnam benchmark
ws = new(6, 'Krishnapatnam', 'Ramayapatnam vs Krishnapatnam', 'Krishnapatnam wins on cost, scale and connectivity; Ramayapatnam relies on captive cargo and Krishnapatnam running near full')
t = 40
r = block_hdr(ws, t, 'Exhibit – benchmark inputs and per-tonne economics (FY30E unless stated)')
p = table(ws, r, 2, ['Item', 'Ramayapatnam', 'Krishnapatnam', 'Unit'], [
 ('Capacity FY30E', [('L', 'JSW', 'Ramayapatnam!S207'), ('L', 'APSEZ', 'Krishnapatnam!Y4'), 'MTPA']),
 ('Capacity FY26', [None, ('L', 'APSEZ', 'Krishnapatnam!U4'), 'MTPA']),
 ('Volume FY30E', [('L', 'JSW', 'Ramayapatnam!S209'), ('L', 'APSEZ', 'Krishnapatnam!Y8'), 'MT']),
 ('Volume FY26', [None, ('L', 'APSEZ', 'Krishnapatnam!U8'), 'MT']),
 ('Coal volume FY26', [None, ('L', 'APSEZ', 'Krishnapatnam!U17'), 'MT']),
 ('Revenue FY30E', [('L', 'JSW', 'Ramayapatnam!S16'), ('L', 'APSEZ', 'Krishnapatnam!Y65'), 'Rs mn']),
 ('EBITDA FY30E', [('L', 'JSW', 'Ramayapatnam!S23'), ('L', 'APSEZ', 'Krishnapatnam!Y74'), 'Rs mn']),
 ('EBITDA FY26', [None, ('L', 'APSEZ', 'Krishnapatnam!U74'), 'Rs mn']),
 ('Revenue share to state', [('L', 'JSW', 'Ramayapatnam!N211'), ('L', 'APSEZ', 'Krishnapatnam!Y68'), '%']),
 ('Gross block FY26 (book)', [('L', 'JSW', f'{RV}!D111'), ('L', 'APSEZ', 'Krishnapatnam!U78'), 'Rs mn']),
 ('Adani purchase EV (100%)', [None, 136750, 'Rs mn']),
 ('Capacity at acquisition', [None, 64, 'MTPA']),
 ('Realisation', ['=C{0}/C{1}', '=D{0}/D{1}', 'Rs/t']),
 ('EBITDA / tonne', ['=C{2}/C{1}', '=D{2}/D{1}', 'Rs/t']),
 ('EBITDA margin', ['=C{2}/C{0}', '=D{2}/D{0}', '%']),
 ('Royalty to state / tonne', ['=C{4}*C{3}', '=D{4}*D{3}', 'Rs/t']),
 ('Utilisation FY30E', ['=C{5}/C{6}', '=D{5}/D{6}', '%']),
 ('Utilisation FY26', ['', '=D{7}/D{8}', '%']),
 ('Third-party coal share of volume FY26', ['', '=D{9}/D{7}', '%']),
 ('Capital per MTPA – book', ['=C{10}/34/1000', '=D{10}/D{8}/1000', 'Rs bn']),
 ('Capital per MTPA – Adani purchase', ['', '=D{11}/D{12}/1000', 'Rs bn']),
 ('EBITDA / capital – book', ["='S07_KeniEcon'!D17/'S07_KeniEcon'!D7", '=D{13}/D{10}', '%']),
 ('EBITDA / capital – on purchase', ['', '=D{13}/D{11}', '%']),
], fmt='#,##0.0;(#,##0.0);-')
# resolve placeholder row references
keys = {0: 'Revenue FY30E', 1: 'Volume FY30E', 2: 'EBITDA FY30E', 3: 'Realisation', 4: 'Revenue share to state', 5: 'Volume FY30E', 6: 'Capacity FY30E',
        7: 'Volume FY26', 8: 'Capacity FY26', 9: 'Coal volume FY26', 10: 'Gross block FY26 (book)', 11: 'Adani purchase EV (100%)', 12: 'Capacity at acquisition', 13: 'EBITDA FY26'}
for lab, rr in p.items():
    for col in (3, 4):
        v = ws.cell(rr, col).value
        if isinstance(v, str) and '{' in v:
            ws.cell(rr, col).value = v.format(*[p[keys[i]] for i in range(14)]); ws.cell(rr, col).font = font()
for lab in ('EBITDA margin', 'Revenue share to state', 'Utilisation FY30E', 'Utilisation FY26', 'Third-party coal share of volume FY26', 'EBITDA / capital – book', 'EBITDA / capital – on purchase'):
    for col in (3, 4): ws.cell(p[lab], col).number_format = '0.0%'
ws.cell(p['Adani purchase EV (100%)'], 4).font = font(col=BLACK); ws.cell(p['Capacity at acquisition'], 4).font = font(col=BLACK)
ch0 = p['Realisation']
bar(ws, f'G{r}', 'Per tonne, FY30E (Rs)', ref(ws, 2, ch0, None, ch0 + 1), [ref(ws, 3, ch0, None, ch0 + 1), ref(ws, 4, ch0, None, ch0 + 1)], names=['Ramayapatnam', 'Krishnapatnam'], w=13, h=7)
bar(ws, f'G{r+16}', 'Royalty to state (Rs/t)', ref(ws, 2, p['Royalty to state / tonne']), [ref(ws, 3, p['Royalty to state / tonne']), ref(ws, 4, p['Royalty to state / tonne'])], names=['Ramayapatnam', 'Krishnapatnam'], w=13, h=6)
P = {k: v for k, v in p.items()}
c = lambda lab, col='D': f'{col}{P[lab]}'
rows = [
 ('Table', 'Capacity FY30E 34 vs 87 MTPA', f'={c("Capacity FY30E")}', 'MTPA', 'Model', 'I01 / I03', 'see exhibit', '', 'Krishnapatnam shown'),
 ('Table', 'Master plan 138.5 vs 300 MTPA', 300, 'MTPA', 'Public', 'D02 / W14', 'line 18 / p.1', '', ''),
 ('Table', 'Draft; largest vessel: 16 m, 80k DWT vs 18.5 m, 200k DWT', '18.5 m / 200k', '', 'Public', 'D05 / W16', 'p.7 / p.1', '', 'Krishnapatnam figures from J M Baxi'),
 ('Table', 'Rail: 7.4 km to Tettu (under construction) vs 26 km double line to Venkatachalam', 26, 'km', 'Public', 'W09 / W15', 'p.1 / n.a.', '', 'OPEN: 26 km only in technical paper (W15, not saved); Wikipedia says 19 km'),
 ('Table', 'Revenue share 10.08% vs ~2.7%', f'={c("Revenue share to state")}', 'fmt:0.0%', 'Model', 'I03', 'Krishnapatnam!Y68', '', 'Corrected from ~3%'),
 ('Table', 'State equity 12% vs nil', 0.12, 'fmt:0%', 'Public', 'W03', 'p.3', '', ''),
 ('Table', 'Realisation Rs 550 vs 485/t', f'={c("Realisation")}', 'fmt:#,##0', 'Calc', 'I03', 'Y65 / Y8', '', ''),
 ('Table', 'Volume 18.7 vs 79.7 MT', f'={c("Volume FY30E")}', 'fmt:0.0', 'Model', 'I03', 'Krishnapatnam!Y8', '', ''),
 ('Table', 'Utilisation 55% vs 98% (FY26) / 92% (FY30E)', f'={c("Utilisation FY26")}', 'fmt:0%', 'Calc', 'I03', 'U8/U4', '', ''),
 ('Table', 'Anchor: third-party coal ~77% of volumes', f'={c("Third-party coal share of volume FY26")}', 'fmt:0%', 'Calc', 'I03', 'U17/U8', '', ''),
 ('Table', 'EBITDA margin 50% vs 62%', f'={c("EBITDA margin")}', 'fmt:0%', 'Calc', 'I03', 'Y74/Y65', '', ''),
 ('Table', 'EBITDA per tonne Rs 275 vs 301', f'={c("EBITDA / tonne")}', 'fmt:#,##0', 'Calc', 'I03', '', '', ''),
 ('Table', 'Capital per MTPA 2.0 vs 1.5 book; 2.1 Adani purchase', f'={c("Capital per MTPA – Adani purchase")}', 'fmt:0.0', 'Calc', 'I03 / W14', 'p.1', '', 'Implied EV Rs 13,675 cr; 64 MTPA'),
 ('Table', 'EBITDA/capital 11.1% vs 16.8% book; 13.7% on purchase', f'={c("EBITDA / capital – book")}', 'fmt:0.0%', 'Calc', 'I03', '', '', ''),
 ('Charts', 'Realisation +13%', f'={c("Realisation","C")}/{c("Realisation")}-1', 'fmt:0%', 'Calc', '', '', '', ''),
 ('Charts', 'EBITDA per tonne –9%', f'={c("EBITDA / tonne","C")}/{c("EBITDA / tonne")}-1', 'fmt:0%', 'Calc', '', '', '', ''),
 ('Charts', 'Royalty ~Rs 55/t vs ~Rs 13/t: 4.3x', f'={c("Royalty to state / tonne","C")}/{c("Royalty to state / tonne")}', 'fmt:0.0"x"', 'Calc', '', '', '', 'Corrected from 3.8x (~Rs 15/t)'),
 ('Box', 'Krishnapatnam adds only ~12 MTPA by FY30E', f'={c("Capacity FY30E")}-{c("Capacity FY26")}', 'fmt:0.0', 'Calc', 'I03', 'Y4–U4', '', ''),
]
claims(ws, rows, 5, {}); SHEETS.append((6, ws.title, 'Krishnapatnam benchmark', len(rows)))

# =====================================================================================================
# S07 – change in estimates
ws = new(9, 'ChangeEst', 'Change in estimates (FY30E)', 'Change in estimates: Ramayapatnam adds 9% to FY30E capacity and ~7% to FY30E EBITDA')
hdr = ['FY30E', 'Previous estimate', 'New estimate', 'Change', 'Change, %']
t = 5
p = table(ws, t, 2, hdr, [
 ('Capacity, MTPA', [('L', 'OLD', 'Valuation!J8'), ('L', 'JSW', 'Valuation!J8'), f'=D{t+1}-C{t+1}', f'=D{t+1}/C{t+1}-1']),
 ('Volume, MT', [('L', 'OLD', 'Valuation!J9'), ('L', 'JSW', 'Valuation!J9'), f'=D{t+2}-C{t+2}', f'=D{t+2}/C{t+2}-1']),
 ('Revenue, Rs mn', [('L', 'JSW', f'{RV}!F9'), ('L', 'JSW', f'{RV}!F10'), f'=D{t+3}-C{t+3}', f'=D{t+3}/C{t+3}-1']),
 ('EBITDA, Rs mn', [('L', 'JSW', f'{RV}!F14'), ('L', 'JSW', f'{RV}!F15'), f'=D{t+4}-C{t+4}', f'=D{t+4}/C{t+4}-1']),
], fmt=['#,##0.0', '#,##0.0', '#,##0.0', '0.0%'])
for rr in (t + 3, t + 4):
    for col in (3, 4, 5): ws.cell(rr, col).number_format = '#,##0'
ws.cell(t + 7, 2, 'Note: revenue / EBITDA in Rs mn (slide shows Rs bn). FY29E unchanged (port starts Mar-29E) – see Ramayapatnam Valuation!E9:E17.').font = font(i=True, col=GREY)
# chart helper data: previous / new-base / increment
s0 = t + 10
ws.cell(s0 - 1, 2, 'Chart data (stacked): base and Ramayapatnam increment').font = font(True, NAVY)
for k, (lab, rr) in enumerate(p.items()):
    rb = s0 + k * 4
    ws.cell(rb, 2, lab).font = font(True); ws.cell(rb, 3, 'Previous / base'); ws.cell(rb, 4, 'Ramayapatnam')
    ws.cell(rb + 1, 2, 'FY30E previous estimate'); ws.cell(rb + 1, 3, f'=C{rr}'); ws.cell(rb + 1, 4, 0)
    ws.cell(rb + 2, 2, 'FY30E new estimate'); ws.cell(rb + 2, 3, f'=C{rr}'); ws.cell(rb + 2, 4, f'=E{rr}')
    bar(ws, f'{"HQ"[k % 2]}{5 + (k // 2) * 16}', f'FY30E {lab}: previous vs new', ref(ws, 2, rb + 1, None, rb + 2),
        [ref(ws, 3, rb + 1, None, rb + 2), ref(ws, 4, rb + 1, None, rb + 2)], names=['Previous estimate', 'Ramayapatnam'], stacked=True, w=12, h=7.5, colors=['336699', 'CD191A'])
rows = [
 ('Capacity', '+34 MTPA (+9%)', f'=F{t+1}', 'fmt:0.0%', 'Calc', 'I01 / I02', 'Valuation!J8 (both models)', '', ''),
 ('Volume', '+18.7 MT (+8%) at 55% utilisation', f'=F{t+2}', 'fmt:0.0%', 'Calc', 'I01 / I02', 'Valuation!J9', '', 'Utilisation Ramayapatnam!S208'),
 ('Revenue', '+Rs 10.3 bn (+6%) at ~Rs 550/t', f'=F{t+3}', 'fmt:0.0%', 'Calc', 'I01', f'{RV}!F9:F12', '', ''),
 ('EBITDA', '+Rs 5.1 bn (+7%) at 50% margin after revenue share', f'=F{t+4}', 'fmt:0.0%', 'Calc', 'I01', f'{RV}!F14:F17', '', ''),
]
claims(ws, rows, s0 + 18, {}); SHEETS.append((9, ws.title, 'Change in estimates', len(rows)))

# =====================================================================================================
# S08 / S09 – port-wise capacity and volumes
A = MW('JSW')['Assumptions']
YRS10 = ['FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
def portwise(slide_no, short, ttl, head, r0, r1, extra_first=None):
    ws = new(slide_no, short, ttl, head, widths=(4, 26) + (9,) * 13)
    t = 5
    rows_ = []
    for rr in range(r0, r1):
        n = A.cell(rr, 2).value
        if not n or n in ('xxx', 'Slurry Pipeline Phase II'): continue
        rows_.append((n, [('L', 'JSW', f'Assumptions!{CL(7 + i)}{rr}') for i in range(10)]))
    n = len(rows_)
    rows_.append(('Total', [f'=SUM({CL(3 + i)}{t+1}:{CL(3 + i)}{t+n})' for i in range(10)]))
    hdr = ['Port'] + YRS10 + ['CAGR FY21–25', 'CAGR FY26–30E']
    p = table(ws, t, 2, hdr, rows_, fmt='#,##0.0;(#,##0.0);-', bold_rows=('Total',))
    for lab, rr in p.items():
        ws.cell(rr, 13, f'=IFERROR((G{rr}/C{rr})^(1/4)-1,"NM")').number_format = '0%'
        ws.cell(rr, 14, f'=IFERROR((L{rr}/H{rr})^(1/4)-1,"NM")').number_format = '0%'
        for col in (13, 14): ws.cell(rr, col).border = BOX; ws.cell(rr, col).font = font(lab == 'Total')
    tot = p['Total']; ram = p['Ramayapatnam']
    ws.cell(tot + 2, 2, 'Ramayapatnam share of FY26–30E addition'); ws.cell(tot + 2, 4, f'=L{ram}/(L{tot}-H{tot})').number_format = '0%'
    ch = BarChart(); ch.type = 'col'; ch.grouping = 'stacked'; ch.overlap = 100; ch.title = f'{ttl} by port'; ch.roundedCorners = False
    ch.height, ch.width = 10, 22
    for rr in range(t + 1, t + n + 1):
        s = Series(ref(ws, 3, rr, 12, rr), title_from_data=False, title=ws.cell(rr, 2).value); ch.series.append(s)
    ch.set_categories(ref(ws, 3, t, 12, t)); ch.legend.position = 'r'; ch.legend.overlay = False; ch.title.overlay = False
    ch.x_axis.delete = False; ch.y_axis.delete = False
    ws.add_chart(ch, f'B{tot + 5}')
    return ws, p
ws, p = portwise(10, 'Capacity', 'Port-wise capacity (MTPA)', 'Capacity more than doubles to ~406 MTPA by FY30E (22% CAGR); Ramayapatnam adds 34 MTPA, ~15% of the FY26–30E addition', 88, 111)
tot = p['Total']; cl0 = tot + 28
rows = [('Headline', 'FY30E capacity ~406 MTPA', f'=L{tot}', 'fmt:0.0', 'Calc', 'I01', 'Assumptions!P88:P110', '', ''),
        ('Headline', '22% CAGR FY26–30E', f'=N{tot}', 'fmt:0%', 'Calc', 'I01', '', '', ''),
        ('Headline', 'Ramayapatnam ~15% of FY26–30E addition', f'=D{tot+2}', 'fmt:0%', 'Calc', 'I01', '', '', ''),
        ('Note', 'Keni 30 MTPA from Dec-31E (beyond period)', ('L', 'JSW', f'{RV}!C110'), 'MTPA', 'Model', 'I01', f'{RV}!C109:C110', '', '')]
claims(ws, rows, cl0, {}); SHEETS.append((10, ws.title, 'Port-wise capacity', len(rows)))
ws, p = portwise(11, 'Volumes', 'Port-wise volumes (MT)', 'Volumes double to ~247 MT by FY30E (20% CAGR); Ramayapatnam contributes ~19 MT, ~15% of the FY26–30E increase', 3, 27)
tot = p['Total']; cl0 = tot + 28
rows = [('Headline', 'FY30E volumes ~247 MT', f'=L{tot}', 'fmt:0.0', 'Calc', 'I01', 'Assumptions!P3:P26', '', ''),
        ('Headline', '20% CAGR FY26–30E', f'=N{tot}', 'fmt:0%', 'Calc', 'I01', '', '', ''),
        ('Headline', 'Ramayapatnam ~19 MT, ~15% of increase', f'=D{tot+2}', 'fmt:0%', 'Calc', 'I01', '', '', '')]
claims(ws, rows, cl0, {}); SHEETS.append((11, ws.title, 'Port-wise volumes', len(rows)))

# =====================================================================================================
# S10 – Keni vs Ramayapatnam economics (rebuilt with formulas)
ws = new(7, 'KeniEcon', 'Keni vs Ramayapatnam Phase 1 – asset economics', 'The trade-off: Ramayapatnam Phase I earns ~5% post-tax ROCE vs ~13% at Keni, but starts ~3 years earlier',
         widths=(4, 46, 16, 16, 14, 50))
t = 5
hdr = ['Steady state, FY32E prices (Rs mn unless stated)', 'Keni', 'Ramayapatnam Ph 1']
ws.cell(t, 2, hdr[0]); ws.cell(t, 3, hdr[1]); ws.cell(t, 4, hdr[2])
for j in range(2, 5): c = ws.cell(t, j); c.font = font(True, 'FFFFFF'); c.fill = HDR; c.border = BOX; c.alignment = CEN
# NB: column B = label, C = Keni, D = Ramayapatnam  (rows 6..)
L_ = [
 ('Capacity, MTPA', ('L', 'JSW', f'{RV}!C110'), ('L', 'JSW', f'{RV}!D110'), '#,##0'),                       # 6
 ('Total capital employed (incl. premium, ex-GST)', ('L', 'JSW', f'{RV}!C111'), ('L', 'JSW', f'{RV}!D111'), '#,##0'),  # 7
 ('  of which upfront premium', ('L', 'JSW', f'{RV}!C112'), ('L', 'JSW', f'{RV}!D112'), '#,##0;-;-'),      # 8
 ('Realisation, Rs/t', ('L', 'JSW', f'{RV}!C114'), ('L', 'JSW', f'{RV}!D114'), '#,##0'),                   # 9
 ('EBITDA margin (after revenue share), %', ('L', 'JSW', f'{RV}!C115'), ('L', 'JSW', f'{RV}!D115'), '0%'),  # 10
 ('Capex / tonne, Rs/t', '=C7/C6', '=D7/D6', '#,##0'),                                                     # 11
 ('Utilisation, %', ('L', 'JSW', f'{RV}!C116'), ('L', 'JSW', f'{RV}!D116'), '0%'),                         # 12
 ('Depreciation rate, % of capital', ('L', 'JSW', 'Assumptions!BD1634'), ('L', 'JSW', 'Assumptions!BD1641'), '0.0%'),                                                 # 13
 ('Tax rate, %', ('L', 'JSW', 'Ramayapatnam!N213'), ('L', 'JSW', 'Ramayapatnam!N213'), '0.00%'),                                                                  # 14
 ('Revenue share to state, %', 0, ('L', 'JSW', 'Ramayapatnam!N211'), '0.00%'),                                                         # 15
 ('Volume, MT', '=C6*C12', '=D6*D12', '0.0'),                                                               # 16
 ('EBITDA', '=C6*C12*C9*C10', '=D6*D12*D9*D10', '#,##0'),                                                   # 17
 ('EBITDA / tonne, Rs/t', '=C17/C16', '=D17/D16', '#,##0'),                                                 # 18
 ('Depreciation', '=C13*C7', '=D13*D7', '#,##0'),                                                           # 19
 ('EBIT', '=C17-C19', '=D17-D19', '#,##0'),                                                                 # 20
 ('Tax', '=C20*C14', '=D20*D14', '#,##0'),                                                                  # 21
 ('NOPAT', '=C20-C21', '=D20-D21', '#,##0'),                                                                # 22
 ('Pre-tax ROCE', '=C20/C7', '=D20/D7', '0.0%'),                                                            # 23
 ('Post-tax ROCE', '=C22/C7', '=D22/D7', '0.0%'),                                                           # 24
 ('Payback (capital / EBITDA), years', '=C7/C17', '=D7/D17', '0.0'),                                        # 25
 ('Check vs model: post-tax ROCE', ('L', 'JSW', f'{RV}!C124'), ('L', 'JSW', f'{RV}!D124'), '0.0%'),        # 26
 ('— Why returns are lower (Ramayapatnam) —', None, None, None),                                           # 27
 ('Premium per tonne of capacity, Rs/t', '', '=D8/D6', '#,##0'),                                            # 28
 ('Post-tax ROCE without premium', '', '=(D17-D13*(D7-D8))*(1-D14)/(D7-D8)', '0.0%'),                       # 29
 ('Premium drag, pp', '', '=(D29-D24)*100', '0.0'),                                                          # 30
 ('Revenue share per tonne, Rs/t', '', '=D9*D15', '#,##0'),                                                  # 31
 ('Post-tax ROCE before revenue share', '', '=(D17+D16*D31-D19)*(1-D14)/D7', '0.0%'),                        # 32
 ('Revenue-share drag, pp', '', '=(D32-D24)*100', '0.0'),                                                    # 33
 ('EBITDA margin before revenue share', '', '=D10+D15', '0.0%'),                                             # 34
 ('Post-tax ROCE on JSW’s 88% share', '', '=D24*0.88', '0.0%'),                                               # 35
]
for i, (lab, k, rp, f_) in enumerate(L_):
    rr = t + 1 + i
    ws.cell(rr, 2, lab).font = font(lab.startswith('Post-tax ROCE') or lab.startswith('—')); ws.cell(rr, 2).fill = LIGHT; ws.cell(rr, 2).border = BOX
    for col, v in ((3, k), (4, rp)):
        c = ws.cell(rr, col); c.border = BOX
        if v is None: continue
        if isinstance(v, tuple): link(ws, c.coordinate, v[1], v[2], f'S07: {lab}', f_)
        else:
            c.value = v; c.number_format = f_ or 'General'
            c.font = font(col=BLUE if isinstance(v, (int, float)) else BLACK)
ws.cell(t + 1 + len(L_) + 1, 2, 'Inputs in blue: depreciation 4.5% and tax 25.17% as in Ramayapatnam Valuation!B119/B121 labels; revenue share 10.08% (D01).').font = font(i=True, col=GREY)
cr = t + len(L_) + 4
ws.cell(cr, 2, 'Chart data').font = font(True, NAVY)
for k, (lab, src) in enumerate((('Capital per tonne of capacity (Rs)', 11), ('EBITDA per tonne (Rs)', 18), ('Post-tax ROCE', 24))):
    rb = cr + 1 + k * 3
    ws.cell(rb, 2, lab); ws.cell(rb, 3, 'Keni'); ws.cell(rb, 4, 'Ramayapatnam')
    ws.cell(rb + 1, 2, 'Value'); ws.cell(rb + 1, 3, f'=C{src}'); ws.cell(rb + 1, 4, f'=D{src}')
    bar(ws, f'{"FFF"[k]}{5 + k * 15}', lab, ref(ws, 3, rb, 4, rb), [ref(ws, 3, rb + 1, 4, rb + 1)], w=11, h=7, pct=(src == 24))
rows = [
 ('Chart', 'Capital per tonne +44%', '=D11/C11-1', 'fmt:0%', 'Calc', 'I01', f'{RV}!C113:D113', '', ''),
 ('Chart', 'EBITDA per tonne –25%', '=D18/C18-1', 'fmt:0%', 'Calc', 'I01', f'{RV}!C118:D118', '', ''),
 ('Chart', 'Post-tax ROCE –7.7 pp', '=(D24-C24)*100', 'fmt:0.0', 'Calc', 'I01', f'{RV}!C124:D124', '', ''),
 ('Box', 'Premium adds ~Rs 440/t of capital', '=D28', 'fmt:#,##0', 'Calc', 'I01', '', '', ''),
 ('Box', 'Premium is the biggest drag: ~2.4 pp of ROCE', '=D30', 'fmt:0.0', 'Calc', 'I01', '', '', 'Corrected from ~3 pp'),
 ('Box', 'Revenue share takes ~Rs 60/t, ~1.7 pp of ROCE', '=D33', 'fmt:0.0', 'Calc', 'I01', '', '', ''),
 ('Box', 'Margin ~60% before revenue share vs 65% at Keni', '=D34', 'fmt:0.0%', 'Calc', 'I01', '', '', ''),
 ('Box', 'Post-tax ROCE on JSW’s 88% share ~4.3%', '=D35', 'fmt:0.0%', 'Calc', 'I01', '', '', ''),
 ('Table', 'Keni royalty ~Rs 17/t (~3% of revenue)', 17.25, 'Rs/t', 'Internal', 'I09', 'Kotak note', '', 'Competitor source – find a public KMB source before publishing'),
]
claims(ws, rows, cr + 12, {}); SHEETS.append((7, ws.title, 'Keni vs Ramayapatnam economics', len(rows)))

# =====================================================================================================
# S11 – value flow (analyst worksheet rebuilt with formulas)
ws = new(8, 'ValueFlow', 'Value flow to JSW Infra (steady state)', 'Similar ports, different value capture: ~74% of Keni’s EV reaches JSW shareholders vs ~36% for Ramayapatnam',
         widths=(4, 48, 14, 10, 14, 10, 50))
t = 5
for j, h in enumerate(['Rs mn unless stated', 'Ramayapatnam', '% of EV', 'Keni', '% of EV'], 2):
    c = ws.cell(t, j, h); c.font = font(True, 'FFFFFF'); c.fill = HDR; c.border = BOX; c.alignment = CEN
VF = [
 ('Capacity, MTPA', "='S07_KeniEcon'!D6", '', "='S07_KeniEcon'!C6", '', '#,##0'),                 # 6
 ('Utilisation, %', "='S07_KeniEcon'!D12", '', "='S07_KeniEcon'!C12", '', '0%'),                  # 7
 ('Volume, MT', '=C6*C7', '', '=E6*E7', '', '0.0'),                                                 # 8
 ('Realisation, Rs/t', "='S07_KeniEcon'!D9", '', "='S07_KeniEcon'!C9", '', '#,##0'),              # 9
 ('Revenue', '=C8*C9', '', '=E8*E9', '', '#,##0'),                                                   # 10
 ('EBITDA margin before revenue share, %', "='S07_KeniEcon'!D34", '', "='S07_KeniEcon'!C10", '', '0.0%'),  # 11
 ('EBITDA before revenue share', '=C10*C11', '', '=E10*E11', '', '#,##0'),                         # 12
 ('Revenue share to the state, %', "='S07_KeniEcon'!D15", '', 0, '', '0.00%'),                     # 13
 ('EV / EBITDA multiple, x', 18, '', 18, '', '0"x"'),                                                # 14
 ('Port EV', '=C14*C12', '=C15/C$15', '=E14*E12', '=E15/E$15', '#,##0'),                             # 15
 ('Less: revenue share to the state (capitalised)', '=-C14*C10*C13', '=C16/C$15', '=-E14*E10*E13', '=E16/E$15', '#,##0;(#,##0);-'),  # 16
 ('Less: project capex', "=-('S07_KeniEcon'!D7-'S07_KeniEcon'!D8)", '=C17/C$15', "=-'S07_KeniEcon'!C7", '=E17/E$15', '#,##0;(#,##0);-'),  # 17
 ('Less: upfront premium to APMB', "=-'S07_KeniEcon'!D8", '=C18/C$15', 0, '=E18/E$15', '#,##0;(#,##0);-'),  # 18
 ('Value created – 100% of SPV', '=SUM(C15:C18)', '=C19/C$15', '=SUM(E15:E18)', '=E19/E$15', '#,##0'),  # 19
 ('Project debt, % of capital', 0.8, '', 0.8, '', '0%'),                                              # 20
 ('SPV equity value (EV after revenue share less project debt)', "=C15+C16-C20*'S07_KeniEcon'!D7", '', '', '', '#,##0'),  # 21
 ('APMB stake, %', 0.12, '', 0, '', '0%'),                                                            # 22
 ('Less: APMB 12% of SPV equity', '=-C21*C22', '=C23/C$15', 0, '=E23/E$15', '#,##0;(#,##0);-'),        # 23
 ('Value flowing to JSW Infra', '=C19+C23', '=C24/C$15', '=E19+E23', '=E24/E$15', '#,##0'),             # 24
 ('Value per JSW Infra share, Rs (shares 2,330 mn)', '=C24/2330', '=D24', '=E24/2330', '=F24', '0.0'),    # 25
]
for i, (lab, a, b, c_, d, f_) in enumerate(VF):
    rr = t + 1 + i
    ws.cell(rr, 2, lab).fill = LIGHT; ws.cell(rr, 2).border = BOX; ws.cell(rr, 2).font = font(lab.startswith('Value'))
    for col, v, ff in ((3, a, f_), (4, b, '0%'), (5, c_, f_), (6, d, '0%')):
        cc = ws.cell(rr, col, v if v != '' else None); cc.number_format = ff; cc.border = BOX
        cc.font = font(lab.startswith('Value'), BLUE if isinstance(v, (int, float)) and not isinstance(v, bool) else BLACK)
ws['D25'] = '=C24/C15'; ws['F25'] = '=E24/E15'   # % of EV reaching JSW
link(ws, 'C22', 'JSW', 'Ramayapatnam!N212', 'APMB equity stake'); ws['C22'].number_format = '0%'
for cc in ('C14', 'E14', 'C20', 'E20'): ws[cc].fill = PatternFill('solid', fgColor='FFFF00')
ws['G14'] = 'Analyst assumption (yellow): 18x as in TP'; ws['G20'] = 'Analyst assumption (yellow): 80:20 project debt'
for cc in ('G14', 'G20'): ws[cc].font = font(i=True, col=GREY)
ws.cell(25, 4).number_format = '0%'; ws.cell(25, 6).number_format = '0%'
# 15x sensitivity
s = 28
ws.cell(s, 2, 'Sensitivity at 15x EV/EBITDA').font = font(True, NAVY)
ws.cell(s + 1, 2, 'Value per share at 15x, Rs'); ws.cell(s + 2, 2, '% of EV to JSW at 15x'); ws.cell(s + 3, 2, 'Fall vs 18x')
ws['C29'] = '=(15*C12-15*C10*C13+C17+C18-C22*(15*C12-15*C10*C13-C20*\'S07_KeniEcon\'!D7))/2330'
ws['E29'] = '=(15*E12+E17)/2330'
ws['C30'] = '=C29*2330/(15*C12)'; ws['E30'] = '=E29*2330/(15*E12)'
ws['C31'] = '=C29/C25-1'; ws['E31'] = '=E29/E25-1'
for cc in ('C29', 'E29'): ws[cc].number_format = '0.0'
for cc in ('C30', 'E30', 'C31', 'E31'): ws[cc].number_format = '0%'
ws.cell(s + 5, 2, 'Present value (Mar-28, 11.2%) – from model').font = font(True, NAVY)
ws.cell(s + 6, 2, 'PV value per share at 18x, Rs'); link(ws, f'C{s+6}', 'JSW', f'{RV}!D164', 'PV Ramayapatnam'); link(ws, f'E{s+6}', 'JSW', f'{RV}!C164', 'PV Keni')
for cc in (f'C{s+6}', f'E{s+6}'): ws[cc].number_format = '0.0'
# waterfall chart data
w = 40
ws.cell(w, 2, 'Chart data – where each port’s EV goes (% of EV)').font = font(True, NAVY)
for j, h in enumerate(['Step', 'Ramayapatnam base', 'Ramayapatnam', 'Keni base', 'Keni'], 2): ws.cell(w + 1, j, h).font = font(True)
WF = [('Port EV', '0', '=D15', '0', '=F15'), ('Rev. share', '=D15+D16', '=-D16', '=F15+F16', '=-F16'), ('Capex', '=D15+D16+D17', '=-D17', '=F15+F16+F17', '=-F17'),
      ('Premium', '=D19', '=-D18', '=F19', '=-F18'), ('APMB 12%', '=D24', '=-D23', '=F24', '=-F23'), ('To JSW', '0', '=D24', '0', '=F24')]
for i, row_ in enumerate(WF):
    for j, v in enumerate(row_, 2):
        cc = ws.cell(w + 2 + i, j, float(v) if v == '0' else v); cc.number_format = '0%'
for k, (nm, col) in enumerate((('Ramayapatnam Ph 1', 3), ('Keni', 5))):
    ch = BarChart(); ch.type = 'col'; ch.grouping = 'stacked'; ch.overlap = 100; ch.title = f'{nm}: % of port EV'; ch.roundedCorners = False
    ch.height, ch.width = 7, 12
    b_ = Series(ref(ws, col, w + 2, None, w + 7), title='base'); b_.graphicalProperties.noFill = True; b_.graphicalProperties.line.noFill = True
    v_ = Series(ref(ws, col + 1, w + 2, None, w + 7), title=nm); v_.graphicalProperties.solidFill = 'CD191A' if k == 0 else 'A6A6A6'
    ch.series += [b_, v_]; ch.set_categories(ref(ws, 2, w + 2, None, w + 7)); ch.legend = None; ch.title.overlay = False
    ch.x_axis.delete = False; ch.y_axis.delete = False; ch.y_axis.numFmt = '0%'
    ws.add_chart(ch, f'H{5 + k * 15}')
rows = [
 ('Headline', '~36% of Ramayapatnam EV reaches JSW', '=D25', 'fmt:0%', 'Calc', 'Analyst', 'rebuilt above', '', 'Analyst value-flow worksheet (screenshot); not a model sheet'),
 ('Headline', '~74% of Keni EV reaches JSW', '=F25', 'fmt:0%', 'Calc', 'Analyst', '', '', ''),
 ('Table', 'Value per share Rs 24.6 vs Rs 50.1', '=C25', 'fmt:0.0', 'Calc', 'Analyst', '', '', ''),
 ('Table', 'At 15x: Rs 16.2 / 28% vs Rs 38.8 / 69%', '=C29', 'fmt:0.0', 'Calc', 'Analyst', '', '', ''),
 ('Takeaway', 'Rs 24.6 vs Rs 50.1 per share at steady state', '=C25', 'fmt:0.0', 'Calc', 'Analyst', '', '', 'Ramayapatnam shown; Keni in E25'),
 ('Takeaway', 'Rs 22 vs Rs 34 per share in PV (Mar-28)', f'=C{s+6}', 'fmt:0.0', 'Model', 'I01', f'{RV}!C164:D164', '', ''),
]
claims(ws, rows, 50, {}); SHEETS.append((8, ws.title, 'Value flow', len(rows)))

# =====================================================================================================
# S12 – valuation: cash flows, valuation table, band chart
ws = new(12, 'Valuation', 'Valuation: cash flows, EV/EBITDA table, 12M forward band', 'Valuation: 18x FY28E EV/EBITDA gives a TP of Rs 360 (~13% upside); ~Rs 283 bn of FY27–30E capex keeps FCFF negative until FY30E',
         widths=(4, 42) + (10,) * 13)
CC = [CL(9 + i) for i in range(11)]  # Consol I..S = FY20..FY30E
YCF = ['FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
def cr_(rows_): return [('L', 'JSW', '+'.join(f'Consol!{col}{r_}' for r_ in rows_)) for col in CC]
t = 5
CFR = [('Sources of funds', None), ('Operating cash flows before WC', cr_([179])), ('Other inflows (interest, dividends, asset sales)', cr_([180, 181])),
       ('Net debt increase/(decrease)', cr_([182])), ('Equity raised', cr_([183])), ('Total sources', cr_([185])),
       ('Application of funds', None), ('Working capital', cr_([188])), ('Taxes paid', cr_([189])), ('Capex', cr_([190])),
       ('Investments (incl. JVs/subsidiaries)', cr_([191, 192])), ('Interest paid', cr_([193])), ('Dividend paid', cr_([194])), ('Others', cr_([195])),
       ('Total application', cr_([196])), ('Net cash generated', cr_([198])), ('Free cash flow to firm (FCFF)', cr_([200])), ('Free cash flow to equity (FCFE)', cr_([201]))]
p = table(ws, t, 2, ['Consolidated cash flows (Rs mn)'] + YCF + ['FY27–30E'], CFR, bold_rows=('Total sources', 'Total application', 'Net cash generated', 'Free cash flow to firm (FCFF)', 'Free cash flow to equity (FCFE)'))
for lab, rr in p.items():
    if ws.cell(rr, 3).value is None and lab in ('Sources of funds', 'Application of funds'): continue
    c = ws.cell(rr, 14, f'=SUM(J{rr}:M{rr})'); c.number_format = '#,##0;(#,##0);-'; c.border = BOX; c.font = font(True)
cf_end = t + len(CFR)
# check rows
ws.cell(cf_end + 1, 2, 'Check: total sources = sum of sources').font = font(i=True, col=GREY)
for j in range(11):
    col = CL(3 + j); c = ws.cell(cf_end + 1, 3 + j, f'={col}{p["Total sources"]}-SUM({col}{p["Operating cash flows before WC"]}:{col}{p["Equity raised"]})'); c.number_format = '#,##0;(#,##0);-'; c.font = font(i=True, col=GREY)
v0 = cf_end + 4
VR = [('Consolidated EBITDA (Rs mn)', 29), ('Implied EV/EBITDA at CMP Rs 318 (x)', 30), ('TP @15x EV/EBITDA (Rs/share)', 33), ('TP @18x EV/EBITDA (Rs/share)', 34), ('TP @20x EV/EBITDA (Rs/share)', 35)]
VY = ['FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
p2 = table(ws, v0, 2, ['Valuation – EV/EBITDA'] + VY, [(lab, [('L', 'JSW', f'Valuation!{JV[y]}{rr}') for y in VY]) for lab, rr in VR],
           fmt='#,##0;(#,##0);-')
for y_i in range(5): ws.cell(p2['Implied EV/EBITDA at CMP Rs 318 (x)'], 3 + y_i).number_format = '0.0'
tpcell = f'E{p2["TP @18x EV/EBITDA (Rs/share)"]}'; ws[tpcell].fill = fill('FFC000')
# recompute TP as a check
ws.cell(v0 + 7, 2, 'Check: (18 × FY28E EBITDA – FY27E net debt) / 2,330 shares')
link(ws, f'H{v0+7}', 'JSW', 'Consol!P233', 'FY27E net debt'); ws.cell(v0 + 7, 7, 'FY27E net debt →').font = font(i=True, col=GREY)
ws.cell(v0 + 7, 5, f'=(18*E{p2["Consolidated EBITDA (Rs mn)"]}-H{v0+7})/2330').number_format = '0.0'
# band data
bw = MW('BAND')['Valuation Band']
b0 = v0 + 11
ws.cell(b0, 2, '12M forward EV/EBITDA band (Bloomberg consensus) – data').font = font(True, NAVY)
for j, h in enumerate(['Date', '12M fwd EV/EBITDA', 'Average', '+1 SD', '–1 SD', '+2 SD', '–2 SD']): ws.cell(b0 + 1, 2 + j, h).font = font(True)
stats = ['AF', 'AG', 'AH', 'AI', 'AJ']
srow = b0 + 2; n = 0
for rr in range(1, bw.max_row + 1):
    d, v = bw.cell(rr, 17).value, bw.cell(rr, 20).value
    if isinstance(d, dt.datetime) and isinstance(v, (int, float)):
        R = srow + n
        link(ws, f'B{R}', 'BAND', f"'Valuation Band'!Q{rr}", 'band date', 'dd-mmm-yy')
        link(ws, f'C{R}', 'BAND', f"'Valuation Band'!T{rr}", 'band value', '0.0')
        for j, scol in enumerate(stats): ws.cell(R, 4 + j, f'=${CL(4 + j)}${srow - 2 + 0}' if False else None)
        n += 1
# stats row above the data block (linked once), series columns reference them
ws.cell(b0, 6, 'Band levels →').font = font(i=True, col=GREY)
for j, scol in enumerate(stats):
    link(ws, f'{CL(7 + j)}{b0}', 'BAND', f"'Valuation Band'!{scol}12", f'band {scol}', '0.0')
for R in range(srow, srow + n):
    for j in range(5): ws.cell(R, 4 + j, f'=${CL(7 + j)}${b0}').number_format = '0.0'
lc = LineChart(); lc.title = 'JSW Infra – 12M forward EV/EBITDA (x)'; lc.roundedCorners = False; lc.height, lc.width = 9, 22
for j in range(6):
    s_ = Series(ref(ws, 3 + j, srow - 1, None, srow + n - 1), title_from_data=True); s_.smooth = False
    s_.graphicalProperties.line.width = 20000 if j == 0 else 12000
    if j > 0: s_.graphicalProperties.line.dashStyle = 'dash'
    lc.series.append(s_)
lc.set_categories(ref(ws, 2, srow, None, srow + n - 1)); lc.legend.position = 'b'; lc.legend.overlay = False; lc.title.overlay = False
lc.x_axis.delete = False; lc.y_axis.delete = False; lc.x_axis.number_format = 'mmm-yy'; lc.x_axis.tickLblSkip = 60
ws.add_chart(lc, f'J{b0}')
rows = [
 ('Headline', 'TP Rs 360 = 18x FY28E EV/EBITDA (Rs 357 rounded)', f'={tpcell}', 'fmt:0.0', 'Model', 'I01', 'Valuation!H34', '', 'OPEN: Rs 40 bn in Consol!P80/P111 lifts TP by ~Rs 17'),
 ('Headline', '~13% upside', f'=ROUND({tpcell},-1)/{CMPREF}-1', 'fmt:0%', 'Calc', 'I07', '', '', ''),
 ('Headline', '~Rs 283 bn FY27–30E capex', f'=N{p["Capex"]}', 'fmt:#,##0', 'Calc', 'I01', 'Consol!P190:S190', '', ''),
 ('Headline', 'FCFF negative until FY30E', f'=N{p["Free cash flow to firm (FCFF)"]}', 'fmt:#,##0;(#,##0)', 'Calc', 'I01', 'Consol!P200:S200', '', ''),
 ('Band', 'Latest 19.4x; average 23.9x; –2 SD 18.4x', f'=C{srow+n-1}', 'fmt:0.0', 'Model', 'I04', "'Valuation Band'!T (last row) / AF12:AJ12", '', ''),
]
claims(ws, rows, srow + n + 3, {}); SHEETS.append((12, ws.title, 'Valuation', len(rows)))

# =====================================================================================================
# S13 – valuation summary (Adani Ports vs JSW Infra)
ws = new(13, 'ValSummary', 'Valuation summary: Adani Ports vs JSW Infra', 'Valuation Summary', widths=(4, 28) + (10,) * 16)
NF = {'FY24': 'I', 'FY25': 'J', 'FY26': 'K', 'FY27E': 'L', 'FY28E': 'M'}      # JSW NewFinSumm FY24 = col 9 (I)
AF = {'FY24': 'W', 'FY25': 'X', 'FY26': 'Y', 'FY27E': 'Z', 'FY28E': 'AA'}    # APSEZ New FinSumm FY24 = col 23 (W)
Y5 = list(NF)
t = 5
ws.cell(t, 2, 'Inputs').font = font(True, NAVY)
inp = table(ws, t + 1, 2, ['Company', 'CMP, Rs', 'Shares, mn', 'FY26 net debt, Rs mn', 'Mcap, Rs bn', 'EV, Rs bn', 'TP, Rs', 'Basis'], [
 ('Adani Ports', [1837.9, ('L', 'APSEZ', "'New FinSumm'!AA76"), ('L', 'APSEZ', "'New FinSumm'!Y34"), f'=C{t+2}*D{t+2}/1000', f'=F{t+2}+E{t+2}/1000', ('L', 'APSEZ', "'Put it briefly'!G44"), '18x FY28E EV/EBITDA']),
 ('JSW Infra', [('L', 'JSW', 'Valuation!C2'), ('L', 'JSW', 'NewFinSumm!L75'), ('L', 'JSW', 'Consol!O233'), f'=C{t+3}*D{t+3}/1000', f'=F{t+3}+E{t+3}/1000', ('L', 'JSW', 'Valuation!H34'), '18x FY28E EV/EBITDA']),
], fmt=['#,##0.0', '#,##0.0', '#,##0', '#,##0', '#,##0', '#,##0', '@'])
ws.cell(t + 2, 3).font = font(col=BLUE); ws.cell(t + 2, 8).font = font(col=BLUE); ws.cell(t + 3, 3).font = font(col=BLUE); ws.cell(t + 3, 4).font = font(col=BLUE)
ws.cell(t + 4, 2, 'CMP: StockScans 15-Dec-26 (I07). APSEZ TP 2,180 = 18x FY28E EV/EBITDA per APSEZ model (I03). JSW shares 2,330 mn post Jun-26 QIP (W19 p.1).').font = font(i=True, col=GREY)
def metric_block(r0, title_, ja, aa, fmt_, jv=None):
    """ja/aa: NewFinSumm / New FinSumm row numbers; jv: JSW Valuation row override."""
    rows_ = [('Adani Ports', [('L', 'APSEZ', f"'New FinSumm'!{AF[y]}{aa}") for y in Y5] if aa else None),
             ('JSW Infra', [('L', 'JSW', f'Valuation!{JV[y]}{jv}') for y in Y5] if jv else [('L', 'JSW', f'NewFinSumm!{NF[y]}{ja}') for y in Y5])]
    return table(ws, r0, 2, [title_] + Y5, rows_, fmt=fmt_)
b = t + 7
pr = metric_block(b, 'Revenue, Rs mn', 5, 5, '#,##0'); b += 4
pe_ = metric_block(b, 'EBITDA, Rs mn', 7, 7, '#,##0'); b += 4
pp = metric_block(b, 'Adj PAT, Rs mn', 15, 15, '#,##0'); b += 4
pes = metric_block(b, 'EPS, Rs', 16, 16, '#,##0.0'); b += 4
# P/E and EV/EBITDA: Adani at CMP (formulas), JSW from valuation table
for title_, jvr in (('Implied P/E, x', 23), ('EV/EBITDA, x', 30)):
    pv = metric_block(b, title_, None, None, '0', jv=jvr)
    ra = pv['Adani Ports']
    for i, y in enumerate(Y5):
        col = CL(3 + i)
        ws.cell(ra, 3 + i, f'=$C${t+2}/{col}{pes["Adani Ports"]}' if title_.startswith('Implied') else f'=$G${t+2}*1000/{col}{pe_["Adani Ports"]}').number_format = '0'
        ws.cell(ra, 3 + i).border = BOX
    b += 4
pm = metric_block(b, 'EBITDA margin', 57, 58, '0%'); b += 4
pro = metric_block(b, 'RoE', 62, 63, '0%'); b += 4
pri = metric_block(b, 'RoIC (pre-tax)', 65, 66, '0%'); b += 4
ws.cell(b, 2, 'CAGR FY26–FY28E').font = font(True, NAVY)
for k, (nm, rp, re_) in enumerate((('Adani Ports', pp['Adani Ports'], pe_['Adani Ports']), ('JSW Infra', pp['JSW Infra'], pe_['JSW Infra']))):
    ws.cell(b + 1 + k, 2, nm); ws.cell(b + 1 + k, 3, f'=(G{rp}/E{rp})^(1/2)-1').number_format = '0%'; ws.cell(b + 1 + k, 4, f'=(G{re_}/E{re_})^(1/2)-1').number_format = '0%'
ws.cell(b, 3, 'PAT'); ws.cell(b, 4, 'EBITDA')
rows = [
 ('Check', 'JSW EPS vs P/E do not reconcile for FY26/FY27E (EPS 7.6/7.7 from NewFinSumm; P/E 44/45 from Valuation, which uses Consol EPS 7.25/7.02)', f'=C{t+3}/E{pes["JSW Infra"]}', 'fmt:0.0', 'Calc', 'I01', 'NewFinSumm!K16 vs Valuation!F22', '', 'OPEN – pick one EPS basis'),
 ('Check', 'APSEZ TP 2,180 ≈ (18 × FY28E EBITDA – FY26 net debt)/shares', f'=(18*G{pe_["Adani Ports"]}-E{t+2})/D{t+2}', 'fmt:#,##0', 'Calc', 'I03', '', '', ''),
]
claims(ws, rows, b + 5, {}); SHEETS.append((13, ws.title, 'Valuation summary', len(rows)))

# =====================================================================================================
# S14 / S15 – financial summary (statements and ratios)
FS_Y = ['FY22', 'FY23', 'FY24', 'FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
NFC = [CL(7 + i) for i in range(9)]       # NewFinSumm G..O
CNC = [CL(11 + i) for i in range(9)]      # Consol K..S
def fsrows(spec):
    out = []
    for lab, sh, rr, f_ in spec:
        if sh is None: out.append((lab, None)); continue
        cols = NFC if sh == 'NewFinSumm' else CNC
        out.append((lab, [('L', 'JSW', f'{sh}!{c}{rr}') for c in cols]))
    return out
ST = [('Income statement (Rs mn)', None, None, None), ('Revenue', 'NewFinSumm', 5, ''), ('EBITDA', 'NewFinSumm', 7, ''), ('Depreciation', 'NewFinSumm', 8, ''), ('EBIT', 'NewFinSumm', 9, ''),
      ('Other Income', 'NewFinSumm', 10, ''), ('Interest expense', 'NewFinSumm', 11, ''), ('Exceptional items', 'NewFinSumm', 12, ''), ('PBT', 'NewFinSumm', 13, ''),
      ('Reported PAT (after minority interest)', 'NewFinSumm', 14, ''), ('Adj PAT', 'NewFinSumm', 15, ''), ('EPS (Rs.)', 'NewFinSumm', 16, ''),
      ('Balance sheet (Rs mn)', None, None, None), ('Net Worth', 'NewFinSumm', 18, ''), ('Total debt', 'NewFinSumm', 19, ''), ('Other liabilities and provisions', 'NewFinSumm', 20, ''),
      ('Total Networth and liabilities', 'NewFinSumm', 21, ''), ('Gross Fixed assets', 'NewFinSumm', 22, ''), ('Net fixed assets', 'NewFinSumm', 23, ''), ('Capital work-in-progress', 'NewFinSumm', 24, ''),
      ('Investments', 'NewFinSumm', 26, ''), ('Cash and bank balances', 'NewFinSumm', 27, ''), ('Loans & advances and other assets', 'NewFinSumm', 28, ''), ('Net working capital', 'NewFinSumm', 29, ''),
      ('Total assets', 'NewFinSumm', 30, ''), ('Capital Employed', 'NewFinSumm', 31, ''), ('Invested Capital (CE - cash - CWIP)', 'NewFinSumm', 32, ''), ('Net debt', 'Consol', 233, ''),
      ('Cash flow (Rs mn)', None, None, None), ('Cash flows from Operations (Pre-tax)', 'NewFinSumm', 35, ''), ('Cash flows from Operations (post-tax)', 'NewFinSumm', 36, ''), ('Capex', 'NewFinSumm', 37, ''),
      ('Free cashflows', 'NewFinSumm', 38, ''), ('Free cashflows (post interest costs)', 'NewFinSumm', 39, ''), ('Cash flows from Investing', 'NewFinSumm', 40, ''), ('Cash flows from Financing', 'NewFinSumm', 41, ''),
      ('Total cash & liquid investments', 'NewFinSumm', 42, '')]
RT = [('Growth (%)', None, None, None), ('Revenue growth', 'NewFinSumm', 52, ''), ('EBITDA growth', 'NewFinSumm', 53, ''), ('Adj PAT growth', 'NewFinSumm', 54, ''),
      ('Margins (%)', None, None, None), ('EBITDA margin', 'NewFinSumm', 57, ''), ('Adj PAT margin', 'NewFinSumm', 58, ''),
      ('Performance', None, None, None), ('Pre-tax OCF/EBITDA', 'NewFinSumm', 60, ''), ('OCF/IC', 'NewFinSumm', 61, ''), ('RoE', 'NewFinSumm', 62, ''), ('RoCE', 'NewFinSumm', 63, ''),
      ('RoCE (pre-tax)', 'NewFinSumm', 64, ''), ('Fixed asset turnover (x)', 'NewFinSumm', 66, ''), ('Total asset turnover (x)', 'NewFinSumm', 67, ''),
      ('Financial stability', None, None, None), ('Net debt to equity (x)', 'Consol', 230, ''), ('Net debt to EBITDA (x)', 'Consol', 231, ''), ('Interest cover (x)', 'NewFinSumm', 71, ''),
      ('Cash conversion days', 'Consol', 216, ''), ('Total working capital days', 'Consol', 211, ''),
      ('Valuation', None, None, None), ('Fully diluted shares (mn)', 'NewFinSumm', 75, ''), ('P/E (x)', 'NewFinSumm', 77, ''), ('EV (Rs mn, ex-CWIP)', 'NewFinSumm', 79, ''),
      ('EV/EBITDA (x)', 'NewFinSumm', 80, ''), ('EV/OCF (x)', 'NewFinSumm', 81, ''), ('FCF yield', 'NewFinSumm', 82, ''), ('Price to BV (x)', 'NewFinSumm', 83, ''),
      ('Dividend pay-out', 'NewFinSumm', 85, ''), ('Dividend yield', 'NewFinSumm', 86, '')]
for no, short, ttl, spec in ((14, 'FinStatements', 'Consolidated financial summary – statements', ST), (15, 'FinRatios', 'Consolidated financial summary – ratios', RT)):
    ws = new(no, short, ttl, 'Imported from 2QFY27 Outlook Review format; values from latest model', widths=(4, 40) + (11,) * 9)
    p = table(ws, 5, 2, ['Rs mn unless stated'] + FS_Y, fsrows(spec), fmt='#,##0;(#,##0);-')
    pct = ('growth', 'margin', 'RoE', 'RoCE', 'OCF', 'yield', 'pay-out')
    for lab, rr in p.items():
        if any(k in lab for k in pct) and '(x)' not in lab:
            for j in range(9): ws.cell(rr, 3 + j).number_format = '0.0%'
        elif '(x)' in lab or lab.startswith('EPS'):
            for j in range(9): ws.cell(rr, 3 + j).number_format = '0.0'
    if no == 15:
        r_ = 5 + len(spec) + 2
        ws.cell(r_, 2, 'Market cap at CMP (Rs mn) = 2,330 × 318.3 (FY26 onward)'); ws.cell(r_, 7, '=2330*318.3').number_format = '#,##0'
    rows = [('Table', 'All figures linked row by row (see Link_Map)', 'see table', '', 'Model', 'I01', 'NewFinSumm / Consol rows as listed', '', 'Net debt, ND/E, ND/EBITDA, cash-conversion and WC days from Consol (analyst instruction)')]
    claims(ws, rows, 5 + len(spec) + 5, {}); SHEETS.append((no, ws.title, ttl, len(rows)))

# =====================================================================================================
# Sources sheet
ws = wb.create_sheet('Sources', 0); ws.sheet_view.showGridLines = False
ws['A1'] = 'Source register'; ws['A1'].font = font(True, NAVY, 14)
ws['A2'] = 'Local files sit in the evidence pack (folder ramayapatnam_docs/raw, next to this workbook’s deck folder). Web articles were saved as PDFs so page numbers are stable.'; ws['A2'].font = font(i=True, col=GREY)
hdr = ['ID', 'Document', 'Publisher / author', 'Date', 'Type', 'Local copy', 'Web link']
for j, h in enumerate(hdr, 1):
    c = ws.cell(4, j, h); c.font = font(True, 'FFFFFF'); c.fill = HDR; c.border = BOX; c.alignment = CEN
for i, s in enumerate(SRC, 5):
    for j, v in enumerate(s, 1):
        c = ws.cell(i, j, v); c.font = font(); c.alignment = WR; c.border = BOX
    if s[5].startswith('ramayapatnam_docs'): ws.cell(i, 6).hyperlink = '../../' + s[5]; ws.cell(i, 6).font = font(col='0563C1', u=True)
    if s[6]: ws.cell(i, 7).hyperlink = s[6]; ws.cell(i, 7).font = font(col='0563C1', u=True)
    if s[0].startswith('I06') or s[0].startswith('I09'): ws.cell(i, 2).fill = MGMT
setw(ws, (7, 60, 26, 13, 20, 60, 60))

# Link map
ws = wb.create_sheet('Link_Map'); ws.sheet_view.showGridLines = False
ws['A1'] = 'Link map – every model-derived value in this workbook (currently pasted as values, blue font)'; ws['A1'].font = font(True, NAVY, 14)
ws['A2'] = 'Model formula is written without the workbook name; prefix each reference with the model file shown in column E.'; ws['A2'].font = font(i=True, col=GREY)
hdr = ['#', 'Backup sheet', 'Backup cell', 'Value now', 'Model file', 'Model reference (formula)', 'Description']
for j, h in enumerate(hdr, 1):
    c = ws.cell(4, j, h); c.font = font(True, 'FFFFFF'); c.fill = HDR; c.border = BOX; c.alignment = CEN
for i, (sh, cell, v, k, ref_, desc) in enumerate(LINKS, 1):
    row_ = [i, sh, cell, v, MNAME[k], ref_, desc]
    for j, x in enumerate(row_, 1):
        c = ws.cell(4 + i, j, x); c.font = font(); c.border = BOX
    ws.cell(4 + i, 2).hyperlink = f"#'{sh}'!{cell}"; ws.cell(4 + i, 2).font = font(col='0563C1', u=True)
    if isinstance(v, dt.datetime): ws.cell(4 + i, 4).number_format = 'dd-mmm-yy'
    elif isinstance(v, float): ws.cell(4 + i, 4).number_format = '#,##0.0000'
setw(ws, (6, 18, 11, 14, 26, 52, 60)); ws.freeze_panes = 'A5'; ws.auto_filter.ref = f'A4:G{4 + len(LINKS)}'

# Open issues
ws = wb.create_sheet('Open_Issues'); ws.sheet_view.showGridLines = False
ws['A1'] = 'Open issues for the analyst'; ws['A1'].font = font(True, NAVY, 14)
OI = [('Rs 40 bn balancing item in Consol!P80 / P111 (FY27E)', 'Lifts FY27E cash, lowers net debt; ~Rs 17/share of TP; FY29E ND/EBITDA 2.5x vs ~3.2x without it', 'S02, S12'),
      ('JSW EPS vs P/E basis', 'NewFinSumm EPS (7.6/7.7) vs Valuation P/E built on Consol EPS (7.25/7.02) for FY26/FY27E', 'S13'),
      ('Management-only claims', '10–20 bps cheaper debt; ~Rs 40 bn spent; 1–1.5 months storage; 10–11 MTPA via Krishnapatnam; ≤2.5x cap; Phase II Rs 25 bn', 'S03, S05'),
      ('Krishnapatnam rail / draft', '26 km double line and 18.5 m draft from a port technical paper only; Wikipedia says 19 km', 'S06'),
      ('“12% in return for land”', 'Our framing; public sources: land leased at Rs 1/acre/yr and 12% non-dilutable stake', 'S02, S04'),
      ('High Court cases', 'Award GO makes execution subject to two pending High Court cases (W01); land award quashed 9-Dec-26 (D07)', 'S02 risks'),
      ('Keni royalty Rs 17/t', 'Only source is a competitor note (I09) – replace with a public KMB / company source', 'S10'),
      ('Phase II interest', 'Ramayapatnam!S254:U254 interest is zero while Phase II debt is drawn (FY31–32E)', 'Model')]
for j, h in enumerate(['Issue', 'Detail', 'Slides'], 1):
    c = ws.cell(3, j, h); c.font = font(True, 'FFFFFF'); c.fill = HDR; c.border = BOX
for i, rr in enumerate(OI, 4):
    for j, v in enumerate(rr, 1): c = ws.cell(i, j, v); c.font = font(); c.alignment = WR; c.border = BOX
setw(ws, (40, 90, 14))

# Index / cover (first sheet)
ws = wb.create_sheet('Index', 0); ws.sheet_view.showGridLines = False
ws['A1'] = 'JSW Infrastructure – Company Update (15-Dec-2026): Ramayapatnam – backup workbook'; ws['A1'].font = font(True, NAVY, 14)
ws['A2'] = 'One sheet per slide (slides 2–15). Each claim carries its value, basis, source ID (see Sources) and page / line / model cell.'; ws['A2'].font = font(i=True)
ws['A4'] = 'Legend'; ws['A4'].font = font(True, NAVY, 11)
LEG = [('Public', PUB, 'Public document – see Sources for the file and page'), ('Model', LIGHT, 'From an Avendus Spark model – blue numbers, to be linked (Link_Map)'),
       ('Calc', CALC, 'Formula in this workbook built from linked values'), ('Mgmt', MGMT, 'Management meeting (internal; shown on slides as our estimate, never cited)'),
       ('Internal', CALC, 'Internal / competitor source – do not cite on slides')]
for i, (k, f_, d) in enumerate(LEG, 5):
    ws.cell(i, 1, k).fill = f_; ws.cell(i, 1).font = font(True); ws.cell(i, 2, d).font = font()
ws.cell(10, 1, 'Font colours: blue = pasted model value (to link) or hard input; black = formula / text.').font = font(i=True, col=GREY)
for j, h in enumerate(['Slide', 'Sheet', 'Content', 'Claims'], 1):
    c = ws.cell(12, j, h); c.font = font(True, 'FFFFFF'); c.fill = HDR; c.border = BOX
for i, (no, sh, ttl, n) in enumerate(sorted(SHEETS), 13):
    ws.cell(i, 1, no); ws.cell(i, 2, sh).hyperlink = f"#'{sh}'!A1"; ws.cell(i, 2).font = font(col='0563C1', u=True); ws.cell(i, 3, ttl); ws.cell(i, 4, n)
    for j in (1, 3, 4): ws.cell(i, j).font = font()
r_ = 13 + len(SHEETS) + 1
for nm in ('Sources', 'Link_Map', 'Open_Issues'):
    ws.cell(r_, 2, nm).hyperlink = f"#'{nm}'!A1"; ws.cell(r_, 2).font = font(col='0563C1', u=True); r_ += 1
ws.cell(r_ + 1, 1, f'Model-linked cells: {len(LINKS)}').font = font(True)
setw(ws, (10, 24, 60, 10))
order = ['Index', 'Sources'] + sorted([n for n in wb.sheetnames if n.startswith('S') and n[1:3].isdigit()]) + ['Link_Map', 'Open_Issues']
wb._sheets = [wb[n] for n in order]; wb.active = 0
wb.save(OUT); print('saved', OUT, 'links', len(LINKS))
