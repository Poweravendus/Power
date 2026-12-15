"""Slide 2: 2x2 'story of the port' – builds the sweat-equity quadrant (bottom-left); other quadrants are empty frames."""
import sys
from lxml import etree
from xml.sax.saxutils import escape

D = sys.argv[1]
NSP = 'http://schemas.openxmlformats.org/presentationml/2006/main'
NSA = 'http://schemas.openxmlformats.org/drawingml/2006/main'
NS = {'p': NSP, 'a': NSA}
EMU = 914400
E = lambda v: int(round(v * EMU))
path = f'{D}/ppt/slides/slide2.xml'
t = etree.parse(path)
tree = t.find('.//p:spTree', NS)
nid = [5000]
def newid():
    nid[0] += 1
    return nid[0]
def add(xml):
    tree.append(etree.fromstring(xml))

HDR = f'xmlns:p="{NSP}" xmlns:a="{NSA}"'
RED, GREY_D, GREY_L = 'CD191A', '595959', 'D9D9D9'

def fill(c):
    if c is None:
        return '<a:noFill/>'
    if c == 'tint':
        return '<a:solidFill><a:schemeClr val="accent6"><a:lumMod val="20000"/><a:lumOff val="80000"/></a:schemeClr></a:solidFill>'
    if c.startswith('#'):
        return f'<a:solidFill><a:srgbClr val="{c[1:]}"/></a:solidFill>'
    return f'<a:solidFill><a:schemeClr val="{c}"/></a:solidFill>'

def rpr(sz, b=False, col='#000000', i=False):
    return (f'<a:rPr lang="en-US" sz="{sz}"{" b=\"1\"" if b else ""}{" i=\"1\"" if i else ""} dirty="0">{fill(col)}'
            f'<a:latin typeface="Calibri"/></a:rPr>')

def para(runs, algn='l', bullet=False, sb=0):
    ppr = f'<a:pPr algn="{algn}"'
    if bullet:
        ppr += (' marL="114300" indent="-114300">'
                + (f'<a:spcBef><a:spcPts val="{sb}"/></a:spcBef>' if sb else '')
                + '<a:buClr><a:schemeClr val="tx1"/></a:buClr><a:buFont typeface="Wingdings" pitchFamily="2" charset="2"/><a:buChar char="&#167;"/></a:pPr>')
    else:
        ppr += '>' + (f'<a:spcBef><a:spcPts val="{sb}"/></a:spcBef>' if sb else '') + '<a:buNone/></a:pPr>'
    return '<a:p>' + ppr + ''.join(f'<a:r>{rpr(*r[1:])}<a:t>{escape(r[0])}</a:t></a:r>' for r in runs) + '</a:p>'

def shape(name, x, y, w, h, paras='', fc=None, ln=None, geom='rect', anchor='ctr', ins=(45720, 18288), lw=9525, dash=False, adj=None):
    lnx = '<a:ln><a:noFill/></a:ln>' if ln is None else (f'<a:ln w="{lw}">{fill(ln)}' + ('<a:prstDash val="dash"/>' if dash else '') + '</a:ln>')
    av = f'<a:gd name="adj" fmla="val {adj}"/>' if adj is not None else ''
    body = paras or '<a:p><a:endParaRPr lang="en-US" sz="800"/></a:p>'
    add(f'''<p:sp {HDR}><p:nvSpPr><p:cNvPr id="{newid()}" name="{name}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
<p:spPr><a:xfrm><a:off x="{E(x)}" y="{E(y)}"/><a:ext cx="{E(w)}" cy="{E(h)}"/></a:xfrm><a:prstGeom prst="{geom}"><a:avLst>{av}</a:avLst></a:prstGeom>{fill(fc)}{lnx}</p:spPr>
<p:txBody><a:bodyPr wrap="square" lIns="{ins[0]}" tIns="{ins[1]}" rIns="{ins[0]}" bIns="{ins[1]}" rtlCol="0" anchor="{anchor}"><a:noAutofit/></a:bodyPr><a:lstStyle/>{body}</p:txBody></p:sp>''')

def arrow(x1, y1, x2, y2, col=GREY_D):
    fh = ' flipH="1"' if x2 < x1 else ''
    add(f'''<p:cxnSp {HDR}><p:nvCxnSpPr><p:cNvPr id="{newid()}" name="Arrow"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr>
<p:spPr><a:xfrm{fh}><a:off x="{E(min(x1,x2))}" y="{E(y1)}"/><a:ext cx="{E(abs(x2-x1))}" cy="{E(y2-y1)}"/></a:xfrm><a:prstGeom prst="straightConnector1"><a:avLst/></a:prstGeom>
<a:ln w="12700">{fill('#' + col)}<a:tailEnd type="triangle" w="med" len="med"/></a:ln></p:spPr></p:cxnSp>''')

# ---------------- 2x2 frames (NEIT geometry) ----------------
Q = {'TL': (0.17, 1.36, 6.25, 2.72), 'TR': (6.58, 1.36, 6.25, 2.72),
     'BL': (0.17, 4.25, 6.25, 2.94), 'BR': (6.58, 4.25, 6.25, 2.94)}
HEAD = {
    'TL': 'Always a landlord port: the state built the marine works, then tendered the whole port',
    'TR': 'Only revenue share was bid: JSW’s 10.08% was 1.8x the next bid, backed by captive cargo',
    'BL': '12% sweat equity buys a land-ready, ~80%-built port and COD ~3 years ahead of Keni',
    'BR': 'Costlier per tonne than Keni, but ~3 years earlier; Phase II brings cost to parity',
}
DONE = ('BL', 'TR', 'TL', 'BR')
for k, (x, y, w, h) in Q.items():
    shape(f'Quadrant {k}', x, y, w, h, fc='#FFFFFF', ln='accent1')
    shape(f'Quadrant Header {k}', x, y, w, 0.39, para([(HEAD[k], 1100 if k in DONE else 1000, True, '#FFFFFF', k not in DONE)]),
          fc='accent1' if k in DONE else '#A6A6A6', ins=(72000, 18000))

# ---------------- BL: sweat-equity quadrant ----------------
X0, Y0 = 0.17, 4.25
# sub-title (chart title style)
shape('BL subtitle', 0.25, 4.7, 3.4, 0.19, para([('Who brings what to the Ramayapatnam port company', 900, True, 'accent1')], 'ctr'), ins=(0, 0))

BW, BX1, BX2 = 1.55, 0.3, 2.05
# contribution boxes
shape('APMB brings', BX1, 4.95, BW, 0.66,
      para([('APMB brings', 800, True, '#000000')], 'ctr') +
      para([('~2,550 acres leased at Rs 1/acre', 750)], 'ctr') +
      para([('(850 Ph-I + ~1,700 expansion)', 700, False, '#404040', True)], 'ctr') +
      para([('Approvals in place; no cash', 750)], 'ctr'),
      fc='#' + GREY_L, geom='roundRect', adj=8000, ins=(27432, 9144))
shape('JSW brings', BX2, 4.95, BW, 0.66,
      para([('JSW brings', 800, True, '#FFFFFF')], 'ctr') +
      para([('Rs 75 bn Phase-I outlay', 750, False, '#FFFFFF')], 'ctr') +
      para([('All future expansion capex', 750, False, '#FFFFFF')], 'ctr') +
      para([('Operations and cargo', 750, False, '#FFFFFF')], 'ctr'),
      fc='accent1', geom='roundRect', adj=8000, ins=(27432, 9144))
# arrows to stakes
arrow(BX1 + BW / 2, 5.61, BX1 + BW / 2, 5.74)
arrow(BX2 + BW / 2, 5.61, BX2 + BW / 2, 5.74)
# stake pills
shape('APMB stake', BX1 + 0.3, 5.74, BW - 0.6, 0.3, para([('12%', 1200, True, '#FFFFFF')], 'ctr'), fc='#' + RED, geom='roundRect', adj=30000, ins=(0, 0))
shape('JSW stake', BX2 + 0.3, 5.74, BW - 0.6, 0.3, para([('88%', 1200, True, '#FFFFFF')], 'ctr'), fc='accent1', geom='roundRect', adj=30000, ins=(0, 0))
# SPV bar
arrow(BX1 + BW / 2, 6.04, BX1 + BW / 2, 6.13)
arrow(BX2 + BW / 2, 6.04, BX2 + BW / 2, 6.13)
shape('SPV', BX1, 6.13, BX2 + BW - BX1, 0.22,
      para([('Ramayapatnam port company: ', 800, True, 'accent1'), ('APMB holds 12% through all phases', 800, False, 'accent1')], 'ctr'),
      fc='tint', ln='accent1', ins=(0, 0))

# time-to-COD strip
shape('COD title', BX1, 6.45, 3.3, 0.17, para([('LoA to commissioning (months)', 800, True, 'accent1')], 'l'), ins=(0, 0))
LBL_W, BAR_X, BAR_MAX = 0.82, BX1 + 0.85, 2.42  # Ramayapatnam LoA Dec-26 -> COD Mar-29E = 27m; Keni LoA Nov-23 -> COD Dec-31E = 97m
for i, (name, months, col, txt, out) in enumerate([
        ('Ramayapatnam', 27, RED, '27', 'Dec-26 to Mar-29E'),
        ('Keni', 97, '7F7F7F', '97 months: LoA Nov-23 to COD Dec-31E', '')]):
    yy = 6.67 + i * 0.22
    shape(f'COD lbl {name}', BX1, yy, LBL_W, 0.17, para([(name, 800, i == 0, '#000000')], 'r'), ins=(0, 0))
    w = BAR_MAX * months / 97
    shape(f'COD bar {name}', BAR_X, yy + 0.005, w, 0.16, para([(txt, 800, True, '#FFFFFF')], 'ctr'), fc='#' + col, ins=(0, 0))
    if out:
        shape(f'COD tag {name}', BAR_X + w + 0.05, yy, 1.6, 0.17, para([('months: LoA ' + out, 800, True, '#' + col)], 'l'), ins=(0, 0))

# commentary box
CX, CY, CW, CH = 3.68, 4.72, 2.66, 2.4
bul = lambda lead, body: para([(lead + ' ', 900, True), (body, 900)], bullet=True, sb=300)
shape('BL commentary', CX, CY, CW, CH,
      para([('Why paying 12% makes sense', 1000, True, 'accent1')]) +
      bul('Land without the risk:', '~2,550 acres pre-acquired with clearances in place; Keni still awaits environmental clearance') +
      bul('Earnings ~3 years earlier:', '~80% of the state’s works done (Jul-26); JSW’s scope is mainly equipment') +
      bul('Aligned partner:', 'the state’s stake supports approvals and road/rail delivery') +
      bul('Modest cost at Phase I:', '12% of FY32E EBITDA is ~Rs 0.8 bn; no PAT leakage until the port turns profitable (~FY32E)') +
      bul('Watch:', 'non-dilutable: APMB keeps 12% through all phases with no new capital'),
      fc='tint', anchor='t', ins=(45720, 45720))



# ---------------- TL: timeline quadrant ----------------
EV = [  # (date, text, jsw?)
    ('2014', 'AP Reorganisation Act: Centre to build a major port in AP', False),
    ('Oct-17', 'RITES study finds Ramayapatnam viable', False),
    ('Jun-20', 'State approves DPR: landlord model via RPDCL; Ph-I Rs 37 bn', False),
    ('Jul-21', 'EPC to Navayuga–Aurobindo JV (Rs 26 bn); works start Jun-22', False),
    ('Mar-23', 'Previous govt nominates 2 captive berths to JSW; not implemented', True),
    ('Feb–Jun-24', 'Cost revised to Rs 49 bn; new govt takes office (~50% built)', False),
    ('Oct-24', 'APMB invites expressions of interest from port operators', False),
    ('Jul-26', 'RFP issued: whole port on DBFOT, bid on revenue share', False),
    ('Dec-26', 'LoA to JSW (8-Dec); 2023 berth nomination cancelled', True),
    ('FY29E', 'Target start of operations', True),
]
TX0, TST, TBW = 0.8, 0.58, 1.08
AX_Y, AX_H = 2.84, 0.2
xs = [TX0 + i * TST for i in range(len(EV))]
BANDS = [(0, 1, 'Concept', '#A6A6A6'), (2, 5, 'State builds (landlord model)', 'accent1'),
         (6, 7, 'Operator tender', '#7F7F7F'), (8, 9, 'JSW', '#' + RED)]
for a, b, name, col in BANDS:
    x1, x2 = xs[a] - TST / 2 + 0.01, xs[b] + TST / 2 - 0.01
    shape(f'TL band {name}', x1, AX_Y, x2 - x1, AX_H, para([(name, 750, True, '#FFFFFF')], 'ctr'), fc=col, ins=(0, 0))
def vline(x, y1, y2, col):
    add(f'''<p:cxnSp {HDR}><p:nvCxnSpPr><p:cNvPr id="{newid()}" name="TL tick"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr>
<p:spPr><a:xfrm><a:off x="{E(x)}" y="{E(y1)}"/><a:ext cx="0" cy="{E(y2 - y1)}"/></a:xfrm><a:prstGeom prst="line"><a:avLst/></a:prstGeom>
<a:ln w="9525">{fill(col)}<a:prstDash val="sysDash"/></a:ln></p:spPr></p:cxnSp>''')
for i, (d, txt, jsw) in enumerate(EV):
    x = xs[i]; up = i % 2 == 0
    dc = '#' + RED if jsw else 'accent1'
    body = para([(d, 850, True, dc)], 'ctr') + para([(txt, 750, False, '#000000')], 'ctr')
    if up:
        by, bh = 1.86, 0.74
        shape(f'TL ev {i}', x - TBW / 2, by, TBW, bh, body, anchor='b', ins=(9144, 0))
        vline(x, by + bh + 0.02, AX_Y, '#' + GREY_D)
    else:
        by, bh = AX_Y + AX_H + 0.24, 0.76
        vline(x, AX_Y + AX_H, by - 0.02, '#' + GREY_D)
        shape(f'TL ev {i}', x - TBW / 2, by, TBW, bh, body, anchor='t', ins=(9144, 0))

# ---------------- TR: bidding quadrant ----------------
shape('TR subtitle', 6.64, 1.8, 3.3, 0.19, para([('Revenue share bid to APMB (% of gross revenue)', 900, True, 'accent1')], 'ctr'), ins=(0, 0))
# chart is added by build/charts.py at (6.64, 2.0, 3.3, 1.5)
shape('TR gap tag', 8.05, 2.12, 1.05, 0.22, para([('1.8x / +4.6 pp', 900, True, '#FFFFFF')], 'ctr'), fc='#' + RED, geom='roundRect', adj=30000, ins=(0, 0))
shape('TR terms', 6.66, 3.55, 3.26, 0.42,
      para([('Fixed by APMB: ', 800, True, 'accent1'), ('Rs 15 bn premium | 12% equity | 30+20 yrs', 800)]) +
      para([('Bid variable: ', 800, True, 'accent1'), ('% of gross revenue; 3 financial bidders', 800)]),
      fc='tint', ln='accent1', anchor='ctr', ins=(45720, 18288))
shape('TR commentary', 10.0, 1.83, 2.76, 2.14,
      para([('Why JSW could bid higher', 1000, True, 'accent1')]) +
      bul('Captive cargo:', '10–11 MTPA of JSW Steel coking coal now via Krishnapatnam fills ~30% of Phase I from day one') +
      bul('Pricing freedom:', 'we model Rs 550/t (FY30E) vs Rs 400–530/t at Krishnapatnam') +
      bul('Need for capacity:', 'Keni slips to Dec-31E; JSW already held a 2023 berth allotment here') +
      bul('Cost of the gap:', '~Rs 0.6 bn in FY32E (~9% of EBITDA) vs paying the runner-up’s 5.51%'),
      fc='tint', anchor='t', ins=(45720, 45720))


# ---------------- BR: cost per tonne vs Keni ----------------
shape('BR subtitle', 6.64, 4.7, 3.3, 0.19, para([('Capex per MTPA (Rs bn): Ramayapatnam vs Keni', 900, True, 'accent1')], 'ctr'), ins=(0, 0))
# chart added by build/charts.py at (6.64, 4.9, 3.3, 1.45)
shape('BR compare', 6.66, 6.5, 3.26, 0.6,
      para([('Ramayapatnam vs Keni', 800, True, 'accent1')]) +
      para([('Revenue share: ', 800, True), ('10.08% vs royalty only', 800), ('  |  JSW stake: ', 800, True), ('88% vs 100%', 800)]) +
      para([('LoA to COD: ', 800, True), ('27 vs 97 months', 800), ('  |  COD: ', 800, True), ('Mar-29 vs Dec-31', 800)]),
      fc='tint', ln='accent1', anchor='ctr', ins=(45720, 18288))
shape('BR commentary', 10.0, 4.72, 2.76, 2.4,
      para([('What the premium buys', 1000, True, 'accent1')]) +
      bul('Dearer entry:', 'the Rs 15 bn premium on only 34 MTPA puts Phase I ~45% above Keni per tonne') +
      bul('Cheap expansion:', 'marine works and land are paid for; Phase II costs ~Rs 0.7 bn/MTPA') +
      bul('Time:', 'COD Mar-29 vs Dec-31 at Keni; ~Rs 17 bn of EBITDA in FY30–32E before Keni starts') +
      bul('Watch:', 'parity needs Phase II (Apr-30 to Mar-32E), and Keni pays no revenue share'),
      fc='tint', anchor='t', ins=(45720, 45720))

# ---------------- headline + source ----------------
for sp in tree.iter(f'{{{NSP}}}sp'):
    for tn in sp.iter(f'{{{NSA}}}t'):
        if tn.text == 'xxx':
            tn.text = 'From state project to JSW: how Ramayapatnam was structured and awarded'
        elif tn.text and tn.text.startswith('Source:'):
            tn.text = 'Source: APMB, media reports, Avendus Spark Research. Note: FY29–32E figures, dates and capex are Avendus Spark estimates; capex ex-GST, Ramayapatnam Phase I incl. Rs 15 bn premium'
t.write(path, xml_declaration=True, encoding='UTF-8', standalone=True)
print('slide2 ok')
