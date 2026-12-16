"""Slide 7 table (left half) and three paired bar charts (right)."""
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.dml import MSO_LINE
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.oxml.ns import qn
from lxml import etree
NAVY, LIGHT, RED, GREY = RGBColor(0x33, 0x66, 0x99), RGBColor(0xDC, 0xE6, 0xF1), RGBColor(0xCD, 0x19, 0x1A), RGBColor(0xA6, 0xA6, 0xA6)
WHITE, BLACK = RGBColor(0xFF, 0xFF, 0xFF), RGBColor(0, 0, 0)
GREY_D = RGBColor(0x59, 0x59, 0x59)
def _sl(prs, n):
    # source slide file -> position in deck (python-pptx renames parts on save)
    return prs.slides[{2: 1, 8: 4, 7: 6, 9: 8, 4: 9, 5: 10, 6: 11, 10: 12}[n] + 3]
prs = Presentation(sys.argv[1]); s = _sl(prs,9)
ROWS = [  # label, ram, ram %EV, keni, keni %EV, kind
 ('Step 1 – What the port earns in a year', '', '', '', '', 'sec'),
 ('Capacity, MTPA', '34', '', '30', '', ''),
 ('Utilisation, %', '75%', '', '75%', '', ''),
 ('Volume, MT', '25.5', '', '22.5', '', ''),
 ('Realisation, Rs/t', '583', '', '600', '', ''),
 ('Revenue', '14,879', '', '13,500', '', ''),
 ('EBITDA margin before revenue share, %', '60.1%', '', '65.0%', '', ''),
 ('EBITDA before revenue share', '8,939', '', '8,775', '', 'b'),
 ('Revenue share to the state, %', '10.08%', '', '–', '', ''),
 ('Step 2 – What the port is worth', '', '', '', '', 'sec'),
 ('EV / EBITDA multiple, x', '18x', '', '18x', '', ''),
 ('Port EV', '160,909', '100%', '157,950', '100%', 'b'),
 ('Step 3 – Who takes a slice', '', '', '', '', 'sec'),
 ('Less: revenue share to the state (capitalised)', '(26,997)', '(17%)', '–', '–', ''),
 ('Less: project capex', '(52,000)', '(32%)', '(41,190)', '(26%)', ''),
 ('Less: upfront premium to APMB', '(15,000)', '(9%)', '–', '–', ''),
 ('Value created – 100% of SPV', '66,912', '42%', '116,760', '74%', 'b'),
 ('Less: APMB 12% of SPV equity', '(9,637)', '(6%)', '–', '–', ''),
 ('Value flowing to JSW Infra', '57,275', '36%', '116,760', '74%', 'b'),
 ('Value per JSW Infra share, Rs', '24.6', '', '50.1', '', 'tot'),
 ('Sensitivity at 15x EV/EBITDA', '', '', '', '', 'sec'),
 ('Value per JSW Infra share at 15x, Rs', '16.2', '28%', '38.8', '69%', 'b'),
]
X, Y, W = 0.17, 1.36, 6.25
widths = [2.89, 0.98, 0.7, 0.98, 0.7]
heights = [0.3, 0.24] + [0.225 if r[5] == 'sec' else 0.23 for r in ROWS]
gf = s.shapes.add_table(len(heights), 5, Inches(X), Inches(Y), Inches(W), Inches(sum(heights)))
gf.name = 'Value flow table'
tbl = gf.table; tp = tbl._tbl.tblPr
for a in ('firstRow', 'bandRow'): tp.set(a, '0')
sid = tp.find(qn('a:tableStyleId'))
if sid is not None: sid.text = '{5940675A-B579-460E-94D1-54222C63F5DA}'
for i, w in enumerate(widths): tbl.columns[i].width = Inches(w)
for i, h in enumerate(heights): tbl.rows[i].height = Inches(h)
def put(r, c, txt, bold=False, col=BLACK, fill=None, al=PP_ALIGN.RIGHT, bot=False, sz=9):
    cell = tbl.cell(r, c)
    cell.margin_left = cell.margin_right = Inches(0.06); cell.margin_top = cell.margin_bottom = Inches(0)
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf = cell.text_frame; tf.word_wrap = True; tf.text = txt or ' '; p = tf.paragraphs[0]; p.alignment = al
    f = p.runs[0].font; f.size = Pt(sz + 1); f.bold = bold; f.name = 'Calibri'; f.color.rgb = col
    ep = p._p.find(qn('a:endParaRPr'))
    if ep is None: ep = etree.SubElement(p._p, qn('a:endParaRPr'))
    ep.set('lang', 'en-US'); ep.set('sz', str(int((sz + 1) * 100)))
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ('a:lnL', 'a:lnR', 'a:lnT', 'a:lnB'):
        ln = etree.SubElement(tcPr, qn(tag), w='9525' if (tag == 'a:lnB' and bot) else '0')
        if tag == 'a:lnB' and bot:
            sf = etree.SubElement(ln, qn('a:solidFill')); etree.SubElement(sf, qn('a:srgbClr'), val='BFBFBF')
        else:
            etree.SubElement(ln, qn('a:noFill'))
    if fill is None: cell.fill.background()
    else: cell.fill.solid(); cell.fill.fore_color.rgb = fill
    for f2 in [x for x in tcPr if x.tag in (qn('a:solidFill'), qn('a:noFill'))]:
        tcPr.remove(f2); tcPr.append(f2)
put(0, 0, 'Value flow to JSW Infra (steady state)', True, WHITE, NAVY, PP_ALIGN.LEFT)
put(0, 1, 'Ramayapatnam Ph 1', True, WHITE, NAVY, PP_ALIGN.CENTER); put(0, 2, '', True, WHITE, NAVY)
put(0, 3, 'Keni', True, WHITE, NAVY, PP_ALIGN.CENTER); put(0, 4, '', True, WHITE, NAVY)
tbl.cell(0, 1).merge(tbl.cell(0, 2)); tbl.cell(0, 3).merge(tbl.cell(0, 4))
for c, h in enumerate(['Rs. mn unless stated', 'Rs. mn', '% of EV', 'Rs. mn', '% of EV']):
    put(1, c, h, True, fill=LIGHT, al=PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER, sz=8)
for i, (lab, r, rp, k, kp, kind) in enumerate(ROWS):
    row = i + 2
    if kind == 'sec':
        for c in range(5): put(row, c, lab if c == 0 else '', True, NAVY, LIGHT, PP_ALIGN.LEFT, sz=8)
        continue
    b_ = kind in ('b', 'tot'); fc = RED if kind == 'tot' else BLACK
    put(row, 0, lab, b_, al=PP_ALIGN.LEFT, bot=True, sz=8)
    for c, v in ((1, r), (2, rp), (3, k), (4, kp)):
        put(row, c, v, b_, RED if (kind == 'tot' and c == 1) else BLACK, al=PP_ALIGN.CENTER, bot=True, sz=8)
fr = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(X), Inches(Y), Inches(W), Inches(sum(heights)))
fr.name = 'Table frame'; fr.fill.background(); fr.shadow.inherit = False; fr.line.color.rgb = NAVY; fr.line.width = Pt(0.75)
bx = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(X + widths[0] + 0.02), Inches(Y + 0.02), Inches(widths[1] + widths[2] - 0.04), Inches(sum(heights) - 0.04))
bx.name = 'Ramayapatnam highlight'; bx.fill.background(); bx.shadow.inherit = False
bx.line.color.rgb = RED; bx.line.width = Pt(1.75); bx.line.dash_style = MSO_LINE.DASH
# three paired charts
WF = [('Ramayapatnam Ph 1', ['Port EV', 'Rev. share', 'Capex', 'Premium', 'APMB 12%', 'To JSW'],
       [0, 83, 51, 42, 36, 0], [100, 17, 32, 9, 6, 36], ['100%', '–17%', '–32%', '–9%', '–6%', '36%'], 6.7, 3.75),
      ('Keni', ['Port EV', 'Capex', 'To JSW'], [0, 74, 0], [100, 26, 74], ['100%', '–26%', '74%'], 10.55, 2.15)]
from pptx.enum.chart import XL_LEGEND_POSITION
for ttl, cats, base, vis, labs, x, w in WF:
    cd = CategoryChartData(); cd.categories = cats
    cd.add_series('base', base); cd.add_series(ttl, vis)
    g = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_STACKED, Inches(x), Inches(1.85), Inches(w), Inches(4.05), cd)
    g.name = f'Waterfall {ttl}'; ch = g.chart; ch.has_legend = False; ch.has_title = True
    ch.chart_title.text_frame.text = ttl
    tf = ch.chart_title.text_frame.paragraphs[0].runs[0].font; tf.size = Pt(10); tf.bold = True; tf.color.rgb = NAVY
    ch.font.size = Pt(9); ch.font.name = 'Calibri'
    pl = ch.plots[0]; pl.gap_width = 40
    b0 = pl.series[0]; b0.format.fill.background(); b0.format.line.fill.background()
    sv = pl.series[1]
    last = len(cats) - 1
    for j in range(len(cats)):
        pt = sv.points[j]; pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = NAVY if j == 0 else (RED if (j == last and 'Ramaya' in ttl) else (GREY_D if j == last else GREY))
        dl = pt.data_label; dl.has_text_frame = True; dl.text_frame.text = labs[j]
        dl.position = XL_LABEL_POSITION.INSIDE_END if vis[j] >= 15 else XL_LABEL_POSITION.CENTER
        f = dl.text_frame.paragraphs[0].runs[0].font; f.size = Pt(9.5); f.bold = True
        f.color.rgb = WHITE if (j == 0 or j == last or vis[j] >= 15) else BLACK
    va = ch.value_axis; va.visible = False; va.has_major_gridlines = False; va.minimum_scale = 0; va.maximum_scale = 108
    ca = ch.category_axis; ca.tick_labels.font.size = Pt(9); ca.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
for txt, x, w in (('Rs 24.6/share to JSW', 6.7, 3.75), ('Rs 50.1/share to JSW', 10.55, 2.15)):
    tb = s.shapes.add_textbox(Inches(x), Inches(5.95), Inches(w), Inches(0.3)); tb.name = 'Per-share ' + txt
    p = tb.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER; r_ = p.add_run(); r_.text = txt
    r_.font.size = Pt(11); r_.font.bold = True; r_.font.color.rgb = RED if '24.6' in txt else GREY_D
prs.save(sys.argv[1]); print('table9 ok')
