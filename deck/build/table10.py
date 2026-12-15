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
MODEL = '/root/.claude/uploads/2c0b58ce-5fd3-51e5-88c1-06a103f7e73a/c219c839-JSW_Infra_2.xlsx'
wb = openpyxl.load_workbook(MODEL, data_only=True); C = wb['Consol']; V = wb['Valuation']
def _sl(prs, n):
    return prs.slides[{10: 9}[n]]
prs = Presentation(sys.argv[1]); s = _sl(prs, 10)

def table(x, y, widths, heights, name):
    gf = s.shapes.add_table(len(heights), len(widths), Inches(x), Inches(y), Inches(sum(widths)), Inches(sum(heights)))
    gf.name = name; tbl = gf.table; tp = tbl._tbl.tblPr
    for a in ('firstRow', 'bandRow'): tp.set(a, '0')
    for i, w in enumerate(widths): tbl.columns[i].width = Inches(w)
    for i, h in enumerate(heights): tbl.rows[i].height = Inches(h)
    fr = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(sum(widths)), Inches(sum(heights)))
    fr.name = name + ' frame'; fr.fill.background(); fr.shadow.inherit = False; fr.line.color.rgb = NAVY; fr.line.width = Pt(0.75)
    return tbl

def put(tbl, r, c, txt, bold=False, col=BLACK, fill=None, al=PP_ALIGN.RIGHT, top=False, sz=8):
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
C_ = PP_ALIGN.CENTER; L_ = PP_ALIGN.LEFT
def title_row(tbl, ncol, text):
    for c in range(1, ncol): put(tbl, 0, c, '', fill=LIGHT)
    tbl.cell(0, 0).merge(tbl.cell(0, ncol - 1))
    put(tbl, 0, 0, text, True, NAVY, LIGHT, L_)

# ---------------- cash-flow table (FY20 onwards)
YC = list(range(9, 20))                      # FY20 .. FY30E
YRS = [C.cell(2, c).value for c in YC]
FC = [16, 17, 18, 19]
def row(r): return [C.cell(r, c).value or 0 for c in YC]
def add(*rs): return [sum(t) for t in zip(*[row(r) for r in rs])]
CF = [('Sources of funds', None, 'sec'),
      ('Operating cash flows before WC', row(179), ''),
      ('Other inflows (interest, dividends, asset sales)', add(180, 181), ''),
      ('Net debt increase/(decrease)', row(182), ''),
      ('Equity raised', row(183), ''),
      ('Total sources', row(185), 'tot'),
      ('Application of funds', None, 'sec'),
      ('Working capital', row(188), ''),
      ('Taxes paid', row(189), ''),
      ('Capex', row(190), ''),
      ('Investments (incl. JVs/subsidiaries)', add(191, 192), ''),
      ('Interest paid', row(193), ''),
      ('Dividend paid', row(194), ''),
      ('Others', row(195), ''),
      ('Total application', row(196), 'tot'),
      ('Net cash generated', row(198), 'b'),
      ('Free cash flow to firm (FCFF)', row(200), 'b'),
      ('Free cash flow to equity (FCFE)', row(201), 'b')]
X, W, Y0 = 0.17, 12.66, 1.3
LW, TW = 3.0, 1.0
yw = (W - LW - TW) / len(YC)
widths = [LW] + [yw] * len(YC) + [TW]
NC = len(widths); RH = 0.16; HH = 0.2
heights = [HH, HH] + [RH] * len(CF)
tb = table(X, Y0, widths, heights, 'Cash-flow table')
title_row(tb, NC, 'JSW Infra – Consolidated cash flows (Rs. mn)')
put(tb, 1, 0, '', fill=LIGHT)
for j, yv in enumerate(YRS): put(tb, 1, j + 1, yv, True, NAVY, None, C_)
put(tb, 1, NC - 1, 'FY27–30E', True, NAVY, None, C_)
for i, (lab, vals, kind) in enumerate(CF):
    r = i + 2
    if kind == 'sec':
        put(tb, r, 0, lab, True, BLACK, LIGHT, L_)
        for c in range(1, NC): put(tb, r, c, '')
        continue
    b_ = kind in ('tot', 'b'); top = kind == 'tot' or lab.startswith('Net cash')
    put(tb, r, 0, lab, b_, BLACK, LIGHT, L_, top=top)
    for j, v in enumerate(vals): put(tb, r, j + 1, fmt(v), b_, al=C_, top=top)
    put(tb, r, NC - 1, fmt(sum(vals[YC.index(c)] for c in FC)), True, al=C_, top=top)
cf_bottom = Y0 + sum(heights)
xb = X + LW + yw * YC.index(16)
bx = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(xb + 0.01), Inches(cf_bottom - RH * 3 + 0.01), Inches(yw * 4 + TW - 0.02), Inches(RH * 3 - 0.02))
bx.name = 'FY27-30E free cash flow highlight'; bx.fill.background(); bx.shadow.inherit = False
bx.line.color.rgb = RED; bx.line.width = Pt(1.5); bx.line.dash_style = MSO_LINE.DASH

# ---------------- valuation table
VC = list(range(6, 11))
VY = ['FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
def vr(r, d=0): return [fmt(V.cell(r, c).value, d) for c in VC]
VAL = [('EV/ EBITDA methodology', None, None, 'sec'),
       ('Consolidated EBITDA', 'Rs. mn', vr(29), ''),
       ('At CMP of Rs. 318/share', 'implied EV/ EBITDA', vr(30), ''),
       ('-Target Price @15x EV/EBITDA', 'Rs./ share', vr(33), ''),
       ('-Target Price @18x EV/EBITDA', 'Rs./ share', vr(34), ''),
       ('-Target Price @20x EV/EBITDA', 'Rs./ share', vr(35), '')]
vy0 = cf_bottom + 0.12
VLW, VUW = 2.15, 1.15
vw = (6.25 - VLW - VUW) / 5
vwidths = [VLW, VUW] + [vw] * 5
vheights = [HH, HH] + [RH] * len(VAL)
vt = table(X, vy0, vwidths, vheights, 'Valuation table')
title_row(vt, 7, 'JSW Infra – Valuation')
put(vt, 1, 0, '', fill=LIGHT); put(vt, 1, 1, '')
for j, yv in enumerate(VY): put(vt, 1, j + 2, yv, True, NAVY, None, C_)
for i, (lab, unit, vals, kind) in enumerate(VAL):
    r = i + 2
    if kind == 'sec':
        put(vt, r, 0, lab, True, BLACK, LIGHT, L_)
        for c in range(1, 7): put(vt, r, c, '')
        continue
    put(vt, r, 0, lab, False, BLACK, LIGHT, L_); put(vt, r, 1, unit, False, al=L_)
    for j, v in enumerate(vals):
        hit = lab.startswith('-Target Price @18x') and VY[j] == 'FY28E'
        put(vt, r, j + 2, v, hit, BLACK, ORANGE if hit else None, C_)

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
CX, CY, CW = 6.58, vy0, 6.25
CH = 7.28 - CY
# frame + title strip in the same style as the tables
fr = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(CX), Inches(CY), Inches(CW), Inches(CH))
fr.name = 'Band frame'; fr.fill.background(); fr.shadow.inherit = False; fr.line.color.rgb = NAVY; fr.line.width = Pt(0.75)
ts = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(CX), Inches(CY), Inches(CW), Inches(HH))
ts.name = 'Band title'; ts.fill.solid(); ts.fill.fore_color.rgb = LIGHT; ts.line.color.rgb = NAVY; ts.line.width = Pt(0.75); ts.shadow.inherit = False
tf = ts.text_frame; tf.margin_left = Inches(0.05); tf.margin_top = tf.margin_bottom = 0; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
tf.text = 'JSW Infra – 12M forward EV/EBITDA (x)'; r0 = tf.paragraphs[0].runs[0]
r0.font.size = Pt(8); r0.font.bold = True; r0.font.color.rgb = NAVY; r0.font.name = 'Calibri'
gf = s.shapes.add_chart(XL_CHART_TYPE.LINE, Inches(CX + 0.05), Inches(CY + HH + 0.02), Inches(CW - 0.1), Inches(CH - HH - 0.05), cd)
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

# ---------------- takeaway box under the valuation table
by = vy0 + sum(vheights) + 0.12
bh = 7.28 - by
lo = min(v for _, v in pts)
fy27, fy28 = V.cell(29, 7).value, V.cell(29, 8).value
bx2 = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(X), Inches(by), Inches(6.25), Inches(bh))
bx2.name = 'Valuation takeaways'; bx2.fill.solid(); bx2.fill.fore_color.rgb = LIGHT; bx2.line.fill.background(); bx2.shadow.inherit = False
tf = bx2.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
tf.margin_left = tf.margin_right = Inches(0.1); tf.margin_top = tf.margin_bottom = Inches(0.04)
items = [('Below its own average: ', f'at Rs 318 the stock trades at {cur:.1f}x 12M forward EV/EBITDA vs its {avg:.1f}x average since Jan-24, ~{abs(cur - avg) / (p1 - avg):.1f} SD below'),
         ('Our 18x is conservative: ', f'it sits near the –2 SD level ({m2:.1f}x) and below the {lo:.1f}x low of the period'),
         ('Earnings-led, not re-rating-led: ', f'the TP rests on FY28E EBITDA of Rs {fy28 / 1000:.1f} bn, +{(fy28 / fy27 - 1) * 100:.0f}% over FY27E')]
for k, (b, t_) in enumerate(items):
    pp = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
    pPr = pp._p.get_or_add_pPr(); pPr.set('marL', '114300'); pPr.set('indent', '-114300')
    bu = etree.SubElement(pPr, qn('a:buFont')); bu.set('typeface', 'Wingdings')
    bc = etree.SubElement(pPr, qn('a:buChar')); bc.set('char', '§')
    pp.alignment = PP_ALIGN.LEFT
    if k: pp.space_before = Pt(4)
    for txt, bold in ((b, True), (t_, False)):
        rr = pp.add_run(); rr.text = txt; rr.font.size = Pt(9); rr.font.bold = bold; rr.font.name = 'Calibri'; rr.font.color.rgb = BLACK

prs.save(sys.argv[1]); print('table10 ok', round(vy0 + sum(vheights), 2))
