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
    put(tb, r, 0, lab, True, BLACK, LIGHT, L_, top=top)
    for j, v in enumerate(vals): put(tb, r, j + 1, fmt(v), b_, al=C_, top=top)
    put(tb, r, NC - 1, fmt(sum(vals[YC.index(c)] for c in FC)), True, al=C_, top=top)
cf_bottom = Y0 + sum(heights)
xb = X + LW + yw * YC.index(16)
bx = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(xb + 0.01), Inches(cf_bottom - RH * 3 + 0.01), Inches(yw * 4 + TW - 0.02), Inches(RH * 3 - 0.02))
bx.name = 'FY27-30E free cash flow highlight'; bx.fill.background(); bx.shadow.inherit = False
bx.line.color.rgb = RED; bx.line.width = Pt(1.5); bx.line.dash_style = MSO_LINE.DASH

# ---------------- valuation table
VC = list(range(4, 11))
VY = ['FY24', 'FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
def vr(r, d=0): return [fmt(V.cell(r, c).value, d) for c in VC]
VAL = [('P/E methodology', None, None, 'sec'),
       ('Consolidated EPS', 'Rs./ share', vr(22, 1), ''),
       ('At CMP of Rs. 318/share', 'implied P/E', vr(23), ''),
       ('-Target Price @30x P/E', 'Rs./ share', vr(24), ''),
       ('-Target Price @40x P/E', 'Rs./ share', vr(25), ''),
       ('-Target Price @50x P/E', 'Rs./ share', vr(26), ''),
       ('EV/ EBITDA methodology', None, None, 'sec'),
       ('Consolidated EBITDA', 'Rs. mn', vr(29), ''),
       ('At CMP of Rs. 318/share', 'implied EV/ EBITDA', vr(30), ''),
       ('-Target Price @15x EV/EBITDA', 'Rs./ share', vr(33), ''),
       ('-Target Price @18x EV/EBITDA', 'Rs./ share', vr(34), ''),
       ('-Target Price @20x EV/EBITDA', 'Rs./ share', vr(35), '')]
vy0 = cf_bottom + 0.12
vw = (W - LW - 1.6) / 7
vwidths = [LW, 1.6] + [vw] * 7
vheights = [HH, HH] + [RH] * len(VAL)
vt = table(X, vy0, vwidths, vheights, 'Valuation table')
title_row(vt, 9, 'JSW Infra – Valuation')
put(vt, 1, 0, '', fill=LIGHT); put(vt, 1, 1, '')
for j, yv in enumerate(VY): put(vt, 1, j + 2, yv, True, NAVY, None, C_)
for i, (lab, unit, vals, kind) in enumerate(VAL):
    r = i + 2
    if kind == 'sec':
        put(vt, r, 0, lab, True, BLACK, LIGHT, L_)
        for c in range(1, 9): put(vt, r, c, '')
        continue
    put(vt, r, 0, lab, True, BLACK, LIGHT, L_); put(vt, r, 1, unit, True, al=L_)
    for j, v in enumerate(vals):
        hit = lab.startswith('-Target Price @18x') and VY[j] == 'FY28E'
        put(vt, r, j + 2, v, hit, BLACK, ORANGE if hit else None, C_)
prs.save(sys.argv[1]); print('table10 ok', round(vy0 + sum(vheights), 2))
