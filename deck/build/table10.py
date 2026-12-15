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
        on = tag == 'a:lnT' and top
        ln = etree.SubElement(tcPr, qn(tag), w='9525' if on else '0')
        if on:
            sf = etree.SubElement(ln, qn('a:solidFill')); etree.SubElement(sf, qn('a:srgbClr'), val='336699')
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

# ---------------- cash-flow table
YC = list(range(7, 20))                      # FY18 .. FY30E
YRS = [C.cell(2, c).value for c in YC]
FC = [16, 17, 18, 19]                        # FY27E-FY30E
def row(r): return [C.cell(r, c).value or 0 for c in YC]
def add(*rs): return [sum((x if isinstance(x, (int, float)) else 0) for x in t) for t in zip(*[row(r) for r in rs])]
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
X, W = 0.17, 12.66
yw = (W - 2.75 - 0.95) / 13
widths = [2.75] + [yw] * 13 + [0.95]
RH = 0.178
heights = [0.22] + [RH] * len(CF)
tb = table(X, 1.3, widths, heights, 'Cash-flow table')
put(tb, 0, 0, 'Consolidated cash flows (Rs. mn)', True, WHITE, NAVY, PP_ALIGN.LEFT)
for j, yv in enumerate(YRS): put(tb, 0, j + 1, yv, True, WHITE, NAVY, PP_ALIGN.RIGHT)
put(tb, 0, 14, 'FY27–30E', True, WHITE, NAVY, PP_ALIGN.RIGHT)
for i, (lab, vals, kind) in enumerate(CF):
    r = i + 1
    if kind == 'sec':
        for c in range(15): put(tb, r, c, lab if c == 0 else '', True, NAVY, LIGHT, PP_ALIGN.LEFT)
        continue
    b_ = kind in ('tot', 'b'); top = kind == 'tot' or lab.startswith('Net cash')
    put(tb, r, 0, lab, b_, al=PP_ALIGN.LEFT, top=top)
    for j, v in enumerate(vals): put(tb, r, j + 1, fmt(v), b_, top=top)
    tot = sum(vals[YC.index(c)] for c in FC)
    put(tb, r, 14, fmt(tot), True, fill=LIGHT, top=top)
cf_bottom = 1.3 + sum(heights)
# red dashed box around FY27E-FY30E FCFF/FCFE block (the funding gap)
xb = X + 2.75 + yw * 9
bx = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(xb + 0.01), Inches(1.3 + 0.22 + RH * (len(CF) - 3) + 0.01), Inches(yw * 4 + 0.95 - 0.02), Inches(RH * 3 - 0.02))
bx.name = 'FY27-30E free cash flow highlight'; bx.fill.background(); bx.shadow.inherit = False
bx.line.color.rgb = RED; bx.line.width = Pt(1.5); bx.line.dash_style = MSO_LINE.DASH

# ---------------- valuation table
VC = list(range(4, 11))                      # FY24 .. FY30E
VY = ['FY24', 'FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
def vr(r, d=0): return [fmt(V.cell(r, c).value, d) for c in VC]
VAL = [('P/E methodology', None, None, 'sec'),
       ('Consolidated EPS', 'Rs/share', vr(22, 1), 'b'),
       ('Implied P/E at CMP of Rs 318', 'x', vr(23), ''),
       ('Target price @30x P/E', 'Rs/share', vr(24), ''),
       ('Target price @40x P/E', 'Rs/share', vr(25), ''),
       ('Target price @50x P/E', 'Rs/share', vr(26), ''),
       ('EV/EBITDA methodology', None, None, 'sec'),
       ('Consolidated EBITDA', 'Rs. mn', vr(29), 'b'),
       ('Implied EV/EBITDA at CMP of Rs 318', 'x', vr(30), ''),
       ('Target price @15x EV/EBITDA', 'Rs/share', vr(33), ''),
       ('Target price @18x EV/EBITDA', 'Rs/share', vr(34), 'b'),
       ('Target price @20x EV/EBITDA', 'Rs/share', vr(35), '')]
vy0 = cf_bottom + 0.16
vw = (W - 3.4 - 1.0) / 7
vwidths = [3.4, 1.0] + [vw] * 7
vheights = [0.22] + [RH] * len(VAL)
vt = table(X, vy0, vwidths, vheights, 'Valuation table')
put(vt, 0, 0, 'JSW Infra – valuation', True, WHITE, NAVY, PP_ALIGN.LEFT); put(vt, 0, 1, '', True, WHITE, NAVY)
for j, yv in enumerate(VY): put(vt, 0, j + 2, yv, True, WHITE, NAVY)
for i, (lab, unit, vals, kind) in enumerate(VAL):
    r = i + 1
    if kind == 'sec':
        for c in range(9): put(vt, r, c, lab if c == 0 else '', True, NAVY, LIGHT, PP_ALIGN.LEFT)
        continue
    b_ = kind == 'b'
    put(vt, r, 0, lab, b_, al=PP_ALIGN.LEFT); put(vt, r, 1, unit, False, al=PP_ALIGN.LEFT)
    for j, v in enumerate(vals):
        hit = lab.startswith('Target price @18x') and VY[j] == 'FY28E'
        put(vt, r, j + 2, v, b_ or hit, RED if hit else BLACK)
# red dashed box on the chosen TP: 18x on FY28E
ri = [i for i, v in enumerate(VAL) if v[0].startswith('Target price @18x')][0] + 1
xc = X + 3.4 + 1.0 + vw * 4
hb = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(xc + 0.02), Inches(vy0 + 0.22 + RH * (ri - 1) + 0.005), Inches(vw - 0.04), Inches(RH - 0.01))
hb.name = 'TP highlight'; hb.fill.background(); hb.shadow.inherit = False
hb.line.color.rgb = RED; hb.line.width = Pt(1.5); hb.line.dash_style = MSO_LINE.DASH
prs.save(sys.argv[1]); print('table10 ok', round(vy0 + sum(vheights), 2))
