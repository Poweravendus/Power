"""Cover (pos 1) and first page (pos 2) from the Ports Sector Update, rewritten for this company update; TP in all headers."""
import sys, copy
from pptx import Presentation
from pptx.util import Emu
prs = Presentation(sys.argv[1])
DATE = '15 December 2026'
TITLE = 'Ramayapatnam: Paying Up for Time'
def set_runs(par, text, keep=0):
    """put text in run[keep], drop other runs"""
    rs = par.runs; rs[keep].text = text
    for i, r in enumerate(rs):
        if i != keep: r._r.getparent().remove(r._r)
def set_shape(sh, text):
    tf = sh.text_frame; set_runs(tf.paragraphs[0], text)
    for p in tf.paragraphs[1:]: p._p.getparent().remove(p._p)
def analyst2(sh):
    """replace Ketan Jain block with Dheeraj Kripalani in any text frame"""
    for p in sh.text_frame.paragraphs:
        full = ''.join(r.text for r in p.runs)
        if 'ketan' in full.lower():
            set_runs(p, full.replace('Ketan Jain', 'Dheeraj Kripalani').replace('ketan.j@avendusspark.com', 'dheeraj.kripalani@avendusspark.com'))
# ---------- cover
cov = prs.slides[0]
def walk0(shapes):
    for sh in shapes:
        if sh.shape_type == 6: yield from walk0(sh.shapes)
        else: yield sh
for sh in list(walk0(cov.shapes)):
    if not sh.has_text_frame: continue
    t = sh.text_frame.text
    if sh.name == 'REPORT_CODE':
        set_shape(sh, DATE)
        from pptx.enum.text import PP_ALIGN
        sh.text_frame.paragraphs[0].alignment = PP_ALIGN.LEFT; sh.text_frame.word_wrap = True
        sn = [x for x in cov.shapes if x.name == 'SECTOR_NAME'][0]; sh.left = sn.left; sh.width = Emu(1600200)
    elif sh.name == 'Title 2': set_shape(sh, 'JSW INFRASTRUCTURE | COMPANY UPDATE')
    elif sh.name == 'Subtitle 8': set_shape(sh, TITLE)
    elif 'ketan' in t.lower(): analyst2(sh)
    elif t.strip() == 'RESEARCH ANALYST': set_runs(sh.text_frame.paragraphs[0], 'RESEARCH ANALYSTS')
# ---------- first page
fp = prs.slides[1]
P1 = ("JSW Infra has won the 30-year (extendable by 20 years) concession to operate Ramayapatnam port in Andhra Pradesh, "
      "a state-built deep-water port with 34 MTPA of Phase-I capacity, scalable to 138.5 MTPA. It pays a Rs. 15bn upfront premium "
      "and a 10.08% revenue share (~1.8x the next-highest bid), while APMB keeps a 12% non-dilutable stake in return for the land. "
      "With ~80% of the state's marine works already built, we expect operations from Mar-29E, ~3 years ahead of Keni (Dec-31E)")
P2 = ("We maintain ADD on JSW Infrastructure with a target price of Rs. 360/share, valuing the company at 18x FY28E EV/EBITDA "
      "(~13% upside from CMP). Ramayapatnam adds 34 MTPA (+9%) to FY30E capacity and ~Rs. 5.1bn (+7%) to FY30E EBITDA; FY29E estimates "
      "are unchanged as the port starts in Mar-29E. The asset is strategically sound: ~50% of Phase-I volumes come from JSW Group "
      "cargo (Vijayanagar coal now routed through Krishnapatnam), the state has pre-built the breakwaters, channel and land, and "
      "Phase-II can be added at low cost. But it comes at a price: Phase-I needs ~44% more capital per tonne than Keni and earns "
      "~5% post-tax ROCE vs ~13%, and only ~36% of its EV reaches JSW shareholders (vs ~74% at Keni) after the revenue share, the "
      "premium and APMB's stake. In our view JSW is paying up for time and capacity, not returns. With ~Rs. 283bn of capex over "
      "FY27–30E, FCFF stays negative until FY30E and net debt/EBITDA peaks at ~2.5x in FY29E")
P3 = ("Against Krishnapatnam (Adani), ~90 km south and serving the same hinterland, Ramayapatnam starts at a disadvantage: "
      "it pays a 10.08% revenue share vs ~2.7%, and Phase-I takes 80,000 DWT vessels vs capesize. We therefore expect it to win cargo "
      "mainly through captive volumes and as Krishnapatnam runs near full (~92% utilisation in FY30E), rather than on price. "
      "On valuation, the stock trades at 19.4x 12M forward EV/EBITDA, below its 23.9x average since Jan-24; our 18x multiple is "
      "close to the –2 SD level")
DR = ('Downside risks to our thesis: ', "Delays in the state's completion of the marine works and the Tettu rail link, "
      "Krishnapatnam's exclusivity claim and price competition from Adani, slower ramp-up of third-party cargo, higher-than-modelled "
      "Phase-II capex, further slippage at Keni and leverage above the 2.5x comfort level")
POS = ('Positives: ', "The market is weighing the costs and missing the benefits. APMB contributes land in lieu of cash: ~2,550 acres at "
       "Rs. 1/acre (850 acres for Phase-I, the rest released as the port expands), which is hard to assemble in bulk today. The breakwater, "
       "channel and common facilities built in Phase-I serve the whole 138.5 MTPA masterplan, so each later +30–34 MTPA phase should need "
       "only ~Rs. 25bn or less. Anchor cargo is in hand: the 10–11 MTPA of Vijayanagar coking coal now moving through Krishnapatnam, plus "
       "~5 MTPA more from the plant's expansion in 2–2.5 years, which could lift the group share above 50% in Phase-II. The state as a "
       "shareholder should mean faster approvals and 10–20 bps cheaper debt, and Ramayapatnam replaces Keni capex in the near term, "
       "keeping net debt/EBITDA within 2.5x")
UR = ('Upside risks to our thesis: ', "Cargo handling before formal COD, a faster shift of JSW Group volumes, marine-services income "
      "from BPCL's proposed refinery and an earlier Phase-II expansion")
def walk(shapes):
    for sh in shapes:
        if sh.shape_type == 6: yield from walk(sh.shapes)
        else: yield sh
for sh in list(walk(fp.shapes)):
    nm = sh.name
    if nm == 'COMPANY_NAME': set_shape(sh, 'JSW Infrastructure')
    elif nm == 'Report Title': set_shape(sh, TITLE)
    elif nm == 'REPORT_CODE': set_shape(sh, 'Company UPDATE')
    elif nm == 'Report Date': set_shape(sh, DATE)
    elif nm == 'TextBox 1' and sh.has_text_frame and 'Cont' in sh.text_frame.text: sh._element.getparent().remove(sh._element)
    elif sh.has_text_frame and 'ketan' in sh.text_frame.text.lower(): analyst2(sh)
    elif nm == 'Content Placeholder 76':
        ps = sh.text_frame.paragraphs
        set_runs(ps[0], P1); set_runs(ps[1], P2)
        for p, (b, t) in ((ps[3], DR), (ps[4], UR)):
            rs = p.runs; rs[0].text = b; rs[1].text = t
            for r in rs[2:]: r._r.getparent().remove(r._r)
        new = copy.deepcopy(ps[1]._p); ps[1]._p.addnext(new)
        ps = sh.text_frame.paragraphs; set_runs(ps[2], P3)
        ps[3]._p.getparent().remove(ps[3]._p)
        ps = sh.text_frame.paragraphs
        dr = [q for q in ps if q.text.startswith('Downside')][0]
        newp = copy.deepcopy(dr._p); ps[1]._p.addnext(newp)
        ps = sh.text_frame.paragraphs; rs = ps[2].runs; rs[0].text = POS[0]; rs[1].text = POS[1]
for sh in fp.shapes:
    if not sh.has_table: continue
    tbl = sh.table; trs = tbl._tbl.findall('{http://schemas.openxmlformats.org/drawingml/2006/main}tr')
    if sh.name == 'Table 6':
        keep = [0, 2]  # header + JSW INFRA
        vals = ['JSW INFRA', '318', '360', 'ADD']
    else:  # StockPerformanceTable: title, header, NIFTY, ADANI, JSW, GPPL
        keep = [0, 1, 2, 4]
        vals = None
    removed = 0
    for i, tr in enumerate(trs):
        if i not in keep: removed += int(tr.get('h')); tr.getparent().remove(tr)
    sh.height = Emu(sh.height - removed)
    if sh.name == 'Table 6':
        for c, v in zip(tbl.rows[1].cells, vals): set_runs(c.text_frame.paragraphs[0], v)
    else:
        rows = {'NIFTY': ['NIFTY', '3.0', '8.6', '-0.5'], 'JSW INFRA': ['JSW INFRA', '-6.2', '8.1', '16.6']}
        for r in list(tbl.rows)[2:]:
            lab = r.cells[0].text.strip()
            for c, v in zip(r.cells, rows[lab]): set_runs(c.text_frame.paragraphs[0], v)
# widen the second analyst's boxes leftwards (longer email) and pull the performance table up
for sh in walk(fp.shapes):
    if sh.name.startswith('PRIMARY_ANALYST') and sh.has_text_frame and ('Dheeraj' in sh.text_frame.text or 'dheeraj' in sh.text_frame.text or sh.text_frame.text.strip() == '+91 44 4344 0036'):
        sh.left = Emu(sh.left - 457200); sh.width = Emu(sh.width + 457200)
t6 = [x for x in fp.shapes if x.name == 'Table 6'][0]
spt = [x for x in fp.shapes if x.name == 'StockPerformanceTable'][0]
spt.top = Emu(t6.top + t6.height + 228600)
# ---------- TP in every header
for s in prs.slides:
    for sh in s.shapes:
        if not sh.has_text_frame: continue
        for p in sh.text_frame.paragraphs:
            for r in p.runs:
                if 'TP: Rs. xx' in r.text: r.text = r.text.replace('TP: Rs. xx', 'TP: Rs. 360')
                if 'Outlook Review 2QFY27' in r.text: r.text = 'JSW Infrastructure | Company Update| Rating: ADD | TP: Rs. 360'
prs.save(sys.argv[1]); print('frontpage ok')
