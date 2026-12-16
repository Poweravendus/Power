"""Slide 10: consolidated cash-flow table (top) and valuation table (bottom), from the latest model."""
import sys, openpyxl
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.dml import MSO_LINE
from pptx.oxml.ns import qn
from lxml import etree
NAVY, LIGHT, RED = RGBColor(0x33, 0x66, 0x99), RGBColor(0xDC, 0xE6, 0xF1), RGBColor(0xCD, 0x19, 0x1A)
WHITE, BLACK = RGBColor(0xFF, 0xFF, 0xFF), RGBColor(0, 0, 0)
MODEL = '/root/.claude/uploads/2c0b58ce-5fd3-51e5-88c1-06a103f7e73a/0888876d-JSW_Infra_2.xlsx'
wb = openpyxl.load_workbook(MODEL, data_only=True); C = wb['Consol']; V = wb['Valuation']
def _sl(prs, n):
    return prs.slides[{10: 11}[n] + 3]
prs = Presentation(sys.argv[1]); s = _sl(prs, 10); SA = s; SB = prs.slides[15]

def table(x, y, widths, heights, name):
    gf = s.shapes.add_table(len(heights), len(widths), Inches(x), Inches(y), Inches(sum(widths)), Inches(sum(heights)))
    gf.name = name; tbl = gf.table; tp = tbl._tbl.tblPr
    for a in ('firstRow', 'bandRow'): tp.set(a, '0')
    for i, w in enumerate(widths): tbl.columns[i].width = Inches(w)
    for i, h in enumerate(heights): tbl.rows[i].height = Inches(h)
    fr = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(sum(widths)), Inches(sum(heights)))
    fr.name = name + ' frame'; fr.fill.background(); fr.shadow.inherit = False; fr.line.color.rgb = NAVY; fr.line.width = Pt(0.75)
    return tbl

def put(tbl, r, c, txt, bold=False, col=BLACK, fill=None, al=PP_ALIGN.RIGHT, top=False, sz=9):
    cell = tbl.cell(r, c)
    cell.margin_left = cell.margin_right = Inches(0.05); cell.margin_top = cell.margin_bottom = Inches(0)
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf = cell.text_frame; tf.word_wrap = False; tf.text = txt or ' '; p = tf.paragraphs[0]; p.alignment = al
    f = p.runs[0].font; f.size = Pt(sz); f.bold = bold; f.name = 'Calibri'; f.color.rgb = col
    ep = p._p.find(qn('a:endParaRPr'))
    if ep is None: ep = etree.SubElement(p._p, qn('a:endParaRPr'))
    ep.set('lang', 'en-US'); ep.set('sz', str(int(sz * 100)))
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ('a:lnL', 'a:lnR', 'a:lnT', 'a:lnB'):
        on = tag == 'a:lnB' or (tag == 'a:lnT' and top)
        ln = etree.SubElement(tcPr, qn(tag), w='6350' if on else '0')
        if on:
            sf = etree.SubElement(ln, qn('a:solidFill')); etree.SubElement(sf, qn('a:srgbClr'), val='336699' if (tag == 'a:lnT' and top) else 'D9D9D9')
        else:
            etree.SubElement(ln, qn('a:noFill'))
    if fill is None: cell.fill.background()
    else: cell.fill.solid(); cell.fill.fore_color.rgb = fill
    for f2 in [x_ for x_ in tcPr if x_.tag in (qn('a:solidFill'), qn('a:noFill'))]:
        tcPr.remove(f2); tcPr.append(f2)

def fmt(v, d=0):
    if v is None or v == '' or v == '-': return '–'
    if abs(v) < 0.5 and d == 0: return '0'
    s_ = f'{abs(v):,.{d}f}'
    return f'({s_})' if v < 0 else s_


ORANGE = RGBColor(0xFF, 0xC0, 0x00)
TOT = LIGHT
C_ = PP_ALIGN.CENTER; L_ = PP_ALIGN.LEFT
def title_row(tbl, ncol, text, sz=9):
    for c in range(1, ncol): put(tbl, 0, c, '', fill=LIGHT, sz=sz)
    tbl.cell(0, 0).merge(tbl.cell(0, ncol - 1))
    put(tbl, 0, 0, text, True, NAVY, LIGHT, L_, sz=sz)


from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_MARKER_STYLE
X, W = 0.17, 12.66
def panel(x, y, w, h, title, name):
    fr = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    fr.name = name + ' frame'; fr.fill.background(); fr.shadow.inherit = False; fr.line.color.rgb = NAVY; fr.line.width = Pt(0.75)
    ts = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.24))
    ts.name = name + ' title'; ts.fill.solid(); ts.fill.fore_color.rgb = LIGHT; ts.line.color.rgb = NAVY; ts.line.width = Pt(0.75); ts.shadow.inherit = False
    tf = ts.text_frame; tf.margin_left = Inches(0.05); tf.margin_top = tf.margin_bottom = 0; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.text = title; r0 = tf.paragraphs[0].runs[0]; r0.font.size = Pt(9.5); r0.font.bold = True; r0.font.color.rgb = NAVY; r0.font.name = 'Calibri'
    return x + 0.05, y + 0.26, w - 0.1, h - 0.3

# ================= SLIDE A: debt charts (top) + condensed cash flow (bottom)
s = SA
YC = list(range(9, 20))                      # Consol cols: FY20 .. FY30E
YRS = [C.cell(2, c).value for c in YC]
FC = [16, 17, 18, 19]
def row(r): return [C.cell(r, c).value or 0 for c in YC]
def add(*rs): return [sum(t) for t in zip(*[row(r) for r in rs])]
CT, CH_ = 1.3, 2.55
debt = [v / 1000 for v in row(78)]; nde = row(231)
for k, (x, title) in enumerate(((X, 'JSW Infra – Total debt (Rs. bn)'), (6.58, 'JSW Infra – Net debt / EBITDA (x)'))):
    cx, cy, cw, chh = panel(x, CT, 6.25, CH_, title, ['Debt chart', 'ND-EBITDA chart'][k])
    cd = CategoryChartData(); cd.categories = YRS
    if k == 0:
        cd.add_series('Total debt', debt, number_format='#,##0')
        gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(cx), Inches(cy), Inches(cw), Inches(chh), cd)
        ch = gf.chart; pl = ch.plots[0]; pl.gap_width = 45; ser = pl.series[0]
        for i, yv in enumerate(YRS):
            pt = ser.points[i]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = NAVY if not yv.endswith('E') else RGBColor(0x8E, 0xB4, 0xE3)
        ch.value_axis.maximum_scale = max(debt) * 1.18
    else:
        cd.add_series('Net debt / EBITDA', nde, number_format='0.0"x"')
        gf = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(cx), Inches(cy), Inches(cw), Inches(chh), cd)
        ch = gf.chart; pl = ch.plots[0]; ser = pl.series[0]; ser.smooth = False
        ser.format.line.color.rgb = NAVY; ser.format.line.width = Pt(2)
        ser.marker.style = XL_MARKER_STYLE.CIRCLE; ser.marker.size = 6
        ser.marker.format.fill.solid(); ser.marker.format.fill.fore_color.rgb = NAVY; ser.marker.format.line.color.rgb = NAVY
        ch.value_axis.maximum_scale = 5.5; ch.value_axis.minimum_scale = 0
    gf.name = ['Total debt chart', 'Net debt to EBITDA chart'][k]
    ch.has_title = False; ch.has_legend = False; ch.font.size = Pt(9); ch.font.name = 'Calibri'
    pl.has_data_labels = True; dl = pl.data_labels; dl.font.size = Pt(9); dl.font.bold = True
    dl.number_format = '#,##0' if k == 0 else '0.0"x"'; dl.number_format_is_linked = False
    dl.position = XL_LABEL_POSITION.OUTSIDE_END if k == 0 else XL_LABEL_POSITION.ABOVE
    va = ch.value_axis; va.visible = False; va.has_major_gridlines = False
    ca = ch.category_axis; ca.tick_labels.font.size = Pt(9); ca.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
# shade the FY29E peak point on the ND/EBITDA line
pk = YRS.index('FY29E')
mp = ser.points[pk]; mp.marker.format.fill.solid(); mp.marker.format.fill.fore_color.rgb = RED; mp.marker.format.line.color.rgb = RED; mp.marker.size = 8

CF = [('Sources of funds', None, 'sec'),
      ('Operating cash flows before WC', row(179), ''),
      ('Other inflows (interest, dividends, asset sales)', add(180, 181), ''),
      ('Net debt increase/(decrease)', row(182), ''),
      ('Equity raised', row(183), ''),
      ('Total sources', row(185), 'tot'),
      ('Application of funds', None, 'sec'),
      ('Working capital', row(188), ''),
      ('Taxes paid', row(189), ''),
      ('Capex and investments (incl. JVs/subsidiaries)', add(190, 191, 192), ''),
      ('Interest paid', row(193), ''),
      ('Dividend paid', row(194), ''),
      ('Total application', row(196), 'tot'),
      ('Net cash generated', row(198), 'b'),
      ('Free cash flow to firm (FCFF)', row(200), 'b'),
      ('Free cash flow to equity (FCFE)', row(201), 'b')]
Y0 = CT + CH_ + 0.13
LW, TW = 3.0, 1.0
yw = (W - LW - TW) / len(YC)
widths = [LW] + [yw] * len(YC) + [TW]
NC = len(widths); HH = 0.2
RH = (7.22 - Y0 - 2 * HH) / len(CF)
heights = [HH, HH] + [RH] * len(CF)
tb = table(X, Y0, widths, heights, 'Cash-flow table')
title_row(tb, NC, 'JSW Infra – Consolidated cash flows (Rs. mn)')
put(tb, 1, 0, '', fill=LIGHT)
for j, yv in enumerate(YRS): put(tb, 1, j + 1, yv, True, NAVY, None, C_)
put(tb, 1, NC - 1, 'FY27–30E', True, NAVY, TOT, C_)
for i, (lab, vals, kind) in enumerate(CF):
    r = i + 2
    if kind == 'sec':
        put(tb, r, 0, lab, True, BLACK, LIGHT, L_)
        for c in range(1, NC): put(tb, r, c, '', fill=TOT if c == NC - 1 else None)
        continue
    b_ = kind in ('tot', 'b'); top = kind == 'tot' or lab.startswith('Net cash')
    put(tb, r, 0, lab, b_, BLACK, LIGHT, L_, top=top)
    for j, v in enumerate(vals): put(tb, r, j + 1, fmt(v), b_, al=C_, top=top)
    put(tb, r, NC - 1, fmt(sum(vals[YC.index(c)] for c in FC)), True, fill=TOT, al=C_, top=top)
cf_bottom = Y0 + sum(heights)
xb = X + LW + yw * YC.index(16)
bx = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(xb + 0.01), Inches(cf_bottom - RH * 3 + 0.01), Inches(yw * 4 + TW - 0.02), Inches(RH * 3 - 0.02))
bx.name = 'FY27-30E free cash flow highlight'; bx.fill.background(); bx.shadow.inherit = False
bx.line.color.rgb = RED; bx.line.width = Pt(1.5); bx.line.dash_style = MSO_LINE.DASH

# ================= SLIDE B: band chart (top) + valuation matrix (bottom)
s = SB
VC = list(range(4, 11))                        # Valuation cols D..J = FY24..FY30E
VY = ['FY24', 'FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
SH = 2330
def vr(r, d=0): return [fmt(V.cell(r, c).value, d) for c in VC]
ebitda = [V.cell(29, c).value for c in VC]
ndprev = [C.cell(233, c + 8).value for c in VC]          # Consol col for prior year net debt (FY23 = col 12)
def tp(m): return [(m * e - n) / SH for e, n in zip(ebitda, ndprev)]
for m, r_ in ((15, 33), (18, 34), (20, 35)):           # check the formula reproduces the model rows
    assert all(abs(a - V.cell(r_, c).value) < 0.6 for a, c in zip(tp(m), VC)), m
VAL = [('EV/ EBITDA methodology', None, None, 'sec'),
       ('Consolidated EBITDA', 'Rs. mn', vr(29), ''),
       ('At CMP of Rs. 321/share', 'implied EV/ EBITDA', vr(30), ''),
       ('-Target Price @12x EV/EBITDA', 'Rs./ share', [fmt(v) for v in tp(12)], ''),
       ('-Target Price @15x EV/EBITDA', 'Rs./ share', vr(33), ''),
       ('-Target Price @18x EV/EBITDA', 'Rs./ share', vr(34), ''),
       ('-Target Price @20x EV/EBITDA', 'Rs./ share', vr(35), '')]
BY, BH = 1.3, 3.0
vy0 = BY + BH + 0.15
VLW, VUW = 3.3, 1.9
vw = (W - VLW - VUW) / len(VY)
vwidths = [VLW, VUW] + [vw] * len(VY)
VRH = (7.22 - vy0) / (len(VAL) + 2)
vheights = [VRH] * (len(VAL) + 2)
vt = table(X, vy0, vwidths, vheights, 'Valuation table')
VS = 10
NV = len(vwidths)
title_row(vt, NV, 'JSW Infra – Valuation', VS)
put(vt, 1, 0, '', fill=LIGHT, sz=VS); put(vt, 1, 1, '', sz=VS)
for j, yv in enumerate(VY): put(vt, 1, j + 2, yv, True, NAVY, None, C_, sz=VS)
for i, (lab, unit, vals, kind) in enumerate(VAL):
    r = i + 2
    if kind == 'sec':
        put(vt, r, 0, lab, True, BLACK, LIGHT, L_, sz=VS)
        for c in range(1, NV): put(vt, r, c, '', sz=VS)
        continue
    put(vt, r, 0, lab, False, BLACK, LIGHT, L_, sz=VS); put(vt, r, 1, unit, False, al=L_, sz=VS)
    for j, v in enumerate(vals):
        hit = lab.startswith('-Target Price @18x') and VY[j] == 'FY28E'
        put(vt, r, j + 2, v, hit, BLACK, ORANGE if hit else None, C_, sz=VS)

# ---------------- 12M forward EV/EBITDA band (Bloomberg consensus, from user's band workbook)
import datetime as _dt, statistics as _st
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.enum.dml import MSO_LINE_DASH_STYLE
BAND = '/root/.claude/uploads/2c0b58ce-5fd3-51e5-88c1-06a103f7e73a/a9e0e84c-valuation_band_JSW_Infra.xlsx'
bw = openpyxl.load_workbook(BAND, data_only=True)['Valuation Band']
pts = []
for r in range(4, bw.max_row + 1):
    d, v = bw.cell(r, 17).value, bw.cell(r, 20).value
    if isinstance(d, _dt.datetime) and isinstance(v, (int, float)) and d.weekday() < 5:
        pts.append((d.date(), v))
avg, p1, m1, p2, m2 = [bw.cell(12, c).value for c in (32, 33, 34, 35, 36)]
cur = pts[-1][1]
cd = CategoryChartData(number_format='0.0')
cd.categories = [d for d, _ in pts]
n = len(pts)
cd.add_series('12M fwd EV/EBITDA (x)', [v for _, v in pts])
cd.add_series(f'Average ({avg:.1f}x)', [avg] * n)
cd.add_series(f'±1 SD ({p1:.1f}x / {m1:.1f}x)', [p1] * n)
cd.add_series('-1 SD', [m1] * n)
cd.add_series(f'±2 SD ({p2:.1f}x / {m2:.1f}x)', [p2] * n)
cd.add_series('-2 SD', [m2] * n)
CX, CY, CW = X, BY, W
CH = BH
VRH = 0.24
# frame + title strip in the same style as the tables
fr = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(CX), Inches(CY), Inches(CW), Inches(CH))
fr.name = 'Band frame'; fr.fill.background(); fr.shadow.inherit = False; fr.line.color.rgb = NAVY; fr.line.width = Pt(0.75)
ts = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(CX), Inches(CY), Inches(CW), Inches(VRH))
ts.name = 'Band title'; ts.fill.solid(); ts.fill.fore_color.rgb = LIGHT; ts.line.color.rgb = NAVY; ts.line.width = Pt(0.75); ts.shadow.inherit = False
tf = ts.text_frame; tf.margin_left = Inches(0.05); tf.margin_top = tf.margin_bottom = 0; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
tf.text = 'JSW Infra – 12M forward EV/EBITDA (x)'; r0 = tf.paragraphs[0].runs[0]
r0.font.size = Pt(9.5); r0.font.bold = True; r0.font.color.rgb = NAVY; r0.font.name = 'Calibri'
gf = s.shapes.add_chart(XL_CHART_TYPE.LINE, Inches(CX + 0.05), Inches(CY + VRH + 0.02), Inches(CW - 0.1), Inches(CH - VRH - 0.05), cd)
gf.name = 'EV/EBITDA band chart'; ch = gf.chart
ch.has_title = False; ch.has_legend = True; ch.legend.position = XL_LEGEND_POSITION.BOTTOM; ch.legend.include_in_layout = False
ch.legend.font.size = Pt(8); ch.legend.font.name = 'Calibri'
GREY = RGBColor(0x7F, 0x7F, 0x7F)
style = [(NAVY, 1.5, None), (GREY, 1.0, MSO_LINE_DASH_STYLE.DASH), (RGBColor(0x8E, 0xB4, 0xE3), 1.0, MSO_LINE_DASH_STYLE.DASH),
         (RGBColor(0x8E, 0xB4, 0xE3), 1.0, MSO_LINE_DASH_STYLE.DASH), (RED, 1.0, MSO_LINE_DASH_STYLE.SQUARE_DOT), (RED, 1.0, MSO_LINE_DASH_STYLE.SQUARE_DOT)]
for ser, (col, w, dash) in zip(ch.plots[0].series, style):
    ser.smooth = False; ser.marker.style = None
    from pptx.enum.chart import XL_MARKER_STYLE
    ser.marker.style = XL_MARKER_STYLE.NONE
    ser.format.line.color.rgb = col; ser.format.line.width = Pt(w)
    if dash: ser.format.line.dash_style = dash
# hide duplicate legend entries for -1 SD and -2 SD
leg = ch.legend._element
for idx in (3, 5):
    le = etree.SubElement(leg, qn('c:legendEntry'))
    etree.SubElement(le, qn('c:idx'), val=str(idx)); etree.SubElement(le, qn('c:delete'), val='1')
    leg.remove(le); leg.insert(1, le)
# label the latest point
lp = ch.plots[0].series[0].points[n - 1]
lp.data_label.has_text_frame = True; lp.data_label.text_frame.text = f'{cur:.1f}x'
lp.data_label.position = XL_LABEL_POSITION.RIGHT
lr = lp.data_label.text_frame.paragraphs[0].runs[0]; lr.font.size = Pt(8); lr.font.bold = True; lr.font.color.rgb = NAVY
va = ch.value_axis; va.minimum_scale = 15; va.maximum_scale = 33; va.major_unit = 3
va.has_major_gridlines = False; va.tick_labels.font.size = Pt(8); va.tick_labels.number_format = '0"x"'; va.tick_labels.number_format_is_linked = False
va.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
ca = ch.category_axis; ca.tick_labels.font.size = Pt(8); ca.tick_labels.number_format = 'mmm-yy'; ca.tick_labels.number_format_is_linked = False
ca.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
cax = ca._element
for tag, val in (('c:majorUnit', '6'), ('c:majorTimeUnit', 'months'), ('c:baseTimeUnit', 'days')):
    e = cax.find(qn(tag))
    if e is None: e = etree.SubElement(cax, qn(tag))
    e.set('val', val)


prs.save(sys.argv[1]); print('table10 ok')
